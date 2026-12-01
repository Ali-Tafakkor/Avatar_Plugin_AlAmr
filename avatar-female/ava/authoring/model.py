"""Small indexed-surface and glTF writer for the independently authored character."""
from pathlib import Path
import io
import json
import struct
import numpy as np
from PIL import Image
from scipy.interpolate import PchipInterpolator


def curve(points):
    a = np.asarray(points, dtype=float)
    spline = PchipInterpolator(a[:, 0], a[:, 1], extrapolate=False)
    return lambda x: spline(np.clip(x, a[0, 0], a[-1, 0]))


def srgb(code):
    value = np.array(list(bytes.fromhex(code))) / 255.
    return np.where(value <= .04045, value / 12.92, ((value + .055) / 1.055) ** 2.4)


class Surface:
    def __init__(self, name, material, bone='head'):
        self.name, self.material, self.bone = name, material, bone
        self.p, self.uv, self.f, self.weights, self.targets, self.extras = [], [], [], [], {}, {}
        self.tint={}

    def vertex(self, p, uv=(0, 0), weights=None):
        i = len(self.p)
        self.p.append(p)
        self.uv.append(uv)
        self.weights.append(weights or {self.bone: 1})
        return i

    def bridge(self, a, b, reverse=False, closed=True):
        for i in range(len(a) if closed else len(a) - 1):
            j = (i + 1) % len(a)
            faces = [(a[i], b[i], a[j]), (a[j], b[i], b[j])]
            self.f.extend(t[::-1] if reverse else t for t in faces)

    def target(self, key, i, delta):
        self.targets.setdefault(key, {})[i] = delta


def normals(p, f):
    tri = p[f]
    cross = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    n = np.zeros_like(p)
    for k in range(3):
        np.add.at(n, f[:, k], cross)
    # Keep duplicate texture/sewing vertices smoothly shaded.
    _, inverse = np.unique(np.round(p, 7), axis=0, return_inverse=True)
    welded = np.zeros((inverse.max() + 1, 3))
    np.add.at(welded, inverse, n)
    n = welded[inverse]
    return n / np.maximum(1e-14, np.linalg.norm(n, axis=1, keepdims=True))


class Model:
    def __init__(self, rig, root_name='NavyManteau', face_name='ManteauFace', generator='Al-Amr / navy manteau reference sculpt'):
        self.rig = rig
        self.face_name=face_name
        self.bin = bytearray()
        self.doc = {'asset': {'version': '2.0', 'generator': generator},
                    'scene': 0, 'scenes': [{'nodes': [0]}], 'nodes': [{'name': root_name, 'children': []}],
                    'meshes': [], 'skins': [], 'materials': [], 'textures': [], 'images': [], 'samplers': [{}],
                    'animations': [], 'bufferViews': [], 'accessors': []}
        self.material_names = {}
        self.parts = []

    def view(self, data, target=None):
        while len(self.bin) % 4:
            self.bin.append(0)
        i = len(self.doc['bufferViews'])
        obj = {'buffer': 0, 'byteOffset': len(self.bin), 'byteLength': len(data)}
        if target:
            obj['target'] = target
        self.doc['bufferViews'].append(obj)
        self.bin.extend(data)
        return i

    def array(self, values, kind, dtype='<f4', bounds=False, target=None):
        dims = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[kind]
        a = np.ascontiguousarray(values, dtype=dtype).reshape((-1, dims))
        assert np.isfinite(a).all(), kind
        comp = {'<f4': 5126, '<u2': 5123, '<u4': 5125, 'u1': 5121}[dtype]
        obj = {'bufferView': self.view(a.tobytes(), target), 'componentType': comp, 'type': kind, 'count': len(a)}
        if bounds:
            obj.update(min=a.min(axis=0).tolist(), max=a.max(axis=0).tolist())
        self.doc['accessors'].append(obj)
        return len(self.doc['accessors']) - 1

    def texture(self, name, pixels, jpg=False):
        data = io.BytesIO()
        Image.fromarray(pixels.astype('uint8')).save(data, format='JPEG' if jpg else 'PNG', **({'quality': 94} if jpg else {}))
        i = len(self.doc['images'])
        self.doc['images'].append({'name': name, 'mimeType': 'image/jpeg' if jpg else 'image/png',
                                   'bufferView': self.view(data.getvalue())})
        self.doc['textures'].append({'source': i, 'sampler': 0})
        return i

    def mat(self, name, color, rough=.62, texture=None, normal=None, double=False, spec=None):
        pbr = {'baseColorFactor': [*srgb(color), 1.], 'metallicFactor': 0., 'roughnessFactor': rough}
        if texture is not None:
            pbr['baseColorTexture'] = {'index': texture}
        mat = {'name': name, 'pbrMetallicRoughness': pbr, 'doubleSided': double}
        if normal is not None:
            mat['normalTexture'] = {'index': normal[0], 'scale': normal[1]}
        if spec is not None:
            extensions=self.doc.setdefault('extensionsUsed',[])
            if 'KHR_materials_specular' not in extensions:extensions.append('KHR_materials_specular')
            mat['extensions']={'KHR_materials_specular':{'specularFactor':spec}}
        self.material_names[name] = len(self.doc['materials'])
        self.doc['materials'].append(mat)

    def surface(self, name, mat, bone='head'):
        s = Surface(name, mat, bone)
        self.parts.append(s)
        return s

    def export(self, path, clips=True):
        nodes = self.doc['nodes']
        names = list(self.rig.pos)
        indices = {n: i for i, n in enumerate(names)}
        for name in names:
            parent = self.rig.parent[name]
            pos = self.rig.pos[name].copy()
            if parent:
                pos -= self.rig.pos[parent]
            nodes.append({'name': name, 'translation': pos.tolist(),
                          'extras': {'driverBind': self.rig.source['rest'][name]['q']}})
            if name=='hips':nodes[-1]['extras']['driverOrigin']=self.rig.source['rest'][name]['p']
        ibm = []
        for i, name in enumerate(names):
            parent = self.rig.parent[name]
            nodes[indices[parent]+1 if parent else 0].setdefault('children', []).append(i+1)
            m = np.eye(4)
            m[:3, 3] = -self.rig.pos[name]
            ibm.append(m.T.ravel())
        self.doc['skins'].append({'name': 'Manteau rig', 'skeleton': 1, 'joints': list(range(1, len(names)+1)),
                                  'inverseBindMatrices': self.array(ibm, 'MAT4')})
        # A material boundary on the same anatomical surface has a shared tangent plane.
        continuous=[s for s in self.parts if s.name in (self.face_name,'Vermilion')]
        common={}
        for s in continuous:
            for p,n in zip(s.p,normals(np.array(s.p),np.array(s.f))):
                key=tuple(np.round(p,7))
                common[key]=common.get(key,0)+n
        for s in self.parts:
            p, f = np.array(s.p, dtype=float), np.array(s.f, dtype=int)
            n = normals(p, f)
            if s in continuous:
                n=np.array([common[tuple(np.round(v,7))] for v in p])
                n/=np.maximum(1e-14,np.linalg.norm(n,axis=1,keepdims=True))
            ji, wt = np.zeros((len(p), 4)), np.zeros((len(p), 4))
            for i, w in enumerate(s.weights):
                top = sorted(((k, v) for k, v in w.items() if v > 0), key=lambda t: -t[1])[:4]
                total = sum(v for _, v in top)
                for j, (k, v) in enumerate(top):
                    ji[i, j], wt[i, j] = indices[k], v/total
            attrs = {'POSITION': self.array(p, 'VEC3', bounds=True, target=34962),
                     'NORMAL': self.array(n, 'VEC3', target=34962), 'TEXCOORD_0': self.array(s.uv, 'VEC2', target=34962),
                     'JOINTS_0': self.array(ji, 'VEC4', 'u1', target=34962), 'WEIGHTS_0': self.array(wt, 'VEC4', target=34962)}
            if s.tint:
                colors=np.ones((len(p),3))
                for i,color in s.tint.items():colors[i]=color
                attrs['COLOR_0']=self.array(colors,'VEC3',target=34962)
            prim = {'attributes': attrs, 'indices': self.array(f, 'SCALAR', '<u4' if len(p)>65535 else '<u2', target=34963),
                    'material': self.material_names[s.material]}
            mesh = {'name': s.name, 'primitives': [prim]}
            if s.targets:
                prim['targets'] = []
                mesh.update(weights=[0.] * len(s.targets), extras={'targetNames': list(s.targets)})
                for data in s.targets.values():
                    # glTF sparse accessors keep local deformations local on disk.
                    ids = np.array(sorted(data), dtype='<u2' if len(p)<65536 else '<u4')
                    val = np.array([data[i] for i in ids], dtype='<f4')
                    ac = {'componentType': 5126, 'count': len(p), 'type': 'VEC3',
                          'min': np.minimum(val.min(0),0).tolist(), 'max': np.maximum(val.max(0),0).tolist(),
                          'sparse': {'count': len(ids), 'indices': {'bufferView': self.view(ids.tobytes()),
                                                                    'componentType':5123 if ids.itemsize==2 else 5125},
                                     'values': {'bufferView': self.view(val.tobytes())}}}
                    prim['targets'].append({'POSITION': len(self.doc['accessors'])})
                    self.doc['accessors'].append(ac)
            nodes[0]['children'].append(len(nodes))
            nodes.append({'name': s.name, 'mesh': len(self.doc['meshes']), 'skin': 0})
            if s.extras:nodes[-1]['extras']=s.extras
            self.doc['meshes'].append(mesh)
        if clips:
            self.rig.animations(self, indices)
        if not self.doc['animations']:
            del self.doc['animations']
        self.doc['buffers'] = [{'byteLength': len(self.bin)}]
        j = json.dumps(self.doc, separators=(',', ':'), ensure_ascii=False).encode()
        j += b' ' * (-len(j) % 4)
        self.bin.extend(b'\0' * (-len(self.bin) % 4))
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(struct.pack('<4sII', b'glTF', 2, 28+len(j)+len(self.bin)) +
                         struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(self.bin), b'BIN\0') + self.bin)
        print(f'{path.name}: {sum(len(s.f) for s in self.parts):,} triangles; {path.stat().st_size:,} bytes', flush=True)
