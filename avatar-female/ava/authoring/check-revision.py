"""Compare the approved body, head, pigment and rig with the delivered revision."""
import argparse
import hashlib
import json
import struct
from pathlib import Path
import numpy as np

def sha(b):
    return hashlib.sha256(b).hexdigest()

class Asset:
    def __init__(self,path):
        blob=path.read_bytes();self.sha=sha(blob)
        length=struct.unpack_from('<I',blob,12)[0]
        self.doc=json.loads(blob[20:20+length])
        self.buf=memoryview(blob)[28+length:]
        self.meshes={m['name']:m for m in self.doc['meshes']}
    def view(self,i):
        v=self.doc['bufferViews'][i];start=v.get('byteOffset',0)
        return self.buf[start:start+v['byteLength']]
    def accessor(self,index):
        obj=self.doc['accessors'][index]
        value={k:v for k,v in obj.items() if k not in ('bufferView','sparse')}
        if 'bufferView' in obj:value['bytes']=sha(self.view(obj['bufferView']))
        if 'sparse' in obj:
            s=obj['sparse'];value['sparse']=[s['count'],s['indices']['componentType'],
                sha(self.view(s['indices']['bufferView'])),sha(self.view(s['values']['bufferView']))]
        return value
    def material(self,value):
        if isinstance(value,dict):
            normalized={k:self.material(v) for k,v in value.items() if k!='index'}
            if 'index' in value:
                tex=self.doc['textures'][value['index']]
                image=self.doc['images'][tex['source']]
                normalized['image']=[image['mimeType'],sha(self.view(image['bufferView']))]
            return normalized
        return value
    def surface(self,name):
        mesh=self.meshes[name];surfaces=[]
        for p in mesh['primitives']:
            attrs={k:self.accessor(v) for k,v in p['attributes'].items() if k not in ('JOINTS_0','WEIGHTS_0')}
            ja,wa=[self.doc['accessors'][p['attributes'][k]] for k in ('JOINTS_0','WEIGHTS_0')]
            bones=np.frombuffer(self.view(ja['bufferView']),np.uint8).reshape(-1,4)
            weights=np.frombuffer(self.view(wa['bufferView']),'<f4').reshape(-1,4)
            # Equal-weight joints can trade slots without changing skinning.
            order=np.argsort(bones,axis=1,kind='stable')
            attrs['binding']=[sha(np.take_along_axis(bones,order,axis=1).tobytes()),
                              sha(np.take_along_axis(weights,order,axis=1).tobytes())]
            surfaces.append([self.accessor(p['indices']),attrs,
                [{k:self.accessor(v) for k,v in t.items()} for t in p.get('targets',[])],
                self.material(self.doc['materials'][p['material']])])
        return sha(json.dumps([mesh.get('extras'),mesh.get('weights'),surfaces],sort_keys=True).encode())

parser=argparse.ArgumentParser()
parser.add_argument('approved',type=Path);parser.add_argument('current',type=Path)
parser.add_argument('before_measure',type=Path);parser.add_argument('after_measure',type=Path)
parser.add_argument('browser',type=Path);parser.add_argument('bundle',type=Path);parser.add_argument('out',type=Path)
a=parser.parse_args()
baseline,delivery=Asset(a.approved),Asset(a.current)
surfaces={}
for name in baseline.meshes:
    if 'Shoe' in name or name.endswith('Ankle'):continue
    surfaces[name]=baseline.surface(name)
    assert surfaces[name]==delivery.surface(name),name
old_rig,new_rig=baseline.doc['skins'][0],delivery.doc['skins'][0]
assert [baseline.doc['nodes'][i] for i in old_rig['joints']]==[delivery.doc['nodes'][i] for i in new_rig['joints']]
assert baseline.accessor(old_rig['inverseBindMatrices'])==delivery.accessor(new_rig['inverseBindMatrices'])
assert sha(a.bundle.read_bytes())==delivery.sha
current=json.loads(a.after_measure.read_text())
for name,measurement in current.items():
    assert not any(measurement['posesWithHandCoatTriangleIntersection']),name
    assert measurement['lowestShoeMm']>=-.25,name
live=json.loads(a.browser.read_text(encoding='utf-8'))
assert not live['errors'] and live['gait']['Walk']['weight']==live['gait']['Run']['weight']==1
report={'priorSha256':baseline.sha,'finalSha256':delivery.sha,'bundleFile':a.bundle.name,
    'bundleMatchesModel':True,'unchangedSurfaceGeometryUVWeightsMorphsAndPigment':surfaces,
    'unchangedBindJoints':len(new_rig['joints']),'sideOrder':['left','right'],
    'before':json.loads(a.before_measure.read_text()),'after':current,
    'method':'Half-frame samples of both Blender NLA clips. Wrist position relative to the moving chest, triangle overlap between each posed hand and coat, and minimum height over every outsole and heel vertex.',
    'studio':{'renderer':live['renderer'],'gait':live['gait'],'errors':live['errors']}}
a.out.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
print(delivery.sha,len(surfaces),'unchanged surfaces')
