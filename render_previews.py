"""Render the three floor-exercise review clips from an upstream Blender build.
Usage: blender -b --python render_previews.py -- --blend library/exercises.blend --metadata library/exercises.json --output previews
Studio setup adapted from the contributor's Workout Media renderer.
"""
import argparse,sys,json
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
def material(name, color):
    result = bpy.data.materials.new(name)
    result.diffuse_color = (*color, 1)
    return result

def box(name, location, dimensions, surface):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dimensions
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(surface)
    bevel = obj.modifiers.new("Rounded edges", "BEVEL")
    bevel.width = 0.008
    bevel.segments = 3
    obj.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    return obj

def point_at(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()

def configure_scene(scene_id):
    seated = scene_id.startswith("seated-")
    wide = scene_id == "seated-wide@1"
    scene = bpy.context.scene
    target = (0, -0.13, (0.82 if wide else 0.65) if seated else 0.87)
    bpy.ops.object.camera_add(location=(2.7, -4.7, 1.65))
    scene.camera = bpy.context.object
    point_at(scene.camera, target)
    scene.camera.data.type = "ORTHO"
    scene.camera.data.ortho_scale = 1.78 if seated and not wide else 2.14
    if scene_id == "standing-wide@1":
        scene.camera.data.ortho_scale = 2.7
        point_at(scene.camera, (0, 0, 1.0))
    if scene_id == "standing-profile@1":
        scene.camera.location = (4, 0, 1.3)
        point_at(scene.camera, (0, 0, .95))
        scene.camera.data.ortho_scale = 2.5
    if scene_id == "floor-profile@1":
        scene.camera.location = (4, -.1, 1.3)
        point_at(scene.camera, (0, -.05, .40))
        scene.camera.data.ortho_scale = 2.3
    if scene_id == "floor-wide@1":
        scene.camera.location = (3.4, -4.7, 3.2)
        point_at(scene.camera, (0, 0, 0.35))
        scene.camera.data.ortho_scale = 2.7
    if scene_id == "seated-ankle-closeup@1":
        scene.camera.location = (4.4, -1.85, 0.64)
        point_at(scene.camera, (0.12, -0.72, 0.40))
        scene.camera.data.ortho_scale = 0.60

    box("Studio floor", (0, 0, -0.07), (200, 200, 0.14), material("Studio", (0.25, 0.30, 0.35)))
    if seated:
        chair = material("Chair", (0.065, 0.14, 0.19))
        box("Seat", (0, 0.045, 0.428), (0.45, 0.41, 0.044), chair)
        box("Backrest", (0, 0.255, 0.76), (0.44, 0.035, 0.18), chair)
        for x in (-0.19, 0.19):
            box("Front leg", (x, -0.12, 0.205), (0.035, 0.035, 0.41), chair)
            box("Back leg", (x, 0.215, 0.205), (0.035, 0.035, 0.41), chair)
            box("Backrest support", (x, 0.255, 0.59), (0.028, 0.028, 0.32), chair)

    if scene_id.startswith("wall-support@"):
        wall = box("Support wall", (-0.65, -0.22, 0.92), (0.06, 1.15, 1.84),
                   material("Wall", (0.50, 0.54, 0.56)))
        wall.rotation_euler.z = 0.34

    if scene_id == "seated-chin-profile@1":
        scene.camera.location = (4.6, -0.5, 1.22)
        point_at(scene.camera, (0, 0, 1.05))
        scene.camera.data.ortho_scale = .57
    elif scene_id == "standing-quad-profile@1":
        scene.camera.location = (4, -1.35, 1.10)
        point_at(scene.camera, (0, .10, .88))

    for name, location, power, size in (
        ("Key", (-3, -4, 5), 650, 4),
        ("Fill", (4, -2, 3), 330, 3),
        ("Rim", (0, 3, 4), 550, 3),
    ):
        bpy.ops.object.light_add(type="AREA", location=location)
        light = bpy.context.object
        light.name = name
        light.data.energy = power
        light.data.shape = "DISK"
        light.data.size = size
        point_at(light, target)

    scene.world = bpy.data.worlds.new("Studio ambience")
    scene.world.use_nodes = True
    scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.35
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 8
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 480
    scene.render.resolution_y = 480
    scene.render.resolution_percentage = 100
    scene.render.fps = 30
    scene.render.fps_base = 1
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    return scene

def stain_wood():
    maple = bpy.data.images["wood.png"]
    width, height = maple.size
    pixels = np.empty(width * height * 4, dtype=np.float32)
    maple.pixels.foreach_get(pixels)
    pixels.reshape(-1, 4)[:, :3] *= (0.70, 0.60, 0.53)
    stain = bpy.data.images.new("Dark-stained maple", width, height, alpha=True)
    stain.colorspace_settings.name = maple.colorspace_settings.name
    stain.pixels.foreach_set(pixels)
    stain.update()
    for name in ("wood", "wood_joint"):
        for node in bpy.data.materials[name].node_tree.nodes:
            if node.type == "TEX_IMAGE" and node.image == maple:
                node.image = stain

p=argparse.ArgumentParser();p.add_argument('--blend',type=Path,required=True);p.add_argument('--metadata',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--stills',action='store_true')
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);blend=a.blend.resolve();out=a.output.resolve();mode='stills' if a.stills else 'video'
meta=json.loads(a.metadata.read_text());meta['exercises']=[e for e in meta['exercises'] if e['id'] in {'knees-to-chest-hug','prone-opposite-lift','gentle-cobra'}]
for ex in meta['exercises']:
 bpy.ops.wm.open_mainfile(filepath=str(blend))
 rig=bpy.data.objects['rig'];act=bpy.data.actions[ex['id']];rig.animation_data_create();rig.animation_data.action=act;rig.animation_data.action_slot=act.slots[0]
 stain_wood();scene=configure_scene('floor-wide@1');scene.cycles.samples=4
 scene.render.resolution_x=640;scene.render.resolution_y=480
 if ex['id']=='gentle-cobra':
  scene.camera.location=(3,-2,1.4);point_at(scene.camera,(0,0,.3));scene.camera.data.ortho_scale=2.1
 folder=out/ex['id'];folder.mkdir(exist_ok=True)
 if mode=='stills':frames=[1+round(t*30) for t in ex['keyTimes']]
 else:frames=list(range(1,1+round(ex['duration']*30),3))
 for i,f in enumerate(frames):
  scene.frame_set(f);scene.render.filepath=str(folder/(('key-' if mode=='stills' else 'frame-')+f'{i:04d}.png'));bpy.ops.render.render(write_still=True)
