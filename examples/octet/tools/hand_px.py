"""hand_px.py -- pixel position of every visible hand (frame list) -> json.  "$B" -b blend -P build/hand_px.py -- 10,20 out.json"""
import bpy, sys, json
from bpy_extras.object_utils import world_to_camera_view
sc = bpy.context.scene
a = sys.argv[sys.argv.index('--') + 1:]; FR = [int(x) for x in a[0].split(',')]; OUT = a[1]
W, Hh = sc.render.resolution_x, sc.render.resolution_y
res = {}
for f in FR:
    sc.frame_set(f); out = []
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.name.split('_')[0] in ('Hand', 'HandPoint', 'HandFist') and not o.hide_render:
            c = world_to_camera_view(sc, sc.camera, o.matrix_world.translation + o.matrix_world.to_3x3() @ __import__('mathutils').Vector((0, 0, -0.05)))
            out.append((o.name, round(c.x * W), round((1 - c.y) * Hh)))
    res[f] = out
json.dump(dict(W=W, H=Hh, px=res), open(OUT, 'w'))
print('PX', res)
