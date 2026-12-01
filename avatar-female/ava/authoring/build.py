"""Rebuild Ava from her chosen portrait and the project's body motion source."""
import argparse
import json
import os
import subprocess
import tempfile
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter1d

here=Path(__file__).resolve().parent
character=here.parent
from model import Model
from rig import Rig
from materials import cloth_materials
from reference import Portrait, MID, ORIGIN, S, TOP
from sculpt import Sculpt, foundation, build_brows
from features import build_eye, build_mouth, build_nose
from complexion import Pigment
from wardrobe import build_body, build_scarf
from ground import ground_translation

def register_profile(parts,ref):
    rows=np.arange(172.,736.,1.5)
    anterior=np.full(len(rows),np.inf)
    for surface in parts:
        if surface.name not in ('AvaFace','Vermilion'):continue
        pts=np.asarray(surface.p)[np.asarray(surface.f)]
        y=16+(TOP-pts[:,:,1])/S;p=ORIGIN-(pts[:,:,2]-.062)/S
        y0,y1=y.min(axis=1),y.max(axis=1)
        for j,h in enumerate(rows):
            use=(y0<=h)&(y1>h)
            a,b=y[use],p[use];ay,by=np.roll(a,-1,axis=1),np.roll(b,-1,axis=1)
            cut=(a<=h)&(ay>h)
            if cut.any():
                z=b[cut]+(by[cut]-b[cut])*((h-a[cut])/(ay[cut]-a[cut]))
                anterior[j]=min(anterior[j],z.min())
    ok=np.isfinite(anterior)
    anterior=np.interp(rows,rows[ok],anterior[ok])
    delta=gaussian_filter1d(np.clip(ref.forward(rows)-anterior,-14,14),1.2)
    for surface in parts:
        pts=np.array(surface.p);h=16+(TOP-pts[:,1])/S;p=ORIGIN-(pts[:,2]-.062)/S
        z=np.interp(h,rows,anterior)
        strength=np.exp(-((p-z)/45)**2)*np.clip((h-167)/20,0,1)*np.clip((739-h)/9,0,1)
        pts[:,2]-=S*np.interp(h,rows,delta)*strength
        surface.p=list(pts)

def build(motion,output,response):
    ref=Portrait(character/'reference.png')
    shape=Sculpt(ref);rig=Rig(json.loads(motion.read_text()),ground_fit=ground_translation)
    m=Model(rig,root_name='Ava',face_name='AvaFace',generator='Al-Amr / Ava two-view sculpt')
    m.doc['nodes'][0]['extras']={'faceMesh':'AvaFace','reference':'01-ava','faceFocus':[0,.084,.074],
                                'gaitFit':{'wristRadius':.224,'hipAllowance':.033,'maxShift':.139,'compression':.78}}
    skin,holes=foundation(m,shape)
    for j in (0,1):build_eye(m,shape,skin,j,holes[j])
    build_mouth(m,shape,skin,holes[2]);build_nose(m,shape,skin,holes[3:]);build_brows(m,shape)
    register_profile(m.parts,ref)
    pigment=Pigment(shape,response);pigment.skin(shape,m);pigment.eyes(m);pigment.mouth(m)
    cloth_materials(m);build_body(m);build_scarf(m,shape);rig.hands(m)
    output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as folder:
        temp=Path(folder)/output.name
        m.export(temp)
        subprocess.run(['node',str(here/'bake-gait.mjs'),str(temp)],check=True)
        os.replace(temp,output)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--motion',type=Path,default=Path('.local/ava-build/motion.json'))
    parser.add_argument('--out',type=Path,default=character/'ava.glb')
    parser.add_argument('--response',type=Path)
    args=parser.parse_args();build(args.motion,args.out,args.response)
