// Extract only the existing lab's motion and articulated hand data. The facial
// and clothing surfaces are authored separately from the approved turnaround.
import { mkdir, writeFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { registerHooks } from 'node:module';
import { loadHybridAssets } from '../../../آواتار/tests/load-hybrid-assets.mjs';

const target = resolve(process.argv[2] ?? '.local/ava-build');
const lab = new URL('../../../avatar-lab/package.json',import.meta.url).href;
const hook = registerHooks({resolve(id,context,next) {
  if(id==='three'||id.startsWith('three/')||id.startsWith('@al-amr-community/'))
    return next(id,{...context,parentURL:lab});
  return next(id,context);
}});
const {Vector3,Quaternion} = await import('three');
const {createHybridRuntime} = await import('@al-amr-community/usr-20dfea67-47be-4f4a-b48c-02c5f210a079--avatar03');
const {legacy,web,motions} = await loadHybridAssets();
const runtime=await createHybridRuntime(legacy,web,motions,{height:1.70});
hook.deregister();
const v=new Vector3(), q=new Quaternion();
const bones=new Map();
for(const [name,node] of runtime.body.bones){
  if(!name.includes('hand') || name.endsWith('hand')) bones.set(name,node);
}
const hands={};
for(const [side,h] of Object.entries(runtime.hands.hands)){
  for(const [name,node] of h.bones)if(name.includes('hand')&&!name.endsWith('hand'))bones.set(name,node);
}
function pose(){
  runtime.root.updateMatrixWorld(true);
  return Object.fromEntries([...bones].map(([name,node])=>[name,{
    p:node.getWorldPosition(v).toArray(),q:node.getWorldQuaternion(q).toArray(),
  }]));
}
runtime.previewClip('Stand');runtime.seekClip(0);
const rest=pose();
for(const [side,h] of Object.entries(runtime.hands.hands)){
  const {mesh}=h,g=mesh.geometry,positions=[];
  mesh.skeleton.update();
  for(let i=0;i<g.attributes.position.count;i++)
    positions.push(...mesh.getVertexPosition(i,v).applyMatrix4(mesh.matrixWorld).toArray());
  const jointNames=mesh.skeleton.bones.map(b=>{
    for(const [name,n] of bones)if(n===b)return name;
    return side+'hand';
  });
  hands[side]={positions,indices:[...g.index.array],joints:[...g.attributes.skinIndex.array],
    weights:[...g.attributes.skinWeight.array],names:jointNames,
    flex:h.joints.map(j=>({digit:j.digit,segment:j.segment,axis:j.axis.clone().applyQuaternion(j.bone.getWorldQuaternion(q)).toArray()}))};
}
const trunk=[...bones.keys()].filter(n=>!(/hand(thumb|index|middle|ring|pinky)/.test(n)));
const clips={};
for(const [name,clip] of runtime.body.clips){
  const n=Math.max(2,Math.ceil(clip.duration*24)), frames=[];
  runtime.previewClip(name);
  for(let i=0;i<=n;i++){
    runtime.seekClip(clip.duration*i/n);
    const p=pose();
    frames.push({hip:p.hips.p,q:trunk.map(k=>p[k].q),feet:['leftfoot','rightfoot'].map(k=>p[k].p)});
  }
  clips[name]={duration:clip.duration,frames};
}
await mkdir(target,{recursive:true});
await writeFile(resolve(target,'motion.json'),JSON.stringify({rest,hands,trunk,clips}));
console.log(JSON.stringify({rest:Object.fromEntries(trunk.map(k=>[k,rest[k].p.map(x=>+x.toFixed(3))])),clips:Object.keys(clips),hands:Object.values(hands).map(h=>h.positions.length/3)}));
runtime.dispose();
