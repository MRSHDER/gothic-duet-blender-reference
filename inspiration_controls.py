"""Gothic Duet controls. Run this text once after opening the blend.
Blender 4.4+. Only changes Actor collections, camera and lights.
"""
import bpy, math, random
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view

def body_points(scene):
    deps = bpy.context.evaluated_depsgraph_get()
    points = []
    for col in ('Actor_A', 'Actor_B'):
        for ob in bpy.data.collections[col].all_objects:
            if ob.type == 'MESH':
                ev = ob.evaluated_get(deps)
                # Full bodies are retained; frame only waist-up and every hand vertex.
                ids = [int(i) for i in ob['upper_body_indices']]
                mesh = ev.to_mesh()
                vertices=[ev.matrix_world @ mesh.vertices[i].co for i in ids]
                lo=[min(p[j] for p in vertices) for j in range(3)]
                hi=[max(p[j] for p in vertices) for j in range(3)]
                points.extend(Vector((x,y,z)) for x in (lo[0],hi[0]) for y in (lo[1],hi[1]) for z in (lo[2],hi[2]))
                ev.to_mesh_clear()
    if bpy.data.collections.get('Lantern_Runtime'):
        for ob in bpy.data.collections['Lantern_Runtime'].objects:
            if ob.type=='MESH':
                ev=ob.evaluated_get(deps)
                points.extend(ev.matrix_world@Vector(v) for v in ev.bound_box)
    return points

def fit_camera(scene, angle=0, elevation=0):
    cam = scene.camera
    bpy.context.view_layer.update()
    pts = body_points(scene)
    lo = Vector(tuple(min(p[i] for p in pts) for i in range(3)))
    hi = Vector(tuple(max(p[i] for p in pts) for i in range(3)))
    target = (lo + hi) / 2
    direction = Vector((math.sin(angle), -math.cos(angle), 0))
    # Camera sits on the waist plane: near and far waists share the same lower
    # screen line, so perspective changes figure size without revealing full legs.
    frame=cam.data.view_frame(scene=scene)
    tan_vertical=max(abs(v.y/v.z) for v in frame)
    pitch=math.atan(.84*tan_vertical)
    distance = .75
    for _ in range(160):
        cam.location = Vector((target.x,target.y,lo.z)) + direction * distance
        forward=Vector((-direction.x,-direction.y,math.tan(pitch)))
        cam.rotation_euler = forward.to_track_quat('-Z', 'Y').to_euler()
        bpy.context.view_layer.update()
        uv = [world_to_camera_view(scene, cam, p) for p in pts]
        if all(p.z > 0 and .055 <= p.x <= .945 and .055 <= p.y <= .945 for p in uv):
            break
        distance *= 1.025
    else:
        raise RuntimeError('Unable to find safe camera framing')
    return [(min(p.x for p in uv), max(p.x for p in uv)),
            (min(p.y for p in uv), max(p.y for p in uv))]

def randomize(seed=None):
    sc = bpy.context.scene
    seed = int(seed if seed is not None else sc.get('inspiration_seed', 17)+1)
    r = random.Random(seed)
    # Both models always remain the same objects. Architecture is never touched.
    mode = seed % 5
    spacing = r.uniform(.65, .82)
    for i, key in enumerate(('A','B')):
        sign = 1 if i == 0 else -1
        root = bpy.data.objects[key+'_ROOT']
        root.location = ((-1 if i == 0 else 1)*spacing/2, (-.36 if i==0 else .40)+r.uniform(-.06,.06), 0)
        root.rotation_euler.z = r.uniform(-.18,.12) if i==0 else r.uniform(-.65,-.30)
        rig = bpy.data.objects[key+'_HumanRig']
        for pb in rig.pose.bones:
            pb.matrix_basis.identity()
        head = rig.pose.bones['head']
        head.rotation_mode = 'XYZ'
        head.rotation_euler = (r.uniform(-.07,.07), sign*r.uniform(-.10,.10), sign*r.uniform(.10,.30))
        head.rotation_euler.x = -.12 if mode in (1,4) else .06
        head.rotation_euler.z = r.uniform(-.25,.05) if i==0 else r.uniform(.25,.65)
        rig.pose.bones['spine_03'].rotation_mode='XYZ'
        rig.pose.bones['spine_03'].rotation_euler.x = .07 if i==0 else -.025
        targets = {}
        def put(part, pos):
            # Existing pose vocabulary mapped to realistic human dimensions.
            targets[part] = Vector((pos[0]*.74, pos[1]*.9, (pos[2]-.96)*.71+.85))
        # Local coordinates: front is negative Y. Elbow and hand controls are editable.
        put('ElbowL', (-.39,-.02,1.40)); put('WristL',(-.34,-.12,1.08))
        put('ElbowR', (.39,-.02,1.40)); put('WristR',(.34,-.12,1.08))
        inside = 'R' if i == 0 else 'L'
        outside = 'L' if i == 0 else 'R'
        if mode == 0: # palms reaching toward each other
            put('Elbow'+inside,(sign*.36,-.22,1.42))
            put('Wrist'+inside,(sign*(spacing/2-.04),-.32,1.52))
        elif mode == 1: # intimate listening / hand to chest
            put('Elbow'+inside,(sign*.39,-.19,1.39))
            put('Wrist'+inside,(-sign*.04,-.31,1.70))
            if i == 1:
                put('Elbow'+outside,(-sign*.41,-.18,1.61))
                put('Wrist'+outside,(-sign*.22,-.28,1.91))
        elif mode == 2: # conversational gesture
            put('Elbow'+inside,(sign*.40,-.14,1.44))
            put('Wrist'+inside,(sign*.42,-.29,1.75))
        elif mode == 3: # back to back, folded hands
            put('Elbow'+inside,(sign*.39,-.15,1.37))
            put('Wrist'+inside,(-sign*.19,-.32,1.52))
        else: # shared focus, open hand
            put('Elbow'+inside,(sign*.34,-.25,1.42))
            put('Wrist'+inside,(sign*.40,-.40,1.52))
            put('Elbow'+outside,(-sign*.41,-.09,1.43))
            put('Wrist'+outside,(-sign*.28,-.24,1.65))
        # Exploration: front figure carries the single lamp; rear figure scans the aisle.
        if i==0:
            put('ElbowL',(-.34,-.14,1.38))
            put('WristL',(-.23,-.29,1.49))
            put('ElbowR',(.35,-.22,1.44))
            put('WristR',(.34,-.48,1.72+(.06 if mode==1 else 0)))
        else:
            put('ElbowR',(.34,-.15,1.37))
            put('WristR',(.20,-.30,1.46))
            put('ElbowL',(-.35,-.12,1.40))
            put('WristL',(-.27,-.26,1.35))
            if mode in (2,4):
                put('ElbowR',(.34,-.12,1.48))
                put('WristR',(.30,-.28,1.78))
        bpy.context.view_layer.update()
        for label, suffix in [('L','r'),('R','l')]:
            upper = rig.pose.bones['upperarm_'+suffix]
            lower = rig.pose.bones['lowerarm_'+suffix]
            shoulder = upper.head.copy()
            target = targets['Wrist'+label]
            hint = targets['Elbow'+label]
            l1,l2 = upper.bone.length,lower.bone.length
            delta=target-shoulder
            distance=min(max(delta.length,.04),l1+l2-.012)
            direction=delta.normalized()
            a=(l1*l1-l2*l2+distance*distance)/(2*distance)
            height=math.sqrt(max(.0001,l1*l1-a*a))
            normal=hint-shoulder
            normal-=direction*normal.dot(direction)
            if normal.length<.001: normal=Vector((0,-1,0))
            elbow=shoulder+direction*a+normal.normalized()*height
            wrist=shoulder+direction*distance
            for pb,start,end in [(upper,shoulder,elbow),(lower,elbow,wrist)]:
                rest=pb.bone.matrix_local
                rest_direction=(pb.bone.tail_local-pb.bone.head_local).normalized()
                rotation=rest_direction.rotation_difference((end-start).normalized()) @ rest.to_quaternion()
                pb.matrix=Matrix.LocRotScale(start,rotation,Vector((1,1,1)))
                bpy.context.view_layer.update()
        if i==0:
            for finger in ('index','middle','ring','pinky'):
                for segment in ('01','02','03'):
                    pb=rig.pose.bones[finger+'_'+segment+'_l']
                    pb.rotation_mode='XYZ';pb.rotation_euler.x=.5
    sc.camera.data.lens = r.uniform(22,30)
    angle = r.uniform(-.18,.18)
    bounds = fit_camera(sc, angle, r.uniform(-.065,.025))
    rim = bpy.data.objects['Rim_Warm']
    rim.location = (r.choice((-1,1))*r.uniform(2.1,3), 1.4, r.uniform(3.2,4.2))
    rim.rotation_euler = (Vector((0,0,1.5))-rim.location).to_track_quat('-Z','Y').to_euler()
    rim.data.energy = r.uniform(200,330)
    bpy.data.objects['Fill_Cool'].data.energy = r.uniform(18,32)
    sc['inspiration_seed'] = seed
    sc['pose_name'] = ['Scouting','Looking upward','Watching the aisle','Checking behind','Alert exploration'][mode]
    sc['framing_bounds'] = str(bounds)
    return bounds

class DUET_OT_random(bpy.types.Operator):
    bl_idname = 'duet.randomize'
    bl_label = '随机双人构图 / New Inspiration'
    bl_options = {'REGISTER','UNDO'}
    def execute(self, context):
        randomize()
        return {'FINISHED'}

class DUET_PT_panel(bpy.types.Panel):
    bl_label = '双人教堂 / Gothic Duet'
    bl_idname = 'DUET_PT_panel'
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'Duet'
    def draw(self, context):
        col = self.layout.column(align=True)
        col.operator('duet.randomize', icon='FILE_REFRESH')
        col.label(text='Seed: '+str(context.scene.get('inspiration_seed',0)))
        col.label(text=context.scene.get('pose_name',''))
        col.separator()
        col.label(text='移动 ROOT：站位与朝向')
        col.label(text='选择 HumanRig → 姿态模式')
        col.label(text='旋转骨骼：头、手臂、手指')

def register():
    for cls in (DUET_OT_random,DUET_PT_panel):
        old = getattr(bpy.types,cls.__name__,None)
        if old:
            bpy.utils.unregister_class(old)
        bpy.utils.register_class(cls)

register()
print('Duet controls registered. 3D View > N > Duet.')
