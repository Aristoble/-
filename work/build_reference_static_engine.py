import bpy
import math
import os
from mathutils import Vector

OUT_BLEND = r'D:\aaa\codex work\engine-simulator\assets\models\four-stroke-engine\engine-reference-static.blend'
OUT_GLB = r'D:\aaa\codex work\engine-simulator\assets\models\four-stroke-engine\engine-reference-static.glb'

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()

# ---------- Materials ----------
def mat(name, color, metallic=0.0, roughness=0.5, alpha=1.0, emission=None, strength=0.0):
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
            bsdf.inputs['Emission Strength'].default_value = strength
    if alpha < 1:
        m.blend_method = 'BLEND'
        m.show_transparent_back = False
    return m

M_CASE = mat('case warm satin cast aluminum', (0.62,0.64,0.63,1), .48, .50)
M_CASE_DARK = mat('deep cutaway cavity blue black', (0.028,0.045,0.065,1), .18, .78)
M_CASE_EDGE = mat('fresh machined cut edge', (0.82,0.83,0.81,1), .58, .38)
M_STEEL = mat('brushed silver steel', (0.82,0.82,0.79,1), .66, .36)
M_DARK = mat('oil dark gunmetal', (0.14,0.15,0.16,1), .58, .52)
M_BLACK = mat('soft black internal occlusion', (0.012,0.016,0.02,1), .05, .82)
M_BLUE = mat('intake enamel blue', (0.03,0.34,0.92,1), .18, .34)
M_RED = mat('exhaust enamel red', (0.88,0.12,0.13,1), .16, .36)
M_CYL = mat('barely visible cylinder blue glass', (0.42,0.70,1.0,0.075), .02, .32, .075)
M_FLAME = mat('controlled orange combustion glow', (1.0,0.48,0.08,0.62), 0, .44, .62, (1,0.36,0.04,1), 1.8)
M_CERAMIC = mat('spark plug ceramic white', (0.94,0.94,0.91,1), .02, .40)

# ---------- Helpers ----------
def bevel(obj, w=.035, seg=3):
    mod=obj.modifiers.new('large soft bevels','BEVEL'); mod.width=w; mod.segments=seg
    obj.modifiers.new('weighted normals','WEIGHTED_NORMAL')
    return obj

def cube(name, loc, scale, material, bevel_width=.035):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o=bpy.context.object; o.name=name; o.dimensions=scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(material); bevel(o, bevel_width, 3)
    return o

def cyl(name, loc, radius, depth, material, axis='Z', vertices=64, bevel_width=.008):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=loc)
    o=bpy.context.object; o.name=name
    if axis=='X': o.rotation_euler[1]=math.radians(90)
    if axis=='Y': o.rotation_euler[0]=math.radians(90)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    o.data.materials.append(material); bevel(o, bevel_width, 2)
    return o

def torus(name, loc, major, minor, material, rot=(0,0,0), seg=128):
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor, major_segments=seg, minor_segments=18, location=loc)
    o=bpy.context.object; o.name=name; o.rotation_euler=rot; o.data.materials.append(material)
    o.modifiers.new('weighted normals','WEIGHTED_NORMAL')
    return o

def tube(name, pts, radius, material, res=24):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.resolution_u=res; cu.bevel_depth=radius; cu.bevel_resolution=8
    spl=cu.splines.new('BEZIER'); spl.bezier_points.add(len(pts)-1)
    for p, co in zip(spl.bezier_points, pts):
        p.co=Vector(co); p.handle_left_type='AUTO'; p.handle_right_type='AUTO'
    o=bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(o); o.data.materials.append(material); return o

def poly_extrude(name, xy, depth, z, material, bevel_width=.035):
    verts=[]; faces=[]; n=len(xy)
    for x,y in xy: verts.append((x,-depth/2,z+y))
    for x,y in xy: verts.append((x, depth/2,z+y))
    faces.append(tuple(range(n)))
    faces.append(tuple(range(n,2*n)))
    for i in range(n): faces.append((i,(i+1)%n,(i+1)%n+n,i+n))
    mesh=bpy.data.meshes.new(name+'Mesh'); mesh.from_pydata(verts, [], faces); mesh.update()
    o=bpy.data.objects.new(name, mesh); bpy.context.collection.objects.link(o); o.data.materials.append(material); bevel(o, bevel_width, 4); return o

def spring(name, cx, cy, cz, lean=0):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.resolution_u=12; cu.bevel_depth=.018; cu.bevel_resolution=5
    spl=cu.splines.new('POLY'); count=210; spl.points.add(count)
    for i,p in enumerate(spl.points):
        t=i/count; a=t*math.tau*7.3
        p.co=(cx+math.cos(a)*.115+lean*t, cy+math.sin(a)*.035, cz-t*.55+math.sin(a)*.115, 1)
    o=bpy.data.objects.new(name,cu); bpy.context.collection.objects.link(o); o.data.materials.append(M_STEEL); return o

# Coordinate: X right, Y depth, Z up. Camera looks from -Y.
root=bpy.data.objects.new('Reference_Static_Engine_Root', None); bpy.context.collection.objects.link(root)

# ---------- Shell / cutaway body: irregular layered outline ----------
outer = [(-1.05,-1.45),(-1.18,-1.18),(-1.16,-.25),(-1.02,.10),(-1.00,.92),(-1.30,1.05),(-1.42,1.33),(-1.18,1.50),(-1.06,1.92),(-.80,2.02),(-.72,2.33),(-.46,2.47),(.46,2.47),(.72,2.33),(.80,2.02),(1.06,1.92),(1.18,1.50),(1.42,1.33),(1.30,1.05),(1.00,.92),(1.02,.10),(1.16,-.25),(1.18,-1.18),(1.05,-1.45),(.64,-1.58),(-.64,-1.58)]
case_back=poly_extrude('irregular thick outer engine cutaway shell', outer, .44, 0, M_CASE, .055); case_back.parent=root
inner_dark = [(-.72,-1.18),(-.80,-.52),(-.64,.05),(-.58,1.26),(-.82,1.42),(-.56,1.63),(-.42,1.95),(.42,1.95),(.56,1.63),(.82,1.42),(.58,1.26),(.64,.05),(.80,-.52),(.72,-1.18),(.42,-1.32),(-.42,-1.32)]
cavity=poly_extrude('single deep dark internal cutaway cavity', inner_dark, .35, 0, M_CASE_DARK, .04); cavity.location.y=-.02; cavity.parent=root

# Depth build-out: rear casting and side masses make orbit views read as a real
# 3D cutaway engine rather than a flat front elevation.
rear_shell=poly_extrude('rear full engine casting silhouette', outer, .28, 0, M_CASE, .05)
rear_shell.location.y=.46
rear_shell.scale.x=.94
rear_shell.scale.z=.96
rear_shell.parent=root
rear_cavity=poly_extrude('recessed rear crankcase blue black pocket', inner_dark, .12, 0, M_CASE_DARK, .03)
rear_cavity.location.y=.30
rear_cavity.scale.x=.78
rear_cavity.scale.z=.84
rear_cavity.parent=root
for name,x in [('left deep side casting wall',-1.12),('right deep side casting wall',1.12)]:
    cube(name,(x,.20,-.02),(.22,.72,2.72),M_CASE,.04).parent=root
for name,z,w in [('rear upper cylinder head bridge',2.12,1.58),('rear lower crankcase bridge',-1.18,1.72),('rear mid cylinder jacket',.58,1.28)]:
    cube(name,(0,.48,z),(w,.30,.24),M_CASE,.035).parent=root
for x in [-.76,.76]:
    cyl(('left' if x<0 else 'right')+' rear vertical oil gallery boss',(x,.30,.58),.075,1.72,M_CASE_EDGE,'Z',40,.008).parent=root

# raised silver cut edges as strips
for name,x in [('left bright stepped cut edge',-.84),('right bright stepped cut edge',.84)]:
    o=cube(name,(x,-.235,.10),(.13,.09,2.75),M_CASE_EDGE,.025); o.parent=root
for name,loc,scale in [
    ('massive top cylinder head cap',(0,-.22,2.33),(1.62,.50,.28)),
    ('left top hex block',(-.55,-.24,2.54),(.44,.42,.23)),
    ('right top hex block',(.55,-.24,2.54),(.44,.42,.23)),
    ('bottom crankcase lip',(0,-.22,-1.48),(1.65,.50,.22)),
    ('upper bridge over combustion chamber',(0,-.235,1.98),(1.18,.22,.18)),
]:
    cube(name,loc,scale,M_CASE,.035).parent=root
for x in [-.55,.55]:
    cyl(('left' if x<0 else 'right')+' top head bolt', (x,-.24,2.72), .10, .18, M_STEEL, 'Z', 48, .008).parent=root
    cyl(('left' if x<0 else 'right')+' rear top head bolt', (x,.34,2.60), .085, .16, M_STEEL, 'Z', 40, .008).parent=root

# Rear/top detail visible from side and top views.
for x in [-.46,.46]:
    for z in [2.05,1.70]:
        torus(f'top-view valve pocket ring x{x:.1f} z{z:.1f}',(x,.52,z),.18,.028,M_CASE_EDGE,(math.radians(90),0,0),96).parent=root
        cyl(f'dark top-view valve recess x{x:.1f} z{z:.1f}',(x,.535,z),.145,.025,M_DARK,'Y',64,.004).parent=root
torus('central top-view spark plug recess',(0,.54,1.88),.12,.022,M_CASE_EDGE,(math.radians(90),0,0),80).parent=root

# side intake/exhaust bosses and curved colored pipes
for side,x,matr,nm in [('left',-1.35,M_BLUE,'intake'),('right',1.35,M_RED,'exhaust')]:
    cyl(f'{side} outer grey port boss',(x,-.22,1.54),.23,.34,M_CASE_EDGE,'X',64,.015).parent=root
    cyl(f'{side} inner dark port shadow',(x,-.405,1.54),.16,.08,M_DARK,'X',48,.006).parent=root
    cyl(f'{side} rear port barrel depth',(x,.24,1.54),.19,.34,M_CASE,'X',64,.012).parent=root
    cube(f'{side} port mounting saddle',(x*.94,.16,1.35),(.24,.46,.30),M_CASE,.025).parent=root
intake=tube('reference blue curved intake runner',[(-1.85,-.25,1.32),(-1.48,-.25,1.32),(-1.22,-.25,1.22),(-1.03,-.25,1.06),(-.70,-.24,1.18)],.105,M_BLUE); intake.parent=root
exhaust=tube('reference red curved exhaust runner',[(.70,-.24,1.18),(1.03,-.25,1.06),(1.22,-.25,1.22),(1.48,-.25,1.32),(1.85,-.25,1.32)],.105,M_RED); exhaust.parent=root
intake_rear=tube('rear depth blue intake branch',[(-1.72,.18,1.48),(-1.25,.26,1.47),(-.92,.22,1.34),(-.64,.08,1.22)],.075,M_BLUE); intake_rear.parent=root
exhaust_rear=tube('rear depth red exhaust branch',[(.64,.08,1.22),(.92,.22,1.34),(1.25,.26,1.47),(1.72,.18,1.48)],.075,M_RED); exhaust_rear.parent=root
for x,matr,nm in [(-1.84,M_BLUE,'intake'),(1.84,M_RED,'exhaust')]:
    cyl(f'{nm} colored pipe mouth',(x,-.25,1.32),.145,.20,matr,'X',64,.01).parent=root

# cylinder liner and blue side glass accents
cyl('transparent cylindrical cylinder wall',(0,-.24,.55),.50,1.35,M_CYL,'Z',96,.004).parent=root
for x in [-.54,.54]:
    cube(('left' if x<0 else 'right')+' vertical blue cylinder window',(x,-.31,.50),(.045,.035,1.35),M_BLUE,.01).parent=root

# piston with rings and wrist pin hole
piston=cyl('large realistic silver piston body',(0,-.31,.45),.45,.36,M_STEEL,'Z',128,.012); piston.scale.x=1.02; piston.parent=root
for z in [.56,.48,.40]:
    torus(f'piston dark ring at {z:.2f}',(0,-.31,z),.445,.015,M_DARK,(0,0,0),128).parent=root
cyl('black wrist pin hole through piston',(0,-.49,.34),.115,.04,M_BLACK,'Y',64,.004).parent=root
cyl('silver wrist pin inner rim',(0,-.485,.34),.145,.025,M_STEEL,'Y',64,.004).parent=root

# combustion zone: smaller bright core and sparks
bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=.24, location=(0,-.58,1.12))
fl=bpy.context.object; fl.name='concentrated combustion glow core'; fl.scale=(1.22,.42,.82); fl.data.materials.append(M_FLAME); fl.parent=root
for i in range(70):
    a=i*math.tau/70; rr=.05+.37*((i*37)%100)/100; z=1.05+math.sin(a*1.7)*rr*.55; x=math.cos(a)*rr
    bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=4, radius=.008+.012*((i*11)%100)/100, location=(x,-.61,z))
    sp=bpy.context.object; sp.name=f'fine orange combustion spark {i:02d}'; sp.data.materials.append(M_FLAME); sp.parent=root

# valves, springs, spark plug: denser top mechanics
for side,x,lean in [('left',-.43,-.16),('right',.43,.16)]:
    spring(f'{side} angled valve spring',x,-.31,2.18,lean).parent=root
    stem=cyl(f'{side} dark valve stem',(x+lean*.40,-.31,1.78),.032,.88,M_STEEL,'Z',32,.004); stem.rotation_euler[1]=lean; stem.parent=root
    head=cyl(f'{side} flared valve head',(x+lean*.78,-.31,1.34),.145,.06,M_STEEL,'Z',64,.004); head.rotation_euler[1]=lean; head.parent=root
    cube(f'{side} black rocker pocket',(x*1.25,-.34,1.86),(.30,.11,.18),M_BLACK,.025).parent=root
# spark plug stacked details
for name,z,r,d,ma in [('spark plug lower metal electrode',1.51,.045,.24,M_STEEL),('spark plug ceramic center',1.80,.075,.34,M_CERAMIC),('spark plug ribbed upper metal',2.05,.09,.28,M_STEEL),('spark plug top nut',2.25,.07,.18,M_STEEL)]:
    cyl(name,(0,-.34,z),r,d,ma,'Z',48,.006).parent=root
for z in [1.92,2.00,2.08]:
    torus(f'spark plug narrow rib {z}',(0,-.34,z),.075,.006,M_DARK,(0,0,0),64).parent=root

# connecting rod and crankshaft assembly
rod_angle=math.radians(-8)
rod=cube('tapered connecting rod broad face',(0,-.34,-.38),(.18,.13,1.05),M_STEEL,.025); rod.rotation_euler[1]=rod_angle; rod.parent=root
cube('dark inset on connecting rod',(0,-.43,-.38),(.07,.035,.82),M_DARK,.012).parent=root
torus('small end bearing at piston pin',(0,-.43,.10),.16,.035,M_STEEL,(math.radians(90),0,0),96).parent=root
torus('large end bearing and cap',(0,-.43,-.86),.25,.055,M_STEEL,(math.radians(90),0,0),128).parent=root
cyl('large end bolt cap',(0,-.50,-.86),.13,.05,M_DARK,'Y',48,.004).parent=root
# crankshaft, counterweights, bearings
cyl('horizontal main crankshaft bright shaft',(0,-.42,-.98),.105,1.95,M_STEEL,'X',96,.006).parent=root
cyl('rear horizontal crankshaft shadow shaft',(0,.22,-.98),.085,1.55,M_DARK,'X',72,.006).parent=root
for x in [-.43,.43]:
    cw=cyl(('left' if x<0 else 'right')+' crank counterweight disk',(x,-.43,-.84),.30,.18,M_STEEL,'X',96,.006); cw.scale.z=.78; cw.parent=root
    rear_cw=cyl(('left' if x<0 else 'right')+' rear crank counterweight depth disk',(x,.18,-.86),.25,.12,M_DARK,'X',72,.006); rear_cw.scale.z=.72; rear_cw.parent=root
    cube(('left' if x<0 else 'right')+' crank web block',(x*.62,-.43,-.72),(.16,.16,.48),M_DARK,.025).parent=root
for x in [-.85,.85]:
    cyl(('left' if x<0 else 'right')+' main crank bearing',(x,-.43,-.98),.22,.18,M_STEEL,'X',96,.006).parent=root
    cyl(('left' if x<0 else 'right')+' rear main bearing cap',(x,.12,-.98),.18,.16,M_DARK,'X',72,.006).parent=root

# thick toothed flywheel on left front
fly_x=-1.23
cyl('left flywheel inner dark side plate',(fly_x,-.42,-.88),.46,.18,M_DARK,'X',128,.006).parent=root
torus('left flywheel thick toothed rim base',(fly_x,-.42,-.88),.49,.075,M_STEEL,(0,math.radians(90),0),160).parent=root
cyl('left flywheel hub',(fly_x,-.54,-.88),.19,.12,M_STEEL,'X',96,.006).parent=root
cyl('left flywheel rear mass disk',(fly_x,.18,-.88),.42,.16,M_DARK,'X',128,.006).parent=root
torus('left flywheel rear rim depth',(fly_x,.18,-.88),.46,.055,M_STEEL,(0,math.radians(90),0),140).parent=root
for i in range(42):
    a=i*math.tau/42
    tooth=cube(f'flywheel rectangular gear tooth {i:02d}',(fly_x, -.42+math.cos(a)*.58, -0.88+math.sin(a)*.58),(.14,.055,.10),M_STEEL,.004)
    tooth.rotation_euler[0]=a; tooth.parent=root

# Side-view timing gear train and cover, inspired by the engineering drawing.
cover_pts=[(.64,-1.28),(.98,-1.20),(1.14,-.94),(1.12,-.58),(.94,-.38),(.62,-.42),(.48,-.64),(.46,-1.02)]
gear_cover=poly_extrude('right side timing gear cover depth plate', cover_pts, .16, 0, M_CASE_EDGE, .035)
gear_cover.location.y=.58
gear_cover.parent=root
for name,x,z,r in [('large side timing gear',.60,-.88,.34),('upper side idler gear',.98,-.52,.17),('lower side idler gear',.98,-1.06,.16)]:
    cyl(name,(x,.68,z),r,.08,M_STEEL,'Y',96,.006).parent=root
    torus(name+' dark inner ring',(x,.725,z),r*.62,.018,M_DARK,(math.radians(90),0,0),96).parent=root
    cyl(name+' hub',(x,.77,z),r*.20,.10,M_DARK,'Y',64,.004).parent=root
for i in range(34):
    a=i*math.tau/34
    cube(f'large side timing gear tooth {i:02d}',(.60+math.cos(a)*.40,.72,-.88+math.sin(a)*.40),(.055,.06,.035),M_STEEL,.003).parent=root

# small right external bearing detail
cyl('right outer crank end cap',(1.04,-.43,-.98),.19,.16,M_STEEL,'X',64,.006).parent=root
cube('right small vertical fastener',(1.08,-.45,-.76),(.08,.08,.32),M_STEEL,.012).parent=root

# front labels anchors as tiny guide rods matching reference callouts, not text
for name,z in [('combustion callout line',1.05),('piston callout line',.47),('rod callout line',-.35),('crank callout line',-.96)]:
    cyl(name,(.72,-.56,z),.006,.80,M_CASE_EDGE,'X',12,.001).parent=root

# Lighting and camera
bpy.ops.object.light_add(type='AREA', location=(-1.8,-4.4,3.6)); l=bpy.context.object; l.name='large left softbox reflection'; l.data.energy=560; l.data.size=4.8
bpy.ops.object.light_add(type='AREA', location=(2.4,-3.5,2.1)); r=bpy.context.object; r.name='small right rim softbox'; r.data.energy=170; r.data.size=2.4
bpy.ops.object.light_add(type='POINT', location=(-2.1,-3.0,1.25)); p=bpy.context.object; p.name='subtle blue pipe glint'; p.data.energy=45
bpy.ops.object.light_add(type='POINT', location=(1.9,-3.1,1.18)); q=bpy.context.object; q.name='subtle red pipe glint'; q.data.energy=35
bpy.ops.object.camera_add(location=(0,-7.4,.45), rotation=(math.radians(86),0,0)); cam=bpy.context.object; cam.name='Reference_Front_Camera'; cam.data.lens=50; bpy.context.scene.camera=cam
bpy.context.scene.render.resolution_x=900; bpy.context.scene.render.resolution_y=1200
bpy.context.scene.world.color=(0.965,0.982,1.0)

for obj in bpy.context.scene.objects:
    if obj.type == 'MESH':
        obj['static_reference_part']=True

bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
bpy.ops.export_scene.gltf(filepath=OUT_GLB, export_format='GLB', export_apply=False, export_yup=True, export_animations=False)
print('EXPORTED_REFERENCE_STATIC', OUT_BLEND, OUT_GLB, 'objects', len(bpy.context.scene.objects))
