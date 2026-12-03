"""Sequence 4 (LAST): "Si tu veux toi aussi savoir generer des videos comme celle-ci, contacte-moi !" -- 3 shots,
exec()'d inside robot.py globals (KAILLI_SEQ=4). Copied from acting_seq3.py (same rig, springs, swaps, glasses, banner).
Starts on the last pose of sequence 3 (build/seq3_end.json: FLEX fist + bicep ball, L hand on the hip, pixel shades on).
Voice 4 at VS = 8 (audio offset 7/24 s). Whispered 0.12-3.12 s = f11-83, silence f83-93, SHOUTED "contacte-moi !"
3.56-4.28 s = f93-111 (con 93-97 | tac 98-100 | te 102-104 | m 104-105 | MOI 106-111). Sequence length NS = 144 (6.0 s).

BEAT SHEET (builder v1)
 frames   time        action (golden poses = G)                                         camera
 A 1-23   0.00-0.96   f1-3 = seq-3 end (flex, shades). f3-9 "pfff": the bicep deflates    CamA = the seq-3 end camera (wide
                      with a wobble, shoulders slump, puff mouth. f6-13 the flex arm      frontal, 2.9 m, 45 mm) that starts
                      unwinds, fist -> open hand at f9; head toss f8-12 flips the shades  a slow push-in (-> 2.25 m, 55 mm):
                      UP onto the forehead (eyes back on f11, squinting, mischievous).    the hero shot turns intimate.
                      f12-23 leans toward the camera, hand to the corner of the mouth,
                      eyes dart left / right (nobody listening?). Whisper starts f11.
 B 24-92  0.96-3.79   G1 'secret' pose: hand beside the visor corner (whisper hand),     CamB macro close-up 3/4 from the
          whisper     body leaning in, twisted to the lens, squinted eyes, small nods on  hand side (th -16, 1.18 -> 1.02 m,
                      "veux"/"toi"/"vidéos"; one more glance f42-48; blink f58.           50 mm, f/2): slow confidential
                      f83-92 ANTICIPATION in the silence: hand leaves the mouth, eyes     drift; f80-92 creeps closer (0.92)
                      wide open, inhale (lean back + crouch -9 %).                         = tension before the shout.
 C 93-144 3.83-6.00   CUT on "con": he springs up (10 cm hop f93-103), L arm shoots out   CamC low hero angle from the pointing
          "contacte-  POINTING at the lens (HandPoint_L, f95), R hand lands on the hip,   side (th +36, z 0.20, 24 mm, 0.75 m)
           moi !"     star eyes f96-114, monitor types "CONTACT / > kAIlli !". f103      = CRASH PULL-BACK to 1.6 m / 30 mm
                      lands (squash), G2 f108-144: pointing at the viewer, hand on hip,  f93-106 (ease-out), then a slow
                      shades on the forehead, wink f121-127, smile, breathing.           final drift in: last image of film.
New objects (created here, sequences 1-3 untouched): HandFist_R / FistPivot_R, HandPoint_L, 'Bicep' shape key, DealGlasses /
DealShine, MonBanner (seq-3 text, kept until f94) + MonBanner4 ("CONTACT / > kAIlli !", typed from f95).
Arm poses: WHISPER (R) and POINT (L) solved by build/solve_s4.py (analytic chain, head/body SDF), HIPS from sequence 3.
"""
import json as _json
VS = 8                                   # voice starts on frame 8 (audio offset 7/24 s)
VOICE = 'voice4.wav'
NS = 144                                 # frames rendered for this sequence
CODE_T0 = 52                             # monitor keeps typing further down the file than sequence 3
# whisper: small shapes on the envelope (no big 'R'); shout: big shapes. (-0.17, -0.02) = the 'pfff' puff of the deflating bicep
SEG = [(-0.17, -0.02, 'U'),
       (0.12, 0.27, 'J'), (0.34, 0.46, 'O'), (0.48, 0.64, 'U'), (0.72, 0.90, 'O'), (0.96, 1.10, 'J'), (1.12, 1.30, 'J'),   # si tu veux toi aussi
       (1.44, 1.56, 'J'), (1.56, 1.70, 'O'), (1.76, 1.86, 'J'), (1.88, 1.98, 'J'), (2.04, 2.18, 'J'),                   # savoir generer des
       (2.26, 2.40, 'O'), (2.40, 2.62, 'O'), (2.68, 2.78, 'O'), (2.78, 2.86, 'B'), (2.88, 3.00, 'O'), (3.00, 3.12, 'J'), # videos comme celle-ci
       (3.56, 3.71, 'O'), (3.74, 3.84, 'R'), (3.86, 3.90, 'J'), (3.90, 4.02, 'J'), (4.02, 4.07, 'B'), (4.07, 4.26, 'R'), (4.26, 4.32, 'U')]
CUT1, CUT2 = 24, 93
t = clip.t
fb = clip.f
s1, s2, s3 = fb < CUT1, (fb >= CUT1) & (fb < CUT2), fb >= CUT2
_E3 = _json.load(open(ROOT + '/build/seq3_end.json'))                     # last frame of sequence 3 (f108)

# ------------------------------------------------------------------ root: where sequence 3 landed; one hop on the shout
MUG_W = np.array([-0.62, 0.38])
_a = math.radians(-10.0); _loc = np.array([-0.452, 0.09])
P0 = MUG_W - np.array([_loc[0] * math.cos(_a) - _loc[1] * math.sin(_a), _loc[0] * math.sin(_a) + _loc[1] * math.cos(_a)])
P1 = P0 + np.array([0.20, -0.05])
RX, RY = P1[0] + 0 * F, P1[1] + 0 * F
T0J, T1J = 93.0, 103.0                                                    # 10 frames of flight
hop = np.maximum(0.10 * (1 - ((fb - (T0J + T1J) / 2) / ((T1J - T0J) / 2)) ** 2), 0)
ryaw = 0 * F
ROOTXY = np.stack([RX, RY], -1)

# ------------------------------------------------------------------ cameras
# A: the sequence-3 end camera (th -8, 2.9 m, 45 mm, z 0.55) starts a slow push-in
thA = math.radians(-8)
dA = clip.c((1, 2.9), (4, 2.9), (23, 2.25), (40, 2.2))
TGA = np.stack([RX + clip.c((1, -0.07), (4, -0.07), (23, -0.04), (40, -0.04)), RY + 0 * F, clip.c((1, 0.47), (4, 0.47), (23, 0.50), (40, 0.50))], -1)
CAMA = np.stack([RX + dA * math.sin(thA), RY - dA * math.cos(thA), clip.c((1, 0.55), (4, 0.55), (23, 0.53), (40, 0.53))], -1)
LENSA = clip.c((1, 45), (4, 45), (23, 55), (40, 55))
# B: macro close-up from the whisper-hand side, slow confidential drift, creeps closer in the silence
thB = np.radians(clip.c((1, -16), (24, -16), (80, -11), (92, -10), (150, -10)))
dB = clip.c((1, 1.50), (24, 1.50), (80, 1.36), (92, 1.26), (150, 1.26))   # final pass P2: wider again (whisper hand read)
TGB = np.stack([RX - 0.06 + 0 * F, RY - 0.05 + 0 * F, clip.c((1, 0.44), (24, 0.44), (80, 0.44), (92, 0.43), (150, 0.43))], -1)
CAMB = np.stack([TGB[:, 0] + dB * np.sin(thB), TGB[:, 1] - dB * np.cos(thB), clip.c((1, 0.53), (24, 0.53), (80, 0.51), (92, 0.49), (150, 0.49))], -1)
# C: low hero angle from the pointing side, crash pull-back then slow drift in
thC = np.radians(clip.c((1, 36), (93, 36), (106, 43), (150, 47)))   # v2: arm read in 3/4   # index ~25 deg off the lens axis: pointing reads in 3/4
dC = clip.c((1, 0.75), (93, 0.75), (97, 1.35), (102, 1.75), (106, 1.94), (120, 1.90), (144, 1.84), (150, 1.83))   # final pass P1: whole robot + CONTACT text
TGC = np.stack([RX + clip.c((1, 0.20), (93, 0.20), (106, 0.35), (150, 0.35)), RY + clip.c((1, 0.15), (93, 0.15), (106, 0.25), (150, 0.25)),
                clip.c((1, 0.48), (93, 0.48), (106, 0.44), (150, 0.44)) + 0.5 * hop], -1)
CAMC = np.stack([RX + dC * np.sin(thC), RY - dC * np.cos(thC), clip.c((1, 0.20), (93, 0.20), (106, 0.24), (150, 0.25))], -1)
LENSC = clip.c((1, 24), (93, 24), (106, 28), (150, 28))   # final pass P1 (build/frame_c.py: robot y .14-.87, banner x .74-.93 @f120)
CAMS = np.where(s1[:, None], CAMA, np.where(s2[:, None], CAMB, CAMC))


def look_yaw(cp):
    d_ = cp[:, :2] - ROOTXY
    return np.degrees(np.arctan2(d_[:, 0], -d_[:, 1]))


def look_pitch(cp, hz=0.55):
    d_ = cp[:, :2] - ROOTXY
    return np.degrees(np.arctan2(hz - cp[:, 2], np.hypot(d_[:, 0], d_[:, 1])))


# ------------------------------------------------------------------ arm poses
# HIPS from sequence 3; WHISPER (R) / POINT (L) from build/solve_s4.py (whisper 6 8 0 1.4 1.25 -> hand 3 cm off the head,
# palm toward the mouth; point -4 -6 0 1.15 1.2 -> index toward the low camera, hand 10 cm under the head)
P = {'L': dict(HIPS=((-19.2, -72, 17.4), (-26.2, 57.1, -54.5), qe((22.4, 75.4, 76.6)) @ qe((-5, 5, 10)) @ qe((0, 0, 180))),
               POINT=(Quaternion((-0.4169, 0.59055, -0.48793, -0.48925)), Quaternion((0.99631, -0.08583, 0.0, 0.0)), (-15, 0, 90))),   # v2: solve_s4 point -4 -6 0 1.3 1.3 (S4_DT .03,-.05,.01, palm down, straight)
     'R': dict(HIPS=((-19.2, 72, -17.4), (-26.2, -57.1, 54.5), qe((22.4, -75.4, -76.6)) @ qe((-5, -5, -10)) @ qe((0, 0, 180))),
               WHISPER=(Quaternion((0.57358, -0.81915, 0.0, 0.0)), Quaternion((0.99619, -0.08716, 0.0, 0.0)), (-15, 30, 60)))}
# MID (L): the pointing pose swung 60 deg out to the side (about Z) -- the direct hip -> point slerp went down through the
# belly (probe -37 mm at f95); hip -> MID -> POINT goes around the outside
P['L']['MID'] = (Quaternion((0, 0, 1), math.radians(35)) @ P['L']['POINT'][0], P['L']['POINT'][1], P['L']['POINT'][2])
# final pass (HANDS_PLAN 4b): pointing arm swung out so the index leaves the body outline seen from CamC
P['L']['POINT'] = (Quaternion((0, 0, 1), math.radians(float(os.environ.get('POINT_OUT', '18')))) @ P['L']['POINT'][0], P['L']['POINT'][1], P['L']['POINT'][2])
for s in ('L', 'R'):
    P[s]['END3'] = tuple(Quaternion(_E3[k + '_' + s]) for k in ('Shoulder', 'Elbow', 'Wrist'))
TRACK = {'L': ['END3', 'MID', 'POINT'], 'R': ['END3', 'WHISPER', 'HIPS']}
U = {'L': clip.c((1, 0), (91, 0), (92, 0.05), (93, 0.4), (94, 0.95), (95, 1.5), (96, 1.9), (97, 2.06), (100, 1.98), (103, 2.0), (150, 2.0)),   # leaves the hip once abducted
     'R': clip.c((1, 0), (7, 0), (10, 0.45), (13, 1.05), (16, 0.99), (19, 1.0), (84, 1.0), (89, 1.25), (92, 1.32), (97, 1.7),
                 (101, 2.03), (104, 2.0), (150, 2.0))}

# ------------------------------------------------------------------ body
breath = np.sin(2 * math.pi * t / 1.6)
BODY_HZ, BODY_Z = 2.8, 0.55
_PL = _E3['Pelvis']
squash = 1 + 0.008 * breath + clip.c(
    (1, _PL[2][2] - 1 - 0.008 * breath[0]), (3, 0), (5, -0.045), (8, -0.03), (11, 0.01), (14, 0), (84, 0), (87, -0.08), (90, -0.12), (92, -0.12),
    (93, 0.08), (96, 0.04), (101, 0), (103, -0.08), (106, 0.02), (109, -0.005), (112, 0), (150, 0))
pz = spring_(clip.c((1, 0), (3, 0), (5, -0.012), (9, -0.006), (12, 0), (84, 0), (87, -0.014), (90, -0.028), (92, -0.028), (93, 0.004), (101, 0),
                    (103, -0.022), (106, 0.004), (109, 0), (150, 0)), 3.0, 0.6) + 0.0012 * breath
px = spring_(clip.c((1, _PL[0][0]), (5, _PL[0][0]), (14, 0), (150, 0)), BODY_HZ, BODY_Z) + clip.drift(0.0007, 0.3, 41)
lean = spring_(clip.c((1, _PL[1][0]), (3, _PL[1][0]), (6, 3), (9, -2), (12, -5), (18, 6), (24, 7), (60, 8), (80, 7), (86, -3),
                      (92, -7), (93, 2), (97, 8), (103, 9), (108, 4), (150, 4)), BODY_HZ, BODY_Z) + clip.drift(0.3, 0.35, 42)
roll = spring_(clip.c((1, _PL[1][1]), (4, _PL[1][1]), (12, 1), (24, 1), (84, 1), (93, 0), (100, -3), (108, -2), (150, -2)),
               BODY_HZ, BODY_Z) + clip.drift(0.25, 0.3, 43)
twist = spring_(clip.c((1, _PL[1][2]), (5, _PL[1][2]), (14, -6), (24, -11), (84, -11), (92, -4), (96, 5), (103, 0), (150, -1)),
                BODY_HZ, BODY_Z) + clip.drift(0.4, 0.25, 44)          # B: whole body turned to the lens (head stays clear of the hand)
heel = {'R': 0 * F, 'L': 0 * F}
FOFF = {'R': np.zeros((clip.n, 3)), 'L': np.zeros((clip.n, 3))}
FYAW = {'R': 0 * F, 'L': 0 * F}

# ------------------------------------------------------------------ head
cam_yaw = look_yaw(CAMS); cam_pitch = np.clip(look_pitch(CAMS), -14, 12)
_N3 = _E3['Neck']
h0 = dict(p=_N3[0] + 0.5 * _PL[1][0], r=_N3[1] + 0.3 * _PL[1][1], y=_N3[2] + 0.85 * _PL[1][2])
w0 = clip.c((1, 1), (3, 1), (7, 0), (150, 0))
# eyes dart screen-left then screen-right (nobody listening?) f15-24, again f42-48 (eyes first, head follows a little)
dart = clip.c((1, 0), (14, 0), (16, -1), (19, -1), (20, 1), (23, 1), (25, 0), (42, 0), (43, 1), (47, 1), (48, 0), (150, 0))
hyaw_t = (1 - w0) * (cam_yaw - ryaw + 7 * dart) + w0 * h0['y']
hpitch_t = (1 - w0) * (cam_pitch + clip.c((1, 0), (7, 0), (9, -16), (12, -10), (15, 4), (20, 2), (150, 2))) + w0 * h0['p']   # head toss f8-12
hroll_t = (1 - w0) * clip.c((1, 12), (8, 12), (12, 4), (20, 6), (93, 6), (98, -6), (106, -9), (120, -8), (150, -8)) + w0 * h0['r']


def shot_spring(x, hz, z):
    out = np.zeros_like(x)
    for m in (s1, s2, s3):
        idx = np.where(m)[0]
        y = x.copy(); y[:idx[0]] = x[idx[0]]; y[idx[-1] + 1:] = x[idx[-1]]
        out[idx] = spring_(y, hz, z)[idx]
    return out


hyaw = shot_spring(hyaw_t, 3.4, 0.5); hpitch = shot_spring(hpitch_t, 3.6, 0.5); hroll = spring_(hroll_t, 3.2, 0.5)
hyaw_n = hyaw - 0.85 * twist; hpitch_n = hpitch - 0.5 * lean; hroll_n = hroll - 0.3 * roll
# whisper: neck held near the solved pose (pitch 6, roll 8 away from the hand, yaw >= 0 = away from the hand)
wW = clip.c((1, 0), (12, 0), (17, 1), (84, 1), (90, 0), (150, 0))
nod = clip.c((1, 0), (24, 0), (28, 6), (33, -1), (35, 0), (37, 0), (41, 5.5), (46, 0), (63, 0), (67, 6), (72, -1), (74, 0), (150, 0))   # v2: 8 deg put the R cuff on the head (probe 0 mm)
hpitch_n = (1 - wW) * hpitch_n + wW * spring_(6 + nod, 4, 0.5)
hroll_n = (1 - wW) * hroll_n + wW * 8
hyaw_n = (1 - wW) * hyaw_n + wW * spring_(np.maximum(7 * dart, -2) + 1, 3.4, 0.5)

# ------------------------------------------------------------------ bake body / legs (same no-slide rig)
bake(root, 'location', clip.bf, np.stack([RX, RY, hop], -1))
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


# ------------------------------------------------------------------ arms: pose track + follow-through springs
def track_q(names, poses, u, j):
    qs = [poses[n][j] if isinstance(poses[n][j], Quaternion) else qe(poses[n][j]) for n in names]
    out = []
    for x in u:
        k = int(np.clip(math.floor(x), 0, len(qs) - 2)); w = x - k
        out.append(pose_blend(qs[k], qs[k + 1], w))
    return out


for s in ('L', 'R'):
    u = U[s]
    u_el = spring_(u, 5.0, 0.38) if s == "R" else spring_(u, 9.0, 0.6); u_wr = spring_(u, 5.0, 0.35) if s == "R" else np.minimum(u, clip.c((1, 0), (92, 0), (93, 0.2), (94, 0.85), (95, 1.0), (97, 2.06), (150, 2.06)))   # v2: hip->point wrist turn spread over f93-96   # L wrist: 1 frame late, no spring (probe f93-95)
    q_sh = track_q(TRACK[s], P[s], u, 0); q_el = track_q(TRACK[s], P[s], u_el, 1); q_wr = track_q(TRACK[s], P[s], u_wr, 2)
    if s == 'R':   # R hand reaches the hip at u = 2: abduct with the landing squash; lifted out while it travels (belly)
        inhip = np.clip(1 - np.abs(u - 2.0) * 2, 0, 1)
        clear_ = clip.c((1, 0), (88, 0), (92, 8), (96, 16), (100, 8), (103, 3), (106, 1.5), (150, 1.5))   # +1.5 deg: landing squash pushed the mitten 2 mm in
        ex = 45 * np.maximum(0, 1.0 - squash + 0.008 * breath) * inhip + clear_
    else:          # L hand on the hip at u = 0 until the shout
        inhip = np.clip(1 - np.abs(u) * 2, 0, 1)
        ex = -(45 * np.maximum(0, 1.0 - squash + 0.008 * breath) * inhip + clip.c((1, 0), (91, 0), (92, 10), (93, 20), (94, 12), (95, 0), (150, 0)))   # probe: hip->point slerp crossed the belly
    bake_q(shoulder[s], [Quaternion((0, 1, 0), math.radians(ex[i])) @ q_sh[i] for i in range(clip.n)])
    bake_q(elbow[s], q_el)
    bake_q(wrist[s], q_wr)

drive = hroll_n + roll + 150 * px; drive_p = hpitch_n + lean - 420 * hop
ant.rotation_mode = 'XYZ'
bake(ant, 'rotation_euler', clip.bf, np.radians(np.stack([(clip.spring(drive_p, 4.5, 0.18) - drive_p) * 2.2,
                                                         (clip.spring(drive, 4.5, 0.18) - drive) * 2.2, 0 * F], -1)))

# arm stretch: flex values at f1 (x1.45 / x1.2), whisper x1.4 / x1.25, hip x1.0; pointing arm x1.15 / x1.2
KU = {'L': clip.c((1, 1.0), (93, 1.0), (97, 1.33), (100, 1.3), (150, 1.3)),
      'R': clip.c((1, 1.45), (6, 1.45), (13, 1.4), (88, 1.4), (100, 1.0), (150, 1.0))}
KF = {'L': clip.c((1, 1.0), (93, 1.0), (97, 1.33), (100, 1.3), (150, 1.3)),
      'R': clip.c((1, 1.2), (6, 1.2), (13, 1.25), (88, 1.25), (100, 1.0), (150, 1.0))}
for s in ('L', 'R'):
    ku, kf = np.maximum(KU[s], 0.9), np.maximum(KF[s], 0.9)
    bake(bpy.data.objects['UpperArm_' + s], 'scale', clip.bf, np.stack([1 + 0 * F, 1 + 0 * F, ku], -1))
    bake(bpy.data.objects['Forearm_' + s], 'scale', clip.bf, np.stack([1 + 0 * F, 1 + 0 * F, kf], -1))
    bake(elbow[s], 'location', clip.bf, np.stack([0 * F, 0 * F, -UA * ku], -1))
    bake(bpy.data.objects['Cuff_' + s], 'location', clip.bf, np.stack([0 * F, 0 * F, CUFF_Z * (kf - 1)], -1))
    bake(wrist[s], 'location', clip.bf, np.stack([0 * F, 0 * F, (CUFF_Z - 0.006) * kf], -1))


# ------------------------------------------------------------------ hand swaps (fast moves + motion blur hide the swap)
def swap(o_old, o_new, f_sw):
    for o_, vis in ((o_old, lambda f: f < f_sw), (o_new, lambda f: f >= f_sw)):
        for f_ in (1, f_sw - 1, f_sw, 150):
            o_.hide_render = not vis(f_); o_.keyframe_insert('hide_render', frame=f_)


_hp = sdf_obj('HandPoint_L', make_hand(1, False, point=True), (0, 0, -0.04), M_N, wrist['L'], 48, 0.2)
swap(bpy.data.objects['Hand_L'], _hp, 95)   # v2: 93 put the index into the head at f94 (probe -26 mm)                    # open hand on the hip -> pointing index, mid-thrust
# hands pass: the hip -> point wrist turn was 168 deg in ONE frame (f94, audit build/hand_audit.py). src/hands.aim_track
# rate-limits it to HANDS_MAXDEG deg/frame on f90-104 (shortest path, lagging = overlapping action under the thrust blur)
import sys as _sys; _sys.path.insert(0, SRC); import hands as _H
_H.aim_track(bpy.context.scene, wrist['L'], 'L', [], max_deg=float(os.environ.get('HANDS_MAXDEG', '60')),
             frames=list(clip.bf), window=(90, 104), bake_q=bake_q, space=os.environ.get('HANDS_SPACE', 'world'),
             max_dev=float(os.environ.get('HANDS_MAXDEV', '70')))


def make_fist(inward):
    """tight cartoon fist (same as sequence 3)"""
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


FISTP = empty('FistPivot_R', (0, 0, 0), wrist['R'])
_fist = sdf_obj('HandFist_R', make_fist(-1), (0, 0, -0.04), M_N, FISTP, 48, 0.2)
swap(_fist, bpy.data.objects['Hand_R'], 9)                   # fist (end of seq 3) -> open hand while the arm unwinds
FSC = clip.c((1, 1.3), (6, 1.3), (8, 1.1), (150, 1.1))
bake(FISTP, 'scale', clip.bf, np.stack([FSC, FSC, FSC], -1))

# ------------------------------------------------------------------ bicep: same ball shape key, deflates with a 'pfff'
_ua = bpy.data.objects['UpperArm_R']
_ua.shape_key_add(name='Basis'); _bk = _ua.shape_key_add(name='Bicep', from_mix=False); _bk.slider_max = 1.5
_co = np.array([v.co[:] for v in _ua.data.vertices])


def _ball_key(co, dx=0.3, dy=-0.95, zc=-0.045, off=0.03, rb=0.048, ez=0.85, k=0.008):
    r0 = np.hypot(co[:, 0], co[:, 1]) + 1e-9; n = co[:, :2] / r0[:, None]
    d = np.array([dx, dy]) / np.hypot(dx, dy); C = d * off
    s2 = 1 - ((co[:, 2] - zc) / (rb * ez)) ** 2
    nc = n @ C; disc = nc ** 2 - (C @ C - rb * rb * s2)
    ok = (s2 > 0) & (disc > 0)
    rb_far = np.where(ok, nc + np.sqrt(np.maximum(disc, 0)), -1.0)
    h = np.clip(0.5 + 0.5 * (rb_far - r0) / k, 0, 1)
    rn = np.where(ok, np.maximum(r0 + (rb_far - r0) * h + k * h * (1 - h), r0), r0)
    return np.concatenate([n * rn[:, None], co[:, 2:3]], 1)


_new = _ball_key(_co)
_bk.data.foreach_set('co', _new.astype(np.float32).ravel())
BICEP = np.maximum(clip.c((1, 1.07), (3, 1.07), (4, 1.13), (5, 0.6), (6, 0.7), (7, 0.22), (8, 0.0), (150, 0.0)), 0)   # flat before the arm moves (probe: ball vs shoulder joint)
bake(_ua.data.shape_keys, 'key_blocks["Bicep"].value', clip.bf, BICEP)

# ------------------------------------------------------------------ pixel shades: start on the face, flipped up onto the forehead
GL_PX = 0.0175
_GL_MAP = ["1111111111111111111111",
           ".111111111..111111111.",
           ".122111111..122111111.",
           ".112211111..112211111.",
           "..1111111....1111111..",
           "...11111......11111..."]


def voxel_mesh(name, cells, depth, mat):
    V, Fq = [], []
    for (cx, cz) in cells:
        x0, x1 = cx * GL_PX - 11 * GL_PX, (cx + 1) * GL_PX - 11 * GL_PX
        z1, z0 = -cz * GL_PX, -(cz + 1) * GL_PX
        b = len(V)
        V += [(x0, -depth, z0), (x1, -depth, z0), (x1, 0, z0), (x0, 0, z0), (x0, -depth, z1), (x1, -depth, z1), (x1, 0, z1), (x0, 0, z1)]
        Fq += [(b + 0, b + 1, b + 5, b + 4), (b + 1, b + 2, b + 6, b + 5), (b + 2, b + 3, b + 7, b + 6), (b + 3, b + 0, b + 4, b + 7),
               (b + 4, b + 5, b + 6, b + 7), (b + 3, b + 2, b + 1, b + 0)]
    o = mesh_obj(name, V, Fq, smooth=False, coll=CH, mats=[mat])
    me = o.data; me.validate()
    import bmesh
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bm.to_mesh(me); bm.free()
    bv = o.modifiers.new('bev', 'BEVEL'); bv.width = 0.0012; bv.segments = 2
    return o


_gm, _gt = new_mat('GlassesBlack'); _gb = _gt.n('ShaderNodeBsdfPrincipled'); _gt.set(_gb, 'Base Color', rgb('0b0b10'))
_gt.set(_gb, 'Roughness', 0.28); _gt.set(_gb, 'Coat Weight', 0.3); _gt.link(_gb, _gt.n('ShaderNodeOutputMaterial').inputs[0])
_wm, _wt = new_mat('GlassesShine'); _wb = _wt.n('ShaderNodeBsdfPrincipled'); _wt.set(_wb, 'Base Color', rgb('f4f1ea'))
_wt.set(_wb, 'Roughness', 0.5); _wt.link(_wb, _wt.n('ShaderNodeOutputMaterial').inputs[0])
GL = empty('DealGlassesPivot', (0, 0, 0), neck)
_black = [(x, z) for z, row in enumerate(_GL_MAP) for x, ch in enumerate(row) if ch == '1']
_white = [(x, z) for z, row in enumerate(_GL_MAP) for x, ch in enumerate(row) if ch == '2']
_g1 = voxel_mesh('DealGlasses', _black, 0.012, _gm); _g1.parent = GL
_g2 = voxel_mesh('DealShine', _white, 0.0115, _wm); _g2.parent = GL
GL_Y = SCR_Y - 0.004
GL_Z = VC[2] + 0.010 + 0.050
# forehead rest pose (pivot = top bar, neck space): tuned with build/gl_fit.py (glasses a few mm off the head)
GLF_Y, GLF_Z, GLF_P = -0.119, 0.352, -42.0
GL_LY = clip.c((1, GL_Y), (8, GL_Y), (10, GL_Y - 0.025), (12, GLF_Y - 0.012), (14, GLF_Y), (150, GLF_Y))
GL_LZ = clip.c((1, GL_Z), (8, GL_Z), (10, GL_Z + 0.055), (12, GLF_Z + 0.012), (14, GLF_Z), (15, GLF_Z - 0.003), (17, GLF_Z), (150, GLF_Z))
GL_PIT = clip.c((1, 0), (8, 0), (10, -14), (12, GLF_P - 6), (14, GLF_P), (150, GLF_P))
bake(GL, 'location', clip.bf, np.stack([0 * F, GL_LY, GL_LZ], -1))
GL.rotation_mode = 'XYZ'
bake(GL, 'rotation_euler', clip.bf, np.radians(np.stack([GL_PIT, 0 * F, 0 * F], -1)))

# ------------------------------------------------------------------ face timing
blink = clip.c((1, 1), (57, 1), (58, 0.08), (59, 0.08), (60, 1), (150, 1))
happy = clip.c((1, 0), (11, 0), (13, 0.5), (84, 0.5), (86, 0), (150, 0))            # 0.5 = squint shape: mischievous
smile = clip.c((1, 1), (150, 1))
star = clip.c((1, 0), (95, 0), (96, 1), (120, 1), (121, 0), (127, 0), (128, 1), (150, 1)) * (1 + 0.12 * np.sin(np.pi * np.clip((fb - 96) % 12, 0, 12) / 12) ** 2)   # v2: stars to the end (not during the wink), pulse
wink = clip.c((1, 1), (120, 1), (121, 0), (127, 0), (128, 1), (150, 1))
flash = 0 * F
noeyes = clip.c((1, 1), (10, 1), (11, 0), (150, 0))                 # eyes back on once the shades leave the visor
gx = clip.c((1, 0.0015), (14, 0.0015), (15, -0.024), (19, -0.024), (20, 0.022), (23, 0.022), (25, -0.006), (41, -0.006),
            (42, 0.022), (47, 0.022), (48, -0.006), (84, -0.006), (86, 0.0015), (150, 0.0015))
gz = clip.c((1, 0.0), (84, 0.0), (86, 0.006), (92, 0.006), (93, 0.0), (150, 0.0))


# ------------------------------------------------------------------ monitor banners: seq-3 text kept, then the call to action
_GLYPH = {'I': ["111", ".1.", ".1.", ".1.", ".1.", ".1.", "111"],
          'A': [".111.", "1...1", "1...1", "11111", "1...1", "1...1", "1...1"],
          'N': ["1...1", "11..1", "1.1.1", "1..11", "1...1", "1...1", "1...1"],
          'V': ["1...1", "1...1", "1...1", "1...1", "1...1", ".1.1.", "..1.."],
          'E': ["11111", "1....", "1....", "1111.", "1....", "1....", "11111"],
          'U': ["1...1", "1...1", "1...1", "1...1", "1...1", "1...1", ".111."],
          'M': ["1...1", "11.11", "1.1.1", "1.1.1", "1...1", "1...1", "1...1"],
          'X': ["1...1", "1...1", ".1.1.", "..1..", ".1.1.", "1...1", "1...1"],
          ':': [".", "1", ".", ".", ".", "1", "."],
          'O': [".111.", "1...1", "1...1", "1...1", "1...1", "1...1", ".111."],
          'K': ["1...1", "1..1.", "1.1..", "11...", "1.1..", "1..1.", "1...1"],
          'C': [".111.", "1...1", "1....", "1....", "1....", "1...1", ".111."],
          'T': ["11111", "..1..", "..1..", "..1..", "..1..", "..1..", "..1.."],
          'k': ["1...", "1...", "1..1", "1.1.", "11..", "1.1.", "1..1"],
          'l': ["11", ".1", ".1", ".1", ".1", ".1", "111"],
          'i': [".1.", "...", "11.", ".1.", ".1.", ".1.", "111"],
          '!': ["1", "1", "1", "1", "1", ".", "1"],
          '>': ["1...", ".1..", "..1.", "...1", "..1.", ".1..", "1..."],
          ' ': ["..", "..", "..", "..", "..", "..", ".."],
          'v': ["......1", ".....11", "....11.", "1..11..", "11.1...", ".111...", "..1...."]}


def monitor_banner(name, lines, t0, yoff, show):
    """IDE pop-up panel on the monitor, typed 1 char/frame from t0, constant emission (no flash). show = (f_on, f_off)."""
    PW, PH = 128, 64
    col = np.zeros((PH, PW, 3)); order = np.zeros((PH, PW)); bg = np.array([0.055, 0.075, 0.16])
    col[:] = bg; col[[0, 1, -1, -2], :] = (1.0, 0.54, 0.12); col[:, [0, 1, -1, -2]] = (1.0, 0.54, 0.12)
    nchar = sum(len(l[0]) for l in lines); k = 0; y = 13
    for text, c, sc_ in lines:
        w = sum((len(_GLYPH[ch][0]) + 1) * sc_ for ch in text) - sc_
        x = (PW - w) // 2
        for ch in text:
            k += 1; g = _GLYPH[ch]
            for gy, row in enumerate(g):
                for gx_, b_ in enumerate(row):
                    if b_ == '1':
                        col[y + gy * sc_:y + (gy + 1) * sc_, x + gx_ * sc_:x + (gx_ + 1) * sc_] = c
                        order[y + gy * sc_:y + (gy + 1) * sc_, x + gx_ * sc_:x + (gx_ + 1) * sc_] = k / (nchar + 1)
            x += (len(g[0]) + 1) * sc_
        y += 7 * sc_ + 9
    img_ = bpy.data.images.new(name + 'Tex', PW, PH, alpha=True)
    rgba = np.concatenate([col, order[..., None]], -1)[::-1].astype(np.float32)
    img_.pixels.foreach_set(rgba.ravel()); img_.alpha_mode = 'CHANNEL_PACKED'
    img_.filepath_raw = ROOT + f'/build/set/{name}_s4.png'; img_.file_format = 'PNG'; img_.save()
    img_ = bpy.data.images.load(ROOT + f'/build/set/{name}_s4.png'); img_.alpha_mode = 'CHANNEL_PACKED'
    m, t_ = new_mat(name)
    tx = t_.n('ShaderNodeTexImage'); tx.image = img_; tx.interpolation = 'Closest'; tx.extension = 'CLIP'
    t_.set(tx, 'Vector', t_.n('ShaderNodeTexCoord').outputs['UV'])
    rv = t_.n('ShaderNodeValue'); rv.name = 'Reveal'
    shown = t_.math('LESS_THAN', tx.outputs['Alpha'], rv.outputs[0])
    c_ = t_.mix(t_.math('MULTIPLY', shown, t_.math('GREATER_THAN', tx.outputs['Alpha'], 0.0)), tuple(bg) + (1,), tx.outputs['Color'])
    c_ = t_.mix(t_.math('LESS_THAN', tx.outputs['Alpha'], 0.0001), c_, tx.outputs['Color'])
    bs = t_.n('ShaderNodeBsdfPrincipled'); t_.set(bs, 'Base Color', (0.01, 0.012, 0.02, 1)); t_.set(bs, 'Roughness', 0.22)
    t_.set(bs, 'Emission Color', c_); t_.set(bs, 'Emission Strength', 3.0)
    t_.link(bs, t_.n('ShaderNodeOutputMaterial').inputs[0])
    rev = (np.clip(np.floor(F - t0 + 1), 0, nchar) + 0.5) / (nchar + 1)
    bake(m.node_tree, 'nodes["Reveal"].outputs[0].default_value', clip.bf, rev)
    hw, hz_, zc = 0.27, 0.135, 0.60
    pan = mesh_obj(name, [(-hw, yoff, zc - hz_), (hw, yoff, zc - hz_), (hw, yoff, zc + hz_), (-hw, yoff, zc + hz_)],
                   [(0, 1, 2, 3)], [(0, 0), (1, 0), (1, 1), (0, 1)], smooth=False, mats=[m])
    link_set(pan); pan.parent = bpy.data.objects['Monitor']
    keys = [(1, not (show[0] <= 1 < show[1]))]
    for f_ in (show[0] - 1, show[0], show[1] - 1, show[1], 150):
        if f_ >= 1: keys.append((f_, not (show[0] <= f_ < show[1])))
    for f_, hid in keys:
        pan.hide_render = hid; pan.keyframe_insert('hide_render', frame=f_)


# ------------------------------------------------------------------ cameras, cuts, light (called after set + lights)
def setup_scene():
    def cam_obj(name, lens, fstop, pos, tgt_xyz, focus):
        cd = bpy.data.cameras.new(name); cd.lens = lens; cd.sensor_width = 36
        co = bpy.data.objects.new(name, cd); coll.objects.link(co)
        tg = empty(name + 'Tgt', (0, 0, 0)); tg.parent = None
        bake(co, 'location', clip.bf, pos); bake(tg, 'location', clip.bf, tgt_xyz)
        c_ = co.constraints.new('TRACK_TO'); c_.target = tg; c_.track_axis = 'TRACK_NEGATIVE_Z'; c_.up_axis = 'UP_Y'
        cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
        bake(cd, 'dof.focus_distance', clip.bf, focus)
        return co, cd
    head_w = np.stack([RX, RY, 0.53 + hop], -1)
    face_w = head_w + np.array([0, -0.20, 0.0])
    ca, cda = cam_obj('CamA', 45, 3.2, CAMA, TGA, np.linalg.norm(CAMA - face_w, axis=1))
    bake(cda, 'lens', clip.bf, LENSA)
    cb, _ = cam_obj('CamB', 40, 2.0, CAMB, TGB, np.linalg.norm(CAMB - (face_w + [-0.02, 0.01, -0.03]), axis=1))
    cc, cdc = cam_obj('CamC', 24, 4.0, CAMC, TGC, np.linalg.norm(CAMC - face_w, axis=1))
    bake(cdc, 'lens', clip.bf, LENSC)
    sc.camera = ca
    for f_, c_ in ((1, ca), (CUT1, cb), (CUT2, cc)):
        m = sc.timeline_markers.new(c_.name, frame=f_); m.camera = c_
    sc.frame_end = NS
    g_ = bpy.data.objects["ScreenGlow"]; g0 = np.array(g_.location); g_.data.energy *= 0.45
    bake(g_, 'location', clip.bf, np.stack([g0[0] + RX, g0[1] + RY, g0[2] + 0 * F], -1))
    bpy.data.objects['Rim'].data.energy = 200
    monitor_banner('MonBanner', [('> IA : OK v', (1.0, 0.62, 0.25), 2), ('NIVEAU MAX', (0.38, 0.84, 1.0), 1)], -100, -0.0372, (1, 95))
    monitor_banner('MonBanner4', [('CONTACT', (1.0, 0.62, 0.25), 2), ('> kAIlli !', (0.38, 0.84, 1.0), 2)], 95, -0.0374, (95, 999))
    ex = bpy.data.collections.new('NoLedSpill')
    for n in ('DealGlasses', 'DealShine'): ex.objects.link(bpy.data.objects[n])
    bpy.data.objects['LedSpill'].light_linking.receiver_collection = ex
    for co_ in ex.collection_objects: co_.light_linking.link_state = 'EXCLUDE'
    aim_index(cc)


IDX_OFF = float(os.environ.get('IDX_OFF', '28'))       # index angle off the CamC lens axis (deg), toward the robot's L side


def aim_index(cam):
    """final pass (HANDS_PLAN 4b): the pointing index read as a fist (foreshortened straight into the lens). Aim it
    IDX_OFF deg off the camera ray, rotated toward the robot's L (out of the body outline on screen), palm down; ramp in
    over the swap (f95-98), then the world rate limit of the hip -> point turn is re-applied on f90-104."""
    from mathutils import Quaternion as _Q
    sc_ = bpy.context.scene; w = wrist['L']; fr = [int(f_) for f_ in clip.bf]
    fcs = {c.array_index: c for c in _H._fcurves(w) if c.data_path == 'rotation_quaternion'}
    qs = [_Q([fcs[k].evaluate(f_) for k in range(4)]).normalized() for f_ in fr]
    a_ = math.radians(IDX_OFF)
    for i, f_ in enumerate(fr):
        if f_ < 95: continue
        sc_.frame_set(f_)
        at = w.matrix_world.translation; c_ = (cam.matrix_world.translation - at).normalized()
        Rp = pelvis.matrix_world.to_3x3().normalized()
        out_ = Rp @ Vector((1, 0, 0)); perp = (out_ - out_.dot(c_) * c_).normalized()
        fing = c_ * math.cos(a_) + perp * math.sin(a_)
        palm = (Rp @ Vector((0, -1, -1.6))).normalized()        # palm down + fwd (orthogonalised vs the index): thumb ~30 deg up, neither flat toward the lens nor a vertical horn
        qa = _H.aim_wrist(_H.parent_rot(w), palm, fing, 'L')
        if qs[i].dot(qa) < 0: qa.negate()
        k_ = min(1.0, (f_ - 95) / 3.0); k_ = k_ * k_ * (3 - 2 * k_)
        qs[i] = qs[i].slerp(qa, k_)
    bake_q(w, qs)
    _H.aim_track(sc_, w, 'L', [], max_deg=55, frames=fr, window=(90, 104), bake_q=bake_q, space='world', max_dev=70)
