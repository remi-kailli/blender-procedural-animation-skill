"""Sequence 2: "Moi c'est Octet, l'assistant de Kailli" -- 3 shots, exec()'d inside robot.py globals.
S1 f1-20   medium low angle, fast push-in      : proud, hands on hips ("Moi c'est...")
S2 f21-43  close-up, small orbit               : crouch, hop, arms up "ta-da", star eyes, LED flash, OCTET on the monitor
S3 f44-120 wide, follows him, slow push-in     : hops next to the mug, leans on it (screen-left arm on the rim),
                                                 points at the logo with the other hand, proud, wink
Starts from the last pose of sequence 1 (trimmed at frame 64), so the wave flows into the hands-on-hips.
"""
VS = 9                                   # voice starts on frame 9 (audio offset 8/24 s)
VOICE = 'voice2.wav'
CODE_T0 = 36                             # monitor keeps typing where sequence 1 stopped
# rhubarb timings (s) mapped to the LED mouth shapes: Moi | c'est | Oc | tet | . | l'as | sis | tant | de | Kai | lli
SEG = [(0.01, 0.07, 'B'), (0.07, 0.15, 'U'), (0.15, 0.27, 'R'), (0.27, 0.48, 'J'), (0.48, 0.69, 'O'), (0.69, 0.84, 'J'),
       (0.84, 1.31, 'R'), (1.46, 1.70, 'R'), (1.70, 1.98, 'J'), (1.98, 2.19, 'O'), (2.19, 2.27, 'J'), (2.27, 2.44, 'R'),
       (2.44, 2.79, 'J')]
CUT1, CUT2, CUT3 = 20, 44, 999
t = clip.t
fb = clip.f                              # authored frame per baked sample
s1, s2, s3, s4 = fb < CUT1, (fb >= CUT1) & (fb < CUT2), (fb >= CUT2) & (fb < CUT3), fb >= CUT3

# ------------------------------------------------------------------ cameras (computed first: the head looks into them)
TGT1 = np.array([0.0, 0.0, 0.50])
d1 = clip.c((1, 2.32), (12, 2.18), (20, 2.12), (24, 2.12))                                  # slow eased push-in
th1 = math.radians(-6)
CAM1 = np.stack([TGT1[0] + d1 * math.sin(th1), -d1 * math.cos(th1), 0.14 + 0 * F], -1)
hop = np.maximum(clip.c((1, 0), (22, 0), (23, 0.014), (25, 0.046), (26, 0.050), (27, 0.044), (29, 0.0), (120, 0)), 0)
th2 = np.radians(clip.c((1, -18), (20, -18), (26, -10), (43, 2), (48, 2)))              # small orbit around him
CAM2 = np.stack([1.75 * np.sin(th2), -1.75 * np.cos(th2), 0.34 + 0 * hop], -1)
shake = clip.c((1, 0), (29, 0), (30, 1), (34, 0), (120, 0)) * np.sin(2 * math.pi * 11 * t)      # landing thump
CAM2[:, 2] += 0.004 * shake
# S3: hop next to the mug (mug world (-0.62, 0.38), its centre ends up 0.47 m to his right, see build/solve_s2.py)
MUG_W = np.array([-0.62, 0.38]); YAW_END = -10.0
_a = math.radians(YAW_END); _loc = np.array([-0.452, 0.09])
P_END = MUG_W - np.array([_loc[0] * math.cos(_a) - _loc[1] * math.sin(_a), _loc[0] * math.sin(_a) + _loc[1] * math.cos(_a)])
T0J, T1J = 49.5, 56.5                                                                       # take-off / landing
mv = np.clip((fb - T0J) / (T1J - T0J), 0, 1)                                                # constant speed in the air
RX, RY = P_END[0] * mv, P_END[1] * mv
RKU, RKF = 1.3, 1.3                                                                         # mug arm stretch (solver)
hop2 = np.maximum(0.08 * (1 - ((fb - (T0J + T1J) / 2) / ((T1J - T0J) / 2)) ** 2), 0)            # parabola, 8 cm apex
# S3 (high angle / plongee, from the left): frames him + the mug, slow push-in and a slight drift round to the left
# final pass: reframe finished by f80 (the edit cuts at f85, the wink lands at f75-82)
d3 = clip.c((1, 2.55), (44, 2.55), (58, 2.48), (80, 1.70), (92, 1.62), (120, 1.60))
th3 = np.radians(clip.c((1, -14), (44, -14), (60, -22), (76, -27), (80, -28), (120, -28)))
el3 = np.radians(clip.c((1, 32), (60, 32), (80, 25), (92, 24), (120, 24)))
wfin = clip.c((1, 0), (60, 0), (80, 1), (120, 1))                                          # reframe onto the face + logo
TG3 = np.stack([(1 - wfin) * (-0.20 + 0.75 * RX) + wfin * (RX - 0.16), (1 - wfin) * (0.10 + 0.6 * RY) + wfin * (RY + 0.02),
                0.30 + 0.12 * wfin], -1)
CAM3 = np.stack([TG3[:, 0] + d3 * np.sin(th3) * np.cos(el3), TG3[:, 1] - d3 * np.cos(th3) * np.cos(el3),
                 TG3[:, 2] + d3 * np.sin(el3)], -1)
# S4: low angle, further to the left, slow push-in + slight rise (hero shot for the end + wink)
d4 = clip.c((1, 1.80), (78, 1.80), (120, 1.55)); th4 = math.radians(-32)
TG4 = np.stack([P_END[0] - 0.10 + 0 * F, P_END[1] + 0 * F, 0.44 + 0 * F], -1)
CAM4 = np.stack([P_END[0] + d4 * math.sin(th4), P_END[1] - d4 * math.cos(th4), clip.c((1, 0.09), (78, 0.09), (120, 0.13))], -1)
CAMS = np.where(s1[:, None], CAM1, np.where(s2[:, None], CAM2, np.where(s3[:, None], CAM3, CAM4)))


ROOTXY = np.stack([RX, RY], -1)


def look_yaw(cp):                        # world yaw that faces the camera (0 = facing -Y, + toward +X / screen right)
    d_ = cp[:, :2] - ROOTXY
    return np.degrees(np.arctan2(d_[:, 0], -d_[:, 1]))


def look_pitch(cp, hz=0.55):
    d_ = cp[:, :2] - ROOTXY
    return np.degrees(np.arctan2(hz - cp[:, 2], np.hypot(d_[:, 0], d_[:, 1])))


# ------------------------------------------------------------------ arm poses (solved: build/solve_s2.py, clearance >= 4 mm)
# final pass (HANDS_PLAN 2b/2c): HDAB = less shoulder abduction on HIPS (hands were floating 14 mm off the hips),
# PAB = POINT shoulder Y offset (negative here: + pushed the hand INTO the head, probe)
HDAB = float(os.environ.get('S2_HDAB', '8')); HDABR = float(os.environ.get('S2_HDABR', '15')); PAB = float(os.environ.get('S2_PAB', '-95')); HR_PT = float(os.environ.get('S2_HR', '13'))
P = {'L': dict(REST=((0, -18, 0), (0, -4, 0), (0, 0, -75)), HIPS=((30, -47 + HDAB, -30), (-80, 0, 0), (-40, 0, -60)),
               HERO=((-30, -125, 30), (0, 0, 0), (20, 0, -30)), POINT=((-110, 20 - PAB, 0), (0, 0, 0), (-90, 0, -120))),
     'R': dict(REST=((0, 18, 0), (-6, 4, 0), (0, 0, 66)), HIPS=((30, 54 - HDABR, 30), (-80, 0, 0), (-40, 0, 60)),
               HERO=((-30, 115, -30), (0, 0, 0), (20, 0, 30)), LEAN=((30, 124, 0), (-20, 30, 0), (-78, 0, 60)))}
import json as _json
_E1 = _json.load(open(ROOT + '/build/seq1_end.json'))                     # last frame kept of sequence 1 (f64)
P['L']['WAVE'] = tuple(Quaternion(_E1[k + '_L']) for k in ('Shoulder', 'Elbow', 'Wrist'))
P['R']['END1'] = tuple(Quaternion(_E1[k + '_R']) for k in ('Shoulder', 'Elbow', 'Wrist'))
TRACK = {'L': ['WAVE', 'HIPS', 'HERO', 'REST', 'POINT'], 'R': ['END1', 'HIPS', 'HERO', 'REST', 'LEAN']}
# pose-track position u (integer = pose index); overshoot keys go past the integer, springs add the drag
U = {'L': clip.c((1, 0), (2, -0.06), (6, 0.9), (8, 1.06), (11, 1.0), (21, 1.0), (23, 1.5), (25, 2.08), (27, 1.98),
                 (29, 2.0), (39, 2.0), (45, 2.65), (49, 3.03), (53, 3.0), (56, 3.0), (58, 2.86), (61, 3.75), (63, 4.03), (65, 4.0),
                 (120, 4.0)),
     'R': clip.c((1, 0), (3, 0), (4, -0.08), (8, 0.9), (10, 1.06), (13, 1.0), (21, 1.0), (23, 1.5), (25, 2.08), (27, 1.98),
                 (29, 2.0), (39, 2.0), (43, 2.6), (46, 3.0), (50, 3.45), (53, 3.9), (56, 4.0),
                 (120, 4.0))}

# ------------------------------------------------------------------ body
breath = np.sin(2 * math.pi * t / 1.6)
BODY_HZ, BODY_Z = 2.8, 0.55                    # body springs heavier than head (3.4) and hands (5.0): no uniform jelly
squash = 1 + 0.008 * breath + clip.c(
    (1, 0), (2, -0.02), (6, 0.025), (9, 0.012), (13, 0), (17, 0), (19, -0.03), (21, -0.065), (23, 0.05), (25, 0.03),
    (28, 0.0), (29, -0.055), (31, -0.02), (33, 0.015), (36, 0), (46, 0), (47, -0.03), (49, -0.06), (50, 0.06), (52, 0.03),
    (54, 0), (56, 0), (57, -0.08), (59, 0.03), (62, -0.005), (65, 0), (73, 0), (75, -0.015), (79, 0.01), (83, 0), (120, 0))
pz = spring_(clip.c((1, 0), (2, -0.006), (6, 0.004), (12, 0.003), (17, 0), (19, -0.008), (21, -0.022), (23, 0.004),
                    (28, 0.0), (29, -0.02), (32, 0.0), (46, 0), (47, -0.008), (49, -0.015), (50, 0.004), (53, 0), (56, 0),
                    (57, -0.018), (59, 0.004), (62, 0), (73, 0), (75, 0.003), (79, -0.002), (83, 0), (120, 0)), 3.0, 0.6) \
    + 0.0012 * breath
PXF = -0.02
px = spring_(clip.c((1, 0), (3, 0), (8, 0.01), (17, 0.01), (20, 0), (52, 0), (58, PXF), (120, PXF)), BODY_HZ, BODY_Z) \
    + clip.drift(0.0007, 0.3, 21)
lean = spring_(clip.c((1, 0), (2, 2), (7, -6), (12, -5.5), (17, -5), (19, 3), (21, 6), (24, -5), (27, -4), (29, 4), (32, -1),
                      (36, 0), (46, 0), (48, 4), (49, 5), (51, -3), (55, -2), (57, 5), (60, -2), (63, -2.5), (67, -1), (70, -3),
                      (70, -2.5), (72, 0), (76, -3), (80, -2.5), (120, -2.5)), BODY_HZ, BODY_Z) + clip.drift(0.28, 0.35, 22)
ROLLF = 6.0                                                                                   # leans INTO the mug
roll = spring_(clip.c((1, 0), (3, 0), (8, 4), (17, 4), (20, 0), (44, 0), (47, 0), (52, ROLLF * 0.8), (56, ROLLF), (120, ROLLF)),
               BODY_HZ, BODY_Z) + clip.drift(0.25, 0.3, 23)                                    # + = top to screen R
TWF = -24.0
twist = spring_(clip.c((1, 0), (6, 0), (12, 3), (20, 0), (26, 0), (44, 0), (47, 0), (49, 5), (52, -12), (55, -28), (58, TWF - 1),
                       (62, TWF + 1), (67, TWF), (88, TWF), (120, TWF)), BODY_HZ, BODY_Z) + clip.drift(0.42, 0.25, 24)
ryaw = clip.c((1, -10), (120, -10))
heel = {'R': np.maximum(clip.c((1, 0), (56, 0), (60, 18), (99, 18), (101, 9), (103, 18), (107, 9), (109, 18), (120, 18)), 0),
        'L': np.maximum(clip.c((1, 0), (120, 0)), 0)}
# mug-side leg kicked out to the front-left during the hop (lands that way), toe turned out, heel up + toe taps at the end
fstep = clip.c((1, 0), (50, 0), (55, 1), (120, 1))
FOFF = {'R': np.stack([-0.11 * fstep, -0.09 * fstep, 0 * F], -1), 'L': np.zeros((clip.n, 3))}
FYAW = {'R': -28 * fstep, 'L': 0 * F}

# ------------------------------------------------------------------ head: looks into each shot's camera, at the mug in S3
cam_yaw = look_yaw(CAMS); cam_pitch = look_pitch(CAMS)
mugw = clip.c((1, 0), (44, 0), (46, 1), (52, 1), (55, 0.5), (59, 1), (64, 1), (70, 0), (120, 0))   # looks at the logo on "Kai-", then at us for the wink
LOGO_W = MUG_W + np.array([0.0, -0.17])
_dl = LOGO_W[None] - ROOTXY
mug_yaw = np.degrees(np.arctan2(_dl[:, 0], -_dl[:, 1]))
mug_pitch = np.degrees(np.arctan2(0.55 - 0.22, np.hypot(_dl[:, 0], _dl[:, 1])))
hyaw_mug = np.maximum(mug_yaw + 10 - 0.15 * twist, -32 + 0.85 * twist)                     # neck turn capped, eyes do the rest
hyaw_t = (cam_yaw + 10 - 0.15 * twist) * (1 - mugw) + hyaw_mug * mugw
hpitch_t = cam_pitch * (1 - mugw) + np.minimum(mug_pitch, 10) * mugw + clip.c((1, 0), (3, 0), (7, -6), (16, -5), (19, 0), (24, -4),
                                                     (28, -3), (31, 3), (34, 0), (61, 0), (63, -3), (65, -2), (67, 4), (71, -3), (120, -3))
hroll_t = clip.c((1, _E1['Neck'][1]), (4, _E1['Neck'][1]), (8, 6), (18, 5), (21, 0), (25, -7), (34, -6), (40, 0), (44, 0), (48, 0),
                 (53, 10), (58, 10), (63, HR_PT), (67, HR_PT), (72, 13), (120, 13))   # final pass: head upright while the L arm rises past the ear,
                 # then tilts back toward L (R ear clear of the mug arm) as he turns to us for the wink
# the cut must not show the head swinging: snap the target per shot, springs run inside each shot only
def shot_spring(x, hz, z):
    out = np.zeros_like(x)
    for m in (s1, s2, s3, s4):
        idx = np.where(m)[0]
        if len(idx) == 0: continue
        y = x.copy(); y[:idx[0]] = x[idx[0]]; y[idx[-1] + 1:] = x[idx[-1]]                      # settled at the cut
        out[idx] = spring_(y, hz, z)[idx]
    return out


hyaw = shot_spring(hyaw_t, 3.4, 0.5); hpitch = shot_spring(hpitch_t, 3.6, 0.5); hroll = spring_(hroll_t, 3.2, 0.5)
hyaw_n = hyaw - 0.85 * twist; hpitch_n = hpitch - 0.5 * lean; hroll_n = hroll - 0.3 * roll

# ------------------------------------------------------------------ bake body / legs (same no-slide rig as sequence 1)
bake(root, 'location', clip.bf, np.stack([RX, RY, hop + hop2], -1))
bake(root, 'scale', clip.bf, np.stack([1 + 0 * F, 1 + 0 * F, 1 + 0 * F], -1))
root.rotation_mode = 'XYZ'
bake(root, 'rotation_euler', clip.bf, np.radians(np.stack([0 * F, 0 * F, ryaw], -1)))
psx = 1 / np.sqrt(squash)
bake(pelvis, 'location', clip.bf, np.stack([px, 0 * F, PELZ + pz], -1))
pelvis.rotation_mode = 'XYZ'
bake(pelvis, 'rotation_euler', clip.bf, np.radians(np.stack([lean, roll, twist], -1)))
bake(pelvis, 'scale', clip.bf, np.stack([psx, psx, squash], -1))
neck.rotation_mode = 'XYZ'
bake(neck, 'rotation_euler', clip.bf, np.radians(np.stack([hpitch_n, hroll_n, hyaw_n], -1)))
for s, sg in (('R', -1), ('L', 1)):
    foot[s].rotation_mode = 'XYZ'
    bake(foot[s], 'rotation_euler', clip.bf, np.radians(np.stack([heel[s], 0 * F, FYAW[s]], -1)))
    bake(foot[s], 'location', clip.bf, np.array(PIV[s])[None] + FOFF[s])
    LA, LQ, LS = np.zeros((clip.n, 3)), [], np.zeros((clip.n, 3))
    for i in range(clip.n):
        Mp = Matrix.Translation((px[i], 0, PELZ + pz[i])) @ Euler(np.radians([lean[i], roll[i], twist[i]]).tolist(), 'XYZ').to_matrix().to_4x4() \
            @ Matrix.Diagonal((psx[i], psx[i], squash[i], 1))
        H = Mp @ Vector((sg * 0.104, 0, 0))
        A = Matrix.Translation(Vector(PIV[s]) + Vector(FOFF[s][i])) @ Matrix.Rotation(math.radians(FYAW[s][i]), 4, 'Z') \
            @ Matrix.Rotation(math.radians(heel[s][i]), 4, 'X') @ (Vector((sg * 0.104, 0, ANKZ)) - PIV[s])
        D = H - A; sz = D.length / (PELZ - ANKZ)
        LA[i] = A; LS[i] = (sz ** -0.5, sz ** -0.5, sz)
        LQ.append(Vector((0, 0, 1)).rotation_difference(D.normalized()) @ Quaternion((0, 0, 1), math.radians(0.5 * twist[i])))
    bake(legctl[s], 'location', clip.bf, LA); bake_q(legctl[s], LQ); bake(legctl[s], 'scale', clip.bf, LS)
    bake(shoulder[s], 'location', clip.bf, np.stack([sg * 0.185 + 0 * F, 0 * F, 0.315 + 0.0015 * clip.delay(breath, 3)], -1))

# ------------------------------------------------------------------ arms: pose track + follow-through springs + hanging life
lagT = spring_(twist, 2.2, 0.3) - twist


def track_q(names, poses, u, j):
    qs = [poses[n][j] if isinstance(poses[n][j], Quaternion) else qe(poses[n][j]) for n in names]
    out = []
    for x in u:
        k = int(np.clip(math.floor(x), 0, len(qs) - 2)); w = x - k
        out.append(pose_blend(qs[k], qs[k + 1], w))
    return out


for s in ('L', 'R'):
    u = U[s]
    u_el = spring_(u, 5.0, 0.38); u_wr = spring_(u, 5.0, 0.35)
    q_sh = track_q(TRACK[s], P[s], u, 0); q_el = track_q(TRACK[s], P[s], u_el, 1); q_wr = track_q(TRACK[s], P[s], u_wr, 2)
    near_rest = np.clip(1 - np.abs(u - np.round(u)) * 3, 0, 1) * np.isin(np.round(u), [3] if s == 'L' else [0, 3])   # only when hanging
    sw = (2.5 * lagT * (1 if s == 'L' else -1) + clip.drift(1.0, 0.4, 41 if s == 'L' else 31)) * near_rest
    el_l = (spring_(sw, 3.2, 0.35) - sw) * 0.8
    # hand planted on the rim: the arm (not the hand) absorbs the body's landing / bounce (shoulder drop -> abduct)
    hold = clip.c((1, 0), (53, 0), (55, 1), (120, 1)) if s == 'R' else 0 * F
    comp = np.degrees((0.163 * (1 - squash) - pz) / 0.2) * hold
    bake_q(shoulder[s], [Quaternion((0, 1, 0), math.radians(comp[i])) @ q_sh[i] @ Quaternion((1, 0, 0), math.radians(sw[i]))
                         for i in range(clip.n)])
    bake_q(elbow[s], [q_el[i] @ Quaternion((1, 0, 0), math.radians(el_l[i])) for i in range(clip.n)])
    bake_q(wrist[s], q_wr)

drive = hroll_n + roll + 150 * px; drive_p = hpitch_n + lean - 420 * (hop + hop2)
ant.rotation_mode = 'XYZ'
bake(ant, 'rotation_euler', clip.bf, np.radians(np.stack([(clip.spring(drive_p, 4.5, 0.18) - drive_p) * 2.2,
                                                         (clip.spring(drive, 4.5, 0.18) - drive) * 2.2, 0 * F], -1)))

# ------------------------------------------------------------------ pointing hand (screen-right hand = robot L)
_hp = sdf_obj('HandPoint_L', make_hand(1, False, point=True), (0, 0, -0.04), M_N, wrist['L'], 48, 0.2)
SWAP = 60                                   # swap open -> pointing hand mid-swing (fast + motion blur)
for o_, vis in ((bpy.data.objects['Hand_L'], lambda f: f < SWAP), (_hp, lambda f: f >= SWAP)):
    for f_ in (1, SWAP - 1, SWAP, 120):
        o_.hide_render = not vis(f_); o_.keyframe_insert('hide_render', frame=f_)
    for kp in o_.animation_data.action.fcurves[0].keyframe_points if hasattr(o_.animation_data.action, 'fcurves') else []:
        kp.interpolation = 'CONSTANT'

KU = {'L': clip.c((1, 1), (21, 1), (24, 1.15), (28, 1.15), (31, 1), (57, 1), (60, 1.2), (62, 1.12), (64, 1.15), (66, 1.2),
                 (70, 1.15), (120, 1.15)),
      'R': clip.c((1, 1), (21, 1), (24, 1.15), (28, 1.15), (31, 1), (46, 1), (52, RKU), (120, RKU))}
KF = {'L': clip.c((1, 1), (21, 1), (24, 1.15), (28, 1.15), (31, 1), (57, 1), (60, 1.55), (62, 1.4), (64, 1.45), (66, 1.58),
                 (70, 1.45), (120, 1.45)),
      'R': clip.c((1, 1), (21, 1), (24, 1.15), (28, 1.15), (31, 1), (46, 1), (52, RKF), (120, RKF))}
for s in ('L', 'R'):
    ku, kf = np.maximum(KU[s], 0.9), np.maximum(KF[s], 0.9)
    bake(bpy.data.objects['UpperArm_' + s], 'scale', clip.bf, np.stack([1 + 0 * F, 1 + 0 * F, ku], -1))
    bake(bpy.data.objects['Forearm_' + s], 'scale', clip.bf, np.stack([1 + 0 * F, 1 + 0 * F, kf], -1))
    bake(elbow[s], 'location', clip.bf, np.stack([0 * F, 0 * F, -UA * ku], -1))
    bake(bpy.data.objects['Cuff_' + s], 'location', clip.bf, np.stack([0 * F, 0 * F, CUFF_Z * (kf - 1)], -1))
    bake(wrist[s], 'location', clip.bf, np.stack([0 * F, 0 * F, (CUFF_Z - 0.006) * kf], -1))

# ------------------------------------------------------------------ face timing
blink = clip.c((1, 1), (41, 1), (42, 0.08), (44, 0.08), (45, 1), (115, 1), (116, 0.06),
               (118, 0.06), (119, 1), (120, 1))
happy = clip.c((1, 1), (3, 1), (4, 0.5), (5, 0), (120, 0))                                   # ^^ carried over the cut
smile = clip.c((1, 1), (120, 1))
star = clip.c((1, 0), (24, 0), (25, 1), (37, 1), (38, 0), (120, 0))
wink = clip.c((1, 1), (74, 1), (75, 0), (81, 0), (82, 1), (120, 1))       # final pass: on "Kailli", before the f85 cut
flash = 0 * F                                                                              # no LED flash
gx = clip.c((1, 0.0015), (43, 0.0015), (44, -0.017), (53, -0.017), (55, -0.006), (58, -0.024), (63, -0.024), (67, 0.0015),
            (109, 0.0015), (110, 0.009), (120, 0.009))
gz = clip.c((1, 0.0), (43, 0.0), (44, -0.006), (53, -0.006), (55, 0.0), (58, -0.014), (63, -0.014), (67, 0.0), (120, 0.0))


# ------------------------------------------------------------------ cameras, cuts, light cues (called after set + lights)
def setup_scene():
    def cam_obj(name, lens, fstop, pos, tgt_xyz, focus):
        cd = bpy.data.cameras.new(name); cd.lens = lens; cd.sensor_width = 36
        co = bpy.data.objects.new(name, cd); coll.objects.link(co)
        tg = empty(name + 'Tgt', (0, 0, 0)); tg.parent = None
        bake(co, 'location', clip.bf, pos); bake(tg, 'location', clip.bf, tgt_xyz)
        c_ = co.constraints.new('TRACK_TO'); c_.target = tg; c_.track_axis = 'TRACK_NEGATIVE_Z'; c_.up_axis = 'UP_Y'
        cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
        bake(cd, 'dof.focus_distance', clip.bf, focus)
        return co
    head_w = np.stack([RX, RY, 0.53 + hop + hop2], -1)
    T1 = np.tile(TGT1, (clip.n, 1)) + np.stack([0 * F, 0 * F, 0.3 * hop], -1)
    c1 = cam_obj('CamS1', 60, 2.8, CAM1, T1, np.linalg.norm(CAM1 - head_w, axis=1))
    T2 = np.stack([0 * F, 0 * F, 0.57 + 0.2 * hop], -1)
    c2 = cam_obj('CamS2', 45, 2.8, CAM2, T2, np.linalg.norm(CAM2 - head_w, axis=1))
    c3 = cam_obj('CamS3', 42, 2.8, CAM3, TG3, np.linalg.norm(CAM3 - head_w, axis=1))
    sc.camera = c1
    for f_, c_ in ((1, c1), (CUT1, c2), (CUT2, c3)):
        m = sc.timeline_markers.new(c_.name, frame=f_); m.camera = c_
    g_ = bpy.data.objects["ScreenGlow"]; g0 = np.array(g_.location); g_.data.energy *= 0.45
    bake(g_, 'location', clip.bf, np.stack([g0[0] + RX, g0[1] + RY, g0[2] + 0 * F], -1))
    # light cues kept minimal on purpose (no LED flash, no lamp flicker, no glint): only a gentle rim swell in S1
    bake(bpy.data.objects['Rim'].data, 'energy', clip.bf, clip.c((1, 190), (6, 190), (16, 240), (44, 240), (52, 200), (120, 200)))

    # "OCTET" splash on the monitor: navy panel + orange letters, pops on the name
    if 'Monitor' in bpy.data.objects:
        mon = bpy.data.objects['Monitor']
        sp = empty('OctetSplash', (0, -0.040, 0.60)); sp.parent = mon
        pm, tp = new_mat('SplashPanel'); e1 = tp.n('ShaderNodeEmission'); tp.set(e1, 'Color', rgb('141b3d')); tp.set(e1, 'Strength', 1.0)
        tp.link(e1, tp.n('ShaderNodeOutputMaterial').inputs[0])
        panel = mesh_obj('SplashPanelM', [(-0.40, 0, -0.25), (0.40, 0, -0.25), (0.40, 0, 0.25), (-0.40, 0, 0.25)], [(0, 1, 2, 3)],
                         mats=[pm]); link_set(panel); panel.parent = sp
        tm_, tt_ = new_mat('SplashText'); e2 = tt_.n('ShaderNodeEmission'); tt_.set(e2, 'Color', rgb('ff8a1f')); tt_.set(e2, 'Strength', 4.0)
        tt_.link(e2, tt_.n('ShaderNodeOutputMaterial').inputs[0])
        for txt, z_, size, mat in (('OCTET', 0.02, 0.17, tm_), ('assistant · kAIlli', -0.12, 0.05, tm_)):
            cu = bpy.data.curves.new('Txt' + txt[:3], 'FONT'); cu.body = txt; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
            cu.extrude = 0.002; cu.materials.append(mat)
            to = bpy.data.objects.new('Txt' + txt[:3], cu); EN.objects.link(to); to.parent = sp
            to.location = (0, -0.003, z_); to.rotation_euler = (math.radians(90), 0, 0)
        scl = np.maximum(clip.c((1, 0), (23, 0), (25, 1.15), (27, 0.96), (29, 1.0), (84, 1.0), (87, 1.05), (90, 0), (120, 0)), 0.0001)
        bake(sp, 'scale', clip.bf, np.stack([scl, scl, scl], -1))


# ------------------------------------------------------------------ final pass hands (HANDS_PLAN 2c): pointing hand aimed in
# pelvis space -- index up/out (out of the ear), palm forward-in (toward CamS3), thumb level toward the head (no "horn");
# world rate-limited swap
import sys as _sys; _sys.path.insert(0, SRC); import hands as _H
_H.aim_track(bpy.context.scene, wrist['L'], 'L', [(62, 92, os.environ.get('S2_PALM', 'fwd+0.5*in_L'), os.environ.get('S2_FING', 'up+0.4*out_L'), 'Pelvis', 3)],
             max_deg=40, frames=[int(x) for x in clip.bf], window=(56, 70), bake_q=bake_q, space='world', max_dev=70)
