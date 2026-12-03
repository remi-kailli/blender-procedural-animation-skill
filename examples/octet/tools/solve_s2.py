"""Arm pose solver for sequence 2 (root frame, pelvis neutral). Euler XYZ (Blender) = Rz@Ry@Rx, degrees."""
import numpy as np, itertools, math, sys
V = np.load('build/armverts.npz')
UA, CUFF_Z = 0.070, -0.060
sub = lambda a, k: a[::k]
UPPER = sub(V['UpperArm_L'], 20); FORE = sub(V['Forearm_L'], 20); CUFF = sub(V['Cuff_L'], 20); HAND_L = sub(V['Hand_L'], 25)
HAND_Lc = V['Hand_L'].mean(0)


def mir(a): return a * np.array([-1, 1, 1])


def E(x, y, z):
    x, y, z = map(math.radians, (x, y, z))
    Rx = np.array([[1, 0, 0], [0, math.cos(x), -math.sin(x)], [0, math.sin(x), math.cos(x)]])
    Ry = np.array([[math.cos(y), 0, math.sin(y)], [0, 1, 0], [-math.sin(y), 0, math.cos(y)]])
    Rz = np.array([[math.cos(z), -math.sin(z), 0], [math.sin(z), math.cos(z), 0], [0, 0, 1]])
    return Rz @ Ry @ Rx


def sd_ell(p, c, r):
    q = p - np.asarray(c); r = np.asarray(r, float)
    k0 = np.linalg.norm(q / r, axis=-1); k1 = np.linalg.norm(q / (r * r), axis=-1)
    return k0 * (k0 - 1.0) / np.maximum(k1, 1e-9)


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)


def smax(a, b, k): return -smin(-a, -b, k)


def rcyl(p, c, axis, r, h, rr):
    q = p - np.asarray(c); a = q[..., axis]; rad = np.linalg.norm(np.delete(q, axis, -1), axis=-1)
    d = np.stack([rad - r + rr, np.abs(a) - h + rr], -1)
    return np.linalg.norm(np.maximum(d, 0), axis=-1) + np.minimum(d.max(-1), 0) - rr


def sdf_body(p):
    d = smax(sd_ell(p, (0, 0, 0.245), (0.184, 0.168, 0.138)), p[..., 2] - 0.352, 0.04)
    for sg in (-1, 1):
        d = np.minimum(d, rcyl(p, (sg * 0.104, 0, 0.152), 2, 0.058, 0.03, 0.02))
        d = np.minimum(d, rcyl(p, (sg * 0.104, 0, 0.092), 2, 0.058, 0.06, 0.026))
    return d


def sdf_head(p):
    d = sd_ell(p, (0, 0, 0.535), (0.24, 0.208, 0.2))
    for sg in (-1, 1):
        d = np.minimum(d, rcyl(p, (sg * 0.236, 0, 0.517), 0, 0.086, 0.032, 0.02))
        d = np.minimum(d, rcyl(p, (sg * 0.268, 0, 0.517), 0, 0.056, 0.012, 0.01))
    return d


def chain(side, sh, el, wr, k=1.0):
    sg = -1 if side == 'R' else 1
    m = (lambda a: mir(a)) if side == 'R' else (lambda a: a)
    S = np.array([sg * 0.185, 0, 0.315]); Rs = E(*sh); Re = Rs @ E(*el); Rw = Re @ E(*wr)
    ku, kf = (k, k) if np.isscalar(k) else k
    Ep = S + Rs @ [0, 0, -UA * ku]; Wp = Ep + Re @ [0, 0, (CUFF_Z - 0.006) * kf]
    up = S + (m(UPPER) * [1, 1, ku]) @ Rs.T; fo = Ep + np.vstack([m(FORE) * [1, 1, kf], m(CUFF) + [0, 0, CUFF_Z * (kf - 1)]]) @ Re.T; ha = Wp + m(HAND_L) @ Rw.T
    hc = Wp + Rw @ m(HAND_Lc); palm = Rw @ [0, -1, 0]; fing = Rw @ [0, 0, -1]
    return dict(up=up, fo=fo, ha=ha, hc=hc, palm=palm, fing=fing, wrist=Wp, thumb=Rw @ [-sg * 0 + (1 if side == 'L' else -1), 0, 0])


def clear(c):
    return dict(body_fo=sdf_body(c['fo']).min(), body_ha=sdf_body(c['ha']).min(),
                head=min(sdf_head(c['up']).min(), sdf_head(c['fo']).min(), sdf_head(c['ha']).min()))


def search(side, score, shr, elr, wrr, k=1.0):
    best = []
    for sh in itertools.product(*shr):
        for el in itertools.product(*elr):
            c0 = chain(side, sh, el, (0, 0, 0), k)
            if sdf_body(c0['fo']).min() < 0.003 or sdf_head(c0['fo']).min() < 0.01: continue
            for wr in itertools.product(*wrr):
                c = chain(side, sh, el, wr, k); s_ = score(c)
                if s_ is not None: best.append((s_, sh, el, wr))
    best.sort(key=lambda r: r[0])
    return best[:5]


def report(side, sh, el, wr):
    c = chain(side, sh, el, wr); cl = clear(c)
    print(f'  {side} sh{sh} el{el} wr{wr}: hand {c["hc"].round(3)} palm {c["palm"].round(2)} fing {c["fing"].round(2)} '
          f'clear body_fo {cl["body_fo"]:.4f} body_hand {cl["body_ha"]:.4f} head {cl["head"]:.4f}')


R = lambda a, b, s: range(a, b + 1, s)
which = sys.argv[1] if len(sys.argv) > 1 else 'all'

if which in ('chest', 'all'):
    def sc_chest(c):
        hb = sdf_body(c['ha']).min()
        if hb < 0.002 or sdf_head(c['ha']).min() < 0.01: return None
        hc = c['hc']
        return abs(hb - 0.005) * 200 + (hc[0] + 0.0) * 6 + abs(hc[2] - 0.25) * 6 + (1 - c['palm'][1]) * 1.0 + max(0, hc[1] + 0.12) * 20
    print('CHEST (R)')
    for r_ in search('R', sc_chest, (R(-110, 0, 10), R(-20, 40, 10), R(-60, 60, 30)), (R(-120, 0, 10), (-30, 0, 30), (0,)),
                     (R(-40, 40, 20), (0,), R(-90, 90, 30))): print(r_[0]); report('R', *r_[1:])

if which in ('hero', 'all'):
    for side in ('R', 'L'):
        sg = -1 if side == 'R' else 1
        def sc_hero(c, sg=sg):
            if sdf_head(c['ha']).min() < 0.025 or sdf_body(c['ha']).min() < 0.01: return None
            hc = c['hc']
            return abs(hc[2] - 0.46) * 8 + abs(hc[0] - sg * 0.40) * 8 + abs(hc[1] + 0.05) * 4 + (1 + c['palm'][1]) * 0.6 + (1 - c['fing'][2]) * 0.4
        print('HERO', side)
        ys = R(20, 110, 10) if side == 'R' else R(-110, -20, 10)
        for r_ in search(side, sc_hero, (R(-40, 20, 10), ys, (0,)), (R(-60, 0, 10), (-sg * 20, 0, sg * 20), (0,)),
                         (R(-40, 40, 20), (0,), R(-90, 90, 30))): print(r_[0]); report(side, *r_[1:])

if which in ('present', 'all'):
    def sc_pres(c):
        if sdf_head(c['ha']).min() < 0.02 or sdf_body(c['ha']).min() < 0.012: return None
        hc = c['hc']
        return abs(hc[2] - 0.30) * 8 + abs(hc[0] + 0.36) * 8 + abs(hc[1] - 0.03) * 4 + (1 - c['palm'][2]) * 0.8 + abs(c['fing'][2]) * 0.3
    print('PRESENT (R)')
    for r_ in search('R', sc_pres, (R(-30, 60, 10), R(30, 90, 10), (-30, 0, 30)), (R(-60, 0, 10), (-30, 0, 30), (0,)),
                     (R(-60, 60, 30), (0,), R(-90, 90, 30))): print(r_[0]); report('R', *r_[1:])

if which == 'hips':
    for side in ('R', 'L'):
        sg = -1 if side == 'R' else 1
        def sc_hip(c, sg=sg):
            hb = sdf_body(c['ha']).min()
            if hb < 0.002: return None
            hc = c['hc']; el = (c['wrist'] + chain_el[0]) if False else None
            return abs(hb - 0.005) * 200 + abs(hc[2] - 0.21) * 8 + abs(hc[1] + 0.01) * 6 + (1 - (-sg) * c['palm'][0]) * 0.8 + abs(c['fing'][2] + 0.3) * 0.3
        print('HIPS', side)
        ys = R(10, 70, 10) if side == 'R' else R(-70, -10, 10)
        for r_ in search(side, sc_hip, (R(-30, 30, 10), ys, (-30, 0, 30)), (R(-110, -30, 10), (-sg * 30, 0), (0,)),
                         (R(-40, 40, 20), (0,), R(-90, 90, 30))): print(r_[0]); report(side, *r_[1:])

if which == 'pres2':
    def sc_p2(c):
        if sdf_head(c['ha']).min() < 0.02 or sdf_body(c['ha']).min() < 0.012: return None
        hc = c['hc']
        return abs(hc[2] - 0.33) * 8 + abs(hc[0] + 0.34) * 8 + abs(hc[1] + 0.09) * 6 + (1 - c['palm'][2]) * 0.8 + abs(c['fing'][2]) * 0.3 + max(0, c['fing'][1]) * 1.0
    print('PRES2 (R)')
    for r_ in search('R', sc_p2, (R(-60, 0, 10), R(50, 100, 10), (-30, 0, 30)), (R(-60, 0, 15), (-30, 0, 30), (0,)),
                     (R(-60, 60, 30), (0,), R(-120, 0, 30))): print(r_[0]); report('R', *r_[1:])

MUG = np.array([-0.47, 0.03])
def sdf_mug(p):
    d = rcyl(p, (MUG[0], MUG[1], 0.21), 2, 0.17, 0.21, 0.012)
    return np.maximum(d, -rcyl(p, (MUG[0], MUG[1], 0.25), 2, 0.151, 0.20, 0.006))

if which == 'lean':
    def sc_lean(c):
        hm = sdf_mug(c['ha']).min()
        if hm < 0.002 or sdf_mug(c['fo']).min() < 0.004 or sdf_mug(c['up']).min() < 0.004: return None
        if sdf_head(c['ha']).min() < 0.015 or sdf_head(c['fo']).min() < 0.012: return None
        hc = c['hc']
        return abs(hm - 0.004) * 150 + abs(hc[2] - 0.44) * 6 + abs(hc[0] - (MUG[0] + 0.165)) * 6 + abs(hc[1] - MUG[1]) * 2 \
            + (1 + c['palm'][2]) * 0.6 + max(0, c['fing'][0] + 0.3) * 0.8
    print('LEAN (R)')
    for r_ in search('R', sc_lean, (R(-40, 40, 10), R(80, 150, 10), (-30, 0, 30)), (R(-90, 0, 15), (-30, 0, 30), (0,)),
                     (R(-60, 60, 30), (0,), R(-120, 120, 30))): print(r_[0]); report('R', *r_[1:])

if which == 'point':
    def sc_pt(c):
        if sdf_head(c['ha']).min() < 0.012 or sdf_body(c['ha']).min() < 0.012 or sdf_head(c['fo']).min() < 0.01: return None
        hc = c['hc']; tgt = np.array([MUG[0], -0.15, 0.22]); dv = (tgt - hc) / np.linalg.norm(tgt - hc)
        return abs(hc[2] - 0.32) * 4 + max(0, hc[0] - 0.10) * 6 + max(0, hc[1] + 0.12) * 6 + (1 - c['fing'] @ dv) * 2.0 \
            + (1 + c['palm'][1]) * 0.3
    print('POINT (L)')
    for r_ in search('L', sc_pt, (R(-100, -20, 10), R(-60, 20, 10), (-60, -30, 0, 30)), (R(-100, 0, 15), (-30, 0, 30), (0,)),
                     (R(-60, 60, 30), (0,), R(-120, 120, 30))): print(r_[0]); report('L', *r_[1:])

def Ry(a):
    a = math.radians(a); return np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])

if which == 'lean2':
    dist, roll = float(sys.argv[2]), float(sys.argv[3])
    MUG = np.array([dist, 0.03]); PIVOT = np.array([0, 0, 0.152]); RR = Ry(roll)
    tw = lambda q: (q - PIVOT) @ RR.T + PIVOT
    def sdf_mug2(p):
        d = rcyl(p, (MUG[0], MUG[1], 0.21), 2, 0.17, 0.21, 0.012)
        return np.maximum(d, -rcyl(p, (MUG[0], MUG[1], 0.25), 2, 0.151, 0.20, 0.006))
    # ear / head vs mug (rotated with the body)
    ear = tw(np.array([[-0.28, 0, 0.517 - 0.086 * k] for k in np.linspace(-1, 1, 9)] + [[-0.24, 0, 0.36]]))
    print('ear clearance', sdf_mug2(ear).min().round(4), 'body', sdf_mug2(tw(np.array([[-0.184, 0, 0.245]]))).min().round(3))
    def sc_l2(c):
        ha, fo, up = tw(c['ha']), tw(c['fo']), tw(c['up'])
        hm = sdf_mug2(ha).min()
        if hm < 0.001 or sdf_mug2(fo).min() < 0.003 or sdf_mug2(up).min() < 0.003: return None
        if sdf_head(c['ha']).min() < 0.012 or sdf_head(c['fo']).min() < 0.01: return None
        hc = tw(c['hc'][None])[0]; rad = np.hypot(hc[0] - MUG[0], hc[1] - MUG[1])
        palm = RR @ c['palm']; fing = RR @ c['fing']
        return abs(hm - 0.003) * 150 + max(0, 0.455 - hc[2]) * 30 + abs(rad - 0.16) * 10 + (1 + palm[2]) * 0.8 \
            + max(0, fing[0] + 0.2) * 0.6 + abs(hc[1] - MUG[1] + 0.03) * 2
    res = search('R', sc_l2, (R(-40, 40, 10), R(100, 170, 10), (-30, 0, 30)), (R(-100, 0, 20), (-30, 0, 30), (0,)),
                 (R(-60, 60, 30), (0,), R(-120, 120, 40)))
    for r_ in res[:3]:
        c = chain('R', *r_[1:]); hc = tw(c['hc'][None])[0]
        print(dist, roll, round(r_[0], 3), r_[1:], 'hand', hc.round(3), 'palm', (RR @ c['palm']).round(2), 'fing', (RR @ c['fing']).round(2),
              'mug', round(float(sdf_mug2(tw(c['ha'])).min()), 4))

if which == 'point2':
    LOGO = np.array([-0.47, -0.17, 0.22])
    def sc_p3(c):
        if sdf_head(c['ha']).min() < 0.012 or sdf_body(c['ha']).min() < 0.012 or sdf_head(c['fo']).min() < 0.01: return None
        hc = c['hc']; dv = (LOGO - hc) / np.linalg.norm(LOGO - hc)
        Rw_x = c['thumb']
        return (1 - c['fing'] @ dv) * 3 + (1 - Rw_x[2]) * 1.2 + max(0, hc[1] + 0.10) * 4 + abs(hc[2] - 0.33) * 3
    print('POINT2 (L)')
    for r_ in search('L', sc_p3, (R(-110, -10, 10), R(-70, 10, 10), (-60, -30, 0, 30)), (R(-100, 0, 15), (-30, 0, 30), (0,)),
                     (R(-90, 90, 30), (0,), R(-180, 150, 30))): print(r_[0]); report('L', *r_[1:]); print('   thumb', chain('L', *r_[1:])['thumb'].round(2))

if which == 'lean3':
    dist, roll = float(sys.argv[2]), float(sys.argv[3])
    MUG = np.array([dist, 0.03]); PIVOT = np.array([0, 0, 0.152]); RR = Ry(roll)
    tw = lambda q: (q - PIVOT) @ RR.T + PIVOT
    def sdf_mug2(p):
        d = rcyl(p, (MUG[0], MUG[1], 0.21), 2, 0.17, 0.21, 0.012)
        return np.maximum(d, -rcyl(p, (MUG[0], MUG[1], 0.25), 2, 0.151, 0.20, 0.006))
    ear = tw(np.array([[-0.28, 0, 0.517 - 0.086 * k] for k in np.linspace(-1, 1, 9)]))
    print('ear clearance', sdf_mug2(ear).min().round(4))
    def sc_l3(c):
        ha, fo, up = tw(c['ha']), tw(c['fo']), tw(c['up'])
        hm = sdf_mug2(ha).min(); fm = sdf_mug2(fo).min()
        if hm < 0.001 or fm < 0.002 or sdf_mug2(up).min() < 0.003: return None
        if sdf_head(c['ha']).min() < 0.012 or sdf_head(c['fo']).min() < 0.01 or sdf_head(c['up']).min() < 0.006: return None
        hc = tw(c['hc'][None])[0]; rad = np.hypot(hc[0] - MUG[0], hc[1] - MUG[1])
        palm = RR @ c['palm']; fing = RR @ c['fing']
        return abs(hm - 0.003) * 100 + max(0, 0.445 - hc[2]) * 60 + max(0, rad - 0.165) * 30 + (1 + palm[2]) * 2.0 \
            + max(0, fing[2] + 0.1) * 1.5 + abs(hc[1] - MUG[1]) * 2 + min(fm, 0.03) * 10
    res = search('R', sc_l3, (R(-40, 40, 10), R(110, 180, 10), (-30, 0, 30)), (R(-120, 0, 20), (-30, 0, 30), (0,)),
                 (R(-60, 60, 30), (0,), R(-150, 150, 30)))
    for r_ in res[:3]:
        c = chain('R', *r_[1:]); hc = tw(c['hc'][None])[0]
        print(dist, roll, round(r_[0], 3), r_[1:], 'hand', hc.round(3), 'rad', round(float(np.hypot(hc[0]-MUG[0], hc[1]-MUG[1])),3), 'palm', (RR @ c['palm']).round(2), 'fing', (RR @ c['fing']).round(2),
              'mug', round(float(sdf_mug2(tw(c['ha'])).min()), 4), 'fore', round(float(sdf_mug2(tw(c['fo'])).min()), 4))

def Rz(a):
    a = math.radians(a); return np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])

if which in ('lean4', 'point4'):
    dist, my, TW, RO, PX = (float(v) for v in sys.argv[2:7])
    MUG = np.array([dist, my]); PIV_ = np.array([0, 0, 0.152]); RR = Rz(TW) @ Ry(RO)
    tw = lambda q: (q - PIV_) @ RR.T + PIV_ + np.array([PX, 0, 0])
    def sdf_mug2(p):
        d = rcyl(p, (MUG[0], MUG[1], 0.21), 2, 0.17, 0.21, 0.012)
        return np.maximum(d, -rcyl(p, (MUG[0], MUG[1], 0.25), 2, 0.151, 0.20, 0.006))
    ear = tw(np.array([[-0.28, 0, 0.517 - 0.086 * k] for k in np.linspace(-1, 1, 9)] + [[-0.184, 0, 0.245], [-0.2, 0.1, 0.245]]))
    print('ear/body clearance', sdf_mug2(ear).min().round(4))
if which == 'lean4':
    def sc_l4(c):
        ha, fo, up = tw(c['ha']), tw(c['fo']), tw(c['up'])
        hm = sdf_mug2(ha).min(); fm = sdf_mug2(fo).min()
        if hm < 0.002 or fm < 0.002 or sdf_mug2(up).min() < 0.003: return None
        if sdf_head(c['ha']).min() < 0.012 or sdf_head(c['fo']).min() < 0.01 or sdf_head(c['up']).min() < 0.006: return None
        hc = tw(c['hc'][None])[0]; rad = np.hypot(hc[0] - MUG[0], hc[1] - MUG[1])
        palm = RR @ c['palm']; fing = RR @ c['fing']
        return abs(hm - 0.004) * 100 + max(0, 0.445 - hc[2]) * 60 + max(0, rad - 0.165) * 30 + (1 + palm[2]) * 2.0 \
            + max(0, fing[2] + 0.1) * 1.5 + min(fm, 0.03) * 10
    res = search('R', sc_l4, (R(-40, 40, 10), R(100, 180, 10), (-30, 0, 30)), (R(-120, 0, 20), (-30, 0, 30), (0,)),
                 (R(-60, 60, 30), (0,), R(-150, 150, 30)))
    for r_ in res[:3]:
        c = chain('R', *r_[1:]); hc = tw(c['hc'][None])[0]
        print('LEAN4', sys.argv[2:7], round(r_[0], 3), r_[1:], 'hand', hc.round(3), 'palm', (RR @ c['palm']).round(2),
              'mug', round(float(sdf_mug2(tw(c['ha'])).min()), 4), 'fore', round(float(sdf_mug2(tw(c['fo'])).min()), 4))
if which == 'point4':
    K = 1.3; LOGO = np.array([dist, my - 0.17, 0.22])
    def sc_p4(c):
        if sdf_head(c['ha']).min() < 0.012 or sdf_body(c['ha']).min() < 0.012 or sdf_head(c['fo']).min() < 0.01 \
                or sdf_body(c['fo']).min() < 0.004: return None
        hc = tw(c['hc'][None])[0]; dv = (LOGO - hc) / np.linalg.norm(LOGO - hc)
        fing = RR @ c['fing']; th = RR @ c['thumb']
        sh_ = tw(np.array([[0.185, 0, 0.315]]))[0]; reach = np.linalg.norm(hc - sh_)
        return (1 - fing @ dv) * 3 + (1 - th[2]) * 0.8 - reach * 4 + max(0, hc[1] + 0.05) * 3
    res = search('L', sc_p4, (R(-120, 0, 10), R(-80, 20, 10), (-60, -30, 0, 30)), (R(-60, 0, 15), (-30, 0, 30), (0,)),
                 (R(-90, 90, 30), (0,), R(-180, 150, 30)), K)
    for r_ in res[:3]:
        c = chain('L', *r_[1:], K); hc = tw(c['hc'][None])[0]
        print('POINT4', round(r_[0], 3), r_[1:], 'hand', hc.round(3), 'fing', (RR @ c['fing']).round(2), 'thumb', (RR @ c['thumb']).round(2))

if which in ('lean5', 'point5'):
    dist, my, TW, RO, PX, KU, KF = (float(v) for v in sys.argv[2:9])
    MUG = np.array([dist, my]); PIV_ = np.array([0, 0, 0.152]); RR = Rz(TW) @ Ry(RO)
    tw = lambda q: (q - PIV_) @ RR.T + PIV_ + np.array([PX, 0, 0])
    def sdf_mug2(p):
        d = rcyl(p, (MUG[0], MUG[1], 0.21), 2, 0.17, 0.21, 0.012)
        return np.maximum(d, -rcyl(p, (MUG[0], MUG[1], 0.25), 2, 0.151, 0.20, 0.006))
    ear = tw(np.array([[-0.28, 0, 0.517 - 0.086 * k] for k in np.linspace(-1, 1, 9)] + [[-0.184, 0, 0.245], [-0.2, 0.1, 0.245], [-0.2, -0.1, 0.245]]))
    print('ear/body clearance', sdf_mug2(ear).min().round(4), flush=True)
if which == 'lean5':
    def sc_l5(c):
        ha, fo, up = tw(c['ha']), tw(c['fo']), tw(c['up'])
        hm = sdf_mug2(ha).min(); fm = sdf_mug2(fo).min()
        if hm < 0.002 or fm < 0.002 or sdf_mug2(up).min() < 0.003: return None
        if sdf_head(c['ha']).min() < 0.012 or sdf_head(c['fo']).min() < 0.01 or sdf_head(c['up']).min() < 0.006: return None
        hc = tw(c['hc'][None])[0]; rad = np.hypot(hc[0] - MUG[0], hc[1] - MUG[1])
        palm = RR @ c['palm']; fing = RR @ c['fing']
        return abs(hm - 0.004) * 100 + max(0, 0.445 - hc[2]) * 60 + max(0, rad - 0.165) * 30 + (1 + palm[2]) * 2.0 \
            + max(0, fing[2] + 0.1) * 1.5 + min(fm, 0.03) * 10 + max(0, 0.03 - sdf_head(c['ha']).min()) * 30
    res = search('R', sc_l5, (R(-40, 40, 10), R(100, 180, 10), (-30, 0, 30)), (R(-120, 0, 20), (-30, 0, 30), (0,)),
                 (R(-60, 60, 30), (0,), R(-150, 150, 30)), (KU, KF))
    for r_ in res[:3]:
        c = chain('R', *r_[1:], (KU, KF)); hc = tw(c['hc'][None])[0]
        print('LEAN5', sys.argv[2:9], round(r_[0], 3), r_[1:], 'hand', hc.round(3), 'palm', (RR @ c['palm']).round(2),
              'mug', round(float(sdf_mug2(tw(c['ha'])).min()), 4), 'fore', round(float(sdf_mug2(tw(c['fo'])).min()), 4),
              'headclr', round(float(sdf_head(c['ha']).min()), 4), flush=True)
if which == 'point5':
    LOGO = np.array([dist, my - 0.17, 0.22])
    def sc_p5(c):
        if sdf_head(c['ha']).min() < 0.012 or sdf_body(c['ha']).min() < 0.012 or sdf_head(c['fo']).min() < 0.01 \
                or sdf_body(c['fo']).min() < 0.004: return None
        hc = tw(c['hc'][None])[0]; dv = (LOGO - hc) / np.linalg.norm(LOGO - hc)
        fing = RR @ c['fing']; th = RR @ c['thumb']
        gap = min(sdf_body(c['ha']).min(), 0.07)
        return (1 - fing @ dv) * 3 + (1 - th[2]) * 0.6 + np.linalg.norm(LOGO - hc) * 5 - gap * 15
    res = search('L', sc_p5, (R(-120, 0, 10), R(-90, 20, 10), (-60, -30, 0, 30)), (R(-60, 0, 15), (-30, 0, 30), (0,)),
                 (R(-90, 90, 30), (0,), R(-180, 150, 30)), (KU, KF))
    for r_ in res[:4]:
        c = chain('L', *r_[1:], (KU, KF)); hc = tw(c['hc'][None])[0]
        print('POINT5', round(r_[0], 3), r_[1:], 'hand', hc.round(3), 'dlogo', round(float(np.linalg.norm(LOGO - hc)), 3),
              'gap', round(float(sdf_body(c['ha']).min()), 3), 'fing', (RR @ c['fing']).round(2), 'thumb', (RR @ c['thumb']).round(2), flush=True)
