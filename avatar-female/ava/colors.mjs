import {Source} from 'three';

export const avaColors = {
  shirt: {label:'مانتو', original:'#24283b'},
  maghnaeh: {label:'مقنعه', original:'#3b3a3d'},
  shoes: {label:'کفش', original:'#282527'},
};

function leatherDetail(map) {
  // The calfskin map includes the original dark pigment. Extract its small
  // brightness variations so a light dye retains the grain, saddle and seams.
  const {width,height}=map.image;
  const canvas=document.createElement('canvas');
  canvas.width=width;
  canvas.height=height;
  const context=canvas.getContext('2d',{willReadFrequently:true});
  context.drawImage(map.image,0,0);
  const image=context.getImageData(0,0,width,height);
  for(let i=0;i<image.data.length;i+=4){
    const luminance=.2126*image.data[i]+.7152*image.data[i+1]+.0722*image.data[i+2];
    const detail=Math.min(255,226*Math.sqrt(luminance/38));
    image.data[i]=image.data[i+1]=image.data[i+2]=detail;
  }
  context.putImageData(image,0,0);
  const texture=map.clone();
  texture.source=new Source(canvas);
  texture.needsUpdate=true;
  return texture;
}

export function mountAvaColors(scene) {
  const slots={shirt:new Map(),maghnaeh:new Map(),shoes:new Map()};
  scene.traverse(node=>{
    if(!node.isMesh)return;
    const name=node.name;
    const slot=name==='Maghnaeh'?'maghnaeh':
      name==='ManteauCoat'||name.endsWith('ManteauSleeve')?'shirt':
      /^(Left|Right)Shoe(Upper|Lining|Sole|Heel)$/.test(name)?'shoes':null;
    if(!slot||slots[slot].has(node.material))return;
    const material=node.material;
    const shade=name.endsWith('Sole')?.31:name.endsWith('Heel')?.45:name.endsWith('Lining')?.42:1;
    slots[slot].set(material,{color:material.color.clone(),map:material.map,shade});
  });
  const leatherTextures=new Map();
  let palette={};
  return {
    set(next){
      for(const [slot,materials] of Object.entries(slots)){
        if(next[slot]===palette[slot])continue;
        const tint=next[slot];
        for(const [material,original] of materials){
          if(tint)material.color.set(tint).multiplyScalar(original.shade);
          else material.color.copy(original.color);
          if(slot==='shoes'&&original.map){
            if(tint&&!leatherTextures.has(original.map))leatherTextures.set(original.map,leatherDetail(original.map));
            const map=tint?leatherTextures.get(original.map):original.map;
            if(material.map!==map){material.map=map;material.needsUpdate=true;}
          }
        }
      }
      palette=next;
    },
    inspect(){
      return Object.fromEntries(Object.entries(slots).map(([slot,materials])=>[
        slot,[...materials.keys()].map(material=>'#'+material.color.getHexString()),
      ]));
    },
    dispose(){
      this.set({});
      for(const texture of leatherTextures.values())texture.dispose();
    },
  };
}
