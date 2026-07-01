import bpy, math
from mathutils import Vector
path = r'D:\aaa\codex work\engine-simulator\assets\models\four-stroke-engine\engine-reference-static.blend'
out_front = r'D:\aaa\codex work\engine-simulator\work\engine-reference-static-preview.png'
out_side = r'D:\aaa\codex work\engine-simulator\work\engine-reference-static-oblique.png'
bpy.ops.wm.open_mainfile(filepath=path)
bpy.context.scene.render.engine='BLENDER_EEVEE'
bpy.context.scene.eevee.taa_render_samples=48
bpy.context.scene.render.resolution_x=900
bpy.context.scene.render.resolution_y=1200
bpy.context.scene.render.filepath=out_front
bpy.ops.render.render(write_still=True)
cam=bpy.context.scene.camera
cam.location=(3.2,-6.7,.65)
direction=Vector((0,0,.45))-cam.location
cam.rotation_euler=direction.to_track_quat('-Z','Y').to_euler()
cam.data.lens=48
bpy.context.scene.render.filepath=out_side
bpy.ops.render.render(write_still=True)
print(out_front)
print(out_side)
