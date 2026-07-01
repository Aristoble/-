import bpy, math
path = r'D:\aaa\codex work\engine-simulator\assets\models\four-stroke-engine\engine-reference-static.blend'
out = r'D:\aaa\codex work\engine-simulator\work\engine-reference-static-preview.png'
bpy.ops.wm.open_mainfile(filepath=path)
bpy.context.scene.render.engine='BLENDER_EEVEE'
bpy.context.scene.eevee.taa_render_samples=48
bpy.context.scene.render.resolution_x=900
bpy.context.scene.render.resolution_y=1200
bpy.context.scene.world.color=(0.965,0.982,1.0)
bpy.context.scene.render.filepath=out
bpy.ops.render.render(write_still=True)
print(out)
