import re
import numpy as np
from scipy.spatial.transform import Rotation


class Rig:
    def __init__(self, source, ground_fit=None):
        self.source = source
        self.ground_fit=ground_fit
        self.pos, self.parent = {}, {}

        def place(name, parent, x, y, z):
            self.parent[name] = parent
            self.pos[name] = np.array([x, y, z], dtype=float)

        place('hips', None, 0, .919, -.016)
        place('spine', 'hips', 0, 1.015, -.020)
        place('spine1', 'spine', 0, 1.135, -.024)
        place('spine2', 'spine1', 0, 1.275, -.021)
        place('neck', 'spine2', 0, 1.436, -.010)
        place('head', 'neck', 0, 1.499, -.010)
        place('headtopend', 'head', 0, 1.700, -.005)
        for side, sign in [('left', 1), ('right', -1)]:
            place(side+'shoulder', 'spine2', sign*.054, 1.420, -.021)
            place(side+'arm', side+'shoulder', sign*.155, 1.383, -.011)
            place(side+'forearm', side+'arm', sign*.213, 1.127, -.023)
            place(side+'hand', side+'forearm', sign*.275, .898, .013)
            place(side+'upleg', 'hips', sign*.078, .882, -.020)
            place(side+'leg', side+'upleg', sign*.077, .461, .001)
            place(side+'foot', side+'leg', sign*.073, .109, -.027)
            place(side+'toebase', side+'foot', sign*.075, .027, .106)
            place(side+'toeend', side+'toebase', sign*.078, .025, .172)
            wrist = side+'hand'
            for name, info in source['rest'].items():
                match = re.fullmatch(wrist+r'(thumb|index|middle|ring|pinky)([1-4])', name)
                if match:
                    d, k = match.groups()
                    self.parent[name] = wrist if k == '1' else wrist+d+str(int(k)-1)
                    self.pos[name] = self.hand_points(side, np.array(info['p']))

    def hand_points(self, side, p):
        wrist = side+'hand'
        return self.pos[wrist] + .86*(p - self.source['rest'][wrist]['p'])

    def hands(self, model):
        for side, data in self.source['hands'].items():
            mesh = model.surface('Manteau'+side.title()+'Hand', 'Hand skin', side+'hand')
            p = self.hand_points(side, np.array(data['positions']).reshape(-1, 3))
            idx, weights = [np.array(data[k]).reshape(-1,4) for k in ('joints', 'weights')]
            for xyz, joints, w in zip(p, idx, weights):
                group = {data['names'][i]:v for i, v in zip(joints, w) if v > 0}
                mesh.vertex(xyz, (xyz[0]*22, xyz[1]*22), group)
            mesh.f = np.array(data['indices']).reshape(-1, 3).tolist()

    def animations(self, model, ids):
        trunk = self.source['trunk']
        rests = {n: Rotation.from_quat(self.source['rest'][n]['q']) for n in trunk}
        soles={s.name:s for s in model.parts if s.extras.get('contactVertices')}
        for name, clip in self.source['clips'].items():
            frames = clip['frames']
            times = model.array(np.linspace(0, clip['duration'], len(frames)), 'SCALAR', bounds=True)
            world = {n: Rotation.from_quat([f['q'][i] for f in frames])*rests[n].inv() for i,n in enumerate(trunk)}
            anim = {'name': name, 'channels': [], 'samplers': []}

            def channel(n, path, values, kind, sample_times=times):
                anim['channels'].append({'sampler': len(anim['samplers']), 'target': {'node':ids[n]+1, 'path':path}})
                anim['samplers'].append({'input':sample_times, 'output':model.array(values, kind), 'interpolation':'LINEAR'})

            local_rotations={}
            for n in trunk:
                parent = self.parent[n]
                local = world[parent].inv()*world[n] if parent else world[n]
                local_rotations[n]=local
                q = local.as_quat()
                for i in range(1,len(q)):
                    if np.dot(q[i-1],q[i]) < 0:
                        q[i] *= -1
                channel(n, 'rotation', q, 'VEC4')
            pelvis = self.pos['hips'] + np.array([f['hip'] for f in frames]) - self.source['rest']['hips']['p']
            if name!='Fly':
                # Preserve the source timing and lift the retargeted feet clear of the floor.
                positions={'hips':pelvis}
                for n in self.pos:
                    if n not in world or n=='hips':continue
                    parent=self.parent[n]
                    positions[n]=positions[parent]+world[parent].apply(self.pos[n]-self.pos[parent])
                floor=np.full(len(frames),np.inf)
                for mesh in soles.values():
                    for i in mesh.extras['contactVertices']:
                        y=np.zeros(len(frames))
                        for n,w in mesh.weights[i].items():
                            offset=world[n].apply(np.array(mesh.p[i])-self.pos[n])
                            y+=w*(positions[n][:,1]+offset[:,1])
                        floor=np.minimum(floor,y)
                pelvis[:,1]+=(-floor if name in ('Sitting','StandToSit','SittoStand') else np.maximum(-floor,0))
            hip_times=times
            if self.ground_fit and name!='Fly':
                samples,pelvis=self.ground_fit(self,soles,local_rotations,np.linspace(0,clip['duration'],len(frames)),pelvis)
                hip_times=model.array(samples,'SCALAR',bounds=True)
            channel('hips', 'translation', pelvis, 'VEC3',hip_times)
            model.doc['animations'].append(anim)
