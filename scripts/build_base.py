# SPDX-License-Identifier: MIT
"""Create an isolated editable Gothic Duet scene using only native geometry.
Run: blender --background --python build_gothic_duet.py
Uses a NEW scene, leaving existing scenes and objects intact.
"""
import bpy, math, os, json, sys
from mathutils import Vector
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'build' / 'base'
OUT.mkdir(parents=True, exist_ok=True)
sc = bpy.data.scenes.new('Gothic_Duet')
bpy.context.window.scene = sc
def collection(name):
    c = bpy.data.collections.new(name); sc.collection.children.link(c); return c
architecture = collection('Church_Architecture')
details = collection('Church_Glass_and_Details')
actors = {k:collection('Actor_'+k) for k in ('A','B')}
stage = collection('Camera_and_Lights')
active_col = architecture

def move(ob, name, mat=None, parent=None):
    ob.name = name
    for c in list(ob.users_collection): c.objects.unlink(ob)
    active_col.objects.link(ob)
    if mat: ob.data.materials.append(mat)
    if parent: ob.parent = parent
    return ob

def material(name,color,metal=0,rough=.6,emission=0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value=(*color,1)
    p.inputs['Roughness'].default_value=rough
    p.inputs['Metallic'].default_value=metal
    if emission:
        p.inputs['Emission Color'].default_value=(*color,1)
        p.inputs['Emission Strength'].default_value=emission
    return m

stone=material('Limestone - cool charcoal',(.075,.09,.12),0,.87)
trim=material('Carved stone edges',(.17,.19,.23),0,.78)
floor=material('Slate tiles',(.055,.065,.08),.15,.3)
gold=material('Aged brass',(.43,.25,.085),.72,.28)
dark=material('Lead window tracery',(.025,.033,.045),.6,.36)
ivory=material('A - ivory porcelain',(.71,.63,.49),.15,.31)
blue=material('B - blue porcelain',(.20,.38,.43),.20,.32)
joint=material('Exposed dark wood joints',(.075,.048,.027),.1,.42)
glass=[material('Glass '+str(i),c,.15,.25,.4) for i,c in enumerate([(.025,.08,.35),(.27,.015,.03),(.02,.2,.22),(.55,.18,.025),(.12,.025,.25)])]

def cube(name,loc,scale,mat,parent=None,bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o=move(bpy.context.object,name,mat,parent); o.location=loc; o.scale=scale
    if bevel:
        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        mod=o.modifiers.new('Soft carved edge','BEVEL'); mod.width=bevel; mod.segments=2
        o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
    return o

def ellipsoid(name,loc,scale,mat,parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,radius=1)
    o=move(bpy.context.object,name,mat,parent);o.location=loc;o.scale=scale
    for p in o.data.polygons:p.use_smooth=True
    return o

def rod(name,a,b,r,mat,parent=None):
    a,b=Vector(a),Vector(b)
    bpy.ops.mesh.primitive_cylinder_add(vertices=16,radius=r,depth=(b-a).length)
    o=move(bpy.context.object,name,mat,parent);o.location=(a+b)/2;o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler()
    for p in o.data.polygons:p.use_smooth=True
    return o

def curve(name,pts,r,mat):
    cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=3
    s=cu.splines.new('POLY');s.points.add(len(pts)-1)
    for p,v in zip(s.points,pts):p.co=(*v,1)
    o=bpy.data.objects.new(name,cu);active_col.objects.link(o);o.data.materials.append(mat);return o

# Pointed arch: two circular segments, genuinely sharp at the apex.
def archpts(cx,y,spring,half):
    pts=[]
    for side in (-1,1):
        angles=[math.pi-j*math.pi/3/24 for j in range(25)] if side==-1 else [math.pi/3-j*math.pi/3/24 for j in range(25)]
        center=cx+half if side==-1 else cx-half
        pts.extend((center+2*half*math.cos(a),y,spring+2*half*math.sin(a)) for a in angles)
    return pts

# floor tiles and side walls; aisle stays completely unobstructed.
cube('Foundation',(0,3,-.13),(10,19,.22),stone)
for x in range(-5,5):
    for y in range(-5,13):cube('Slate flagstone',(x+.5,y+.5,0),( .985,.985,.035),floor)
for side in (-1,1):
    cube('Nave side wall',(side*4.7,3,4),( .45,19,8),stone)
    for y in (1.8,5.4,9):
        for dx in (-.18,0,.18):
            x=side*2.2+dx
            rod('Clustered stone shaft',(x,y,.15),(x,y,3.2),.13,trim)
        cube('Column plinth',(side*2.2,y,.15),(.8,.8,.3),stone,bevel=.04)
        cube('Capital',(side*2.2,y,3.2),(.78,.7,.25),trim,bevel=.04)
for y in (1.8,5.4,9):
    curve('Nave pointed rib',archpts(0,y,3.22,2.2),.16,trim)
    curve('Inner arch fillet',archpts(0,y-.06,3.22,2.04),.045,gold)
cube('Apse backdrop',(0,10.9,4.1),(9,.45,8.2),stone)
active_col=details
# Three luminous lancet windows, leaded mosaic panels and stone borders.
for wi,cx in enumerate((-2.35,0,2.35)):
    y=10.60; half=.84; bottom=.7; spring=2.7
    curve('Lancet stone arch',archpts(cx,y,spring,half),.105,trim)
    for side in (-1,1):rod('Window stone jamb',(cx+side*half,y,bottom),(cx+side*half,y,spring),.105,trim)
    rod('Window sill',(cx-half,y,bottom),(cx+half,y,bottom),.09,trim)
    # Mosaic grid follows circular pointed arch boundary.
    step=.205
    for ix in range(8):
        x=cx-half+(ix+.5)*step
        rel=abs(x-cx)
        top=spring+math.sqrt(max(0,(2*half)**2-(half+rel)**2))
        for iz in range(int((top-bottom)/step)):
            z=bottom+(iz+.5)*step
            cube('Stained glass tessera',(x,y+.025,z),(step-.018,.035,step-.018),glass[(ix+iz*2+wi)%len(glass)])
    for side in (-1,1):
        rod('Tracery mullion',(cx+side*.28,y-.07,bottom),(cx+side*.28,y-.07,3.3),.032,dark)
    for z in (1.1,1.7,2.3,2.7):rod('Lead crossbar',(cx-half,y-.075,z),(cx+half,y-.075,z),.026,dark)
    # brass circular motifs
    for z in (1.4,2.0,2.6):
        curve('Quatrefoil ring',[(cx+.24*math.cos(a*math.tau/48),y-.09,z+.24*math.sin(a*math.tau/48)) for a in range(49)],.025,gold)
cube('Apse steps',(0,8.9,.12),(4.5,2,.24),trim,bevel=.025)
cube('Altar',(0,9.7,.75),(2.1,.7,1.15),stone,bevel=.035)
# Low pews stay behind the subjects and outside the camera foreground.
for side in (-1,1):
    for y in (3.4,5.6,7.8):
        cube('Pew seat',(side*2.1,y,.51),(1.4,.43,.11),joint,bevel=.025)
        cube('Pew back',(side*2.1,y+.21,.85),(1.4,.09,.65),joint,bevel=.025)

def empty(name,loc,parent=None):
    ob=bpy.data.objects.new(name,None);active_col.objects.link(ob);ob.location=loc
    ob.empty_display_type='SPHERE';ob.empty_display_size=.045
    if parent:ob.parent=parent
    return ob

def limb(name,start,end,r,mat,root):
    # Unit length cylinder with origin at the start, continuously follows controls.
    o=rod(name,(0,0,0),(0,0,1),r,mat,root)
    # Stretch To points the local Y axis toward its target.
    for v in o.data.vertices:
        x,y,z=v.co
        v.co=(x,z+.5,-y)
    o.location=(0,0,0);o.rotation_euler=(0,0,0)
    c=o.constraints.new('COPY_LOCATION');c.target=start
    c=o.constraints.new('STRETCH_TO');c.target=end;c.rest_length=1;c.volume='NO_VOLUME'
    return o

for key,mat in (('A',ivory),('B',blue)):
    active_col=actors[key]
    root=empty(key+'_ROOT',(0,0,0));root.empty_display_type='CIRCLE';root.empty_display_size=.35
    root['asset_source']='Native Blender geometric upper-body mannequin; no external model'
    # Upper body only: cut ends at waist, no legs to enter the reference frame.
    ellipsoid(key+'_Waist',(0,0,1.065),(.215,.145,.10),joint,root)
    ellipsoid(key+'_Abdomen',(0,0,1.25),(.225,.155,.22),mat,root)
    ellipsoid(key+'_Ribcage',(0,0,1.53),(.285,.17,.265),mat,root)
    rod(key+'_Neck',(0,0,1.72),(0,0,1.87),.075,joint,root)
    head=empty(key+'_HeadPivot',(0,0,1.86),root)
    ellipsoid(key+'_Head',(0,0,.125),(.143,.136,.205),mat,head)
    ellipsoid(key+'_FacePlane',(0,-.111,.09),(.102,.039,.115),mat,head)
    ellipsoid(key+'_Nose',(0,-.147,.12),(.025,.038,.032),mat,head)
    # Minimal face landmarks aid direction without implying a finished character.
    for side in (-1,1):
        ellipsoid(key+'_Ear',(side*.142,0,.12),(.023,.028,.047),joint,head)
        ellipsoid(key+'_Eye',(side*.052,-.145,.155),(.016,.009,.009),joint,head)
    for side,label in ((-1,'L'),(1,'R')):
        sh=empty(key+'_Shoulder'+label,(side*.28,0,1.68),root)
        el=empty(key+'_Elbow'+label,(side*.39,-.02,1.40),root)
        wr=empty(key+'_Wrist'+label,(side*.34,-.12,1.08),root)
        for suffix,ctrl,rad in [('Shoulder',sh,.087),('Elbow',el,.064),('Wrist',wr,.043)]:
            ellipsoid(key+'_'+suffix+'Joint'+label,(0,0,0),(rad,rad,rad),joint,ctrl)
        limb(key+'_UpperArm'+label,sh,el,.072,mat,root)
        limb(key+'_Forearm'+label,el,wr,.054,mat,root)
        palm=ellipsoid(key+'_Hand'+label,(0,-.035,-.018),(.048,.075,.028),mat,wr)
        for f in range(4):
            ellipsoid(key+'_Finger'+label+str(f),((f-1.5)*.021,-.095,-.015),(.009,.038,.011),mat,wr)
        ellipsoid(key+'_Thumb'+label,(side*.047,-.04,-.02),(.022,.035,.016),mat,wr)

active_col=stage
bpy.ops.object.camera_add();cam=move(bpy.context.object,'Duet_Camera');sc.camera=cam
cam.data.lens=60;cam.data.clip_start=.05;cam.data.clip_end=100
def area(name,loc,power,color,size,target):
    d=bpy.data.lights.new(name,'AREA');d.energy=power;d.color=color;d.shape='DISK';d.size=size
    o=bpy.data.objects.new(name,d);stage.objects.link(o);o.location=loc
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();return o
area('Rim_Warm',(-2.8,1.4,3.5),270,(1,.54,.23),1.2,(0,0,1.5))
area('Fill_Cool',(0,-3,3),25,(.33,.52,1),3.0,(0,0,1.5))
area('Window_Blue',(2,7,5),300,(.22,.36,1),3,(0,3,2))
area('Architecture_Wash',(-1,2,6),160,(.40,.54,1),5,(0,8,4))
world=bpy.data.worlds.new('Midnight ambient');sc.world=world;world.use_nodes=True
bg=next(n for n in world.node_tree.nodes if n.type=='BACKGROUND');bg.inputs[0].default_value=(.035,.05,.10,1);bg.inputs[1].default_value=.06
sc.render.engine='CYCLES';sc.cycles.samples=48;sc.cycles.use_denoising=True
sc.render.resolution_x=1800;sc.render.resolution_y=1200;sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG'
sc.view_settings.view_transform='AgX'
sc.view_settings.exposure=-.55
sc['asset_license_note']='All models are original native Blender geometry. No external CC0 assets used.'
sc['guide']='Text Editor: inspiration_controls.py > Run Script. 3D View > N > Duet. Select ROOT / Elbow / Wrist / HeadPivot to edit.'
# Embedded script is registered for trusted Blender file loads; manual execution also works.
controls=ROOT/'scripts'/'base_controls.py'
txt=bpy.data.texts.load(str(controls));txt.use_module=True
exec(compile(controls.read_text(encoding='utf-8'),str(controls),'exec'),globals())
readme=bpy.data.texts.new('START_HERE_使用说明')
readme.write('双人半身教堂参考场景\n\n人物：Blender 原生几何木偶，非真人模型。\n打开后如未出现面板：文本编辑器选择 inspiration_controls.py，点运行脚本。\n3D 视图按 N，选择 Duet 标签，点击随机双人构图。\n数字小键盘 0：相机视角；F12：渲染。\nActor_A / Actor_B 内：ROOT 移动及旋转整体；Elbow / Wrist 移动手臂关节；HeadPivot 旋转头。\n灯光与教堂在独立集合。随机操作支持 Ctrl+Z。\n手动大幅移动后，再随机会重设姿势；随机取景保障仅适用于此功能生成的状态。\n如需保留手动姿势，先另存文件。\n')
randomize(20)
for screen in bpy.data.screens:
    for area_ui in screen.areas:
        if area_ui.type=='VIEW_3D':
            area_ui.spaces.active.region_3d.view_perspective='CAMERA'
            area_ui.spaces.active.overlay.show_overlays=False
            area_ui.spaces.active.shading.type='MATERIAL'
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Gothic_Duet.blend'))
if '--render' in sys.argv:
    for seed in (20,21,23):
        randomize(seed)
        sc.render.filepath=str(OUT/('preview_%s.png'%seed))
        bpy.ops.render.render(write_still=True)
    randomize(20)
    sc.render.filepath=str(OUT/'preview_20.png')
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Gothic_Duet.blend'))
print('GOTHIC_DUET_BUILD_COMPLETE')
