import bpy, math, os
from mathutils import Vector
path = r'D:\aaa\codex work\engine-simulator\assets\models\four-stroke-engine\engine-teaching.glb'
out_dir = r'D:\aaa\codex work\engine-simulator\work\orientation-check'
os.makedirs(out_dir, exist_ok=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
bpy.ops.import_scene.gltf(filepath=path)
bpy.context.scene.render.engine = 'BLENDER_EEVEE'
bpy.context.scene.render.resolution_x = 500
bpy.context.scene.render.resolution_y = 700
bpy.context.scene.world.color = (0.96, 0.98, 1.0)
bpy.ops.object.light_add(type='AREA', location=(0,-4,5))
light=bpy.context.object; light.data.energy=500; light.data.size=5
bpy.ops.object.camera_add()
cam=bpy.context.object; bpy.context.scene.camera=cam; cam.data.lens=62

def look_at(obj, target):
    direction = Vector(target) - obj.location
    obj.rotation_euler = direction.to_track_quat('-Z','Y').to_euler()

views = {
    'plus_z': (0,-6,1.0),
    'minus_z': (0,6,1.0),
    'plus_x': (6,0,1.0),
    'minus_x': (-6,0,1.0),
}
for name, loc in views.items():
    cam.location = loc
    look_at(cam, (0,0,0.45))
    bpy.context.scene.render.filepath = os.path.join(out_dir, f'{name}.png')
    bpy.ops.render.render(write_still=True)
print(out_dir)
