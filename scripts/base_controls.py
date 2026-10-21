# SPDX-License-Identifier: MIT
"""Gothic Duet controls. Run this text once after opening the blend.
Blender 4.4+. Only changes Actor collections, camera and lights.
"""
import bpy, math, random
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

def body_points(scene):
    deps = bpy.context.evaluated_depsgraph_get()
    points = []
    for col in ('Actor_A', 'Actor_B'):
        for ob in bpy.data.collections[col].all_objects:
            if ob.type == 'MESH':
                ev = ob.evaluated_get(deps)
                points.extend(ev.matrix_world @ Vector(v) for v in ev.bound_box)
    return points

def fit_camera(scene, angle=0, elevation=0):
    cam = scene.camera
    bpy.context.view_layer.update()
    pts = body_points(scene)
    lo = Vector(tuple(min(p[i] for p in pts) for i in range(3)))
    hi = Vector(tuple(max(p[i] for p in pts) for i in range(3)))
    target = (lo + hi) / 2
    direction = Vector((math.sin(angle), -math.cos(angle), elevation)).normalized()
    distance = .75
    for _ in range(160):
        cam.location = target + direction * distance
        cam.rotation_euler = (target-cam.location).to_track_quat('-Z', 'Y').to_euler()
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
    spacing = r.uniform(.79, 1.03)
    for i, key in enumerate(('A','B')):
        sign = 1 if i == 0 else -1
        root = bpy.data.objects[key+'_ROOT']
        root.location = ((-1 if i == 0 else 1)*spacing/2, r.uniform(-.10,.10), 0)
        root.rotation_euler.z = sign*r.uniform(.04,.35) if mode != 3 else -sign*.35
        bpy.data.objects[key+'_HeadPivot'].rotation_euler = (r.uniform(-.10,.08), sign*r.uniform(-.08,.14), sign*r.uniform(.02,.2))
        def put(part, pos):
            bpy.data.objects[key+'_'+part].location = pos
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
    sc.camera.data.lens = r.uniform(22,30)
    angle = r.uniform(-.18,.18)
    bounds = fit_camera(sc, angle, r.uniform(-.065,.025))
    rim = bpy.data.objects['Rim_Warm']
    rim.location = (r.choice((-1,1))*r.uniform(2.1,3), 1.4, r.uniform(3.2,4.2))
    rim.rotation_euler = (Vector((0,0,1.5))-rim.location).to_track_quat('-Z','Y').to_euler()
    rim.data.energy = r.uniform(200,330)
    bpy.data.objects['Fill_Cool'].data.energy = r.uniform(18,32)
    sc['inspiration_seed'] = seed
    sc['pose_name'] = ['Reaching','Listening','Dialogue','Back to back','Shared focus'][mode]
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
        col.label(text='移动 Elbow / Wrist：手臂姿势')
        col.label(text='旋转 HeadPivot：头部朝向')

def register():
    for cls in (DUET_OT_random,DUET_PT_panel):
        old = getattr(bpy.types,cls.__name__,None)
        if old:
            bpy.utils.unregister_class(old)
        bpy.utils.register_class(cls)

register()
print('Duet controls registered. 3D View > N > Duet.')
