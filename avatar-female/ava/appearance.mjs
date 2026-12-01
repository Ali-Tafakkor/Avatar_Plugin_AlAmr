import {Group, Matrix4, MeshStandardMaterial, Object3D, Quaternion, Vector3} from 'three';
import {createGaitFit} from './gait.mjs';
import {mountAvaColors} from './colors.mjs';

export function disposeAva(scene) {
  const resources=new Set(), images=new Set();
  scene.traverse(node=>{
    if (!node.isMesh) return;
    resources.add(node.geometry);
    if (node.skeleton) resources.add(node.skeleton);
    for (const mat of Array.isArray(node.material)?node.material:[node.material]) {
      resources.add(mat);
      for (const texture of Object.values(mat)) if (texture?.isTexture) {
        resources.add(texture); if(texture.image?.close) images.add(texture.image);
      }
    }
  });
  for (const resource of resources) resource.dispose();
  for (const image of images) image.close();
}

// The lab's actions and finger controls drive this independent bind skeleton.
// Only motion crosses between the rigs. Vertex positions, weights and expressions
// belong to the imported character, also playable as an ordinary animated GLB.
export function mountAva(runtime, scene) {
  const hidden=[], meshMaterials=new Map(), targets=[], joints=[], deltas=new Map(),soles=[];
  const root=runtime.root, metric=new Group();
  metric.name='AvaMetricSpace';metric.scale.setScalar(1/root.scale.x);
  root.traverse(n=>{if(n.isMesh){hidden.push([n,n.visible]);n.visible=false;n.userData.avatarMotionOnly=true;}});
  root.add(metric);metric.add(scene);
  const sourceShapes=new Map(runtime.face.bindings.map(b=>[b.normalized,b]));
  const design=scene.getObjectByName('Ava').userData;
  const face=scene.getObjectByName(design.faceMesh);
  const fitGait=createGaitFit(scene,design.gaitFit);
  const shifts={left:0,right:0};
  let gaitWeight=0;
  const normalize=name=>name.toLowerCase().replace(/[^a-z0-9]/g,'');
  const clay=new MeshStandardMaterial({color:'#aaa39a',roughness:.80});
  const colors=mountAvaColors(scene);
  scene.traverse(node=>{
    if(node.isBone){
      const name=node.name;
      const hand=runtime.hands?.hands[name.startsWith('left')?'left':'right'];
      const driver=/hand(thumb|index|middle|ring|pinky)/.test(name)?hand?.bones.get(name):runtime.body.bones.get(name);
      if(!driver||!node.userData.driverBind)throw new Error('Ava motion joint: '+name);
      const delta=new Quaternion();
      deltas.set(name,delta);
      joints.push({node,driver,delta,parent:node.parent?.isBone?deltas.get(node.parent.name):null,
        inverseBind:new Quaternion().fromArray(node.userData.driverBind).invert()});
    }
    if(!node.isMesh)return;
    const facialDetail=/^(Eyeb|Iris|Eyelash|Palpebral|Caruncle|Nostril|Vermilion|MouthInterior|UpperDentition)/.test(node.name);
    node.castShadow=!facialDetail;
    node.receiveShadow=!facialDetail&&node!==face;
    node.frustumCulled=false;
    meshMaterials.set(node,node.material);
    if(node.userData.contactVertices)soles.push(node);
    for(const [name,index] of Object.entries(node.morphTargetDictionary??{})){
      const source=sourceShapes.get(normalize(name));
      if(source)targets.push({mesh:node,index,source});
    }
  });
  const hips=joints.find(j=>j.node.name==='hips'),hipBind=hips.node.position.clone();
  const origin=new Vector3().fromArray(hips.node.userData.driverOrigin);
  const invMatrix=new Matrix4(),invRoot=new Quaternion(),tmp=new Quaternion(),p=new Vector3();
  const names=Object.keys(face.morphTargetDictionary);
  const focus=new Object3D();focus.name='AvaFaceFocus';focus.position.fromArray(design.faceFocus);
  scene.getObjectByName('head').add(focus);
  const markers=['head','lefthand','righthand','leftleg','rightleg'].map(name=>[name,scene.getObjectByName(name)]);
  metric.userData.inspect=()=>({
    joints:joints.length,morphs:names.length,
    weights:Object.fromEntries(names.map(name=>[name,face.morphTargetInfluences[face.morphTargetDictionary[name]]])),
    landmarks:Object.fromEntries(markers.map(([name,joint])=>[name,joint.getWorldPosition(p).toArray()])),
    colors:colors.inspect(),clay:face.material===clay,
    gait:{weight:gaitWeight,wristInwardMetres:{...shifts}},
  });
  function update(_turntable,seconds=1/60){
    root.updateWorldMatrix(true,true);
    invMatrix.copy(metric.matrixWorld).invert();metric.getWorldQuaternion(invRoot).invert();
    for(const {node,driver,delta,parent,inverseBind} of joints){
      driver.getWorldQuaternion(delta).premultiply(invRoot).multiply(inverseBind);
      node.quaternion.copy(delta);
      if(parent)node.quaternion.premultiply(tmp.copy(parent).invert());
    }
    hips.node.position.copy(p.setFromMatrixPosition(hips.driver.matrixWorld).applyMatrix4(invMatrix)).sub(origin).add(hipBind);
    for(const {mesh,index,source} of targets)mesh.morphTargetInfluences[index]=source.node.morphTargetInfluences[source.index];
    scene.updateWorldMatrix(false,true);
    const {state,clip,mode}=runtime.body.getStatus();
    const desired=Number(clip==='Walk'||clip==='Run');
    gaitWeight=mode==='preview'?desired:desired+(gaitWeight-desired)*Math.exp(-Math.max(0,seconds)/.085);
    if(Math.abs(desired-gaitWeight)<.0001)gaitWeight=desired;
    fitGait(gaitWeight,shifts);
    if(!['jump','fall','fly'].includes(state)&&clip!=='Fly'){
      let floor=Infinity;
      for(const sole of soles)for(const index of sole.userData.contactVertices){
        sole.getVertexPosition(index,p).applyMatrix4(sole.matrixWorld).applyMatrix4(invMatrix);
        floor=Math.min(floor,p.y);
      }
      if(Number.isFinite(floor)&&(floor<0||['Sitting','StandToSit','SittoStand'].includes(clip))){
        hips.node.position.y-=floor;hips.node.updateWorldMatrix(false,true);
      }
    }
  }
  update();
  return {
    update,
    set:colors.set,
    setClay(enabled){for(const [mesh,material] of meshMaterials)mesh.material=enabled?clay:material;},
    dispose(){
      for(const [node,visible] of hidden){delete node.userData.avatarMotionOnly;node.visible=visible;}
      for(const [mesh,material] of meshMaterials)mesh.material=material;
      colors.dispose();
      metric.removeFromParent();clay.dispose();disposeAva(scene);
    },
  };
}
