"""Sequence 3: "Chez Kailli, on maitrise l'IA comme personne" -- 3 shots, exec()'d inside robot.py globals (KAILLI_SEQ=3).
Starts on the last pose of sequence 2 (build/seq2_end.json: leaning on the mug rim, pointing at the logo).
Voice 3 at VS = 10 (audio offset 9/24 s = 0.375 s). Word frames (frame = VS + 24 t, from the envelope + Rhubarb):
  Chez 10-16 | Kai 17-25 | LLI 26-30 | on 30-36 | m 37 | ai 38-41 | TRI 44-48 | se 48-51 | l'I 53-55 | A 55-58 |
  (pause 58-60) | co 60-63 | mme 63-65 | per 67-69 | SONNE 69-73 | ne 73-75.  Sequence length NS = 108 (4.5 s).

BEAT SHEET (v2: expert plan docs/SEQ3_CRITIQUE.md applied)
 frames   time        action (golden poses = G)                                         camera
 S1 1-31  0.00-1.29   f1-3 reads the new camera (eyes first), hand still on the rim.     CamS1  lateral tracking shot from the
          "Chez       f3-6 anticipation: DEEP crouch (squash -10 %), presses on the rim  front-right (14 -> 28 deg: starts
           Kailli"    (arm absorbs, rim gap 3.5-4.5 mm). f6 shoves off -> hop 20 cm,     high + frontal so the hand on the
                      12 cm apex, 9 frames of flight, stretch +9 % at push-off, turns    rim shows), eases in/out with the
                      to camera in the air, hands go to the hips. f15 lands (squash      hop, target spring 2.4 Hz overshoot,
                      -10 %), G1 f17-33 mitten + cuff resting on the flanks (0.3-2.9     tilts down: feet in frame.
                      mm), elbows out; blink f20; nod on "LLI" f25-29.
 S2 32-58 1.29-2.42   f32-33 new frame read. f33-37 anticipation: twist away, R hand     CamS2  low 3/4 from the LEFT (-52 ->
          "on         lifted off the hip, arm dips. f37-42 whip into the BICEP FLEX,      -40 deg, z 0.31, 28 mm): fist in
           maitrise   open hand -> x1.3 cartoon fist at f39. Eyes then head look at the  front of the dark monitor, mug out
           l'IA"      bicep. f44-46 small pop on "TRI". f53-56 the bicep balloons into   of frame, push-in 0.88 -> 0.72 m
                      ONE round ball with an elastic rebound on "l'I-A", ^^ eyes f53-61. on the balloon (f48-52).
 S3 59-108 2.42-4.50  f59-60 medium frontal: whole flex + mug. f60-64 CRASH ZOOM on     CamS3  frontal crash zoom 32 -> 70 mm
          "comme      "comme"; f62-67 eyes look up (anticipation), f63-69 pixel shades    (settles 66), framed on face + fist
           personne"  fall with a tilt/pitch wobble, land on "perSONNE" f69, 1.8 cm       + bicep; f84-108 decided pull-back
                      bounce f70-72. G3: smug smile, shades on, flex held. f86-102 head  1.95 -> 2.9 m + zoom out 66 -> 45 mm
                      turns to the bicep, proud nod f94-97, bicep PUMP + fist tremble     (eases out) = final hero tableau
                      f94-100, settles; f53+ monitor pop-up types "> IA : OK v" /        with mug, monitor banner, whole
                      "NIVEAU MAX". Alive end with breathing.                             robot.
New in this sequence (all created here, so sequences 1-2 build exactly as before): fist 'HandFist_R' (make_fist, scaled about
the wrist by 'FistPivot_R'), pointing hand 'HandPoint_L' (continuity), shape key 'Bicep' on UpperArm_R (ball model),
voxel sunglasses 'DealGlasses' (+ 'DealShine'), monitor pop-up 'MonBanner'.
Arm poses: FLEX solved by build/solve_s3.py (flex 0 12 -8 1.25 1.2: head clearance 48 mm), HIPS by build/solve_hips5.py +
build/tune_wrist.py. Probes: build/probe_hips.py, build/probe_pair.py, build/probe_s3.py, build/probe_rim3.py, probe_mug.py.
"""
import json as _json
VS = 10                                  # voice starts on frame 10 (audio offset 9/24 s)
VOICE = 'voice3.wav'
NS = 108                                 # frames rendered for this sequence
CODE_T0 = 44                             # monitor keeps typing further down the file than sequence 2
# rhubarb cues (audio/visemes3.json) remapped with the envelope; accented word ends get the big 'R' shape
SEG = [(0.02, 0.10, 'U'), (0.10, 0.28, 'J'), (0.30, 0.46, 'O'), (0.46, 0.64, 'J'), (0.68, 0.83, 'R'),      # Chez Kai LLI
       (0.84, 1.10, 'O'), (1.10, 1.16, 'B'), (1.16, 1.31, 'R'), (1.31, 1.42, 'J'), (1.42, 1.58, 'R'),      # on m ai t RI
       (1.58, 1.72, 'J'), (1.78, 1.86, 'J'), (1.86, 1.99, 'R'),                                            # se l'I A
       (2.10, 2.20, 'O'), (2.20, 2.29, 'B'), (2.29, 2.36, 'B'), (2.36, 2.47, 'J'), (2.47, 2.62, 'R'), (2.62, 2.72, 'U')]
CUT1, CUT2 = 32, 59
t = clip.t
fb = clip.f
s1, s2, s3 = fb < CUT1, (fb >= CUT1) & (fb < CUT2), fb >= CUT2
_E2 = _json.load(open(ROOT + '/build/seq2_end.json'))                     # last frame of sequence 2 (f120)

# ------------------------------------------------------------------ root: sideways hop away from the mug (f6 -> f13)
MUG_W = np.array([-0.62, 0.38])
_a = math.radians(-10.0); _loc = np.array([-0.452, 0.09])                 # same maths as sequence 2 (P_END)
P0 = MUG_W - np.array([_loc[0] * math.cos(_a) - _loc[1] * math.sin(_a), _loc[0] * math.sin(_a) + _loc[1] * math.cos(_a)])
P1 = P0 + np.array([0.20, -0.05])                                       # lands clear of the mug (flex arm needs room)
T0J, T1J = 6.0, 15.0                                                      # 9 frames of flight (plan #6)
mv = np.clip((fb - T0J) / (T1J - T0J), 0, 1)                               # constant horizontal speed in the air
RX, RY = P0[0] + (P1[0] - P0[0]) * mv, P0[1] + (P1[1] - P0[1]) * mv
hop = np.maximum(0.12 * (1 - ((fb - (T0J + T1J) / 2) / ((T1J - T0J) / 2)) ** 2), 0)     # parabola, 12 cm apex
ryaw = clip.c((1, -10), (T0J, -10), (T1J, 0), (120, 0))                                  # turns to camera in the air
ROOTXY = np.stack([RX, RY], -1)

# ------------------------------------------------------------------ cameras (computed first: the head looks into them)
# S1: lateral tracking from the front-right. Camera slides sideways along the perpendicular of its view axis.
th1 = np.radians(clip.c((1, 14), (6, 15), (16, 28), (120, 28)))          # plan #11: starts more frontal (hand on the rim seen), swings out
_sx, _sy = clip.spring(RX, 2.4, 0.6), clip.spring(RY, 2.4, 0.6)                          # target lags the hop, small overshoot
TG1 = np.stack([_sx - 0.03, _sy, clip.c((1, 0.46), (8, 0.46), (16, 0.40), (120, 0.40)) + 0.2 * hop], -1)   # feet in frame after landing
d1 = clip.c((1, 2.4), (10, 2.3), (20, 2.1), (31, 2.05)); lat1 = clip.c((1, -0.22), (5, -0.20), (14, 0.06), (24, 0.11), (31, 0.12))
CAM1 = np.stack([TG1[:, 0] + d1 * np.sin(th1) + lat1 * np.cos(th1), TG1[:, 1] - d1 * np.cos(th1) + lat1 * np.sin(th1),
                 clip.c((1, 0.58), (6, 0.57), (14, 0.44), (120, 0.44))], -1)   # high at first: hand on the rim visible
# S2: worm's-eye, very low and close, 25 mm, from the front-left, slow orbit toward the front + push-in
th2 = np.radians(clip.c((1, -52), (32, -52), (58, -40), (120, -40)))     # plan #4 (adapted): from the LEFT, monitor behind the fist
d2 = clip.c((1, 0.92), (32, 0.92), (48, 0.88), (52, 0.72), (56, 0.70), (120, 0.70))     # quick push-in on the balloon
TG2 = np.stack([RX - 0.08, RY + 0 * F, 0.49 + 0 * F], -1)          # flexed arm nearer frame centre
CAM2 = np.stack([RX + d2 * np.sin(th2), RY - d2 * np.cos(th2), 0.31 + 0 * F], -1)   # low 3/4: fist on the dark monitor
# S3: frontal, crash zoom on "comme" (lens), then slow dolly back for the final tableau
th3 = math.radians(-8)
d3 = clip.c((1, 1.95), (78, 1.95), (81, 2.15), (87, 2.82), (90, 2.9), (120, 2.9))       # final pass P1: pull-back compressed 84-108 -> 78-90
TG3 = np.stack([RX + clip.c((1, -0.06), (60, -0.06), (63, -0.05), (78, -0.05), (88, -0.07), (120, -0.07)), RY + 0 * F,
                clip.c((1, 0.42), (60, 0.42), (63, 0.55), (78, 0.55), (88, 0.47), (120, 0.47))], -1)
CAM3 = np.stack([RX + d3 * math.sin(th3), RY - d3 * math.cos(th3), clip.c((1, 0.52), (78, 0.52), (90, 0.55), (120, 0.55))], -1)
LENS3 = clip.c((1, 32), (60, 32), (61, 40), (62, 58), (63, 68), (64, 70), (66, 66), (78, 66), (81, 60), (88, 46), (90, 45),
               (120, 45))      # snap zoom + overshoot (keeps the bicep in), then zooms out with the pull-back
CAMS = np.where(s1[:, None], CAM1, np.where(s2[:, None], CAM2, CAM3))


def look_yaw(cp):                        # world yaw that faces the camera (0 = facing -Y, + toward +X / screen right)
    d_ = cp[:, :2] - ROOTXY
    return np.degrees(np.arctan2(d_[:, 0], -d_[:, 1]))


def look_pitch(cp, hz=0.55):             # + = face down
    d_ = cp[:, :2] - ROOTXY
    return np.degrees(np.arctan2(hz - cp[:, 2], np.hypot(d_[:, 0], d_[:, 1])))


# ------------------------------------------------------------------ arm poses
# FLEX (robot R = screen-left): solved analytically by build/solve_s3.py, quaternions (w, x, y, z); wrist re-aimed in Blender
# (/thumb test: euler (-30, 0, 30) puts the fist's thumb toward the head instead of sticking up like a horn)
# HIPS (plan #3): build/solve_hips5.py (hill-climb, body SDF - 4 mm mesh calibration) -- mitten edge + cuff ring both resting on
# the flank at pelvis height, elbow out (symmetric L/R). A flat palm is impossible: the 6 cm cuff ring would sink 2.6 cm in the body.
# wrist then re-aimed on the real meshes (build/tune_wrist.py at f25: extra euler (-5, -5, -10) -> mitten 2 mm off, contact patch x6)
P = {'L': dict(HIPS=((-19.2, -72, 17.4), (-26.2, 57.1, -54.5), qe((22.4, 75.4, 76.6)) @ qe((-5, 5, 10)) @ qe((0, 0, 180)))),   # palm against the hip (was palm out = 'upside down')
     'R': dict(HIPS=((-19.2, 72, -17.4), (-26.2, -57.1, 54.5), qe((22.4, -75.4, -76.6)) @ qe((-5, -5, -10)) @ qe((0, 0, 180))), DIP=((18, 28, 0), (-45, 0, 0), (-20, 0, 40)),
               FLEX=(Quaternion((0.52101, -0.44866, 0.62091, -0.37647)), Quaternion((0.81596, -0.57811, 0.0, 0.0)), (-30, 0, 30)))}   # wrist: thumb toward the head
for s in ('L', 'R'):
    P[s]['END2'] = tuple(Quaternion(_E2[k + '_' + s]) for k in ('Shoulder', 'Elbow', 'Wrist'))
TRACK = {'L': ['END2', 'HIPS'], 'R': ['END2', 'HIPS', 'DIP', 'FLEX']}
# pose-track position u (integer = pose index); keys past the integer = overshoot, springs add the drag
U = {'L': clip.c((1, 0), (3, 0), (5, -0.10), (9, 0.55), (13, 1.03), (16, 0.99), (19, 1.0), (120, 1.0)),
     'R': clip.c((1, 0), (7, 0), (9, 0.08), (12, 0.6), (15, 1.02), (18, 1.0), (33, 1.0),     # leaves the rim only once clear (36, 1.85), (37, 2.0),
                 (39, 2.55), (41, 3.0), (42, 3.04), (45, 3.0), (120, 3.0))}

# ------------------------------------------------------------------ body
breath = np.sin(2 * math.pi * t / 1.6)
BODY_HZ, BODY_Z = 2.8, 0.55
_PL = _E2['Pelvis']                       # [loc, rot(deg), scale] at the end of sequence 2
squash = 1 + 0.008 * breath + clip.c(
    (1, _PL[2][2] - 1 - 0.008 * breath[0]),                                  # f1 = squash at the end of seq 2
    (3, 0), (4, -0.05), (6, -0.10), (7, 0.09), (9, 0.04), (13, 0), (15, -0.10), (17, 0.03),
    (20, -0.005), (23, 0), (33, 0), (35, -0.03), (37, -0.035), (39, 0.04), (42, 0.02), (45, 0), (50, 0), (52, -0.02),
    (54, 0.035), (57, 0.01), (60, 0), (68, 0), (70, -0.04), (73, 0.012), (76, 0), (85, 0), (86, 0.012), (88, 0), (120, 0))
pz = spring_(clip.c((1, 0), (3, 0), (4, -0.012), (6, -0.03), (7, 0.004), (13, 0), (15, -0.025), (18, 0.004), (21, 0), (33, 0),
                    (36, -0.008), (39, 0.004), (42, 0), (52, -0.004), (55, 0.004), (58, 0), (69, 0), (71, -0.008), (74, 0.002),
                    (77, 0), (120, 0)), 3.0, 0.6) + 0.0012 * breath
px = spring_(clip.c((1, _PL[0][0]), (5, _PL[0][0]), (14, 0), (18, 0.01), (33, 0.01), (37, 0.0), (42, 0.012), (120, 0.012)),
             BODY_HZ, BODY_Z) + clip.drift(0.0007, 0.3, 31)
lean = spring_(clip.c((1, _PL[1][0]), (3, _PL[1][0]), (4, 3), (6, 7), (8, -5), (15, 6), (18, -6), (22, -5), (25, -3), (28, -5.5),
                      (33, -5), (35, 3), (37, 2), (40, -7), (43, -8), (47, -7), (52, -6), (55, -9), (58, -8), (68, -7),
                      (70, -3), (74, -7), (120, -6.5)), BODY_HZ, BODY_Z) + clip.drift(0.28, 0.35, 32)
roll = spring_(clip.c((1, _PL[1][1]), (4, _PL[1][1] + 0.5), (8, 0), (15, 2), (18, 4.5), (33, 4), (35, 1), (38, 6), (42, 5),
                      (120, 5)), BODY_HZ, BODY_Z) + clip.drift(0.25, 0.3, 33)                 # + = top to screen R (away from flex)
twist = spring_(clip.c((1, _PL[1][2]), (6, _PL[1][2]), (9, -18), (13, 6), (18, -2), (22, 0), (33, 0), (35, 8),
                       (38, -10), (42, -7), (55, -9), (58, -7), (120, -6)), BODY_HZ, BODY_Z) + clip.drift(0.42, 0.25, 34)
# feet: the mug-side leg was kicked out (sequence 2); it comes back under him in the air. Contact only before/after the hop.
heel = {'R': np.maximum(clip.c((1, 18), (T0J, 18), (T1J - 1, 0), (120, 0)), 0), 'L': np.maximum(clip.c((1, 0), (120, 0)), 0)}
fstep = clip.c((1, 1), (T0J, 1), (T1J - 1, 0), (120, 0))
FOFF = {'R': np.stack([-0.11 * fstep, -0.09 * fstep, 0 * F], -1), 'L': np.zeros((clip.n, 3))}
FYAW = {'R': -28 * fstep, 'L': 0 * F}

# ------------------------------------------------------------------ head: starts where sequence 2 ended, then looks into each camera
cam_yaw = look_yaw(CAMS); cam_pitch = np.clip(look_pitch(CAMS), -14, 12)
_N2 = _E2['Neck']                                                      # neck euler (pitch, roll, yaw) at the end of seq 2
h0 = dict(p=_N2[0] + 0.5 * _PL[1][0], r=_N2[1] + 0.3 * _PL[1][1], y=_N2[2] + 0.85 * _PL[1][2])   # un-compensated targets
w0 = clip.c((1, 1), (2, 1), (5, 0), (120, 0))                          # eyes snap at f2, head follows f2-5
bw = clip.c((1, 0), (41, 0), (43, 1), (51, 1), (53, 0), (77, 0), (80, 1), (85, 1), (88, 0), (120, 0))   # looks at the bicep (again f78-86, final pass P1)
hyaw_t = (1 - w0) * ((cam_yaw - ryaw - 0.15 * twist) * (1 - bw) + (-24 + 0.85 * twist) * bw) + w0 * h0['y']
hpitch_t = (1 - w0) * (cam_pitch * (1 - bw) + 6 * bw + clip.c((1, 0), (14, 0), (16, 4), (19, -3), (24, -2), (26, 7), (29, -3),
                                                               (33, -2), (52, 0), (54, -4), (58, -2), (68, -3), (70, 9), (73, -4),
                                                               (76, -2), (78, 3), (80, -2), (83, -2), (85, 6), (87, -3), (89, -2), (120, -2))) + w0 * h0['p']
# head stays tilted away from the mug arm until the hand has left the rim (else the ear meets the cuff)
hroll_t = (1 - w0) * clip.c((1, 12), (8, 12), (13, 3), (18, 8), (24, 6), (29, 9), (33, 8), (35, 6), (38, 15), (58, 15), (60, 15), (69, 14),
                            (72, 16), (80, 15), (88, 16), (120, 16)) + w0 * h0['r']


def shot_spring(x, hz, z):               # springs run inside each shot only: no visible head swing right after a cut
    out = np.zeros_like(x)
    for m in (s1, s2, s3):
        idx = np.where(m)[0]
        y = x.copy(); y[:idx[0]] = x[idx[0]]; y[idx[-1] + 1:] = x[idx[-1]]
        out[idx] = spring_(y, hz, z)[idx]
    return out


hyaw = shot_spring(hyaw_t, 3.4, 0.5); hpitch = shot_spring(hpitch_t, 3.6, 0.5); hroll = spring_(hroll_t, 3.2, 0.5)
hyaw_n = hyaw - 0.85 * twist; hpitch_n = hpitch - 0.5 * lean; hroll_n = hroll - 0.3 * roll

# ------------------------------------------------------------------ bake body / legs (same no-slide rig as sequences 1-2)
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


# hand still pressing the rim during the crouch (f1-6): the arm absorbs the shoulder drop (same formula as sequence 2)
hold = clip.c((1, 1), (6, 1), (8, 0), (120, 0))
comp = clip.c((1, 1.4), (5, 1.4), (6, 1.55), (120, 1.55)) * np.degrees((0.163 * (squash[0] - squash) - (pz - pz[0])) / 0.2) * hold
# push-off: the hand rises straight up off the rim before the arm heads for the hip (else it dives into the mug)
lift = clip.c((1, 0), (6, 0), (7, 6), (9, 14), (12, 5), (15, 0), (120, 0))
# effort shake before the bicep balloons (keyed, irregular), applied as extra shoulder raise in the pelvis frame
pump = clip.c((1, 0), (49, 0), (50, -3), (51, 2.5), (52, -2.5), (53, 1.5), (54, -3), (56, 1), (58, 0), (83, 0), (84, -4), (85, 3),
              (86, -4), (87, 3.5), (88, -2.5), (89, 1.5), (90, 0), (120, 0))           # final 'pump' f84-90 (final pass P1)
for s in ('L', 'R'):
    u = U[s]
    u_el = spring_(u, 5.0, 0.38); u_wr = spring_(u, 5.0, 0.35)
    q_sh = track_q(TRACK[s], P[s], u, 0); q_el = track_q(TRACK[s], P[s], u_el, 1); q_wr = track_q(TRACK[s], P[s], u_wr, 2)
    # hands-on-hips: the landing squash widens the body -> abduct a little so the cuffs stay out of the belly
    inhip = np.clip(1 - np.abs(u - 1.0) * 2, 0, 1)
    abd = 0.0 * inhip + 45 * np.maximum(0, 1.0 - squash + 0.008 * breath) * inhip
    # L arm: from pointing across the belly to the hip, swing it out a little on the way (forearm cleared the belly by -3 mm)
    swing_out = clip.c((1, 0), (5, 0), (8, 18), (9, 30), (10, 28), (11, 20), (13, 5), (15, 0), (120, 0))
    # R hand leaves the hip: lift it out first (else the HIPS -> DIP slerp drags it through the belly, probe f35 -23 mm)
    clear_ = clip.c((1, 0), (33, 0), (34, 10), (35, 20), (36, 18), (38, 6), (40, 0), (120, 0))
    # shot 3: flexed arm swung 7 deg outward from the cut on (invisible pop): the x1.3 fist cleared the ear by only
    # -4 mm at the shades impact nod (probe_pair f70-72); now >= +5 mm
    flexout = clip.c((1, 0), (58, 0), (59, -7), (120, -7))
    ex = (comp + abd + lift + clear_ + flexout) if s == 'R' else -(abd + swing_out)
    py = pump if s == 'R' else 0 * F
    bake_q(shoulder[s], [Quaternion((0, 1, 0), math.radians(ex[i])) @ Quaternion((1, 0, 0), math.radians(py[i])) @ q_sh[i]
                         for i in range(clip.n)])
    bake_q(elbow[s], q_el)
    bake_q(wrist[s], q_wr)

drive = hroll_n + roll + 150 * px; drive_p = hpitch_n + lean - 420 * hop
ant.rotation_mode = 'XYZ'
bake(ant, 'rotation_euler', clip.bf, np.radians(np.stack([(clip.spring(drive_p, 4.5, 0.18) - drive_p) * 2.2,
                                                         (clip.spring(drive, 4.5, 0.18) - drive) * 2.2, 0 * F], -1)))

# arm stretch: sequence-2 values at f1 (pointing arm x1.15/x1.45, mug arm x1.3), back to 1 in the hop, flex stretch x1.25/x1.2
KU = {'L': clip.c((1, 1.15), (6, 1.15), (11, 1.0), (120, 1.0)),
      'R': clip.c((1, 1.3), (6, 1.3), (12, 1.0), (37, 1.0), (41, 1.5), (44, 1.4), (47, 1.45), (120, 1.45))}
KF = {'L': clip.c((1, 1.45), (6, 1.45), (11, 1.0), (120, 1.0)),
      'R': clip.c((1, 1.3), (6, 1.3), (12, 1.0), (37, 1.0), (41, 1.26), (44, 1.18), (47, 1.2), (120, 1.2))}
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
        for f_ in (1, f_sw - 1, f_sw, 120):
            o_.hide_render = not vis(f_); o_.keyframe_insert('hide_render', frame=f_)


_hp = sdf_obj('HandPoint_L', make_hand(1, False, point=True), (0, 0, -0.04), M_N, wrist['L'], 48, 0.2)
swap(_hp, bpy.data.objects['Hand_L'], 8)                     # pointing hand (end of seq 2) -> open hand, mid-hop
# final pass (HANDS_PLAN 3a): the hop whipped the L hand 54-95 deg/frame (hand vanishing into the cuff f8-9):
# world rate limit + wrist bend clamp on f6-14 (src/hands.aim_track)
import os as _os, sys as _sys; _sys.path.insert(0, SRC); import hands as _H
_H.aim_track(bpy.context.scene, wrist['L'], 'L', [(9, 13, 'in_L+back', 'down+in_L+0.4*fwd', 'Pelvis', 2)], max_deg=float(_os.environ.get('HANDS_MAXDEG3', '45')), frames=[int(f_) for f_ in clip.bf],
             window=(6, 17), bake_q=bake_q, space='world', max_dev=float(_os.environ.get('HANDS_MAXDEV3', '120')))


def make_fist(inward):
    """tight cartoon fist (plan #8): palm + one rounded roll of curled fingers with knuckle bumps, thumb folded over the
    index (palm side = -Y, like make_hand). Same scale convention as make_hand."""
    S_ = 1.35

    def f(p):
        p = p / S_
        d = sd_ellipsoid(p, (0, -0.002, -0.028), (0.030, 0.021, 0.030))
        d = smin(d, sd_cone_capsule(p, (-0.017, -0.007, -0.050), (0.017, -0.007, -0.050), 0.0135, 0.0135), 0.008)   # curled fingers
        for xi in (-0.0165, -0.0055, 0.0055, 0.0165):                                                               # knuckles
            d = smin(d, sd_sphere(p, (xi, 0.002, -0.052), 0.0105), 0.004)
        tb = np.array([inward * 0.022, -0.006, -0.020])
        d = smin(d, sd_cone_capsule(p, tb, (inward * 0.004, -0.021, -0.044), 0.0118, 0.0102), 0.006)                # thumb over the index
        return d * S_
    return f


FISTP = empty('FistPivot_R', (0, 0, 0), wrist['R'])                 # scales about the wrist: the fist grows away from the cuff
_fist = sdf_obj('HandFist_R', make_fist(-1), (0, 0, -0.04), M_N, FISTP, 48, 0.2)
swap(bpy.data.objects['Hand_R'], _fist, 39)                  # open hand -> fist in the middle of the flex whip
FSC = clip.c((1, 1.0), (38, 1.0), (40, 1.35), (42, 1.3), (120, 1.3))                  # cartoon fist x1.3 (plan #8)
bake(FISTP, 'scale', clip.bf, np.stack([FSC, FSC, FSC], -1))

# ------------------------------------------------------------------ bicep: shape key on the upper arm (fold side = local -Y)
_ua = bpy.data.objects['UpperArm_R']
_ua.shape_key_add(name='Basis'); _bk = _ua.shape_key_add(name='Bicep', from_mix=False); _bk.slider_max = 1.5
_co = np.array([v.co[:] for v in _ua.data.vertices])
# plan #2: ONE round ball. Ellipsoid (r 4.8 cm, 0.85 x that along the arm) centred 3 cm off the arm axis toward local
# (0.3, -0.95) = up/front at f57-100 (build/ua_axes.py: local -Y faces up, +X faces the cameras); each sleeve vertex is
# pushed radially out to the ball surface with a smooth max (k 8 mm). The old radial 'profile x angle' bulge made a cone.
# Variants compared on crops (build/bicep_ball.py, renders/bic_sheet.png): this one reads as a single smooth ball.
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
BICEP = np.maximum(clip.c((1, 0), (43, 0), (44, 0.15), (45, 0.38), (46, 0.28), (48, 0.32), (52, 0.32), (53, 0.6), (54, 1.15),
                          (55, 0.9), (56, 1.05), (58, 1.0), (83, 1.0), (84, 1.0), (86, 1.25), (87, 1.03), (89, 1.12), (91, 1.07),
                          (120, 1.07)), 0)      # small 'pop' on TRI, balloon + elastic rebound on l'I-A, final pump f94-104
bake(_ua.data.shape_keys, 'key_blocks["Bicep"].value', clip.bf, BICEP)

# ------------------------------------------------------------------ "deal with it" voxel sunglasses (fall onto the LED face)
GL_PX = 0.0175                                                          # 22 px = 38.5 cm: a bit wider than the visor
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
    me = o.data; me.validate(); 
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
GL_Y = SCR_Y - 0.004                                                  # back face 4 mm in front of the LED screen (its most forward point)
GL_Z = VC[2] + 0.010 + 0.050                                          # top bar just above the LED eyes
GL_DROP = clip.c((1, 0.40), (63, 0.40), (65, 0.26), (67, 0.10), (68, 0.03), (69, 0.0), (70, 0.018), (72, 0.0), (120, 0.0))
GL_TILT = clip.c((1, 14), (63, 14), (66, 8), (69, 0), (70, -4), (72, 1), (74, 0), (120, 0))
GL_PIT = clip.c((1, -6), (63, -6), (67, -2), (69, 0), (70, -1.5), (72, 0), (120, 0))     # bottom swings off the visor, never into it
bake(GL, 'location', clip.bf, np.stack([0 * F, GL_Y + 0 * F, GL_Z + GL_DROP], -1))
GL.rotation_mode = 'XYZ'
bake(GL, 'rotation_euler', clip.bf, np.radians(np.stack([GL_PIT, GL_TILT, 0 * F], -1)))
for o_ in (_g1, _g2):
    for f_, hid in ((1, True), (62, True), (63, False), (120, False)):
        o_.hide_render = hid; o_.keyframe_insert('hide_render', frame=f_)

# ------------------------------------------------------------------ face timing
blink = clip.c((1, 1), (19, 1), (20, 0.08), (21, 0.08), (22, 1), (120, 1))
happy = clip.c((1, 0), (52, 0), (53, 1), (61, 1), (62, 0), (120, 0))       # proud ^^ when the bicep balloons
smile = clip.c((1, 1), (120, 1))
star = 0 * F
wink = 1 + 0 * F
flash = 0 * F                                                               # no LED flash (client: sober lighting)
noeyes = clip.c((1, 0), (68, 0), (69, 1), (120, 1))                         # LED eyes off behind the shades (from impact)
gx = clip.c((1, 0.009), (2, 0.0015), (40, 0.0015), (41, -0.022), (51, -0.022), (52, 0.0015), (120, 0.0015))
gz = clip.c((1, 0.0), (40, 0.0), (41, -0.012), (51, -0.012), (52, 0.0), (61, 0.0), (62, 0.012), (67, 0.012), (68, 0.0), (120, 0.0))   # eyes go up: anticipates the shades


# ------------------------------------------------------------------ monitor banner (plan #13): big pixel text typed from f53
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
          '>': ["1...", ".1..", "..1.", "...1", "..1.", ".1..", "1..."],
          ' ': ["..", "..", "..", "..", "..", "..", ".."],
          'v': ["......1", ".....11", "....11.", "1..11..", "11.1...", ".111...", "..1...."]}   # check mark
BAN_T0 = 53                                                               # first character typed (balloon on l'I-A)


def monitor_banner():
    """IDE pop-up panel on the monitor: '> IA : OK' (orange) then 'NIVEAU MAX' (cyan), typed 1 char/frame, constant
    emission like the code (no flash). Colour image + per-pixel typing order in alpha (CLOSEST lookup)."""
    lines = [('> IA : OK v', (1.0, 0.62, 0.25), 2), ('NIVEAU MAX', (0.38, 0.84, 1.0), 1)]
    PW, PH = 128, 64                                                      # panel texels (1 texel = 1 glyph pixel at scale 1)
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
    img_ = bpy.data.images.new('BannerTex', PW, PH, alpha=True)
    rgba = np.concatenate([col, order[..., None]], -1)[::-1].astype(np.float32)        # image rows start at the bottom
    img_.pixels.foreach_set(rgba.ravel()); img_.alpha_mode = 'CHANNEL_PACKED'
    img_.filepath_raw = ROOT + '/build/set/banner_s3.png'; img_.file_format = 'PNG'; img_.save()
    img_ = bpy.data.images.load(ROOT + '/build/set/banner_s3.png'); img_.alpha_mode = 'CHANNEL_PACKED'
    m, t_ = new_mat('MonBanner')
    tx = t_.n('ShaderNodeTexImage'); tx.image = img_; tx.interpolation = 'Closest'; tx.extension = 'CLIP'
    t_.set(tx, 'Vector', t_.n('ShaderNodeTexCoord').outputs['UV'])
    rv = t_.n('ShaderNodeValue'); rv.name = 'Reveal'
    shown = t_.math('LESS_THAN', tx.outputs['Alpha'], rv.outputs[0])                 # typed chars (bg has order 0)
    c_ = t_.mix(t_.math('MULTIPLY', shown, t_.math('GREATER_THAN', tx.outputs['Alpha'], 0.0)), tuple(bg) + (1,), tx.outputs['Color'])
    c_ = t_.mix(t_.math('LESS_THAN', tx.outputs['Alpha'], 0.0001), c_, tx.outputs['Color'])   # frame + background always on
    bs = t_.n('ShaderNodeBsdfPrincipled'); t_.set(bs, 'Base Color', (0.01, 0.012, 0.02, 1)); t_.set(bs, 'Roughness', 0.22)
    t_.set(bs, 'Emission Color', c_); t_.set(bs, 'Emission Strength', 3.0)
    t_.link(bs, t_.n('ShaderNodeOutputMaterial').inputs[0])
    nch = sum(len(l[0]) for l in lines)
    rev = (np.clip(np.floor(F - BAN_T0 + 1), 0, nch) + 0.5) / (nch + 1)
    bake(m.node_tree, 'nodes["Reveal"].outputs[0].default_value', clip.bf, rev)
    hw, hz_, zc = 0.27, 0.135, 0.60
    pan = mesh_obj('MonBanner', [(-hw, -0.0372, zc - hz_), (hw, -0.0372, zc - hz_), (hw, -0.0372, zc + hz_), (-hw, -0.0372, zc + hz_)],
                   [(0, 1, 2, 3)], [(0, 0), (1, 0), (1, 1), (0, 1)], smooth=False, mats=[m])
    link_set(pan); pan.parent = bpy.data.objects['Monitor']
    for f_, hid in ((1, True), (BAN_T0 - 1, True), (BAN_T0, False), (120, False)):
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
    c1, _ = cam_obj('CamS1', 50, 4.0, CAM1, TG1, np.linalg.norm(CAM1 - head_w, axis=1))
    c2, _ = cam_obj('CamS2', 28, 5.6, CAM2, TG2, np.linalg.norm(CAM2 - (head_w - [0.05, 0, 0.08]), axis=1))
    face_w = head_w + np.array([0, -0.20, 0.0])                       # focus on the visor / sunglasses plane
    c3, cd3 = cam_obj('CamS3', 32, 3.2, CAM3, TG3, np.linalg.norm(CAM3 - face_w, axis=1))
    bake(cd3, 'lens', clip.bf, LENS3)
    sc.camera = c1
    for f_, c_ in ((1, c1), (CUT1, c2), (CUT2, c3)):
        m = sc.timeline_markers.new(c_.name, frame=f_); m.camera = c_
    sc.frame_end = NS
    g_ = bpy.data.objects["ScreenGlow"]; g0 = np.array(g_.location); g_.data.energy *= 0.45
    bake(g_, 'location', clip.bf, np.stack([g0[0] + RX, g0[1] + RY, g0[2] + 0 * F], -1))
    bpy.data.objects['Rim'].data.energy = 200                           # = end value of sequence 2, constant (no light cue)
    monitor_banner()
    # the pink LED spill light (6 cm in front of the face) turned the black shades purple: exclude them from it
    ex = bpy.data.collections.new('NoLedSpill')
    for n in ('DealGlasses', 'DealShine'): ex.objects.link(bpy.data.objects[n])
    bpy.data.objects['LedSpill'].light_linking.receiver_collection = ex
    for co_ in ex.collection_objects: co_.light_linking.link_state = 'EXCLUDE'
