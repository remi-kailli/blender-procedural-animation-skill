"""Acting for sequence 1: "Bonjour bonjour !" (wave). exec()'d inside robot.py globals."""
VS = 31                                                   # voice starts on this frame (audio offset (VS-1)/24 s)
VOICE = 'voice.wav'
SEG = [(0.08, 0.14, 'B'), (0.14, 0.24, 'O'), (0.24, 0.29, 'J'), (0.29, 0.40, 'U'), (0.40, 0.44, 'B'), (0.44, 0.62, 'O'),
       (0.62, 0.71, 'J'), (0.71, 0.85, 'U'), (0.85, 1.13, 'R'), (1.13, 1.22, 'S')]

# ---- arm launch curve: fast-out / slow-in (70 % of the travel in the first third), overshoot then settle
raise_ = clip.c((1, 0), (20, 0), (23, -0.15), (25, 0.72), (27, 1.05), (29, 0.99), (31, 1.0),
                (78, 1.0), (82, 0.93), (86, 0.55), (91, 0.05), (94, -0.06), (98, 0.01), (101, 0), (120, 0))
up_ = np.clip(raise_, 0, 1)
# ---- hand-keyed wave on the elbow: holds at the extremes, irregular periods (12, 12, 13, 14 f), outward side wider, damping
we = clip.c((1, 0), (29, 0), (32, 24), (33, 25), (38, -6), (39, -7), (44, 27), (45, 27), (50, -5), (51, -5),
            (57, 22), (58, 22), (64, -2), (65, -2), (70, 12), (71, 11), (76, 2), (80, 0), (120, 0))
osc = we.copy()                                             # the pure wave swing drives the body's counter-motion
we = we + clip.c((1, 0), (21, 0), (25, 12), (80, 12), (88, 0), (120, 0))      # keep the whole wave outside the ear cup
wr_follow = (spring_(we, 3.6, 0.32) - we) * 0.7            # wrist whips behind the forearm (x0.7 final pass: thumb no longer points up at the wave extremes)
sh_part = 0.22 * we                                        # shoulder takes part (+-6 deg)

# ---- PELVIS (upper body over the feet). A: weight toward the papers, R heel off | B: recentre, lift up on the notice
# C: crouch + wind-up away from the arm, then the launch throws the weight onto the R leg, chest turns into the arm
# D: counter-sway against each wave swing, small dips on the syllables, accent dip on "jour !" | E: settled contrapposto
# F: weight back to centre, landing bounce f94 | G: tiny settle, body follows the glance f114
breath = np.sin(2 * math.pi * t / 1.7)
squash = 1 + 0.008 * breath + clip.c(
    (1, 0), (14, 0), (18, 0.025), (21, 0.0), (23, -0.03), (26, 0.03), (30, 0.0),
    (49, 0), (51, -0.012), (55, 0.008), (58, 0),
    (88, 0), (94, -0.025), (98, 0.014), (103, 0), (106, 0.015), (111, -0.006), (115, 0), (120, 0))    # f104-112 content sigh
px = spring_(clip.c((1, 0.007), (12, 0.007), (18, -0.002), (21, 0), (23, 0.006), (27, -0.017), (31, -0.012), (60, -0.012),
                    (66, -0.014), (78, -0.013), (84, -0.004), (90, 0.004), (95, 0.0), (100, 0), (108, 0.005), (113, 0.003), (118, 0.005), (120, 0.005)),
             2.6, 0.55) - 0.00025 * clip.delay(osc, 2) + clip.drift(0.0012, 0.3, 21)
pz = spring_(clip.c((1, 0), (14, 0), (18, 0.006), (21, 0), (23, -0.016), (26, 0.007), (30, -0.002), (33, 0), (34, -0.003), (36, 0),
                    (37, -0.002), (39, 0), (42, -0.003), (44, 0), (49, 0), (51, -0.008), (55, 0.002), (58, 0),
                    (88, 0), (94, -0.014), (98, 0.005), (103, 0), (106, 0.003), (111, -0.003), (115, 0), (120, 0)), 3.4, 0.5) + 0.0012 * breath
lean = spring_(clip.c((1, 2.5), (7, 4), (12, 3.5), (17, -2), (21, 0), (23, 4), (27, -3), (31, -1), (34, 1), (36, 0), (42, 1.2), (44, 0),
                      (49, 0), (51, 3), (56, -1), (60, -0.5), (80, -0.5), (86, 1), (94, 3), (98, -1), (103, 0), (120, 0)), 3.4, 0.5) \
    + clip.drift(0.4, 0.35, 22)                                                  # + = forward
roll = spring_(clip.c((1, 1.2), (12, 1.2), (19, 0), (21, 0), (23, 1.5), (27, -3), (31, -2.2), (78, -2.2), (86, -0.5),
                      (92, 0.6), (98, 0), (120, 0)), 2.8, 0.5) - 0.12 * clip.delay(osc, 2) + clip.drift(0.35, 0.3, 23)   # + = top to screen R
twist = spring_(clip.c((1, 4), (12, 4), (20, 0), (23, 3), (27, -5), (31, -3.5), (78, -3.5), (86, -1), (92, 1.5), (98, 0),
                       (104, -1.5), (112, 0), (116, 1.5), (120, 1.5)), 2.6, 0.42) + 0.10 * clip.delay(osc, 3) + clip.drift(0.6, 0.25, 24)
ryaw = clip.c((1, -10), (120, -10))
lagT = spring_(twist, 2.2, 0.3) - twist                    # inertia of hanging limbs vs the torso turn
lagX = spring_(px, 2.4, 0.3) - px                          # ... vs the side shift
# ---- feet: toe pivots only rotate (heel peel), never below the floor (monotone keys, clamped >= 0)
heel = {'R': np.maximum(clip.c((1, 2.5), (12, 2.5), (16, 0), (104, 0), (110, 2.2), (120, 2.2)), 0),   # A, G: weight on the L leg
        'L': np.maximum(clip.c((1, 0), (27, 0), (31, 4.5), (34, 3.5), (49, 3.5), (51, 5.5), (55, 3.5), (78, 3.5), (83, 1.0),
                               (86, 0), (120, 0)), 0)}                              # C-E: weight on the R leg, L heel peels
# ---- head: look at the papers, then find the camera; nods on the accents; tilt in the "hi" pose. Springs = natural overshoot
hyaw_k = clip.c((1, 26), (13, 26), (17, 11), (120, 11))   # final pass: film opens on this glance, 2 f quicker + clip.c((1, 0), (112, 0), (114, 3), (119, 3), (120, 3))
hpitch_k = clip.c((1, 15), (13, 15), (17, 3), (33, 3), (35, 5), (38, 3), (49, 3), (51, 12), (55, 2), (60, 3), (120, 3))
hroll_k = clip.c((1, 0), (21, 0), (24, 2), (29, -7), (60, -7), (64, -11), (72, -12), (82, -3), (92, 0), (120, 0))   # tilt away from the hand
hyaw = spring_(hyaw_k, 3.8, 0.42); hpitch = spring_(hpitch_k, 4.2, 0.45); hroll = spring_(hroll_k, 3.2, 0.5)
hyaw_n = hyaw - 0.85 * twist; hpitch_n = hpitch - 0.5 * lean; hroll_n = hroll - 0.3 * roll    # head stabilises over the torso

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
    bake(foot[s], 'rotation_euler', clip.bf, np.radians(np.stack([heel[s], 0 * F, 0 * F], -1)))
    LA, LQ, LS = np.zeros((clip.n, 3)), [], np.zeros((clip.n, 3))
    for i in range(clip.n):
        Mp = Matrix.Translation((px[i], 0, PELZ + pz[i])) @ Euler(np.radians([lean[i], roll[i], twist[i]]).tolist(), 'XYZ').to_matrix().to_4x4() \
            @ Matrix.Diagonal((psx[i], psx[i], squash[i], 1))
        H = Mp @ Vector((sg * 0.104, 0, 0))                                         # hip socket (moves with the pelvis)
        A = Matrix.Translation(PIV[s]) @ Matrix.Rotation(math.radians(heel[s][i]), 4, 'X') @ (Vector((sg * 0.104, 0, ANKZ)) - PIV[s])
        D = H - A; sz = D.length / (PELZ - ANKZ)
        LA[i] = A; LS[i] = (sz ** -0.5, sz ** -0.5, sz)                             # volume kept: a squashed leg bulges
        LQ.append(Vector((0, 0, 1)).rotation_difference(D.normalized()) @ Quaternion((0, 0, 1), math.radians(0.5 * twist[i])))
    bake(legctl[s], 'location', clip.bf, LA); bake_q(legctl[s], LQ); bake(legctl[s], 'scale', clip.bf, LS)
    bake(shoulder[s], 'location', clip.bf, np.stack([sg * 0.185 + 0 * F, 0 * F, 0.315 + 0.0015 * clip.delay(breath, 3)], -1))

# ---- left arm: quaternion pose-to-pose; elbow / wrist follow through springs (drag, then catch up), not plain delays
SH0, SH1 = qe((0, -18, 0)), qe((-15, -105, 0))          # solved: hand beside the tilted head, clear of the ear
EL0, EL1 = qe((0, -4, 0)), qe((10, -50, 0))
WR0, WR1 = qe((0, 0, -75)), qe((0, 0, -20))
w_sh = raise_
w_el = spring_(raise_, 4.5, 0.42)
w_wr = spring_(raise_, 3.4, 0.38)
# hanging-arm life (fades out while the arm is up): wind-back before the launch, pendulum after the drop, torso inertia
gateL = (1 - up_) ** 2
swL = (spring_(clip.c((1, -2), (12, -2), (18, 1), (21, 2), (23, 8), (26, 0), (86, 0), (91, -7), (95, 6), (99, -2.5),
                      (104, 1), (110, 0), (120, 0)), 3.0, 0.4) + 2.5 * lagT + clip.drift(1.0, 0.4, 41)) * gateL
elL = (spring_(swL, 3.2, 0.35) - swL) * 0.8                 # elbow drags behind the shoulder swing
qs_sh, qs_el, qs_wr = [], [], []
for i in range(clip.n):
    qs_sh.append(pose_blend(SH0, SH1, w_sh[i]) @ Quaternion((0, 1, 0), math.radians(sh_part[i])) @ Quaternion((1, 0, 0), math.radians(swL[i])))
    qs_el.append(pose_blend(EL0, EL1, w_el[i]) @ Quaternion((0, 1, 0), math.radians(we[i])) @ Quaternion((1, 0, 0), math.radians(elL[i])))
    qs_wr.append(pose_blend(WR0, WR1, w_wr[i]) @ Quaternion((0, 1, 0), math.radians(wr_follow[i])))
bake_q(shoulder['L'], qs_sh); bake_q(elbow['L'], qs_el); bake_q(wrist['L'], qs_wr)
# final pass (HANDS_PLAN 1a): at the outward wave extremes the hand lay at 90 deg (thumb up, fingers sideways). Pull the
# baked wrist part of the way toward "palm to camera, fingers up" (world axes; Cam is built after the acting) (weight S1_AIMW), the swing keeps some
# wrist life. Ramped to 0 before f64 so the seq-1 end pose (seq1_end.json) is unchanged by this layer.
import sys as _sys; _sys.path.insert(0, SRC); import hands as _H
_sc = bpy.context.scene; _AW = float(os.environ.get('S1_AIMW', '0.65')); _FING = os.environ.get('S1_FING', 'up+0.3*out_L')
_aw = clip.c((1, 0), (27, 0), (31, 1), (58, 1), (62, 0), (120, 0)) * _AW
_qn = list(qs_wr)
for _i, _f in enumerate(clip.bf):
    if _aw[_i] <= 0: continue
    _sc.frame_set(int(_f)); _at = wrist['L'].matrix_world.translation
    _qa = _H.aim_wrist(_H.parent_rot(wrist['L']), _H.words('fwd'), _H.words(_FING), 'L')   # world: the seq-1 camera looks down +Y
    if _qn[_i].dot(_qa) < 0: _qa.negate()
    _qn[_i] = _qn[_i].slerp(_qa, float(_aw[_i]))
bake_q(wrist['L'], _qn)
# ---- right arm (screen left): not a mirror. Swings back on the crouch, thrown forward/out by the launch, a little
# fist-pump on "bon-jour bon-JOUR !", drops with a pendulum overshoot, reacts to the landing bounce; inertia everywhere
swR = spring_(clip.c((1, -3), (12, -3), (18, -1), (21, 0), (23, 9), (27, -12), (31, -7), (36, -5), (40, -14), (44, -16),
                     (47, -14), (51, -20), (55, -15), (58, -12), (62, -3), (66, 2.5), (70, -2), (80, -2), (88, 2), (94, -7),
                     (99, 0.5), (106, -2), (120, -2)), 3.0, 0.4) - 2.5 * lagT + clip.drift(1.2, 0.4, 31)       # + = back
abdR = 18 + spring_(clip.c((1, 0), (21, 0), (23, -2), (27, 7), (31, 4), (58, 4), (64, 1.5), (80, 1.5), (90, 0), (95, 5),
                           (100, 0), (120, 0)), 3.0, 0.4) - 500 * lagX + clip.drift(1.0, 0.35, 5) \
    + spring_(clip.c((1, 0), (37, 0), (41, 10), (58, 10), (64, 0), (120, 0)), 3.0, 0.5)    # elbow opens out so the cuff clears the belly
elbRx = spring_(clip.c((1, -6), (36, -6), (40, -28), (43, -50), (45, -42), (47, -52), (51, -64), (53, -52), (56, -55),
                       (60, -32), (65, -4), (68, -9), (72, -5), (120, -5)), 4.0, 0.45) \
    + 0.6 * (spring_(swR, 3.0, 0.35) - swR) + clip.drift(1.5, 0.5, 8)                                         # - = forearm forward
elbRy = 4 + spring_(7 * up_, 3, 0.4)
wrRx = 0.9 * (spring_(elbRx, 3.4, 0.35) - elbRx) + clip.drift(3, 0.45, 12)
wrR = 66 + clip.drift(4, 0.4, 11)
bake_q(shoulder['R'], [qe((swR[i], abdR[i], 0)) for i in range(clip.n)])
bake_q(elbow['R'], [qe((elbRx[i], elbRy[i], 0)) for i in range(clip.n)])
bake_q(wrist['R'], [qe((wrRx[i], 0, wrR[i])) for i in range(clip.n)])
sway = roll                                                # (kept name)
drive = hroll_n + roll + 150 * px; drive_p = hpitch_n + lean
ant.rotation_mode = 'XYZ'
bake(ant, 'rotation_euler', clip.bf, np.radians(np.stack([(clip.spring(drive_p, 3.2, 0.22) - drive_p) * 2.2,
                                                         (clip.spring(drive, 3.2, 0.22) - drive) * 2.2, 0 * F], -1)))


# ---- face timing
blink = clip.c((1, 1), (14, 1), (15, 0.1), (17, 0.1), (18, 1), (105, 1), (107, 0.06), (110, 0.06), (112, 1), (120, 1))
happy = clip.c((1, 0), (23, 0), (24, 0.5), (25, 1), (30, 1), (31, 0.5), (32, 0), (49, 0), (50, 1), (54, 1), (55, 0), (62, 0), (63, 0.5), (64, 1), (71, 1),
               (72, 0.5), (73, 0), (120, 0))
smile = clip.c((1, 0.35), (16, 0.35), (22, 1), (120, 1))
gx = clip.c((1, 0.016), (12, 0.016), (13, 0.0015), (78, 0.0015), (79, -0.004), (85, -0.004), (86, 0.0015), (113, 0.0015),
            (114, 0.011), (120, 0.011))
gz = clip.c((1, -0.013), (12, -0.013), (13, 0.0), (120, 0.0))
