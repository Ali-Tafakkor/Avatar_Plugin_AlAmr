"""Render the exported GLB at the scale of the selected reference in Blender."""
import math
import sys
from pathlib import Path
import bpy
from mathutils import Vector

src, destination, mode, *requested = sys.argv[sys.argv.index('--')+1:]
draft = 'draft' in requested
if draft:
    requested.remove('draft')
out = Path(destination).resolve()
out.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(Path(src).resolve()))
scene = bpy.context.scene
poses = {'walk': ('Walk', 4), 'raised': ('HandRaise', 47), 'seated': ('Sitting', 29)}
body = mode in poses or mode in ('body','motion','gait','feet')
for obj in scene.objects:
    if obj.animation_data:
        obj.animation_data.action = None
        for track in obj.animation_data.nla_tracks:
            track.mute = True
    if obj.type == 'ARMATURE':
        for bone in obj.pose.bones:
            bone.matrix_basis.identity()
        if mode in poses:
            clip, frame = poses[mode]
            for track in obj.animation_data.nla_tracks:
                track.mute = track.name != clip
            scene.frame_set(frame)
    if obj.type == 'MESH':
        for poly in obj.data.polygons:
            poly.use_smooth = True
        keys = obj.data.shape_keys
        if keys:
            for key in list(keys.key_blocks)[1:]:
                key.value = 1 if mode == 'blink' and key.name.startswith('eyeBlink') else 0

def aim(obj, point):
    obj.rotation_euler = (Vector(point)-obj.location).to_track_quat('-Z','Y').to_euler()

def diffuse(name, rgb):
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    nodes = material.node_tree.nodes
    nodes.remove(nodes.get('Principled BSDF'))
    bsdf = nodes.new('ShaderNodeBsdfDiffuse')
    bsdf.inputs[0].default_value = (*rgb,1)
    material.node_tree.links.new(bsdf.outputs[0],nodes.get('Material Output').inputs[0])
    return material

wardrobe = ('Maghnaeh','Manteau','Trouser','Shoe','Sleeve','Hand','Cuff','Ankle')
if mode in ('response','clay'):
    grey = diffuse('Calibration grey' if mode=='response' else 'Sculpting clay', (.45,.45,.45) if mode=='response' else (.52,.46,.39))
    for obj in scene.objects:
        if obj.type != 'MESH' or any(n in obj.name for n in wardrobe):
            continue
        if obj.name.startswith(('Eyebrows','Eyelashes')) or (mode=='clay' and obj.name.startswith('Iris')):
            obj.hide_render = True
        for i in range(len(obj.data.materials)):
            obj.data.materials[i] = grey
else:
    for name in ('Skin','Hand skin','Lips'):
        mat = bpy.data.materials.get(name)
        if mat:
            bsdf = next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
            bsdf.inputs['Subsurface Weight'].default_value = .10 if name=='Skin' else .06
            bsdf.inputs['Subsurface Radius'].default_value = (1,.45,.29)
            bsdf.inputs['Subsurface Scale'].default_value = .00135

world = bpy.data.worlds.new('Portrait studio')
world.use_nodes = True
world.node_tree.nodes['Background'].inputs[0].default_value = (.78,.79,.80,1)
world.node_tree.nodes['Background'].inputs[1].default_value = .57
scene.world = world

def light(name,position,power,size,color,specular):
    data = bpy.data.lights.new(name,'AREA')
    data.shape = 'DISK'
    data.size, data.energy, data.color, data.specular_factor = size,power,color,specular
    obj = bpy.data.objects.new(name,data)
    scene.collection.objects.link(obj)
    obj.location = position
    aim(obj,(0,-.04,1.46))

light('Large window',(-1.85,-2.9,3.8),245,2.50,(1,.968,.932),.52)
light('White bounce',(2.30,-2.2,2.42),91,2.80,(.94,.965,1),.065)
light('Cloth separation',(.5,1.7,3.2),110,1.9,(.94,.966,1),.06)

camera = bpy.data.cameras.new('Reference camera')
cam = bpy.data.objects.new(camera.name,camera)
scene.collection.objects.link(cam)
scene.camera = cam
camera.type='ORTHO'
camera.clip_start=.01
scene.render.engine='CYCLES'
scene.cycles.samples = 12 if mode=='response' else (28 if body else 42)
scene.cycles.use_denoising=True
scene.cycles.max_bounces=4
scene.render.threads_mode='FIXED'
scene.render.threads=8
scene.view_settings.view_transform='Standard'
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGB'
scene.render.resolution_x,scene.render.resolution_y=(560,820) if body else (768,1024)
scene.render.resolution_percentage=100
if draft and mode!='response':
    scene.render.resolution_percentage=56
    scene.cycles.samples=6

# Give camera rays a neutral seamless background without adding an emissive
# surface to the radiometric calibration or skin illumination.
tree = world.node_tree
path = tree.nodes.new('ShaderNodeLightPath')
camera_background = tree.nodes.new('ShaderNodeBackground')
camera_background.inputs[0].default_value=(.51,.49,.465,1)
mix = tree.nodes.new('ShaderNodeMixShader')
tree.links.new(path.outputs['Is Camera Ray'],mix.inputs[0])
tree.links.new(tree.nodes['Background'].outputs[0],mix.inputs[1])
tree.links.new(camera_background.outputs[0],mix.inputs[2])
tree.links.new(mix.outputs[0],tree.nodes['World Output'].inputs[0])
if body:
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0,0,-.002))
    floor = bpy.context.object
    floor.data.materials.append(diffuse('Studio floor',(.47,.46,.45)))

scale=.000318
if mode in ('motion','gait'):
    scene.render.resolution_x,scene.render.resolution_y=368,526
    scene.cycles.samples=8
    scene.render.use_persistent_data=True
    camera.ortho_scale=1.89
    arm=next(obj for obj in scene.objects if obj.type=='ARMATURE')
    destination_frame=0
    sequence=([('Walk',2,4),('Run',3,4)] if mode=='gait' else [('Walk',2,27),('HandRaise',1,-16),('StandToSit',1,32)])
    output_fps=14 if mode=='gait' else 10
    for action,repetitions,degrees in sequence:
        for track in arm.animation_data.nla_tracks:
            track.mute=track.name!=action
        strip=next(track for track in arm.animation_data.nla_tracks if track.name==action).strips[0]
        start,end=strip.frame_start,strip.frame_end
        fps=scene.render.fps/scene.render.fps_base
        count=max(1,round((end-start)/fps*output_fps))
        target=Vector((0,-.006,.85))
        a=math.radians(degrees)
        cam.location=target+Vector((1.85*math.sin(a),-1.85*math.cos(a),.08))
        aim(cam,target)
        for index in range(count*repetitions):
            position=start+(index%count)/count*(end-start)
            scene.frame_set(int(position),subframe=position-int(position))
            label=('-'+action) if mode=='gait' else ''
            scene.render.filepath=str(out/(mode+'-%03d'%destination_frame+label+'.png'))
            bpy.ops.render.render(write_still=True)
            destination_frame+=1
    sys.exit(0)
angles=[('front',0),('quarter',37),('side',90)]
if mode=='feet':
    angles=[('quarter',58),('front',18)]
    scene.render.resolution_x,scene.render.resolution_y=920,580
    scene.cycles.samples=36
if mode=='response':
    angles=[angles[0],angles[2]]
for label,degrees in angles:
    if requested and label not in requested:
        continue
    if mode=='feet':
        target=Vector((0,-.021,.074))
        camera.ortho_scale=.455
    elif body:
        target=Vector((0,-.006,.855))
        camera.ortho_scale=1.81
    elif label=='side':
        side_scale=.982
        center_y=379+(512-377)/side_scale
        center_x=960+(1152-960)/side_scale
        target=Vector((0,-(.062+(974-center_x)*scale),1.700-(center_y-16)*scale))
        camera.ortho_scale=1024*scale/side_scale
    else:
        target=Vector(((384-390)*scale,-.026,1.700-(512-16)*scale))
        camera.ortho_scale=1024*scale
    a=math.radians(degrees)
    elevation=.65 if mode=='feet' else (.075 if body else 0)
    cam.location=target+Vector((1.85*math.sin(a),-1.85*math.cos(a),elevation))
    aim(cam,target)
    scene.render.filepath=str(out/(mode+'-'+label+'.png'))
    bpy.ops.render.render(write_still=True)
