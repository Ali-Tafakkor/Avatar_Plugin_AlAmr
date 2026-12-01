"""Fit the moving outsole and heel to the floor between GLB rotation keys."""
import numpy as np
from scipy.spatial.transform import Rotation, Slerp

def ground_translation(rig,soles,local,original,pelvis):
    times=np.linspace(original[0],original[-1],(len(original)-1)*6+1)
    centers=np.stack([np.interp(times,original,pelvis[:,i]) for i in range(3)],axis=1)
    names=['hips']+[side+part for side in ('left','right') for part in ('upleg','leg','foot','toebase')]
    rotation={};position={}
    for name in names:
        parent=rig.parent[name];q=Slerp(original,local[name])(times)
        rotation[name]=rotation[parent]*q if parent else q
        position[name]=position[parent]+rotation[parent].apply(rig.pos[name]-rig.pos[parent]) if parent else centers
    floor=np.full(len(times),np.inf)
    for sole in soles.values():
        points=np.asarray(sole.p);heights=np.zeros((len(times),len(points)))
        for joint in {name for row in sole.weights for name,value in row.items() if value>0}:
            weights=np.array([row.get(joint,0) for row in sole.weights])
            ids=np.flatnonzero(weights>0)
            rel=points[ids]-rig.pos[joint]
            row=rotation[joint].as_matrix()[:,1,:]
            heights[:,ids]+=weights[ids]*(row@rel.T+position[joint][:,1,None])
        floor=np.minimum(floor,heights.min(axis=1))
    centers[:,1]+=np.maximum(0,.00025-floor)
    return times,centers
