"""frame_c.py -- CamC framing search for seq 4 end (f120): project robot extremes + MonBanner4 corners for candidate
(dx, dy, tz, d, th, lens). "$B" -b build/shot_s4.blend -P build/frame_c.py -- 120"""
import bpy, sys, math, itertools
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
sc = bpy.context.scene
f = int(sys.argv[sys.argv.index('--') + 1:][0]); sc.frame_set(f)
root = bpy.data.objects['Root'] if 'Root' in bpy.data.objects else None
pts = {}
dg = bpy.context.evaluated_depsgraph_get()
# robot: all CH meshes visible -> world bbox
lo = Vector((9, 9, 9)); hi = Vector((-9, -9, -9)); rob = []
for o in bpy.data.objects:
    if o.type != 'MESH' or o.hide_render: continue
    if not any(c.name in ('ROBOT',) for c in o.users_collection): continue
    for c in o.bound_box:
        rob.append(o.matrix_world @ Vector(c))
ban = bpy.data.objects['MonBanner4']
bc = [ban.matrix_world @ v.co for v in ban.data.vertices]
cam = bpy.data.objects['CamC']; tg = bpy.data.objects['CamCTgt']
print('ROBOTPTS', len(rob), 'cam', tuple(round(x, 3) for x in cam.matrix_world.translation), 'tgt', tuple(round(x, 3) for x in tg.matrix_world.translation))
tg0 = tg.matrix_world.translation.copy()
# robot root xy from target - current offsets is unknown: derive from robot bbox centre
rx = sum(p.x for p in rob) / len(rob); ry = sum(p.y for p in rob) / len(rob)
print('ROBOT centre', round(rx, 3), round(ry, 3), 'zmin', round(min(p.z for p in rob), 3), 'zmax', round(max(p.z for p in rob), 3))
for o in (cam, tg):
    o.animation_data_clear()
cd = cam.data
if cd.animation_data: cd.animation_data_clear()


def proj(dx, dy, tz, d, th, lens, RX, RY):
    tg.location = (RX + dx, RY + dy, tz)
    cam.location = (RX + d * math.sin(math.radians(th)), RY - d * math.cos(math.radians(th)), 0.25)
    cd.lens = lens
    bpy.context.view_layer.update()
    r = [world_to_camera_view(sc, cam, p) for p in rob]; b = [world_to_camera_view(sc, cam, p) for p in bc]
    return (min(p.x for p in r), max(p.x for p in r), min(p.y for p in r), max(p.y for p in r),
            min(p.x for p in b), max(p.x for p in b), min(p.y for p in b), max(p.y for p in b))


for a in sys.argv[sys.argv.index('--') + 2:]:
    v = [float(x) for x in a.split(',')]
    r = proj(*v)
    print('CAND', a, 'robot x %.2f-%.2f y %.2f-%.2f | banner x %.2f-%.2f y %.2f-%.2f' % r)
