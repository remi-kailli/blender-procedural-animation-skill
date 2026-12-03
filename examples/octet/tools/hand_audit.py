"""hand_audit.py -- per-frame audit of every visible hand.  "$B" -b build/shot_s2.blend -P build/hand_audit.py -- 1-120 out.json
For each frame and visible hand object (Hand_*, HandPoint_*, HandFist_*): world palm / finger / thumb directions (convention
palm -Y, fingers -Z, thumb +X for robot L / -X for R, see src/hands.py), rotation vs the previously visible hand of that
side (flip detector, swaps included), camera-space palm facing, min signed distance to body parts, fingertip visibility
(camera ray cast), contact verts (< 6 mm)."""
import bpy, sys, json, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, bpy.path.abspath('//../src')); import hands as H
sc = bpy.context.scene
args = sys.argv[sys.argv.index('--') + 1:]
F0, F1 = (int(x) for x in args[0].split('-')); OUT = args[1]
HANDS = [o.name for o in bpy.data.objects if o.type == 'MESH' and o.name.split('_')[0] in ('Hand', 'HandPoint', 'HandFist')]
OTH = [n for n in ('Body', 'Hip_L', 'Hip_R', 'Head', 'Ear_L', 'Ear_R', 'ShJoint_L', 'ShJoint_R', 'Leg_L', 'Leg_R', 'Mug')
       if n in bpy.data.objects]
sc.frame_set(F0); dg = bpy.context.evaluated_depsgraph_get(); CACHE = {}
for o in bpy.data.objects:
    for md in getattr(o, 'modifiers', []): md.show_viewport = False


def local(n):
    if n not in CACHE:
        oe = bpy.data.objects[n].evaluated_get(dg); me = oe.to_mesh()
        vs = [v.co.copy() for v in me.vertices]; ps = [list(p.vertices) for p in me.polygons]
        oe.to_mesh_clear(); CACHE[n] = (vs, BVHTree.FromPolygons(vs, ps) if ps else None)
    return CACHE[n]


def sdist(n, pts):
    o = bpy.data.objects[n]; M = o.matrix_world; Mi = M.inverted(); N3 = M.to_3x3().inverted().transposed(); T = local(n)[1]
    m = 9.0; near = 0
    for v in pts:
        loc, nrm, _, _ = T.find_nearest(Mi @ v)
        if loc is None: continue
        lw = M @ loc; d = (v - lw).length; d = d if (v - lw).dot(N3 @ nrm) >= 0 else -d
        m = min(m, d); near += d < 0.006
    return m, near


TIPS = {n: H.tip_points(local(n)[0], n) for n in HANDS}
for n in HANDS: print('CONV', n, H.check_convention(local(n)[0], n[-1]), 'tips', len(TIPS[n]))
res = []; prev = {}
for f in range(F0, F1 + 1):
    for n in HANDS: bpy.data.objects[n].hide_viewport = False
    sc.frame_set(f)
    for n in HANDS:     # ray casts must ignore hidden hands
        o = bpy.data.objects[n]; o.hide_viewport = o.hide_render
    bpy.context.view_layer.update()
    for n in ('Cuff_L', 'Cuff_R'): pass
    dg = bpy.context.evaluated_depsgraph_get(); cam = sc.camera
    for n in HANDS:
        o = bpy.data.objects[n]
        if o.hide_render: continue
        side = n[-1]; ax = H.hand_axes(o)
        R = o.matrix_world.to_3x3().normalized()
        dq = None
        if side in prev:
            dq = math.degrees(prev[side].to_quaternion().rotation_difference(R.to_quaternion()).angle)
            dq = min(dq, 360 - dq)
        prev[side] = R
        M = o.matrix_world; pts = [M @ v for v in local(n)[0][::6]]
        best = (9.0, '', 0)
        for b in OTH:
            d, near = sdist(b, pts)
            if d < best[0]: best = (d, b, near)
        vis = H.fingers_visible(sc, dg, cam, o, TIPS[n])
        cdir = (cam.matrix_world.translation - M.translation).normalized()
        res.append(dict(f=f, hand=n, cam=cam.name, palm=list(ax['palm']), fingers=list(ax['fingers']), thumb=list(ax['thumb']),
                        palm_cam=round(ax['palm'].dot(cdir), 2), thumb_up=round(ax['thumb'].z, 2), fing_z=round(ax['fingers'].z, 2),
                        drot=None if dq is None else round(dq, 1), dmin=round(best[0] * 1000, 1), near=best[1], ncontact=best[2],
                        tips_vis=vis))
json.dump(res, open(OUT, 'w'), indent=0)
print('AUDIT', len(res), OUT)
