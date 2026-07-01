import bpy
import math
from mathutils import Vector

OUT_BLEND = r'D:\aaa\codex work\engine-simulator\assets\models\four-stroke-engine\engine-teaching.blend'
OUT_GLB = r'D:\aaa\codex work\engine-simulator\assets\models\four-stroke-engine\engine-teaching.glb'

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()

# ---------- Materials ----------
def mat(name, color, metallic=0.0, roughness=0.55, alpha=1.0, emission=None, emission_strength=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get('Principled BSDF')
    if bsdf:
        bsdf.inputs['Base Color'].default_value = color
        bsdf.inputs['Metallic'].default_value = metallic
        bsdf.inputs['Roughness'].default_value = roughness
        bsdf.inputs['Alpha'].default_value = alpha
        if emission:
            bsdf.inputs['Emission Color'].default_value = emission
            bsdf.inputs['Emission Strength'].default_value = emission_strength
    if alpha < 1:
        m.blend_method = 'BLEND'
        m.use_screen_refraction = True
        m.show_transparent_back = True
    return m

M_CASE = mat('mat_case_matte_warm_grey', (0.55,0.60,0.65,1), .45, .58)
M_CASE_DARK = mat('mat_cutaway_deep_blue_black', (0.045,0.075,0.11,1), .25, .70)
M_EDGE = mat('mat_cut_edge_light_grey', (0.72,0.76,0.80,1), .42, .50)
M_STEEL = mat('mat_satin_steel', (0.72,0.74,0.75,1), .68, .42)
M_DARK_STEEL = mat('mat_dark_steel', (0.28,0.31,0.34,1), .62, .48)
M_PISTON = mat('mat_piston_brushed_silver', (0.80,0.82,0.82,1), .62, .38)
M_RING = mat('mat_piston_ring_dark', (0.12,0.14,0.16,1), .55, .45)
M_BLUE = mat('mat_intake_blue', (0.02,0.31,0.95,1), .18, .36)
M_RED = mat('mat_exhaust_red', (0.95,0.13,0.18,1), .16, .38)
M_GLASS = mat('mat_cylinder_glass_blue', (0.50,0.74,1.0,0.24), .05, .28, .24)
M_FLAME = mat('mat_combustion_orange_glow', (1.0,0.44,0.04,0.45), .0, .42, .45, (1.0,0.38,0.02,1), 1.2)
M_SPARK = mat('mat_sparkplug_ceramic', (0.91,0.93,0.91,1), .08, .35)

# ---------- Helpers ----------
def set_origin_cursor(obj, loc):
    bpy.context.scene.cursor.location = loc
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR', center='MEDIAN')

def bevel(obj, amount=0.04, segments=3):
    mod = obj.modifiers.new('soft bevels', 'BEVEL')
    mod.width = amount
    mod.segments = segments
    mod.affect = 'EDGES'
    obj.modifiers.new('weighted normals', 'WEIGHTED_NORMAL')
    return obj

def cube_obj(name, loc, scale, material, bevel_width=0.035):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(material)
    bevel(obj, bevel_width, 3)
    return obj

def cyl_obj(name, loc, radius, depth, material, vertices=64, axis='Z'):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=loc)
    obj = bpy.context.object
    obj.name = name
    if axis == 'X': obj.rotation_euler[1] = math.radians(90)
    if axis == 'Y': obj.rotation_euler[0] = math.radians(90)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    obj.data.materials.append(material)
    bevel(obj, 0.01, 2)
    return obj

def torus_obj(name, loc, major, minor, material, rotate=(0,0,0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor, major_segments=96, minor_segments=14, location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.rotation_euler = rotate
    obj.data.materials.append(material)
    obj.modifiers.new('weighted normals','WEIGHTED_NORMAL')
    return obj

def curve_tube(name, points, radius, material, bevel_res=6):
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.resolution_u = 18
    cu.bevel_depth = radius
    cu.bevel_resolution = bevel_res
    spl = cu.splines.new('BEZIER')
    spl.bezier_points.add(len(points)-1)
    for p, co in zip(spl.bezier_points, points):
        p.co = co
        p.handle_left_type = 'AUTO'
        p.handle_right_type = 'AUTO'
    obj = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(material)
    return obj

def make_spring(name, center_x, center_z, lean, material):
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'; cu.resolution_u = 12; cu.bevel_depth = .018; cu.bevel_resolution = 4
    spl = cu.splines.new('POLY'); n=180; spl.points.add(n)
    top=2.15; height=.62; turns=7.5; rad=.13
    for i,p in enumerate(spl.points):
        t=i/n; a=t*math.tau*turns
        x=center_x + math.cos(a)*rad + lean*t
        y=-0.16 + math.sin(a)*rad
        z=top - height*t
        p.co=(x,y,z,1)
    obj=bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(obj); obj.data.materials.append(material)
    return obj

def make_empty(name, loc):
    obj = bpy.data.objects.new(name, None)
    obj.empty_display_type = 'PLAIN_AXES'
    obj.empty_display_size = .25
    obj.location = loc
    bpy.context.collection.objects.link(obj)
    return obj

def parent_keep_world(obj, parent):
    obj.parent = parent
    obj.matrix_parent_inverse = parent.matrix_world.inverted()
    return obj

root = make_empty('EngineRoot', (0,0,0))
static = make_empty('Static_Cutaway_Assembly', (0,0,0)); static.parent=root
motion = make_empty('Kinematic_Assembly', (0,0,0)); motion.parent=root

# ---------- Static cutaway shell ----------
for obj in [
    cube_obj('Case_Left_Thick_CutWall', (-.82,0,0.42), (.34,.52,3.05), M_CASE),
    cube_obj('Case_Right_Thick_CutWall', (.82,0,0.42), (.34,.52,3.05), M_CASE),
    cube_obj('Case_Top_CylinderHead', (0,0,2.28), (1.95,.58,.42), M_CASE),
    cube_obj('Case_Upper_Dark_Cavity', (0,-.03,1.82), (1.52,.18,.42), M_CASE_DARK, .025),
    cube_obj('Case_Crankcase_Dark_Back', (0,.05,-.72), (1.92,.42,1.24), M_CASE_DARK, .055),
    cube_obj('Case_Bottom_Lip', (0,0,-1.33), (1.72,.55,.28), M_CASE),
    cube_obj('Case_Cut_Edge_Left_Liner', (-.58,-.235,.35), (.08,.08,2.25), M_EDGE, .018),
    cube_obj('Case_Cut_Edge_Right_Liner', (.58,-.235,.35), (.08,.08,2.25), M_EDGE, .018),
]:
    obj.parent=static

# head bolts / caps
for x in [-.55,.55]:
    o=cyl_obj(f'Head_Bolt_{"L" if x<0 else "R"}', (x,0,2.63), .105, .18, M_STEEL, 48, 'Z'); o.parent=static

# transparent cylinder and vertical ribs
liner = cyl_obj('Cylinder_Liner_Transparent', (0,-.02,.62), .56, 1.74, M_GLASS, 96, 'Z'); liner.parent=static
for i, x in enumerate([-.46,-.24,.24,.46]):
    r=cyl_obj(f'Cylinder_Liner_Vertical_Rib_{i+1}', (x,-.57,.62), .008, 1.74, M_EDGE, 12, 'Z'); r.parent=static

# intake and exhaust pipes
intake = curve_tube('IntakePipe_Blue_Tube', [Vector((-1.95,-.04,1.55)),Vector((-1.45,-.04,1.55)),Vector((-1.14,-.05,1.35)),Vector((-.65,-.06,1.36))], .105, M_BLUE); intake.parent=static
exhaust = curve_tube('ExhaustPipe_Red_Tube', [Vector((.65,-.06,1.36)),Vector((1.14,-.05,1.35)),Vector((1.45,-.04,1.55)),Vector((1.95,-.04,1.55))], .105, M_RED); exhaust.parent=static
for name,x,ma in [('IntakePipe_Outer_Mouth',-2.02,M_BLUE),('ExhaustPipe_Outer_Mouth',2.02,M_RED)]:
    o=cyl_obj(name,(x,-.04,1.55),.165,.24,ma,48,'X'); o.parent=static

# valves and springs with separate movable groups
intake_valve = make_empty('IntakeValve_Group', (-.36,-.04,1.47)); intake_valve.parent=motion
exhaust_valve = make_empty('ExhaustValve_Group', (.36,-.04,1.47)); exhaust_valve.parent=motion
for group, side, x, angle in [(intake_valve,'Intake',-.36,math.radians(-16)),(exhaust_valve,'Exhaust',.36,math.radians(16))]:
    stem=cyl_obj(f'{side}Valve_Stem',(0,0,0),.032,.78,M_STEEL,32,'Z')
    stem.location=(x,-.22,1.77); stem.rotation_euler[1]=angle; parent_keep_world(stem, group)
    head=cyl_obj(f'{side}Valve_Head',(x,-.22,1.30),.145,.06,M_STEEL,48,'Z'); head.rotation_euler[1]=angle; parent_keep_world(head, group)
    spr=make_spring(f'{side}Valve_Spring', x*.98, 0, -0.10 if side=='Intake' else 0.10, M_STEEL); spr.location.y -= .17; parent_keep_world(spr, group)

# spark plug
spark_group=make_empty('SparkPlug_Group',(0,-.05,2.02)); spark_group.parent=static
for o in [
    cyl_obj('SparkPlug_Metal_Body',(0,-.05,1.92),.058,.58,M_STEEL,32,'Z'),
    cyl_obj('SparkPlug_White_Ceramic',(0,-.05,2.17),.075,.24,M_SPARK,32,'Z'),
    cyl_obj('SparkPlug_Electrode',(0,-.05,1.53),.025,.20,M_DARK_STEEL,24,'Z')]:
    parent_keep_world(o, spark_group)

# combustion glow: low-key particles and halo
flame=make_empty('Combustion_Group',(0,-.18,1.18)); flame.parent=motion
bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=.23, location=(0,-.18,1.18))
halo=bpy.context.object; halo.name='Combustion_Halo'; halo.scale=(1.35,.55,.9); halo.data.materials.append(M_FLAME); parent_keep_world(halo, flame)
for i in range(28):
    a=i*math.tau/28; rr=.08+.18*((i*37)%100)/100
    bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=4, radius=.014+0.014*((i*11)%100)/100, location=(math.cos(a)*rr, -.20, 1.18+math.sin(a)*rr*.7))
    p=bpy.context.object; p.name=f'Combustion_Spark_{i+1:02d}'; p.data.materials.append(M_FLAME); parent_keep_world(p, flame)

# piston group, origin at cylinder axis center for vertical translation
piston=make_empty('Piston_Group',(0,0,.62)); piston.parent=motion
body=cyl_obj('Piston_Body',(0,-.14,.62),.43,.36,M_PISTON,96,'Z'); parent_keep_world(body, piston)
cap=torus_obj('Piston_Top_Rounded_Edge',(0,-.14,.82),.35,.045,M_PISTON); parent_keep_world(cap, piston)
for i,z in enumerate([.70,.62,.54]):
    ring=torus_obj(f'Piston_Ring_{i+1}',(0,-.14,z),.43,.012,M_RING); parent_keep_world(ring, piston)
pin=cyl_obj('Piston_Wrist_Pin',(0,-.14,.51),.075,.70,M_DARK_STEEL,48,'X'); parent_keep_world(pin, piston)

# crankshaft assembly, origin at crank center; X shaft, Z/Y crank rotation plane
crank=make_empty('Crankshaft_Group',(0,0,-.82)); crank.parent=motion
main=cyl_obj('Crankshaft_Main_Journal',(0,0,-.82),.105,1.95,M_STEEL,64,'X'); parent_keep_world(main, crank)
for x in [-.56,.56]:
    web=cube_obj(f'Crankshaft_Web_{"L" if x<0 else "R"}',(x,-.02,-.54),(.14,.20,.58),M_STEEL,.035); parent_keep_world(web, crank)
    cw=cyl_obj(f'Crankshaft_Counterweight_{"L" if x<0 else "R"}',(x,.02,-1.03),.22,.13,M_DARK_STEEL,48,'X'); cw.scale.z=.62; parent_keep_world(cw, crank)
pin=cyl_obj('Crankshaft_Crank_Pin',(0,-.02,-.36),.085,.92,M_STEEL,48,'X'); parent_keep_world(pin, crank)
for x in [-.86,.86]:
    br=cyl_obj(f'Crankshaft_Bearing_{"L" if x<0 else "R"}',(x,0,-.82),.19,.18,M_DARK_STEEL,64,'X'); parent_keep_world(br, crank)

# flywheel gear on left, same origin as crank center for sync rotation
fly=make_empty('Flywheel_Group',(-1.06,0,-.82)); fly.parent=motion
rim=torus_obj('Flywheel_Thick_Rim',(-1.06,0,-.82),.48,.075,M_STEEL,(0,math.radians(90),0)); parent_keep_world(rim, fly)
hub=cyl_obj('Flywheel_Hub',(-1.06,0,-.82),.19,.22,M_DARK_STEEL,64,'X'); parent_keep_world(hub, fly)
for a in [0,math.pi/2,math.pi,math.pi*1.5]:
    spoke=cube_obj(f'Flywheel_Spoke_{int(a*100)}',(-1.06,0,-.82),(.06,.78,.08),M_STEEL,.012)
    spoke.rotation_euler[0]=a; parent_keep_world(spoke, fly)
for i in range(36):
    a=i*math.tau/36
    tooth=cube_obj(f'Flywheel_Gear_Tooth_{i+1:02d}',(-1.06,math.cos(a)*.56,-.82+math.sin(a)*.56),(.16,.055,.10),M_STEEL,.006)
    tooth.rotation_euler[0]=a; parent_keep_world(tooth, fly)

# connecting rod, separate group to be transformed by JS between wrist pin and crank pin
rod=make_empty('ConnectingRod_Group',(0,-.13,-.12)); rod.parent=motion
rod_body=cube_obj('ConnectingRod_I_Beam',(0,-.13,-.12),(.16,.12,1.08),M_STEEL,.025); parent_keep_world(rod_body, rod)
small=torus_obj('ConnectingRod_Small_End',(0,-.13,.46),.145,.035,M_STEEL,(math.radians(90),0,0)); parent_keep_world(small, rod)
big=torus_obj('ConnectingRod_Big_End',(0,-.13,-.72),.215,.052,M_STEEL,(math.radians(90),0,0)); parent_keep_world(big, rod)

# labels helpers (exported as planes? skip text for GLB readability in webpage HTML labels already exist)

# camera and lights for Blender screenshots
bpy.ops.object.light_add(type='AREA', location=(0,-4,4))
light=bpy.context.object; light.name='Preview_Key_Area_Light'; light.data.energy=550; light.data.size=5
bpy.ops.object.camera_add(location=(0,-6.4,1.0), rotation=(math.radians(82),0,0))
bpy.context.scene.camera=bpy.context.object

# Set origins for motion groups
# Empties already define clean origins.

# custom properties for web animation metadata
root['animation_contract'] = 'crankshaft rotates around local X; piston translates along local Z; rod follows wrist/crank pins; valves translate along local Z; flywheel rotates with crankshaft'
root['crank_radius'] = 0.46
root['rod_length'] = 1.18
root['piston_base_z'] = 0.62
root['crank_center_z'] = -0.82

# view scaling/orientation: front is negative Y, vertical is Z
for obj in bpy.context.scene.objects:
    if obj.type == 'MESH':
        obj.select_set(True)
        obj.data.update()
        obj['engine_part'] = True
    else:
        obj.select_set(False)

bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
bpy.ops.export_scene.gltf(filepath=OUT_GLB, export_format='GLB', use_selection=False, export_apply=False, export_yup=True, export_animations=False)
print('EXPORTED_TEACHING_ENGINE', OUT_BLEND, OUT_GLB, 'objects', len(bpy.context.scene.objects))
