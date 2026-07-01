import bpy, math
path = r'D:\aaa\codex work\engine-simulator\assets\models\four-stroke-engine\engine-teaching.blend'
out = r'D:\aaa\codex work\engine-simulator\work\engine-teaching-preview.png'
bpy.ops.wm.open_mainfile(filepath=path)
bpy.context.scene.render.engine = 'BLENDER_EEVEE'
bpy.context.scene.eevee.taa_render_samples = 32
bpy.context.scene.render.resolution_x = 900
bpy.context.scene.render.resolution_y = 1200
bpy.context.scene.world.color = (0.96, 0.98, 1.0)
cam = bpy.context.scene.camera
if cam:
    cam.location = (0, -6.4, 0.85)
    cam.rotation_euler = (math.radians(82), 0, 0)
    cam.data.lens = 58
bpy.context.scene.render.filepath = out
bpy.ops.render.render(write_still=True)
print(out)
