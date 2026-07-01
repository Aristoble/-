import bpy, json
path = r'D:\aaa\codex work\engine-simulator\assets\models\four-stroke-engine\engine-teaching.glb'
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
bpy.ops.import_scene.gltf(filepath=path)
names = [o.name for o in bpy.context.scene.objects]
needed = ['EngineRoot','Piston_Group','Crankshaft_Group','ConnectingRod_Group','Flywheel_Group','IntakeValve_Group','ExhaustValve_Group','Combustion_Group']
print(json.dumps({'count': len(names), 'needed': {n:(n in names) for n in needed}, 'sample': names[:80]}, ensure_ascii=False, indent=2))
