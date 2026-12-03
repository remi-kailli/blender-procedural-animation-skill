"""probe_pair.py -- signed min distance (mm) of one visible object vs others, per frame.
"$B" -b build/shot_s3.blend -P build/probe_pair.py -- f0-f1 Query Other1,Other2 [step]"""
import bpy, sys
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index('--') + 1:]
F0, F1 = (int(x) for x in a[0].split('-')); q = a[1]; oth = a[2].split(','); step = int(a[3]) if len(a) > 3 else 4
sc = bpy.context.scene; sc.frame_set(F0); dg = bpy.context.evaluated_depsgraph_get(); CACHE = {}


def local(n):
    if n not in CACHE:
        oe = bpy.data.objects[n].evaluated_get(dg); me = oe.to_mesh()
        vs = [v.co.copy() for v in me.vertices]; ps = [list(p.vertices) for p in me.polygons]
        oe.to_mesh_clear(); CACHE[n] = (vs, BVHTree.FromPolygons(vs, ps))
    return CACHE[n]


local(q); [local(n) for n in oth]
for o in bpy.data.objects:
    for md in getattr(o, 'modifiers', []): md.show_viewport = False
out = []
for f in range(F0, F1 + 1):
    sc.frame_set(f)
    if bpy.data.objects[q].hide_render: continue
    M = bpy.data.objects[q].matrix_world; pts = [M @ v for v in local(q)[0][::step]]; best = (9, '')
    for n in oth:
        o = bpy.data.objects[n]; Mo = o.matrix_world; Mi = Mo.inverted(); N3 = Mo.to_3x3().inverted().transposed(); T = local(n)[1]
        for v in pts:
            loc, nrm, _, _ = T.find_nearest(Mi @ v); lw = Mo @ loc; d = (v - lw).length
            d = d if (v - lw).dot(N3 @ nrm) >= 0 else -d
            if d < best[0]: best = (d, n)
    out.append(f'{f}:{best[0]*1000:+.1f}{best[1][:4]}')
print('PAIR', q, ' '.join(out))
