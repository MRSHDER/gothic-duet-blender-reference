# SPDX-License-Identifier: MIT
"""Replace native puppets with the bundled CC0 MakeHuman/MPFB anatomical rig.
Run with Blender after opening ../Gothic_Duet.blend. Assets and controls beside this script.
"""
import bpy, bmesh, json, math, sys
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'build'/'humans'
OUT.mkdir(parents=True,exist_ok=True)
sc=bpy.context.scene
sc.render.resolution_x=1920;sc.render.resolution_y=1080
for key in ('A','B'):
    col=bpy.data.collections['Actor_'+key]
    for ob in list(col.objects): bpy.data.objects.remove(ob,do_unlink=True)
    before=set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(ROOT/'assets/human-base-rigged.glb'))
    # The importer also makes hidden bone-display helper meshes. Keep them hidden.
    imported=list(bpy.context.selected_objects)
    root=bpy.data.objects.new(key+'_ROOT',None);col.objects.link(root)
    root.empty_display_type='CIRCLE';root.empty_display_size=.3;root.scale=(1.2,)*3
    rig=next(o for o in imported if o.type=='ARMATURE');rig.name=key+'_HumanRig';rig.parent=root
    rig.show_in_front=True
    rig['license']='CC0-1.0';rig['source']='MakeHuman/MPFB; repackaged by Innerscene'
    for ob in imported:
        for c in list(ob.users_collection):c.objects.unlink(ob)
        col.objects.link(ob)
        if ob.type=='MESH':
            ob.name=key+'_AnatomicalBody'
            bm=bmesh.new();bm.from_mesh(ob.data)
            bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00002)
            bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
            bm.to_mesh(ob.data);bm.free();ob.data.update()
            ob['upper_body_indices']=[v.index for v in ob.data.vertices if v.co.z>=.96 or (abs(v.co.x)>.3 and v.co.z>.84)]
            for p in ob.data.polygons:p.use_smooth=True
            # Neutral sculpting clay makes the anatomical planes readable in the dark light.
            mat=bpy.data.materials.new(key+'_Neutral_Clay');mat.use_nodes=True
            node=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
            color=(.48,.43,.37,1) if key=='A' else (.26,.34,.39,1)
            node.inputs['Base Color'].default_value=color
            node.inputs['Roughness'].default_value=.58
            mat.diffuse_color=color
            ob.data.materials.clear();ob.data.materials.append(mat)
            for p in ob.data.polygons:p.material_index=0
            # The source already has 53k welded vertices; avoid subdividing glTF triangle seams.
lantern=bpy.data.collections.new('Lantern_Runtime');sc.collection.children.link(lantern)
anchor=bpy.data.objects.new('Lantern_Follows_A_Hand',None);lantern.objects.link(anchor)
c=anchor.constraints.new('COPY_LOCATION');c.target=bpy.data.objects['A_HumanRig'];c.subtarget='hand_l';c.head_tail=1
def lampmat(name,color,emission=0,metal=0):
    mat=bpy.data.materials.new(name);mat.use_nodes=True
    node=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    node.inputs['Base Color'].default_value=(*color,1);node.inputs['Metallic'].default_value=metal;node.inputs['Roughness'].default_value=.32
    if emission:
        node.inputs['Emission Color'].default_value=(*color,1);node.inputs['Emission Strength'].default_value=emission
    return mat
brass=lampmat('Lantern worn brass',(.18,.11,.035),metal=.8)
glow=lampmat('Lantern amber glass',(1,.35,.045),emission=3)
def lampbox(name,loc,size,mat):
    bpy.ops.mesh.primitive_cube_add(size=1);ob=bpy.context.object;ob.name=name
    for col in list(ob.users_collection):col.objects.unlink(ob)
    lantern.objects.link(ob);ob.parent=anchor;ob.location=loc;ob.scale=size;ob.data.materials.append(mat)
    return ob
lampbox('Lantern_glowing_core',(0,0,-.235),(.095,.095,.14),glow)
for z in (-.15,-.32):lampbox('Lantern_cap',(0,0,z),(.14,.14,.025),brass)
for x in (-.063,.063):
    for y in (-.063,.063):lampbox('Lantern_cage',(x,y,-.235),(.012,.012,.17),brass)
for x in (-.055,.055):lampbox('Lantern_handle_side',(x,0,-.07),(.009,.009,.15),brass)
lampbox('Lantern_grip',(0,0,.003),(.12,.013,.013),brass)
light=bpy.data.lights.new('Lantern warm pool','POINT');light.energy=14;light.color=(1,.32,.07);light.shadow_soft_size=.08
ob=bpy.data.objects.new('Lantern warm pool',light);lantern.objects.link(ob);ob.parent=anchor;ob.location=(0,-.05,-.23)
base_text=bpy.data.texts.get('base_controls.py')
if base_text:bpy.data.texts.remove(base_text)
old=bpy.data.texts.get('inspiration_controls.py')
if old:bpy.data.texts.remove(old)
txt=bpy.data.texts.load(str(ROOT/'inspiration_controls.py'));txt.use_module=True
exec(compile(txt.as_string(),'inspiration_controls.py','exec'),globals())
sc['asset_license_note']='CC0 MakeHuman/MPFB anatomical human mesh and 53-bone rig, repackaged by Innerscene. See THIRD_PARTY.md.'
sc['guide']='Run embedded inspiration_controls.py; N > Duet. ROOT: placement; HumanRig > Pose Mode: bones.'
readme=bpy.data.texts.get('START_HERE_使用说明')
readme.clear();readme.write('真人比例人体 V2：CC0 MakeHuman/MPFB 人体，每人 53 骨骼。\n运行 inspiration_controls.py，N → Duet 随机构图。\n选择 A_ROOT / B_ROOT 移动或旋转整体。\n选择 A_HumanRig / B_HumanRig，切换姿态模式，旋转骨骼调整手臂、头和手指。\n保留全身网格，相机按腰部以上取景。\n模型为中性人体参考，未制作服装与头发。\n来源及许可见交付目录 SOURCES.md。\n')
randomize(20)
# Verify random framing and architecture preservation before rendering.
architecture={o.name:tuple(v for row in o.matrix_world for v in row) for name in ('Church_Architecture','Church_Glass_and_Details') for o in bpy.data.collections[name].objects}
tests=[]
for seed in range(100):
    bounds=randomize(seed)
    assert .055<=bounds[0][0]<=bounds[0][1]<=.945
    assert .055<=bounds[1][0]<=bounds[1][1]<=.945
    for name,matrix in architecture.items():assert tuple(v for row in bpy.data.objects[name].matrix_world for v in row)==matrix
    assert all(len(bpy.data.objects[k+'_HumanRig'].pose.bones)==53 for k in ('A','B'))
    tests.append({'seed':seed,'bounds':bounds})
(OUT/'validation.json').write_text(json.dumps({'passed':True,'random_seeds':100,'rig_bones_each':53,'architecture_unchanged':True,'samples':tests},indent=2),encoding='utf-8')
randomize(20)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Gothic_Duet_Human_V2.blend'))
if '--render' in sys.argv:
    for seed in (20,21,23):
        randomize(seed)
        sc.render.filepath=str(OUT/('human_preview_%s.png'%seed))
        bpy.ops.render.render(write_still=True)
randomize(20)
sc.render.filepath=str(OUT/'human_preview_20.png')
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Gothic_Duet_Human_V2.blend'))
print('HUMAN_V2_COMPLETE_100_SEEDS_VERIFIED')
