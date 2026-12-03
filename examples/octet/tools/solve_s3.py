"""Arm pose solver for sequence 3 (root frame, pelvis neutral) -- reuses the vertex sets / SDFs of solve_s2.py.
Mode 'flex' (robot R arm = screen-left, bicep flex), built ANALYTICALLY instead of an euler grid (fast):
  upper-arm direction ud (azimuth/elevation grid) + forearm direction fd (grid) ->
  shoulder matrix Rs with Rs@(0,0,-1)=ud and Rs@(0,-1,0)=b (fold side: component of fd normal to ud, where the bicep
  bulges), elbow = pure hinge Rx(-theta) (theta = angle ud->fd), wrist euler grid for the fist.
  Head rotated by the neck euler (pitch HP, roll HR, yaw HY); roll + = top toward robot L = away from the R arm.
   python build/solve_s3.py flex HP HR HY KU KF
Prints the best poses as quaternions (w, x, y, z) ready to paste into src/acting_seq3.py.
"""
import numpy as np, math, sys, itertools
src = open('tools/solve_s2.py', encoding='utf-8').read()
exec(src[:src.index('R = lambda')])                       # E, mir, sdf_body, sdf_head, UPPER/FORE/CUFF/HAND_L, UA, CUFF_Z
which = sys.argv[1]


def unit(v): v = np.asarray(v, float); return v / np.linalg.norm(v)


def m2q(M):
    """rotation matrix -> quaternion (w, x, y, z)"""
    t = np.trace(M)
    if t > 0:
        s = math.sqrt(t + 1) * 2; return np.array([0.25 * s, (M[2, 1] - M[1, 2]) / s, (M[0, 2] - M[2, 0]) / s, (M[1, 0] - M[0, 1]) / s])
    i = int(np.argmax(np.diag(M)))
    if i == 0:
        s = math.sqrt(1 + M[0, 0] - M[1, 1] - M[2, 2]) * 2
        return np.array([(M[2, 1] - M[1, 2]) / s, 0.25 * s, (M[0, 1] + M[1, 0]) / s, (M[0, 2] + M[2, 0]) / s])
    if i == 1:
        s = math.sqrt(1 + M[1, 1] - M[0, 0] - M[2, 2]) * 2
        return np.array([(M[0, 2] - M[2, 0]) / s, (M[0, 1] + M[1, 0]) / s, 0.25 * s, (M[1, 2] + M[2, 1]) / s])
    s = math.sqrt(1 + M[2, 2] - M[0, 0] - M[1, 1]) * 2
    return np.array([(M[1, 0] - M[0, 1]) / s, (M[0, 2] + M[2, 0]) / s, (M[1, 2] + M[2, 1]) / s, 0.25 * s])


def dirv(az, el):
    """R-arm direction: az 0 = straight out (-X), + = toward the front (-Y); el + = up"""
    a, e = math.radians(az), math.radians(el)
    return np.array([-math.cos(e) * math.cos(a), -math.cos(e) * math.sin(a), math.sin(e)])


def chain_m(Rs, Re_rel, Rw_rel, ku, kf):
    S = np.array([-0.185, 0, 0.315]); Re = Rs @ Re_rel; Rw = Re @ Rw_rel
    Ep = S + Rs @ [0, 0, -UA * ku]; Wp = Ep + Re @ [0, 0, (CUFF_Z - 0.006) * kf]
    up = S + (mir(UPPER) * [1, 1, ku]) @ Rs.T
    fo = Ep + np.vstack([mir(FORE) * [1, 1, kf], mir(CUFF) + [0, 0, CUFF_Z * (kf - 1)]]) @ Re.T
    ha = Wp + mir(HAND_L) @ Rw.T
    return dict(up=up, fo=fo, ha=ha, hc=Wp + Rw @ mir(HAND_Lc), palm=Rw @ [0, -1, 0], fing=Rw @ [0, 0, -1], el=Ep, wrist=Wp)


if which == 'flex':
    HP, HR, HY, KU, KF = (float(v) for v in sys.argv[2:7])
    PIV = np.array([0, 0, 0.352]); RH = E(HP, HR, HY)
    sdf_head_t = lambda p: sdf_head((np.atleast_2d(p) - PIV) @ RH + PIV)
    out = []
    for az_u, el_u, az_f, el_f in itertools.product(range(0, 61, 10), range(-10, 31, 5), range(-40, 81, 20), range(50, 91, 10)):
        ud = dirv(az_u, el_u); fd = dirv(az_f, el_f) if el_f < 90 else np.array([0, 0, 1.0])
        th = math.acos(np.clip(ud @ fd, -1, 1))
        if not (math.radians(70) <= th <= math.radians(115)): continue
        b = unit(fd - (fd @ ud) * ud)
        Rs = np.stack([np.cross(b, ud), -b, -ud], 1)                       # columns = images of x, y, z
        Re_rel = E(-math.degrees(th), 0, 0)
        c0 = chain_m(Rs, Re_rel, np.eye(3), KU, KF)
        if sdf_head_t(c0['fo']).min() < 0.015 or sdf_head_t(c0['up']).min() < 0.012 or sdf_body(c0['fo']).min() < 0.006: continue
        for wr in itertools.product(range(-40, 41, 20), (0,), range(-90, 91, 30)):
            c = chain_m(Rs, Re_rel, E(*wr), KU, KF)
            hh = sdf_head_t(c['ha']).min()
            if hh < 0.02 or sdf_body(c['ha']).min() < 0.01: continue
            hc = c['hc']
            # fist high and out, palm toward the head, forearm close to vertical, bicep side (b) facing up/front
            s_ = abs(hc[2] - 0.47) * 6 + (1 - fd[2]) * 1.5 + (1 - c['palm'] @ unit((1, 0.2, 0))) * 0.6 + (1 - b @ unit((0, -0.4, 0.9))) * 0.8 \
                + max(0, hc[0] + 0.25) * 8 - min(hh, 0.05) * 8 + abs(wr[0]) / 400
            out.append((s_, (az_u, el_u, az_f, el_f, wr), Rs, Re_rel, c, hh, sdf_head_t(c['fo']).min(), sdf_head_t(c['up']).min()))
    out.sort(key=lambda r: r[0])
    for s_, prm, Rs, Re_rel, c, hh, hf, hu in out[:6]:
        print('FLEX', sys.argv[2:7], round(s_, 3), prm, 'hand', c['hc'].round(3), 'elbow', c['el'].round(3), 'palm', c['palm'].round(2),
              'head h/f/u %.4f %.4f %.4f' % (hh, hf, hu))
        print('   QS', [round(float(x), 5) for x in m2q(Rs)], 'QE', [round(float(x), 5) for x in m2q(Re_rel)],
              'WR_EULER', prm[4], flush=True)
