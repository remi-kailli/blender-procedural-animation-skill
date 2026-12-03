"""hands.py -- definitive hand toolkit for the Octet film (all sequences).

CONVENTION (checked numerically on every mesh by check_convention / build/hand_audit.py):
    hand object local space == wrist space (meshes are built in wrist space, origin at the wrist pivot)
    palm normal = -Y local, fingers = -Z local, thumb = +X for robot L (screen right in a front view), -X for robot R
    (meshes are mirrored with `inward` = +1 for L, -1 for R; the axes stay right-handed, so the thumb is simply
    thumb = palm x fingers for L, fingers x palm for R).
    Body words (ref 'Pelvis'): fwd = -Y (the robot faces -Y), back = +Y, up = +Z, down = -Z, out_L = +X, out_R = -X.

SHAPES (same pivot / scale / convention, swap by hide_render in CONSTANT):
    'open'  make_hand(sg, True)            Hand_L / Hand_R (seq >= 2), Hand_L seq 1
    'rest'  make_hand(sg, False)           Hand_R seq 1 (relaxed curled fingers; also good for flat-rest on hips/rim)
    'point' make_hand(sg, False, True)     HandPoint_L
    'fist'  make_fist(sg)  (below)         HandFist_R under FistPivot_R (scale about the wrist)
    shape_fn(kind, side, g) returns the SDF for any of them (g = robot.py globals: sd_* / smin / np).

API (Blender side, mathutils):
    hand_axes(obj) -> dict(palm, fingers, thumb) world unit vectors
    words(spec, sc=None, ref=None, at=None) -> world Vector from 'fwd+down', 'cam', 'body' ... (ref = object for body words)
    aim_wrist(parent_world, palm_w, fingers_w, side) -> local wrist Quaternion (closed form: R_local = R_parent^-1 R_target;
        fingers are exact, palm is orthogonalised against them)
    limit_rate(quats, max_deg=35) -> quats, shortest path, never more than max_deg per frame (kills flips)
    aim_track(sc, wrist, side, aims, max_deg=35, frames=None) -> re-bakes wrist.rotation_quaternion:
        aims = [(f0, f1, palm_words, finger_words, ref_name, ramp), ...]  held orientation in ref space on [f0, f1],
        slerped in/out over `ramp` frames from the baked track, then the whole track is rate-limited.
        Call it at the END of the acting script (all arm / pelvis curves baked), once per side.
        space='world' (recommended for swings): limits the HAND's world rotation per frame (arm swing included) and
        clamps the wrist bend vs the baked pose to max_dev deg; space='local': limits the wrist channel only (not
        enough when the forearm itself whips -- seq 4 f94 stayed at 147 deg).
    fingers_visible(sc, dg, cam, hand, tips) -> fraction of fingertips seen by the camera (ray cast, hidden hands
        must have hide_viewport = hide_render)
    tip_points(verts_local, name) -> fingertip + thumb-tip local points
    contact(hand, others, dg) -> (min signed distance m, verts within 6 mm)
"""
import math
from mathutils import Vector, Matrix, Quaternion

SIDE_SIGN = {'L': 1, 'R': -1}
WORDS = {'fwd': (0, -1, 0), 'back': (0, 1, 0), 'up': (0, 0, 1), 'down': (0, 0, -1),
         'out_L': (1, 0, 0), 'out_R': (-1, 0, 0), 'in_L': (-1, 0, 0), 'in_R': (1, 0, 0),
         'right': (1, 0, 0), 'left': (-1, 0, 0)}     # right/left = robot +X / -X (robot L side is +X)


# ------------------------------------------------------------------ shapes
def make_fist(inward, g):
    """tight cartoon fist: palm + one rolled finger bar with knuckle bumps, thumb folded over the index (from seq 3)."""
    np, smin, sd_ellipsoid, sd_cone_capsule, sd_sphere = g['np'], g['smin'], g['sd_ellipsoid'], g['sd_cone_capsule'], g['sd_sphere']
    S_ = 1.35

    def f(p):
        p = p / S_
        d = sd_ellipsoid(p, (0, -0.002, -0.028), (0.030, 0.021, 0.030))
        d = smin(d, sd_cone_capsule(p, (-0.017, -0.007, -0.050), (0.017, -0.007, -0.050), 0.0135, 0.0135), 0.008)
        for xi in (-0.0165, -0.0055, 0.0055, 0.0165):
            d = smin(d, sd_sphere(p, (xi, 0.002, -0.052), 0.0105), 0.004)
        tb = np.array([inward * 0.022, -0.006, -0.020])
        d = smin(d, sd_cone_capsule(p, tb, (inward * 0.004, -0.021, -0.044), 0.0118, 0.0102), 0.006)
        return d * S_
    return f


def shape_fn(kind, side, g):
    sg = SIDE_SIGN[side]
    if kind == 'open': return g['make_hand'](sg, True)
    if kind == 'rest': return g['make_hand'](sg, False)
    if kind == 'point': return g['make_hand'](sg, False, point=True)
    if kind == 'fist': return make_fist(sg, g)
    raise KeyError(kind)


def swap(o_old, o_new, f_sw, f_end=200):
    """CONSTANT hide_render swap at f_sw. Put f_sw mid fast-move AND where aim_track keeps the wrist continuous."""
    for o_, vis in ((o_old, lambda f: f < f_sw), (o_new, lambda f: f >= f_sw)):
        for f_ in (1, f_sw - 1, f_sw, f_end):
            o_.hide_render = not vis(f_); o_.keyframe_insert('hide_render', frame=f_)


# ------------------------------------------------------------------ axes / convention
def side_of(obj):
    return obj.name[-1]


def hand_axes(obj):
    R = obj.matrix_world.to_3x3().normalized()
    s = SIDE_SIGN[side_of(obj)]
    return dict(palm=-R.col[1], fingers=-R.col[2], thumb=s * R.col[0])


def check_convention(verts, side):
    """dots of the measured mesh directions with the convention (all should be > 0.5): fingers, thumb, palm (curl)."""
    n = len(verts); c = sum(verts, Vector()) / n
    zmin = min(v.z for v in verts)
    tips = [v for v in verts if v.z < zmin + 0.01]; t = sum(tips, Vector()) / len(tips)
    s = SIDE_SIGN[side]
    th = max(verts, key=lambda v: s * v.x)
    return dict(fingers=round((t - c).normalized().dot(Vector((0, 0, -1))), 2),
                thumb=round(Vector((th.x - c.x, 0, 0)).normalized().dot(Vector((s, 0, 0))), 2),
                palm=round(-(t.y - c.y) / max(abs(t.y - c.y), 1e-6), 2))


def tip_points(verts, name=''):
    """fingertips (lowest-z vert per 1.2 cm x-bin) + thumb tip, local space"""
    zmin = min(v.z for v in verts)
    low = [v for v in verts if v.z < zmin + 0.012]
    bins = {}
    for v in low:
        k = round(v.x / 0.012)
        if k not in bins or v.z < bins[k].z: bins[k] = v
    s = SIDE_SIGN.get(name[-1:], 1)
    th = max(verts, key=lambda v: s * v.x)
    return [b.copy() for b in bins.values()] + [th.copy()]


# ------------------------------------------------------------------ words -> world vectors
def words(spec, sc=None, ref=None, at=None):
    """'fwd+down' -> world unit vector. Body words use ref (object, its world rotation) or world axes if ref is None.
    'cam' = toward sc.camera from `at` (world point). Weights: '2*fwd+down'."""
    R = ref.matrix_world.to_3x3().normalized() if ref is not None else Matrix.Identity(3)
    v = Vector()
    for term in spec.replace('-', '+-').split('+'):
        term = term.strip()
        if not term: continue
        w = 1.0; neg = term.startswith('-'); term = term.lstrip('-')
        if '*' in term: w, term = float(term.split('*')[0]), term.split('*')[1]
        if neg: w = -w
        if term == 'cam': d = (sc.camera.matrix_world.translation - at).normalized()
        else: d = R @ Vector(WORDS[term])
        v += w * d
    return v.normalized()


# ------------------------------------------------------------------ closed-form wrist aim
def target_matrix(palm_w, fingers_w):
    z = -Vector(fingers_w).normalized()
    y = -Vector(palm_w); y = (y - y.dot(z) * z).normalized()
    x = y.cross(z)
    return Matrix((x, y, z)).transposed()


def parent_rot(wrist):
    return (wrist.parent.matrix_world @ wrist.matrix_parent_inverse).to_3x3().normalized()


def aim_wrist(parent_world, palm_w, fingers_w, side=None):
    """local wrist quaternion that puts the hand's palm / fingers on the given world directions."""
    P = parent_world.to_3x3().normalized() if len(parent_world) == 4 else parent_world.normalized()
    return (P.inverted() @ target_matrix(palm_w, fingers_w)).to_quaternion()


def limit_rate(qs, max_deg=35.0):
    out = []; prev = None; mx = math.radians(max_deg)
    for q in qs:
        q = q.copy()
        if prev is not None:
            if prev.dot(q) < 0: q.negate()
            a = prev.rotation_difference(q).angle
            if a > mx: q = prev.slerp(q, mx / a)
        out.append(q); prev = q
    return out


def _smooth(t):
    return t * t * (3 - 2 * t)


def limit_rate_lag(qs, max_deg, window):
    """rate-limit only frames whose index is in `window` (set of indices); outside, the baked track is kept."""
    out = [q.copy() for q in qs]; mx = math.radians(max_deg)
    for i in range(1, len(out)):
        if out[i - 1].dot(out[i]) < 0: out[i].negate()
        if i not in window: continue
        a = out[i - 1].rotation_difference(out[i]).angle
        if a > mx: out[i] = out[i - 1].slerp(out[i], mx / a)
    return out


def aim_track(sc, wrist, side, aims, max_deg=35.0, frames=None, window=None, bake_q=None, space="local", max_dev=70.0):
    """re-time / re-aim the baked wrist track.
    frames : all baked frames (clip.bf); window : (fa, fb) frames where the rate limit applies (default: all);
    aims   : [(f0, f1, palm_words, finger_words, ref_name, ramp)] held in ref space on [f0, f1], ramped over `ramp`.
    bake_q : robot.py bake_q (rebakes the whole track). Returns the new quaternion list."""
    fr = list(frames or range(sc.frame_start, sc.frame_end + 1))
    fcs = {c.array_index: c for c in _fcurves(wrist) if c.data_path == 'rotation_quaternion'}
    qs = [Quaternion([fcs[k].evaluate(f) for k in range(4)]).normalized() for f in fr]
    out = [q.copy() for q in qs]
    for (f0, f1, palm, fing, ref, ramp) in aims:
        refo = sc.objects.get(ref) if ref else None
        for i, f in enumerate(fr):
            if f < f0 - ramp or f > f1 + ramp: continue
            sc.frame_set(f)
            at = wrist.matrix_world.translation
            qa = aim_wrist(parent_rot(wrist), words(palm, sc, refo, at), words(fing, sc, refo, at), side)
            w = 1.0 if f0 <= f <= f1 else _smooth((f - (f0 - ramp)) / ramp if f < f0 else ((f1 + ramp) - f) / ramp)
            if out[i].dot(qa) < 0: qa.negate()
            out[i] = out[i].slerp(qa, w)
    wa, wb = window or (fr[0], fr[-1])
    if space == 'world':     # limit the HAND's world rotation (arm swing included), wrist bend vs baked <= max_dev
        idx = [i for i, f in enumerate(fr) if wa - 1 <= f <= wb]
        P = {}
        for i in idx:
            sc.frame_set(int(fr[i])); P[i] = parent_rot(wrist).to_quaternion()
        wq = {i: P[i] @ out[i] for i in idx}; prev = wq[idx[0]]; mx = math.radians(max_deg); md = math.radians(max_dev)
        for i in idx[1:]:
            q = wq[i].copy()
            if prev.dot(q) < 0: q.negate()
            a = prev.rotation_difference(q).angle
            if a > mx: q = prev.slerp(q, mx / a)
            loc = P[i].inverted() @ q
            if out[i].dot(loc) < 0: loc.negate()
            dv = out[i].rotation_difference(loc).angle
            if dv > md: loc = out[i].slerp(loc, md / dv)
            out[i] = loc; prev = P[i] @ loc
    else:
        out = limit_rate_lag(out, max_deg, {i for i, f in enumerate(fr) if wa <= f <= wb})
    if bake_q: bake_q(wrist, out)
    return out


def _fcurves(o):
    ad = o.animation_data; act = ad.action
    if hasattr(act, 'fcurves'):
        try:
            if len(act.fcurves): return list(act.fcurves)
        except Exception: pass
    for lay in act.layers:
        for st in lay.strips:
            cb = st.channelbag(ad.action_slot)
            if cb: return list(cb.fcurves)
    return []


# ------------------------------------------------------------------ checks
def fingers_visible(sc, dg, cam, hand, tips):
    """fraction of tips (local points) whose camera ray reaches the hand (no cuff / body / head in between)."""
    M = hand.matrix_world; o = cam.matrix_world.translation; ok = 0
    for t in tips:
        p = M @ t; d = p - o; L = d.length
        hit, loc, _, _, ob, _ = sc.ray_cast(dg, o, d / L, distance=L + 0.01)
        if not hit or ob.name == hand.name or (loc - p).length < 0.005: ok += 1
    return round(ok / len(tips), 2)


def contact(hand, others, dg):
    from mathutils.bvhtree import BVHTree
    he = hand.evaluated_get(dg); M = hand.matrix_world
    pts = [M @ v.co for v in he.data.vertices][::3]
    best = 9.0; near = 0
    for n in others:
        o = n if not isinstance(n, str) else hand.id_data.users_scene[0].objects[n]
        T = BVHTree.FromObject(o, dg); Mi = o.matrix_world.inverted(); N3 = o.matrix_world.to_3x3().inverted().transposed()
        for p in pts:
            loc, nrm, _, _ = T.find_nearest(Mi @ p)
            if loc is None: continue
            lw = o.matrix_world @ loc; d = (p - lw).length; d = d if (p - lw).dot(N3 @ nrm) >= 0 else -d
            best = min(best, d); near += d < 0.006
    return best, near
