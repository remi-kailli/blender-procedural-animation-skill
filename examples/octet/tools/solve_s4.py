"""Arm pose solver for sequence 4 (root frame, pelvis neutral; same analytic chain as solve_s3.py, both sides).
  python build/solve_s4.py whisper HP HR HY KU KF   -> robot R arm (screen-left): open hand beside the mouth corner
                                                       of the visor, palm toward the face centre, fingers up
  python build/solve_s4.py point   HP HR HY KU KF   -> robot L arm (screen-right): index toward the camera (-Y, a bit
                                                       right and down), arm reaching forward under the head
Prints quaternions (w, x, y, z) for shoulder / elbow (hinge) and the wrist euler (deg) to paste in src/acting_seq4.py.
"""
import numpy as np, math, sys, itertools, os
src = open('tools/solve_s2.py', encoding='utf-8').read()
exec(src[:src.index('R = lambda')])
s3 = open('tools/solve_s3.py', encoding='utf-8').read()
exec(s3[s3.index('def unit'):s3.index('def chain_m')])          # unit, m2q, dirv
mode = sys.argv[1]
HP, HR, HY, KU, KF = (float(v) for v in sys.argv[2:7])
side = 'R' if mode == 'whisper' else 'L'
sg = -1 if side == 'R' else 1
m = mir if side == 'R' else (lambda a: a)
PIV = np.array([0, 0, 0.352]); RH = E(HP, HR, HY)
sdf_head_t = lambda p: sdf_head((np.atleast_2d(p) - PIV) @ RH + PIV)


def dv(az, el):                       # az 0 = straight out sideways, + = toward the front (-Y); el + = up
    a, e = math.radians(az), math.radians(el)
    return np.array([sg * math.cos(e) * math.cos(a), -math.cos(e) * math.sin(a), math.sin(e)])


def chain(Rs, Re_rel, Rw_rel):
    S = np.array([sg * 0.185, 0, 0.315]); Re = Rs @ Re_rel; Rw = Re @ Rw_rel
    Ep = S + Rs @ [0, 0, -UA * KU]; Wp = Ep + Re @ [0, 0, (CUFF_Z - 0.006) * KF]
    up = S + (m(UPPER) * [1, 1, KU]) @ Rs.T
    fo = Ep + np.vstack([m(FORE) * [1, 1, KF], m(CUFF) + [0, 0, CUFF_Z * (KF - 1)]]) @ Re.T
    ha = Wp + m(HAND_L) @ Rw.T
    return dict(up=up, fo=fo, ha=ha, hc=Wp + Rw @ m(HAND_Lc), palm=Rw @ [0, -1, 0], fing=Rw @ [0, 0, -1], el=Ep, wrist=Wp)


# visor lower corner on the arm side (head turned by the neck euler)
corner = (np.array([sg * 0.175, -0.165, 0.445]) - PIV) @ RH.T + PIV
TGT = corner + np.array([sg * 0.015, -0.035, -0.005]) if mode == 'whisper' else np.array([sg * 0.22, -0.18, 0.35])
TGT = TGT + np.array([float(v) for v in os.environ.get('S4_DT', '0,0,0').split(',')])   # v2: shift target (m)
CAMDIR = unit((0.42, -0.9, -0.08))
arms = []
for az_u, el_u, az_f, el_f in itertools.product(range(-10, 91, 10), range(-40, 71, 10), range(-10, 101, 10), range(-30, 91, 10)):
    ud = dv(az_u, el_u); fd = dv(az_f, el_f) if el_f < 90 else np.array([0, 0, 1.0])
    th = math.acos(np.clip(ud @ fd, -1, 1))
    if th > math.radians(130): continue
    if th < 0.05: continue
    b = unit(fd - (fd @ ud) * ud)
    Rs = np.stack([np.cross(b, ud), -b, -ud], 1)
    Re_rel = E(-math.degrees(th), 0, 0)
    c0 = chain(Rs, Re_rel, np.eye(3))
    tip = c0['wrist'] + fd * 0.045                   # rough hand centre
    e = np.linalg.norm(tip - TGT)
    if e > 0.06: continue
    if sdf_head_t(c0['fo']).min() < 0.010 or sdf_head_t(c0['up']).min() < 0.008 or sdf_body(c0['fo']).min() < 0.008 \
            or sdf_body(c0['up'][np.abs(c0['up'][:, 0]) < 0.14]).min(initial=1) < 0.0: continue
    arms.append((e, (az_u, el_u, az_f, el_f), Rs, Re_rel, fd, ud))
arms.sort(key=lambda r: r[0]); print('arm candidates', len(arms), flush=True)
out = []
for e, prm, Rs, Re_rel, fd, ud_ in arms[:30]:
    for wr in itertools.product(range(-60, 61, 15), range(-45, 46, 15), range(-180, 180, 30)):
        c = chain(Rs, Re_rel, E(*wr))
        hh = sdf_head_t(c['ha']).min(); hb = sdf_body(c['ha']).min()
        if hh < 0.006 or hb < 0.008: continue
        if mode == 'whisper':      # palm faces the face centre (+/-X inward, a bit back), fingers up
            s_ = np.linalg.norm(c['hc'] - TGT) * 20 + (1 - c['palm'] @ unit((-sg, 0.35, 0))) * 0.8 + (1 - c['fing'] @ unit((0, -0.2, 1))) * 0.8 \
                + max(0, 0.02 - hh) * 30
        else:                      # finger toward the camera, hand well out in front, wrist straight-ish
            s_ = (1 - c['fing'] @ CAMDIR) * 3 + (1 - fd @ unit((0.45, -0.9, 0.08))) * 1.0 + np.linalg.norm(c['hc'] - TGT) * 4 \
                + (abs(wr[0]) + abs(wr[1])) / 600 + (1 - c['palm'] @ unit((-sg, 0, -0.3) if not os.environ.get('S4_PDOWN') else (-0.3 * sg, 0, -1))) * float(os.environ.get('S4_PW', '0.3')) \
                + (math.acos(np.clip(ud_ @ fd, -1, 1)) * float(os.environ.get('S4_STRAIGHT', '0')) if True else 0)
        out.append((s_, prm, wr, Rs, Re_rel, c, hh, sdf_head_t(c['fo']).min(), hb))
out.sort(key=lambda r: r[0])
print('target', TGT.round(3))
for s_, prm, wr, Rs, Re_rel, c, hh, hf, hb in out[:4]:
    print(mode.upper(), sys.argv[2:7], round(s_, 3), prm, wr, 'hand', c['hc'].round(3), 'palm', c['palm'].round(2), 'fing', c['fing'].round(2),
          'head h/f %.4f %.4f body %.4f' % (hh, hf, hb))
    print('   QS', [round(float(x), 5) for x in m2q(Rs)], 'QE', [round(float(x), 5) for x in m2q(Re_rel)], 'WR_EULER', wr, flush=True)
