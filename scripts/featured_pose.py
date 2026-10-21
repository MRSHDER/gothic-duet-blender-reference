# SPDX-License-Identifier: MIT
"""Apply the manually developed hand-on-column pose and add the wall cross."""
import math
import bpy
from mathutils import Matrix, Vector

sc=bpy.context.scene
root=bpy.data.objects['B_ROOT']
root.location=(1.38,2.05,0)
root.rotation_euler.z=.7
rig=bpy.data.objects['B_HumanRig']
head=rig.pose.bones['head']
head.rotation_mode='XYZ'
head.rotation_euler=(.02,.04,.25)
bpy.context.view_layer.update()

inv=rig.matrix_world.inverted()
upper=rig.pose.bones['upperarm_l']
lower=rig.pose.bones['lowerarm_l']
shoulder=upper.head.copy()
target=inv @ Vector((1.865,1.80,1.61))
hint=inv @ Vector((1.60,2.07,1.34))
l1,l2=upper.bone.length,lower.bone.length
delta=target-shoulder
distance=min(delta.length,l1+l2-.008)
direction=delta.normalized()
a=(l1*l1-l2*l2+distance*distance)/(2*distance)
height=math.sqrt(max(.00001,l1*l1-a*a))
normal=hint-shoulder
normal-=direction*normal.dot(direction)
elbow=shoulder+direction*a+normal.normalized()*height
wrist=shoulder+direction*distance
for pb,start,end in [(upper,shoulder,elbow),(lower,elbow,wrist)]:
    rest=pb.bone.matrix_local
    restdir=(pb.bone.tail_local-pb.bone.head_local).normalized()
    rotation=restdir.rotation_difference((end-start).normalized()) @ rest.to_quaternion()
    pb.matrix=Matrix.LocRotScale(start,rotation,Vector((1,1,1)))
    bpy.context.view_layer.update()

hand=rig.pose.bones['hand_l']
forward=(rig.data.bones['middle_01_l'].head_local-hand.bone.head_local).normalized()
across=rig.data.bones['index_01_l'].head_local-rig.data.bones['pinky_01_l'].head_local
across=(across-forward*across.dot(forward)).normalized()
normal=across.cross(forward).normalized()
restbasis=Matrix((across,forward,normal)).transposed()
worldinv=rig.matrix_world.to_quaternion().inverted()
wantforward=worldinv @ Vector((0,0,1))
wantnormal=worldinv @ Vector((1,0,0))
wantacross=wantforward.cross(wantnormal).normalized()
wantbasis=Matrix((wantacross,wantforward,wantnormal)).transposed()
rotation=(wantbasis @ restbasis.transposed()) @ hand.bone.matrix_local.to_3x3()
hand.matrix=Matrix.LocRotScale(wrist,rotation.to_quaternion(),Vector((1,1,1)))
for finger in ('index','middle','ring','pinky'):
    for segment in ('01','02','03'):
        pb=rig.pose.bones[finger+'_'+segment+'_l']
        pb.rotation_mode='XYZ'
        pb.rotation_euler=(0,0,0)

if not bpy.data.objects.get('Wall_Cross'):
    col=bpy.data.collections.new('Church_Wall_Cross')
    sc.collection.children.link(col)
    mat=bpy.data.materials.new('Wall Cross - aged warm stone')
    mat.use_nodes=True
    node=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    node.inputs['Base Color'].default_value=(.32,.21,.095,1)
    node.inputs['Metallic'].default_value=.3
    node.inputs['Roughness'].default_value=.55
    node.inputs['Emission Color'].default_value=(.24,.13,.045,1)
    node.inputs['Emission Strength'].default_value=.12
    mat.diffuse_color=(.46,.34,.18,1)
    cross=bpy.data.objects.new('Wall_Cross',None)
    col.objects.link(cross)
    cross.location=(0,10.49,5.35)
    for name,loc,size in [('Cross_vertical',(0,0,0),(.14,.14,2.05)),('Cross_horizontal',(0,-.005,.36),(1.28,.15,.14))]:
        bpy.ops.mesh.primitive_cube_add(size=1)
        ob=bpy.context.object
        ob.name=name
        for old in list(ob.users_collection):old.objects.unlink(ob)
        col.objects.link(ob)
        ob.parent=cross
        ob.location=loc
        ob.scale=size
        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        ob.data.materials.append(mat)
        bevel=ob.modifiers.new('Worn softened edges','BEVEL')
        bevel.width=.018
        bevel.segments=3
        ob.modifiers.new('Face normals','WEIGHTED_NORMAL')
bpy.context.view_layer.update()
print('Featured pose and wall cross applied. No render started by this script.')
