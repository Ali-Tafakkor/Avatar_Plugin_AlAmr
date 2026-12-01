import {readFile,writeFile} from 'node:fs/promises';
import {registerHooks} from 'node:module';

const lab=new URL('../../../avatar-lab/package.json',import.meta.url).href;
const hook=registerHooks({resolve(id,context,next){
  return id==='three'?next(id,{...context,parentURL:lab}):next(id,context);
}});
const {Bone,Group}=await import('three');
const {createGaitFit}=await import('../gait.mjs');
hook.deregister();

// Apply exactly the studio's fit to the two embedded clips in a freshly
// exported GLB. The input/output path is a temporary file owned by build.py.
const path=process.argv[2],file=await readFile(path);
const end=20+file.readUInt32LE(12),doc=JSON.parse(file.toString('utf8',20,end));
function floats(index) {
  const a=doc.accessors[index],v=doc.bufferViews[a.bufferView];
  if(a.componentType!==5126)throw Error('Expected floating-point animation data');
  const dims={SCALAR:1,VEC3:3,VEC4:4}[a.type];
  return new Float32Array(file.buffer,file.byteOffset+end+8+(v.byteOffset??0)+(a.byteOffset??0),a.count*dims);
}
const rig=new Group(),bones=new Map();
for(const id of doc.skins[0].joints) {
  const node=doc.nodes[id],bone=new Bone();
  bone.name=node.name;bone.position.fromArray(node.translation);bones.set(id,bone);
}
for(const [id,bone] of bones)for(const child of doc.nodes[id].children??[])if(bones.has(child))bone.add(bones.get(child));
rig.add(bones.get(doc.skins[0].skeleton));
const apply=createGaitFit(rig,doc.nodes[0].extras.gaitFit);
for(const action of doc.animations.filter(a=>['Walk','Run'].includes(a.name))) {
  const tracks=action.channels.map(channel=>{
    const sampler=action.samplers[channel.sampler];
    return {bone:bones.get(channel.target.node),path:channel.target.path,keys:floats(sampler.output),frames:doc.accessors[sampler.input].count};
  });
  const upper=tracks.filter(t=>t.path==='rotation'&&['leftarm','rightarm'].includes(t.bone.name));
  const frames=upper[0].frames;
  for(let i=0;i<frames;i++) {
    for(const t of tracks) {
      if(t.path==='rotation')t.bone.quaternion.fromArray(t.keys,i*4);
      else if(t.path==='translation')t.bone.position.fromArray(t.keys,Math.round(i*(t.frames-1)/(frames-1))*3);
    }
    rig.updateMatrixWorld(true);apply(1);
    for(const t of upper) {
      const q=t.bone.quaternion;
      if(i&&q.x*t.keys[i*4-4]+q.y*t.keys[i*4-3]+q.z*t.keys[i*4-2]+q.w*t.keys[i*4-1]<0)
        q.set(-q.x,-q.y,-q.z,-q.w);
      q.toArray(t.keys,i*4);
    }
  }
}
await writeFile(path,file);
