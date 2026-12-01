"""Measure the exported mesh against the chosen portrait at its native scale."""
import argparse
import hashlib
import json
import struct
from pathlib import Path
import numpy as np
from PIL import Image
from reference import MID, ORIGIN, S, TOP, Portrait

root=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser()
parser.add_argument('--browser',type=Path)
parser.add_argument('--motion-frames',type=Path)
args=parser.parse_args()
source=root/'reference.png'
binary=(root/'ava.glb').read_bytes()
length=struct.unpack_from('<I',binary,12)[0]
asset=json.loads(binary[20:20+length])
buffer=memoryview(binary)[28+length:]
meshes={m['name']:m for m in asset['meshes']}
def access(index):
    a=asset['accessors'][index];v=asset['bufferViews'][a['bufferView']]
    n={'SCALAR':1,'VEC3':3}[a['type']]
    dtype={5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
    array=np.frombuffer(buffer,dtype,a['count']*n,v.get('byteOffset',0)+a.get('byteOffset',0))
    return array.reshape(a['count'],n)

ref=Portrait(source)
ys=np.arange(190.,735.,2)
leading=np.full(len(ys),np.inf)
for name in ('AvaFace','Vermilion'):
    prim=meshes[name]['primitives'][0]
    points=access(prim['attributes']['POSITION'])[access(prim['indices']).reshape(-1,3)]
    heights=16+(TOP-points[:,:,1])/S
    depth=ORIGIN-(points[:,:,2]-.062)/S
    for j,y in enumerate(ys):
        hits=(heights.min(axis=1)<=y)&(heights.max(axis=1)>y)
        a,b=heights[hits],depth[hits]
        a1,b1=np.roll(a,-1,axis=1),np.roll(b,-1,axis=1)
        crossing=((a<=y)&(a1>y))|((a1<=y)&(a>y))
        if crossing.any():
            ix=b[crossing]+(b1[crossing]-b[crossing])*(y-a[crossing])/(a1[crossing]-a[crossing])
            leading[j]=min(leading[j],ix.min())
assert np.isfinite(leading).all()
difference=np.abs(leading-ref.forward(ys))
eyes=[]
for name in ('IrisRight','IrisLeft'):
    pole=access(meshes[name]['primitives'][0]['attributes']['POSITION'])[:96].mean(axis=0)
    eyes.append([round(float(MID+pole[0]/S),2),round(float(16+(TOP-pole[1])/S),2)])
counts=sum(asset['accessors'][p['indices']]['count']//3 for m in asset['meshes'] for p in m['primitives'])
report={
    'file':'ava.glb','sha256':hashlib.sha256(binary).hexdigest(),'bytes':len(binary),
    'reference':'reference.png','referenceSha256':hashlib.sha256(source.read_bytes()).hexdigest(),
    'triangles':counts,'headVertices':asset['accessors'][meshes['AvaFace']['primitives'][0]['attributes']['POSITION']]['count'],
    'joints':len(asset['skins'][0]['joints']),'clips':[a['name'] for a in asset['animations']],
    'headShapeKeys':meshes['AvaFace']['extras']['targetNames'],
    'registration':{
        'description':'Distance between the foremost skin or lip triangle and the calibrated sagittal trace at corresponding heights. Native portrait pixels, 0.318 mm per pixel. This measures the registered silhouette only.',
        'rows':len(ys),'medianProfileErrorPx':round(float(np.median(difference)),2),
        'p90ProfileErrorPx':round(float(np.percentile(difference,90)),2),
        'frontPupilCentersPx':eyes,
    }
}
if args.browser:
    browser=json.loads(args.browser.read_text(encoding='utf-8'))
    report['studio']={k:browser[k] for k in ('renderer','poses','errors')}
    report['studio']['smileLeft']=browser['smile']['mouthSmileLeft']
if args.motion_frames:
    frames=[]
    for path in sorted(args.motion_frames.glob('motion-*.png')):
        with Image.open(path) as frame:
            frames.append(frame.convert('RGB'))
    assert len(frames)>=60
    frames[0].save(root/'evidence'/'body-motion.webp',save_all=True,append_images=frames[1:],
                   duration=100,loop=0,quality=84,method=5)
    report['bodyPreview']={'frames':len(frames),'framesPerSecond':10,'clips':['Walk','HandRaise','StandToSit']}
(root/'evidence'/'verification.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:report[k] for k in ('sha256','bytes','triangles','joints','registration')}))
