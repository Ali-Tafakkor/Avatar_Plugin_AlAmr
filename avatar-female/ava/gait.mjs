import {Matrix4,Quaternion,Vector3} from 'three';

// Work in the chest frame so turning, leaning and scene scale do not change
// the fit. Rotate the whole arm about its shoulder and retain its sagittal swing.
export function createGaitFit(root,fit) {
  const chest=root.getObjectByName('spine2');
  const arms=['left','right'].map(side=>({
    upper:root.getObjectByName(side+'arm'),wrist:root.getObjectByName(side+'hand'),
    sign:side==='left'?1:-1,
  }));
  const chestInverse=new Matrix4(),chestQ=new Quaternion(),toParent=new Quaternion();
  const shoulder=new Vector3(),wrist=new Vector3(),from=new Vector3(),to=new Vector3();
  const delta=new Quaternion(),inverse=new Quaternion();
  return function apply(strength,shifts) {
    if(shifts){shifts.left=0;shifts.right=0;}
    if(strength<=0)return;
    chestInverse.copy(chest.matrixWorld).invert();
    chest.getWorldQuaternion(chestQ);
    for(const arm of arms) {
      shoulder.setFromMatrixPosition(arm.upper.matrixWorld).applyMatrix4(chestInverse);
      wrist.setFromMatrixPosition(arm.wrist.matrixWorld).applyMatrix4(chestInverse);
      const byHip=Math.exp(-(((wrist.y+.34)/.23)**2)-((wrist.z/.17)**4));
      const clearance=fit.wristRadius+fit.hipAllowance*byHip;
      const excess=arm.sign*wrist.x-clearance;
      if(excess<=0)continue;
      const shift=Math.min(fit.maxShift,fit.compression*excess)*strength;
      from.subVectors(wrist,shoulder);
      const sagittal=Math.hypot(from.y,from.z);
      if(sagittal<1e-5)continue;
      if(shifts)shifts[arm.sign===1?'left':'right']=shift;
      const x=from.x-arm.sign*shift;
      const scale=Math.sqrt(Math.max(0,from.lengthSq()-x*x))/sagittal;
      to.set(x,from.y*scale,from.z*scale);
      delta.setFromUnitVectors(from.normalize(),to.normalize());
      arm.upper.parent.getWorldQuaternion(toParent).invert().multiply(chestQ);
      inverse.copy(toParent).invert();
      delta.premultiply(toParent).multiply(inverse);
      arm.upper.quaternion.premultiply(delta).normalize();
      arm.upper.updateWorldMatrix(false,true);
    }
  };
}
