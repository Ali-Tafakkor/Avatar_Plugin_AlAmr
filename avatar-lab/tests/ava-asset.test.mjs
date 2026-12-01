import {readFileSync} from 'node:fs';
import {registerHooks} from 'node:module';
import test from 'node:test';
import assert from 'node:assert/strict';
import {Bone,Group,Vector3} from 'three';
const hook=registerHooks({resolve(id,context,next){
  return id==='three'?next(id,{...context,parentURL:import.meta.url}):next(id,context);
}});
const {createGaitFit}=await import('../../avatar-female/ava/gait.mjs');
hook.deregister();

function openGLB(path) {
  const file=readFileSync(new URL(path,import.meta.url));
  const end=20+file.readUInt32LE(12);
  const gltf=JSON.parse(file.toString('utf8',20,end));
  function bytes(index) {
    const accessor=gltf.accessors[index], view=gltf.bufferViews[accessor.bufferView];
    const start=end+8+(view.byteOffset??0)+(accessor.byteOffset??0);
    return file.subarray(start,start+view.byteLength);
  }
  function values(index) {
    const data=bytes(index);
    const type={5121:Uint8Array,5123:Uint16Array,5125:Uint32Array,5126:Float32Array}[gltf.accessors[index].componentType];
    return new type(data.buffer,data.byteOffset,data.length/type.BYTES_PER_ELEMENT);
  }
  return {gltf,values,mesh:name=>gltf.meshes.find(m=>m.name===name)};
}
const ava=openGLB('../../avatar-female/ava/ava.glb');

test('Ava has her own head topology, separated eye and lip surfaces, and measured nasal projection',()=>{
  const {gltf,mesh,values}=ava;
  const head=mesh('AvaFace');
  const primitive=head.primitives[0], coordinates=values(primitive.attributes.POSITION);
  assert.equal(gltf.nodes[0].extras.faceMesh,head.name);
  function leadingZ(absX, y) {
    let z=-Infinity;
    for(let i=0;i<coordinates.length;i+=3)
      if(Math.abs(Math.abs(coordinates[i])-absX)<.0025&&Math.abs(coordinates[i+1]-y)<.0025)z=Math.max(z,coordinates[i+2]);
    assert.ok(Number.isFinite(z));
    return z;
  }
  const tip=leadingZ(0,1.5443);
  assert.ok(tip-leadingZ(.031,1.5443)>.018);
  assert.ok(tip-gltf.accessors[mesh('Vermilion').primitives[0].attributes.POSITION].max[2]>.012);
  const irisBounds=['Right','Left'].map(side=>gltf.accessors[mesh('Iris'+side).primitives[0].attributes.POSITION]);
  const pupilX=irisBounds.map(a=>(a.min[0]+a.max[0])/2);
  assert.ok(Math.abs((pupilX[1]-pupilX[0])-.06258)<.0008);
  assert.notEqual(mesh('Maghnaeh').primitives[0].material,mesh('ManteauCoat').primitives[0].material);
  assert.ok(gltf.images.every(i=>i.bufferView!==undefined));
});

test('Ava keeps the authored skeleton and all eight actions, with local arm fits and sole-height adjustments',()=>{
  const {gltf,values}=ava;
  const skeleton=gltf.skins[0];
  assert.equal(skeleton.joints.length,65);
  assert.equal(values(skeleton.inverseBindMatrices).length,65*16);
  assert.deepEqual(gltf.animations.map(a=>a.name).sort(),['Fly','HandRaise','Run','SittoStand','Sitting','Stand','StandToSit','Walk'].sort());
  for(const action of gltf.animations) {
    const arms=new Set();
    let translationFrames=0,rotationFrames=0;
    for(const c of action.channels) {
      const sampler=action.samplers[c.sampler],times=values(sampler.input),keys=values(sampler.output);
      assert.equal(times[0],0);
      assert.ok(times.every((value,i)=>!i||value>times[i-1]));
      assert.ok(keys.every(Number.isFinite));
      if(c.target.path==='translation'){
        assert.equal(gltf.nodes[c.target.node].name,'hips');
        assert.equal(keys.length,times.length*3);
        translationFrames=times.length;
      }else if(c.target.path==='rotation'){
        const name=gltf.nodes[c.target.node].name;
        if(name==='leftarm'||name==='rightarm')arms.add(name);
        assert.equal(keys.length,times.length*4);
        rotationFrames=times.length;
        for(let i=0;i<keys.length;i+=4)assert.ok(Math.abs(Math.hypot(...keys.subarray(i,i+4))-1)<1e-5);
      }
    }
    assert.equal(arms.size,2);
    assert.equal(translationFrames,action.name==='Fly'?rotationFrames:(rotationFrames-1)*6+1);
  }
});

function poseReader(asset,clip){
  const {gltf,values}=asset,root=new Group(),bones=new Map();
  for(const i of gltf.skins[0].joints){
    const b=new Bone();b.name=gltf.nodes[i].name;b.position.fromArray(gltf.nodes[i].translation);bones.set(i,b);
  }
  for(const [i,b] of bones)for(const child of gltf.nodes[i].children??[])if(bones.has(child))b.add(bones.get(child));
  root.add(bones.get(gltf.skins[0].skeleton));
  const animation=gltf.animations.find(item=>item.name===clip);
  const tracks=animation.channels.map(c=>({bone:bones.get(c.target.node),rotation:c.target.path==='rotation',keys:values(animation.samplers[c.sampler].output)}));
  return {root,frames:tracks.find(t=>t.rotation).keys.length/4,set(t){
    for(const {bone,rotation,keys} of tracks){
      const count=rotation?4:3,index=Math.round(t*(keys.length/count-1))*count;
      (rotation?bone.quaternion:bone.position).fromArray(keys,index);
    }
    root.updateMatrixWorld(true);
  }};
}
test('the studio fit brings an outward arm pose inward without losing sagittal swing',()=>{
  const config=ava.gltf.nodes[0].extras.gaitFit;
  for(const clip of ['Walk','Run']){
    const pose=poseReader(ava,clip),fit=createGaitFit(pose.root,config);
    for(let i=0;i<pose.frames;i++){
      pose.set(i/(pose.frames-1));
      const chest=pose.root.getObjectByName('spine2');
      const point=name=>chest.worldToLocal(pose.root.getObjectByName(name).getWorldPosition(new Vector3()));
      for(const side of ['left','right']){
        const upper=pose.root.getObjectByName(side+'arm');
        upper.rotateZ(side==='left'?.24:-.24);
      }
      pose.root.updateMatrixWorld(true);
      const start=Object.fromEntries(['left','right'].map(side=>[side,point(side+'hand')]));
      fit(1);
      for(const side of ['left','right']){
        const end=point(side+'hand'),shoulder=point(side+'arm');
        const before=start[side].clone().sub(shoulder),after=end.clone().sub(shoulder);
        assert.ok(Math.abs(end.x)<=Math.abs(start[side].x)+1e-6);
        assert.ok(Math.abs(after.length()-before.length())<1e-6);
        assert.ok(Math.abs(after.y*before.z-after.z*before.y)<1e-6);
      }
    }
  }
});

test('both loafers have an almond last, a slim forefoot, a lifted waist and a separate grounded heel',()=>{
  for(const side of ['Left','Right']){
    const part=suffix=>ava.mesh(side+'Shoe'+suffix).primitives[0];
    const pos=suffix=>ava.values(part(suffix).attributes.POSITION);
    const front=[],ball=[],arch=[],heel=pos('Heel');
    const u=pos('Upper'),sole=pos('Sole');
    for(let i=0;i<u.length;i+=3){
      if(u[i+2]>.137)front.push(u[i]);
      if(Math.abs(u[i+2]-.083)<.004)ball.push(u[i]);
    }
    for(let i=0;i<sole.length;i+=3)if(Math.abs(sole[i+2])<.009)arch.push(sole[i+1]);
    const width=xs=>Math.max(...xs)-Math.min(...xs);
    assert.ok(width(front)<width(ball)*.60);
    assert.ok(ava.gltf.accessors[part('Sole').attributes.POSITION].max[2]-ava.gltf.accessors[part('Sole').attributes.POSITION].min[2]<.25);
    assert.ok(Math.min(...arch)>.009);
    assert.ok(Math.min(...heel.filter((_,i)=>i%3===1))<.002);
    for(const suffix of ['Heel','Sole']){
      const node=ava.gltf.nodes.find(n=>n.name===side+'Shoe'+suffix);
      assert.ok(node.extras.contactVertices.length>=12);
    }
    assert.ok(ava.mesh(side+'ShoeLining'));
  }
});

test('the exposed skin, both eyes, nostrils, lips and brows stay bound to the moving head and support local expressions',()=>{
  const {gltf,mesh,values}=ava;
  const joint=gltf.skins[0].joints.indexOf(gltf.nodes.findIndex(n=>n.name==='head'));
  const features=['Eyebrows','Vermilion','UpperDentition','MouthInterior',...['Left','Right'].flatMap(s=>['Eyeball','Iris','Nostril','Eyelashes'].map(n=>n+s))];
  for(const name of ['AvaFace',...features]) {
    const a=mesh(name).primitives[0].attributes;
    const position=values(a.POSITION),joints=values(a.JOINTS_0),weights=values(a.WEIGHTS_0);
    let exposed=0;
    for(let i=0;i<position.length/3;i++) {
      if(name==='AvaFace'&&position[i*3+1]<1.471)continue;
      assert.equal(joints[i*4],joint,name);
      assert.equal(weights[i*4],1,name);
      exposed++;
    }
    assert.ok(exposed>20);
  }
  for(const [name,shapes] of [['AvaFace',['eyeBlinkLeft','eyeBlinkRight','jawOpen','mouthSmileLeft','mouthSmileRight']],['Vermilion',['jawOpen','mouthSmileLeft','mouthSmileRight']]]) {
    const surface=mesh(name);
    for(const shape of shapes) {
      const target=surface.primitives[0].targets[surface.extras.targetNames.indexOf(shape)];
      assert.ok(gltf.accessors[target.POSITION].sparse.count>25,shape);
    }
  }
});
