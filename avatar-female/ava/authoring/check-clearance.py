"""Blender background audit of executed gait, hand clearance and floor contact."""
import json
import sys
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

asset,out=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(Path(asset).resolve()))
scene=bpy.context.scene
arm=next(o for o in scene.objects if o.type=='ARMATURE')
arm.animation_data.action=None
coat=scene.objects['ManteauCoat']
hands=[scene.objects['Manteau'+s+'Hand'] for s in ('Left','Right')]
soles=[o for o in scene.objects if o.type=='MESH' and ('ShoeSole' in o.name or 'ShoeHeel' in o.name)]

def geometry(obj,graph):
    evaluated=obj.evaluated_get(graph)
    m=evaluated.data;matrix=np.array(evaluated.matrix_world)
    vertices=np.empty(len(m.vertices)*3,np.float32)
    m.vertices.foreach_get('co',vertices)
    return vertices.reshape(-1,3)@matrix[:3,:3].T+matrix[:3,3]

def faces(obj):
    m=obj.data;m.calc_loop_triangles()
    indices=np.empty(len(m.loop_triangles)*3,np.int32)
    m.loop_triangles.foreach_get('vertices',indices)
    return indices.reshape(-1,3).tolist()
topology={o.name:faces(o) for o in [coat,*hands]}
report={}
for clip in ('Walk','Run'):
    for track in arm.animation_data.nla_tracks:
        track.mute=track.name!=clip
    strip=next(t for t in arm.animation_data.nla_tracks if t.name==clip).strips[0]
    widths=[[],[]];gap=[[],[]];swings=[[],[]];floor=[];intersections=[0,0]
    frames=np.arange(strip.frame_start,strip.frame_end+.01,.5)
    for time in frames:
        scene.frame_set(int(time),subframe=time-int(time))
        graph=bpy.context.evaluated_depsgraph_get()
        verts=geometry(coat,graph)
        tree=BVHTree.FromPolygons(verts.tolist(),topology[coat.name],all_triangles=True)
        b=arm.pose.bones['spine2']
        chest=arm.matrix_world@b.head
        orient=(arm.matrix_world@b.matrix@b.bone.matrix_local.inverted()@arm.matrix_world.inverted()).to_quaternion()
        for i,(name,hand) in enumerate(zip(('lefthand','righthand'),hands)):
            relative=orient.inverted()@((arm.matrix_world@arm.pose.bones[name].head)-chest)
            widths[i].append(abs(relative.x));swings[i].append(-relative.y)
            fingers=geometry(hand,graph)
            hand_tree=BVHTree.FromPolygons(fingers.tolist(),topology[hand.name],all_triangles=True)
            intersections[i]+=int(bool(tree.overlap(hand_tree)))
            gap[i].append(min(tree.find_nearest(Vector(p))[3] for p in fingers))
        floor.append(min(float(geometry(o,graph)[:,2].min()) for o in soles))
    report[clip]={
        'sampledPoses':len(frames),'wristLateralMeanMm':(np.mean(widths,axis=1)*1000).round(2).tolist(),
        'wristLateralMaxMm':(np.max(widths,axis=1)*1000).round(2).tolist(),
        'foreAftSwingMm':(np.ptp(swings,axis=1)*1000).round(2).tolist(),
        'handCoatMinVertexDistanceMm':(np.min(gap,axis=1)*1000).round(2).tolist(),
        'posesWithHandCoatTriangleIntersection':intersections,'lowestShoeMm':round(1000*min(floor),3),
    }
Path(out).write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
print(json.dumps(report))
