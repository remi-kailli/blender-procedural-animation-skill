"""KAILLI ROBOT v2 - 5 s "coucou + bonjour" on a desk.  blender -b --factory-startup -P robot.py
Model rebuilt from the 3D references (refs/): soft vinyl toy, navy piping on the seams, recessed LED screen.
Units: robot is 0.86 tall (front view of the turnaround measured in px/1000)."""
import bpy, sys, os, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bl import *
from geo import *
from anim import Clip, bake, smooth
from mathutils import Vector

N = 144 if os.environ.get("KAILLI_SEQ") == "4" else 120          # sequence 4 is longer (final hold)
SEQ = int(os.environ.get('KAILLI_SEQ', '1'))
# decor look: 'A' = cool blue-grey wall + cool rim (client choice, contrast vs the warm robot); 'OLD' = cream wall
DECORS = {'A': dict(wall='7d8a99', world='8c97a6', fill=22, rim_col='cfe2ff', rim_gain=320 / 190, wall_l=(70, 'cfe0ff')),
          'OLD': dict(wall='ddcbb2', world='eee2d0', fill=28, rim_col='ffe8cc', rim_gain=1.0, wall_l=(120, 'ffe2bd'))}
DECOR = DECORS[os.environ.get('KAILLI_DECOR', 'A')]             # which sequence's acting/camera file to use
SRC = os.path.dirname(os.path.abspath(__file__))
reset()
sc = bpy.context.scene
render_setup(sc, 1920, 1080, 64)
sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'Medium Contrast'; sc.view_settings.exposure = -1.2
sc.render.motion_blur_shutter = 0.5   # AgX desaturated the signature orange
sc.frame_start, sc.frame_end = 1, N
clip = Clip(N)
F = clip.f
coll = sc.collection
CH = bpy.data.collections.new('ROBOT'); coll.children.link(CH)

CREAM, ORANGE, NAVY, PINK = rgb('efe6c6'), rgb('f27a08'), rgb('1b1f5a'), rgb('ff3fa0')


# ================================================================== materials
def vinyl(name, col, rough=0.42, sss=0.12, coat=0.12, clay=True):
    """soft 'modelling clay / soft vinyl' look: matte, warm subsurface glow, velvet sheen, hand-made surface wobble"""
    m, t = new_mat(name)
    b = t.n('ShaderNodeBsdfPrincipled'); t.set(b, 'Base Color', col)
    tc = t.n('ShaderNodeTexCoord').outputs['Object']
    if clay:
        rough = max(rough, 0.58); sss = 0.12 if sss > 0 else 0.0; coat = 0.04
        t.set(b, 'Sheen Weight', 0.2); t.set(b, 'Sheen Roughness', 0.45); t.set(b, 'Sheen Tint', (1, 0.97, 0.93, 1))
        low = t.noise(tc, 9, 2, 0.5).outputs[0]                 # broad thumb-pressed undulation
        fine = t.noise(tc, 260, 3, 0.55).outputs[0]             # fine clay grain
        rv = t.maprange(t.noise(tc, 40, 2, 0.5).outputs[0], 0.3, 0.7, rough - 0.06, rough + 0.06)
        t.set(b, 'Roughness', rv)
        bump = t.n('ShaderNodeBump'); t.set(bump, 'Height', t.math('ADD', t.math('MULTIPLY', low, 1.0), t.math('MULTIPLY', fine, 0.12)))
        bump.inputs['Distance'].default_value = 0.0014
    else:
        t.set(b, 'Roughness', rough)
        nz = t.noise(tc, 140, 2, 0.5).outputs[0]
        bump = t.n('ShaderNodeBump'); t.set(bump, 'Height', nz); bump.inputs['Distance'].default_value = 0.00025
    t.set(b, 'Subsurface Weight', sss); t.set(b, 'Subsurface Scale', 0.035); t.set(b, 'Subsurface Radius', (1.0, 0.85, 0.65))
    t.set(b, 'Coat Weight', coat); t.set(b, 'Coat Roughness', 0.35)
    t.set(b, 'Normal', bump.outputs[0])
    t.link(b, t.n('ShaderNodeOutputMaterial').inputs[0])
    return m


M_C, M_O, M_N = vinyl('Cream', CREAM, 0.5, 0.15), vinyl('Orange', ORANGE, 0.45, 0.05), vinyl('Navy', NAVY, 0.45, 0.0, 0.1)


# ================================================================== helpers
def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None); CH.objects.link(e); e.empty_display_size = 0.04
    e.parent = parent; e.location = loc
    return e


def sdf_obj(name, f, center, mat, parent, n=40, rmax=0.5, sub=2, relax=40):
    V, Fq, UV = sdf_mesh(f, center, n=n, rmax=rmax, relax=relax)
    o = mesh_obj(name, V, Fq, UV, coll=CH, mats=[mat] if mat else ())
    o.parent = parent
    if sub:
        s = o.modifiers.new('sub', 'SUBSURF'); s.levels = 1; s.render_levels = sub
    return o


def tube(name, pts, r, mat, parent, closed=False):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 4
    cu.use_fill_caps = True
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts): sp.points[i].co = tuple(p) + (1,)
    sp.use_cyclic_u = closed
    o = bpy.data.objects.new(name, cu); CH.objects.link(o); o.parent = parent
    cu.materials.append(mat)
    return o


def rbox(p, c, b, r):
    q = np.abs(p - np.asarray(c)) - (np.asarray(b) - r)
    return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - r


def rcyl(p, c, axis, r, h, rr):
    """rounded cylinder: axis 0/1/2, radius r, half-height h, edge rounding rr"""
    q = p - np.asarray(c)
    a = q[..., axis]; rad = np.linalg.norm(np.delete(q, axis, -1), axis=-1)
    d = np.stack([rad - r + rr, np.abs(a) - h + rr], -1)
    return np.linalg.norm(np.maximum(d, 0), axis=-1) + np.minimum(d.max(-1), 0) - rr


def ray_in(f, o, d, tmax=1.0, n=400):
    o = np.asarray(o, float); d = np.asarray(d, float)
    ts = np.linspace(0, tmax, n); v = f(o[None] + d[None] * ts[:, None])
    k = int(np.argmax(v < 0)); lo, hi = ts[max(k - 1, 0)], ts[k]
    for _ in range(30):
        m = (lo + hi) / 2
        if f((o + d * m)[None])[0] < 0: hi = m
        else: lo = m
    p = o + d * hi
    return p, sd_grad(f, p[None])[0]


def ray_hit(f, o, d, tmax=0.5):
    o = np.asarray(o, float); d = np.asarray(d, float); lo, hi = 0.0, tmax
    for _ in range(40):
        m = (lo + hi) / 2
        if f(o + d * m) < 0: lo = m
        else: hi = m
    p = o + d * lo
    return p, sd_grad(f, p[None])[0]


# ================================================================== rig
root = empty('Root')
NECKZ = 0.352
neck = empty('Neck', (0, 0, NECKZ), root)

# ================================================================== body: rounded pot, flat top under the head
f_body = lambda p: smax(sd_ellipsoid(p, (0, 0, 0.245), (0.184, 0.168, 0.138)), p[..., 2] - 0.352, 0.04)
body = sdf_obj('Body', f_body, (0, 0, 0.24), M_C, root, 48, 0.4)
# chest button: orange disc with navy ring
bp_, bn = ray_hit(f_body, (0, 0, 0.285), (0, -1, 0))
btn = sdf_obj('Button', lambda p: rcyl(p, bp_ + bn * 0.004, 1, 0.040, 0.010, 0.008), bp_, M_O, root, 28, 0.1)
ring = [bp_ + bn * 0.001 + np.array([0.046 * math.cos(a), 0, 0.046 * math.sin(a)]) for a in np.linspace(0, 2 * math.pi, 48, endpoint=False)]
ring = [ray_hit(f_body, (q[0], 0, q[2]), (0, -1, 0))[0] + np.array([0, -0.002, 0]) for q in ring]
tube('ButtonRing', ring, 0.0058, M_N, root, True)
# neck seam (navy piping where head meets body)
tube('NeckSeam', [(0.127 * math.cos(a), 0.116 * math.sin(a), 0.346) for a in np.linspace(0, 2 * math.pi, 64, endpoint=False)], 0.0042, M_N, root, True)

# legs: navy hip, cream leg, wavy orange band, navy shoe with a cream sole line
for s, sg in (('R', -1), ('L', 1)):
    x = sg * 0.104
    sdf_obj('Hip_' + s, lambda p, x=x: rcyl(p, (x, 0, 0.152), 2, 0.058, 0.03, 0.02), (x, 0, 0.152), M_N, root, 24, 0.15)
    sdf_obj('Leg_' + s, lambda p, x=x: smin(rcyl(p, (x, 0, 0.092), 2, 0.054, 0.058, 0.026), sd_sphere(p, (x, 0.0, 0.10), 0.0), 0.0),
            (x, 0, 0.085), M_C, root, 28, 0.15)
    sdf_obj('LegBand_' + s, lambda p, x=x: rcyl(p, (x, -0.006, 0.050), 2, 0.062, 0.018, 0.014), (x, 0, 0.050), M_O, root, 28, 0.15)
    f_shoe = lambda p, x=x: smax(smin(sd_ellipsoid(p, (x, -0.034, 0.014), (0.078, 0.106, 0.046)),
                                       sd_ellipsoid(p, (x, 0.0, 0.024), (0.076, 0.078, 0.038)), 0.02), -p[..., 2] + 0.0, 0.006)
    sdf_obj('Shoe_' + s, f_shoe, (x, -0.02, 0.018), M_N, root, 32, 0.15)
    sole = [ray_hit(f_shoe, (x, -0.02, 0.008), (math.cos(a), math.sin(a), 0))[0] for a in np.linspace(0, 2 * math.pi, 48, endpoint=False)]
    tube('Sole_' + s, [q + (q - np.array([x, -0.02, 0.008])) * 0.02 for q in sole], 0.0028, M_C, root, True)

# arms, measured on the front reference (head shell width H = 0.48): one smooth gourd-shaped sleeve, narrow at the
# shoulder (0.13 H) and widest just above the cuff (0.23 H), 0.28 H long, hanging 16 deg out; thick orange cuff
# (0.22 H x 0.056 H); puffy navy mitten (0.14 H long) with a fat thumb; tall narrow navy joint between torso and arm.
shoulder, elbow, wrist = {}, {}, {}
UA, FA = 0.070, 0.066
CUFF_Z = -0.060            # elbow space: cuff centre


def make_hand(inward, open_, point=False):
    S_ = 1.35

    def f(p):
        p = p / S_
        d = sd_ellipsoid(p, (0, 0, -0.026), (0.029, 0.019, 0.028))
        if open_:
            fx = (-0.017, -0.0058, 0.0058, 0.017)
            for k, xi in enumerate(fx):
                L = 0.020 + 0.004 * (k in (1, 2))
                tip = (xi * 1.3, -0.009, -0.044 - L)
                d = smin(d, sd_cone_capsule(p, (xi, 0.0, -0.040), tip, 0.0092, 0.0086), 0.005)
        elif point:                                       # index straight, 3 fingers curled (fist), thumb along
            xi0 = inward * 0.0160
            d = smin(d, sd_cone_capsule(p, (xi0, -0.001, -0.040), (xi0 * 1.1, -0.006, -0.074), 0.0098, 0.0088), 0.005)
            for xi in (inward * 0.0040, inward * -0.0075, inward * -0.0180):
                j = (xi, -0.007, -0.054); tip = (xi * 0.9, -0.017, -0.058)
                d = smin(d, np.minimum(sd_cone_capsule(p, (xi, -0.001, -0.040), j, 0.0100, 0.0096), sd_cone_capsule(p, j, tip, 0.0096, 0.0088)), 0.005)
        else:
            fx = (-0.0125, 0.0, 0.0125)
            for k, xi in enumerate(fx):
                j = (xi, -0.006, -0.056); tip = (xi * 0.9, -0.016, -0.062)
                d = smin(d, np.minimum(sd_cone_capsule(p, (xi, -0.001, -0.040), j, 0.0102, 0.0098), sd_cone_capsule(p, j, tip, 0.0098, 0.009)), 0.005)
        tb = np.array([inward * 0.022, -0.006, -0.018])
        t1 = tb + unit(np.array([inward * 0.7, -0.45 if not open_ else -0.2, -0.55])) * 0.019
        d = smin(d, sd_cone_capsule(p, tb, t1, 0.0118, 0.0105), 0.006)
        return d * S_
    return f


hand_open, hand_rest = {}, {}
for s, sg in (('R', -1), ('L', 1)):
    sh = shoulder[s] = empty('Shoulder_' + s, (sg * 0.185, 0, 0.315), root)
    # tall narrow navy joint wedge (between torso and arm, on the body)
    sdf_obj('ShJoint_' + s, lambda p, sg=sg: sd_ellipsoid(p, (sg * 0.168, 0, 0.296), (0.028, 0.042, 0.062)), (sg * 0.168, 0, 0.296), M_N, root, 24, 0.15)
    sdf_obj('UpperArm_' + s, lambda p: sd_cone_capsule(p, (0, 0, -0.010), (0, 0, -UA), 0.031, 0.042),
            (0, 0, -0.04), M_C, sh, 28, 0.15)
    el = elbow[s] = empty('Elbow_' + s, (0, 0, -UA), sh)
    sdf_obj('Forearm_' + s, lambda p: sd_cone_capsule(p, (0, 0, 0), (0, 0, CUFF_Z + 0.006), 0.042, 0.049),
            (0, 0, -0.03), M_C, el, 28, 0.15)
    sdf_obj('Cuff_' + s, lambda p: rcyl(p, (0, 0, CUFF_Z), 2, 0.060, 0.0145, 0.012), (0, 0, CUFF_Z), M_O, el, 32, 0.15)
    wr = wrist[s] = empty('Wrist_' + s, (0, 0, CUFF_Z - 0.006), el)
    if s == 'L' or SEQ >= 2:
        hand_open[s] = sdf_obj('Hand_' + s, make_hand(sg, True), (0, 0, -0.04), M_N, wr, 48, 0.2)
    else:
        hand_rest[s] = sdf_obj('Hand_' + s, make_hand(sg, False), (0, 0, -0.04), M_N, wr, 48, 0.2)




# ================================================================== head
HC = np.array([0, 0, 0.535 - NECKZ])            # neck space
HA, HB, HCZ = 0.240, 0.208, 0.200
FRONT = -0.168
f_shell = lambda p: smax(sd_ellipsoid(p, HC, (HA, HB, HCZ)), -(p[..., 1] - FRONT), 0.07)
VC = HC + np.array([0, -0.3, 0.012]); VBX, VBZ, VR = 0.172, 0.112, 0.06
vis_box = lambda p, sh=0.0: rbox(p, VC, (VBX - sh, 0.3, VBZ - sh), VR - sh * 0.5)
REC = 0.011
cut = lambda p: np.maximum(vis_box(p), -(f_shell(p) + REC))
f_head = lambda p: smax(f_shell(p), -cut(p), 0.006)
head = sdf_obj('Head', f_head, HC, M_C, neck, 72, 0.5, relax=60)
SCR_Y = FRONT + REC - 0.001
f_screen = lambda p: np.maximum(sd_ellipsoid(p, (0, SCR_Y + 0.6, VC[2]), (0.75, 0.6, 0.75)), vis_box(p, 0.007))
screen = sdf_obj('Screen', f_screen, (0, SCR_Y + 0.05, VC[2]), None, neck, 56, 0.5)


def on_shell(x, z, off):
    """point on the shell surface seen from the front, pushed back by off"""
    p_, n_ = ray_in(f_shell, (x, -0.5, z), (0, 1, 0), 0.5)
    return p_ + np.array([0, off, 0])


# navy bezel piping around the screen
per = []
for (cx, cz, a0) in ((VBX - VR, VBZ - VR, 0), (-(VBX - VR), VBZ - VR, 90), (-(VBX - VR), -(VBZ - VR), 180), (VBX - VR, -(VBZ - VR), 270)):
    for a in np.radians(np.linspace(a0, a0 + 90, 14, endpoint=False)):
        per.append((cx + (VR - 0.002) * math.cos(a), VC[2] + cz + (VR - 0.002) * math.sin(a)))
tube('Bezel', [on_shell(x, z, 0.003) for x, z in per], 0.0095, M_N, neck, True)
# side seams: vertical through the ears, over the top (hidden under the antenna base)
seam = [np.array([HA * math.sin(t_) + 0.0015 * math.sin(t_), 0.0, HC[2] + HCZ * math.cos(t_)]) for t_ in np.linspace(-1.05, 1.05, 60)]
tube('SeamTop', seam, 0.0048, M_N, neck)
for sg in (-1, 1):
    tube(f'SeamLow{sg}', [np.array([sg * (HA + 0.0015) * math.sin(t_), 0.0, HC[2] + (HCZ + 0.0015) * math.cos(t_)]) for t_ in np.linspace(2.15, 2.6, 16)], 0.0038, M_N, neck)

# ears: thick orange cushion + inner raised orange button + navy ring where it meets the head
EZ = HC[2] - 0.018
M_O2 = vinyl('Orange2', rgb('d4520a'), 0.45, 0.05)
for s, sg in (('R', -1), ('L', 1)):
    x0 = sg * 0.222
    sdf_obj('Ear_' + s, lambda p, x0=x0: rcyl(p, (x0 + sg * 0.014, 0, EZ), 0, 0.086, 0.032, 0.02), (x0 + sg * 0.014, 0, EZ), M_O, neck, 36, 0.15)
    sdf_obj('EarBtn_' + s, lambda p, x0=x0: rcyl(p, (x0 + sg * 0.046, 0, EZ), 0, 0.056, 0.012, 0.01), (x0 + sg * 0.046, 0, EZ), M_O2, neck, 32, 0.12)
    tube('EarRing_' + s, [(x0 - sg * 0.016, 0.084 * math.cos(a), EZ + 0.084 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 48, endpoint=False)], 0.0055, M_N, neck, True)

# antenna: flattened navy dome, slightly bent navy stem, orange ball
TOP = HC[2] + HCZ
sdf_obj('AntBase', lambda p: sd_ellipsoid(p, (0, 0, TOP - 0.003), (0.052, 0.052, 0.022)), (0, 0, TOP), M_N, neck, 24, 0.1)
ant = empty('AntPivot', (0, 0, TOP + 0.012), neck)
tube('AntStem', [(0.016 * math.sin(u * 1.6) ** 2, 0.006 * u, u * 0.078) for u in np.linspace(0, 1, 12)], 0.0135, M_N, ant)
sdf_obj('AntBall', lambda p: sd_sphere(p, (0.016, 0.006, 0.112), 0.043), (0.016, 0.006, 0.112), M_O, ant, 28, 0.1)

# ================================================================== ACTING (expert plan): beats A-G, voice "Bonjour bonjour !" at VS
# A f1-12 looks at the papers, breathing | B f12-22 notices the camera: eyes snap, head follows with overshoot, blink
# C f20-31 anticipation then arm launch above the head | D f31-60 "bonjour bonjour !" + irregular hand-keyed wave
# E f58-80 wave damps, "hi" pose, head tilt, short ^^ accent | F f80-100 arm down, wrist drags, bounce | G alive end
import wave as _wave
from mathutils import Euler, Quaternion
t = clip.t


def spring_(x, hz=3.5, z=0.45): return clip.spring(np.asarray(x, float), hz, z)


def qe(e): return Euler([math.radians(v) for v in e], 'XYZ').to_quaternion()


def pose_blend(q0, q1, w):
    d = q0.rotation_difference(q1); ax, ang = d.to_axis_angle()
    return q0 @ Quaternion(ax, ang * w)


def bake_q(o, qs):
    o.rotation_mode = 'QUATERNION'; arr = np.zeros((len(qs), 4)); prev = None
    for i, q in enumerate(qs):
        q = q.copy()
        if prev is not None and prev.dot(q) < 0: q.negate()
        arr[i] = q; prev = q
    bake(o, 'rotation_quaternion', clip.bf, arr)


# ---- rig v2 (full-body acting): Root stays still on the floor; 'Pelvis' carries the whole upper body (body, hips,
# neck/head, shoulders) over planted feet; each leg is a stretchy segment 'LegCtl_*' from its ankle (on the shoe) to its
# hip socket (on the pelvis) -> legs compress / tilt, volume kept (knees implied); each shoe rolls on its toe ('Foot_*').
from mathutils import Matrix
PELZ, ANKZ = 0.152, 0.030
pelvis = empty('Pelvis', (0, 0, PELZ), root)
legctl, foot, PIV = {}, {}, {}
for s, sg in (('R', -1), ('L', 1)):
    sv = np.array([v.co[:] for v in bpy.data.objects['Shoe_' + s].data.vertices])
    flat = sv[sv[:, 2] < sv[:, 2].min() + 0.0015]
    PIV[s] = Vector((sg * 0.104, float(flat[:, 1].min()), 0.0))      # front edge of the flat contact patch = toe pivot
    foot[s] = empty('Foot_' + s, PIV[s], root)
    legctl[s] = empty('LegCtl_' + s, (sg * 0.104, 0, ANKZ), root)
for o in list(root.children):
    n_ = o.name
    if n_ == 'Pelvis' or n_.startswith(('Foot_', 'LegCtl_')): continue
    p_ = foot[n_[-1]] if n_.startswith(('Shoe_', 'Sole_')) else legctl[n_[-1]] if n_.startswith(('Leg_', 'LegBand_')) else pelvis
    o.parent = p_; o.matrix_parent_inverse = Matrix.Translation(-p_.location)

exec(compile(open(f'{SRC}/acting_seq{SEQ}.py', encoding='utf-8').read(), f'acting_seq{SEQ}.py', 'exec'), globals())

# ================================================================== LED face: open eyes + gaze, short ^^ accents, lip sync
# voice envelope (per frame); VOICE / VS / SEG come from the acting file
with _wave.open(ROOT + '/audio/' + VOICE) as wf:
    sr = wf.getframerate(); aud = np.frombuffer(wf.readframes(wf.getnframes()), np.int16).astype(np.float32) / 32768
env_t = np.arange(0, len(aud) / sr, 0.005)
env = np.array([np.sqrt(np.mean(aud[int(a * sr):int(a * sr) + int(0.03 * sr)] ** 2) + 1e-12) for a in env_t])
env = np.clip((20 * np.log10(env) - (20 * np.log10(env.max()) - 30)) / 30, 0, 1)


def viseme(fr):
    tv = (fr - VS) / 24.0
    for a_, b_, v in SEG:
        if a_ <= tv < b_:
            op = float(np.interp(tv + 0.02, env_t, env))
            return v, op
    return None, 0.0


star = globals().get('star', 0 * F); wink = globals().get('wink', 1 + 0 * F); flash = globals().get('flash', 0 * F)
noeyes = globals().get('noeyes', 0 * F)                   # seq 3: eyes switched off behind the sunglasses (default: never)
PITCH = 0.0056
GW, GH = int(2 * VBX / PITCH), int(2 * VBZ / PITCH)
PX = 10
xs_ = (np.arange(GW) + 0.5) * PITCH - VBX
zs_ = (np.arange(GH) + 0.5) * PITCH - VBZ
X, Z = np.meshgrid(xs_, zs_, indexing='xy')


def face(i, fr):
    o = np.zeros_like(X)
    h = happy[i]; b = blink[i]; sm = smile[i]
    for sg in (-1, 1):
        ex, ez = sg * 0.074 + gx[i], 0.010 + gz[i]
        sz = 1.0 + 0.04 * sg * np.clip(hroll[i] / 10, -1, 1)          # tiny asymmetry when the head tilts
        if star[i] > 0.5:                                              # sparkle-star eyes (4-point astroid)
            r_ = 0.040 * (0.8 + 0.2 * star[i])
            e_ = 1 - sstep(0.85, 1.05, (np.abs(X - ex) / r_) ** 0.55 + (np.abs(Z - ez) / r_) ** 0.55)
        elif sg == 1 and wink[i] < 0.5:                                # wink: that eye becomes a happy arc
            rr = np.hypot(X - ex, (Z - (ez - 0.018)) / 1.1)
            e_ = (1 - sstep(0.008, 0.013, np.abs(rr - 0.031))) * sstep(-0.004, 0.004, Z - (ez - 0.018))
        elif h > 0.75:                                                 # ^^ accent
            rr = np.hypot(X - ex, (Z - (ez - 0.018)) / 1.1)
            e_ = (1 - sstep(0.008, 0.013, np.abs(rr - 0.031))) * sstep(-0.004, 0.004, Z - (ez - 0.018))
        else:
            hh = 0.042 * sz * max(b, 0.06) * (0.45 if h > 0.25 else 1.0)   # one squint in-between frame, no cross-fade
            e_ = 1 - sstep(0.92, 1.05, np.hypot((X - ex) / (0.031 * sz), (Z - ez) / hh))
        o = np.maximum(o, e_ * (noeyes[i] < 0.5))
    # mouth: smile line at rest; viseme shapes while talking, corners kept up
    my = -0.062
    v, op = viseme(fr)
    if v is None or v in ('B', 'S'):
        rr = np.hypot(X, Z - (my + 0.012))
        w_ = 0.022 if v != 'B' else 0.018
        mo = (1 - sstep(0.0055, 0.009, np.abs(rr - w_))) * sstep(0.004, -0.004, Z - (my + 0.004 + (0.006 if v == 'B' else 0)))
        if v == 'B':
            mo = np.maximum(mo * 0, (np.abs(Z - my) < 0.0045) * (np.abs(X) < 0.022))     # lips pressed: a flat bar
        mo = mo * (sm if v is None else 1)
    else:
        W_, Hmax = {'O': (0.021, 0.026), 'J': (0.019, 0.011), 'U': (0.014, 0.016), 'R': (0.032, 0.028)}[v]
        hh = 0.005 + Hmax * np.clip(op, 0.45, 1.0)
        if v == 'R':      # big happy open "D" shape: flat top, round bottom
            mo = (1 - sstep(0.9, 1.05, np.hypot(X / W_, (Z - my) / hh))) * sstep(-0.002, 0.002, (my + 0.004) - Z)
            mo = np.maximum(mo, (np.abs(Z - (my + 0.004)) < 0.003) * (np.abs(X) < W_))
        else:
            mo = 1 - sstep(0.9, 1.05, np.hypot(X / W_, (Z - my) / hh))
        for sg in (-1, 1):                                             # little upturned corners keep the smile
            cx = sg * (W_ + 0.007)
            mo = np.maximum(mo, (1 - sstep(0.0025, 0.004, np.hypot(X - cx, Z - (my + 0.006)))) * 0.9)
    return np.clip(np.maximum(o, mo), 0, 1)


XP, ZP = np.meshgrid((np.arange(GW * PX) + 0.5) * PITCH / PX - VBX, (np.arange(GH * PX) + 0.5) * PITCH / PX - VBZ, indexing='xy')
BL = np.zeros_like(XP)
for sg in (-1, 1):                                                 # blush "///"
    for k in range(3):
        bx, bz = sg * 0.100 + (k - 1) * 0.0125, -0.056
        a = math.radians(63); d_ = np.array([math.cos(a), math.sin(a)])
        along = (XP - bx) * d_[0] + (ZP - bz) * d_[1]; across = -(XP - bx) * d_[1] + (ZP - bz) * d_[0]
        BL = np.maximum(BL, (1 - sstep(0.0022, 0.0032, np.abs(across))) * (1 - sstep(0.0105, 0.0125, np.abs(along))))
yy, xx = np.mgrid[0:PX, 0:PX] + 0.5
dot = np.clip(1 - (np.hypot(xx - PX / 2, yy - PX / 2) - PX * 0.33) / 1.0, 0, 1)
TAG = os.environ.get('KAILLI_TAG', '' if SEQ == 1 else f'_s{SEQ}')                 # parallel work: separate blend + face dirs per agent
FD = ROOT + '/build/face' + TAG; os.makedirs(FD, exist_ok=True)
img = bpy.data.images.new('facebuf', GW * PX, GH * PX, alpha=False)
k1 = np.exp(-np.linspace(-2, 2, 11) ** 2); k1 /= k1.sum()
for i, fr in enumerate(clip.bf.astype(int)):
    if fr < 1 or fr > N: continue
    led = np.maximum(face(i, fr), 0.035 + 0.55 * flash[i])          # flash: the whole dot matrix lights up
    big = np.kron(led, np.ones((PX, PX))) * np.tile(dot, (GH, GW))
    glow = big
    for ax in (0, 1): glow = np.apply_along_axis(lambda m: np.convolve(m, k1, 'same'), ax, glow)
    val = np.clip(np.maximum(big + 0.3 * glow, BL * 0.85), 0, 1)
    rgba = np.ones((GH * PX, GW * PX, 4), np.float32); rgba[..., :3] = val[..., None]
    img.pixels.foreach_set(rgba.ravel())
    img.filepath_raw = f'{FD}/face_{fr:04d}.png'; img.file_format = 'PNG'; img.save()


def screen_mat():
    m, t = new_mat('Screen')
    tc = t.n('ShaderNodeTexCoord').outputs['Object']
    sep = t.n('ShaderNodeSeparateXYZ'); t.set(sep, 0, tc)
    uu = t.maprange(sep.outputs['X'], -VBX, VBX, 0, 1, smooth=False)
    vv = t.maprange(sep.outputs['Z'], VC[2] - VBZ, VC[2] + VBZ, 0, 1, smooth=False)
    cmb = t.n('ShaderNodeCombineXYZ'); t.set(cmb, 0, uu); t.set(cmb, 1, vv)
    im = bpy.data.images.load(f'{FD}/face_0001.png'); im.source = 'SEQUENCE'
    tx = t.n('ShaderNodeTexImage'); tx.image = im; tx.extension = 'CLIP'
    tx.image_user.frame_duration = N; tx.image_user.frame_start = 1; tx.image_user.use_auto_refresh = True
    t.set(tx, 'Vector', cmb.outputs[0])
    b = t.n('ShaderNodeBsdfPrincipled'); t.set(b, 'Base Color', rgb('0a0a1c')); t.set(b, 'Roughness', 0.16); t.set(b, 'Specular IOR Level', 0.25)
    t.set(b, 'Coat Weight', 0.35); t.set(b, 'Coat Roughness', 0.05)
    t.set(b, 'Emission Color', PINK); t.set(b, 'Emission Strength', t.math('MULTIPLY', tx.outputs['Color'], 11.0))
    t.link(b, t.n('ShaderNodeOutputMaterial').inputs[0])
    return m


screen.data.materials.append(screen_mat())
gl = bpy.data.lights.new('ScreenGlow', 'AREA'); gl.size = 0.3; gl.size_y = 0.2; gl.shape = 'RECTANGLE'; gl.energy = 6.0; gl.color = (1.0, 0.25, 0.75)
gl.energy = 45.0; gl.size = 0.22; gl.size_y = 0.14
glo = bpy.data.objects.new('ScreenGlow', gl); CH.objects.link(glo)
glo.location = (-0.03, -0.30, 0.40); glo.rotation_euler = (Vector((0.0, -0.40, 0.0)) - Vector(glo.location)).to_track_quat('-Z', 'Y').to_euler()
glo.visible_camera = False; glo.visible_glossy = False
GLOW_RECV = bpy.data.collections.new('GlowReceivers')
pk = bpy.data.lights.new('LedSpill', 'POINT'); pk.energy = 1.2; pk.color = (1.0, 0.31, 0.85); pk.shadow_soft_size = 0.08
pko = bpy.data.objects.new('LedSpill', pk); CH.objects.link(pko); pko.parent = neck; pko.location = (0, FRONT - 0.06, VC[2] - 0.02)
pko.visible_camera = False

# ================================================================== desk scene (like the reference shot)
# SET-DRESSING HOOK: extra props live in src/set_dressing.py (agent A). Called once the desk/mug/papers exist (see below).
EN = bpy.data.collections.new('SET'); coll.children.link(EN)


def link_set(o):
    for c in list(o.users_collection): c.objects.unlink(o)
    EN.objects.link(o); return o


mw, t_ = new_mat('Wood')
tc = t_.n('ShaderNodeTexCoord').outputs['Object']
mp = t_.n('ShaderNodeMapping'); t_.set(mp, 'Vector', tc); mp.inputs['Scale'].default_value = (0.25, 4.0, 1.0)
wv = t_.n('ShaderNodeTexWave'); t_.set(wv, 'Vector', mp.outputs[0]); wv.inputs['Scale'].default_value = 3.0
wv.inputs['Distortion'].default_value = 6.0; wv.inputs['Detail'].default_value = 3.0
nz = t_.noise(mp.outputs[0], 8, 6, 0.6).outputs[0]
col = t_.ramp(t_.math('ADD', t_.math('MULTIPLY', wv.outputs['Fac'], 0.6), t_.math('MULTIPLY', nz, 0.4)),
              [(0, rgb('32200f')), (0.5, rgb('4a2d16')), (1, rgb('603c1f'))])
b = t_.n('ShaderNodeBsdfPrincipled'); t_.set(b, 'Base Color', col); t_.set(b, 'Roughness', 0.42)
t_.set(b, 'Coat Weight', 0.35); t_.set(b, 'Coat Roughness', 0.12)
t_.link(b, t_.n('ShaderNodeOutputMaterial').inputs[0])
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0.4, 0)); desk = link_set(bpy.context.active_object)
desk.scale = (8, 5, 1); desk.data.materials.append(mw)
GLOW_RECV.objects.link(desk); glo.light_linking.receiver_collection = GLOW_RECV
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 2.4, 2.0), rotation=(math.radians(90), 0, 0)); wall = link_set(bpy.context.active_object)
wall.scale = (12, 4.5, 1); wall.data.materials.append(vinyl('Wall', rgb(DECOR['wall']), 0.9, 0, 0, clay=False))

# mug (left) and a stack of paper (right)
mm, tm = new_mat('Stoneware')
vo = tm.n('ShaderNodeTexVoronoi'); tm.set(vo, 'Vector', tm.n('ShaderNodeTexCoord').outputs['Object']); vo.inputs['Scale'].default_value = 160
spk = tm.maprange(vo.outputs['Distance'], 0.08, 0.02)
bm = tm.n('ShaderNodeBsdfPrincipled'); tm.set(bm, 'Base Color', tm.mix(tm.math('MULTIPLY', spk, 0.8), rgb('d9c7a8'), rgb('6e5a44'))); tm.set(bm, 'Roughness', 0.75)
tm.set(bm, 'Coat Weight', 0.0); tm.link(bm, tm.n('ShaderNodeOutputMaterial').inputs[0])
prof = [(0.0, 0.0), (0.15, 0.0), (0.168, 0.012), (0.17, 0.2), (0.17, 0.40), (0.166, 0.418), (0.158, 0.42), (0.152, 0.412), (0.151, 0.40), (0.151, 0.2), (0.15, 0.04), (0.0, 0.035)]
na = 64; nP = len(prof)
LV = np.array([(r * math.cos(a), r * math.sin(a), z) for a in np.linspace(0, 2 * math.pi, na, endpoint=False) for (r, z) in prof])
LF = np.array([(i * nP + j, ((i + 1) % na) * nP + j, ((i + 1) % na) * nP + j + 1, i * nP + j + 1) for i in range(na) for j in range(nP - 1)])
MUG_LOC, MUG_ROT = (-0.62, 0.38), 200.0
CAM_XY = (0.10, -3.75)
a_world = math.atan2(CAM_XY[1] - MUG_LOC[1], CAM_XY[0] - MUG_LOC[0])
a0 = a_world - math.radians(MUG_ROT) - math.radians(4)         # logo centre in mug space, a bit toward the open side
ml, tl = new_mat('MugLogo')
oc = tl.n('ShaderNodeTexCoord').outputs['Object']
vr = tl.n('ShaderNodeVectorRotate'); vr.rotation_type = 'Z_AXIS'; tl.set(vr, 'Vector', oc); vr.inputs['Angle'].default_value = -a0
sp_ = tl.n('ShaderNodeSeparateXYZ'); tl.set(sp_, 0, vr.outputs[0])
ang = tl.math('ARCTAN2', sp_.outputs['Y'], sp_.outputs['X'])
SPAN, Z0L, HL = 1.75, 0.165, 0.105                              # radians of arc, bottom, height (logo 283x114 px)
uu = tl.math('ADD', tl.math('DIVIDE', ang, SPAN), 0.5)
vv = tl.math('DIVIDE', tl.math('SUBTRACT', sp_.outputs['Z'], Z0L), HL)
cm = tl.n('ShaderNodeCombineXYZ'); tl.set(cm, 0, uu); tl.set(cm, 1, vv)
li = tl.n('ShaderNodeTexImage'); li.image = bpy.data.images.load(ROOT + '/build/logo_rgba.png'); li.extension = 'CLIP'
tl.set(li, 'Vector', cm.outputs[0])
outside = tl.maprange(tl.vmath('LENGTH', tl.n('ShaderNodeCombineXYZ', X=sp_.outputs['X'], Y=sp_.outputs['Y'])), 0.160, 0.166)
la = tl.math('MULTIPLY', li.outputs['Alpha'], outside)
vo2 = tl.n('ShaderNodeTexVoronoi'); tl.set(vo2, 'Vector', oc); vo2.inputs['Scale'].default_value = 160
spk2 = tl.maprange(vo2.outputs['Distance'], 0.08, 0.02)
base_c = tl.mix(tl.math('MULTIPLY', spk2, 0.8), rgb('d9c7a8'), rgb('6e5a44'))
bl_ = tl.n('ShaderNodeBsdfPrincipled'); tl.set(bl_, 'Base Color', tl.mix(tl.math('MULTIPLY', la, 0.95), base_c, li.outputs['Color']))
tl.set(bl_, 'Roughness', tl.mix(la, (0.75, 0.75, 0.75, 1), (0.45, 0.45, 0.45, 1)))
tl.link(bl_, tl.n('ShaderNodeOutputMaterial').inputs[0])
mug = mesh_obj('Mug', LV, LF, mats=[ml]); link_set(mug)
mug.modifiers.new('s', 'SUBSURF').render_levels = 2
bpy.ops.mesh.primitive_torus_add(major_radius=0.1, minor_radius=0.025, location=(0.17, 0, 0.22), rotation=(math.radians(90), 0, 0))
hd = link_set(bpy.context.active_object); hd.data.materials.append(mm); hd.scale = (0.9, 1.2, 1); hd.parent = mug
hd.modifiers.new('s', 'SUBSURF').render_levels = 2
mug.location = (MUG_LOC[0], MUG_LOC[1], 0); mug.rotation_euler = (0, 0, math.radians(MUG_ROT))
mp_ = vinyl('Paper', rgb('f4f1ea'), 0.7, 0, 0, clay=False)
for k in range(7):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0.78 + 0.01 * math.sin(k * 2.1), 0.45, 0.006 + k * 0.011))
    o = link_set(bpy.context.active_object); o.scale = (0.75, 0.55, 0.009); o.rotation_euler = (0, 0, math.radians(-12 + 1.5 * math.sin(k * 3.3)))
    o.data.materials.append(mp_); bv = o.modifiers.new('b', 'BEVEL'); bv.width = 0.003

try:
    import set_dressing; set_dressing.build(globals())
except ModuleNotFoundError:
    pass
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = rgb(DECOR['world']); w.node_tree.nodes['Background'].inputs[1].default_value = 0.3


def area(name, loc, target, size, energy, col):
    L = bpy.data.lights.new(name, 'AREA'); L.size = size; L.energy = energy; L.color = col[:3]
    o = bpy.data.objects.new(name, L); coll.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()


area('Key', (-1.7, -1.6, 2.6), (0, 0, 0.4), 3.2, 420, rgb('ffefd8'))
area('Fill', (2.2, -2.4, 1.0), (0, 0, 0.4), 3.5, DECOR['fill'], rgb('fff2e2'))
area('Rim', (1.4, 1.1, 1.5), (0, 0, 0.55), 1.2, 190, rgb(DECOR['rim_col']))
area('Bounce', (0.0, -1.2, 0.02), (0, 0, 0.35), 1.6, 18, rgb('ffe6c4'))
area('Wall', (0, 0.8, 2.6), (0, 2.4, 1.0), 3.0, DECOR['wall_l'][0], rgb(DECOR['wall_l'][1]))

if 'setup_scene' in globals():                            # sequence-specific cameras / light cues
    setup_scene()
else:
    camd = bpy.data.cameras.new('Cam'); camd.lens = 85; camd.sensor_width = 36
    cam = bpy.data.objects.new('Cam', camd); coll.objects.link(cam); sc.camera = cam
    tgt = empty('CamTarget', (0.03, 0, 0.50)); tgt.parent = None
    camd.dof.use_dof = True; camd.dof.focus_object = tgt; camd.dof.aperture_fstop = 2.2
    cons = cam.constraints.new('TRACK_TO'); cons.target = tgt; cons.track_axis = 'TRACK_NEGATIVE_Z'; cons.up_axis = 'UP_Y'
    cy = clip.c((1, -4.75), (10, -4.73), (110, -4.2), (120, -4.19))
    bake(cam, 'location', clip.bf, np.stack([0.10 + 0 * F, cy, 0.30 + clip.drift(0.003, 0.3, 2)], -1))
# decor rim gain applied after the sequence's own light cues (static value or baked keys)
_rim = bpy.data.objects['Rim'].data
if _rim.animation_data and _rim.animation_data.action:
    _ad = _rim.animation_data.action
    for _fc in (getattr(_ad, 'fcurves', None) or [fc for l in getattr(_ad, 'layers', []) for st in l.strips for cb in st.channelbags for fc in cb.fcurves]):
        for _kp in _fc.keyframe_points:
            _kp.co[1] *= DECOR['rim_gain']; _kp.handle_left[1] *= DECOR['rim_gain']; _kp.handle_right[1] *= DECOR['rim_gain']
else:
    _rim.energy *= DECOR['rim_gain']

os.makedirs(ROOT + '/build', exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=ROOT + f'/build/shot{TAG}.blend')
print('SAVED robot v2')
