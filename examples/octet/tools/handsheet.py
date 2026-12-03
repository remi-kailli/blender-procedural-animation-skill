
import bpy, math, sys
from mathutils import Vector
sc = bpy.context.scene
h = bpy.data.objects['HandPoint_L']
for o in sc.objects:
    if o != h and o.type in ('MESH', 'CURVE', 'FONT'): o.hide_render = True
cd = bpy.data.cameras.new('HC'); cd.lens = 50; c = bpy.data.objects.new('HC', cd); sc.collection.objects.link(c); sc.camera = c
sc.timeline_markers.clear()
sc.render.resolution_x = 640; sc.render.resolution_y = 640; sc.cycles.samples = 16; sc.render.use_motion_blur = False
sc.frame_set(70)
M = h.matrix_world; ctr = M @ Vector((0, 0, -0.05))
for k, d in enumerate([(0, 1, 0), (0, -1, 0), (-1, 0, 0)]):
    D = (M.to_3x3() @ Vector(d)).normalized()
    c.location = ctr - D * 0.30; c.rotation_euler = D.to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = f'renders/s2pv/hand_{k}.png'; bpy.ops.render.render(write_still=True)
