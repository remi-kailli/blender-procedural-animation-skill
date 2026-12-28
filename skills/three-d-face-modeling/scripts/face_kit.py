"""face_kit: stylized character face built from surfaces that are smooth by construction (numpy; bpy only for the assembly).

Principle
- Surface: round shape r(direction) = polynomial with few coefficients, fitted to three outlines. Too few settings to make a bump.
- Face: lays on a Surface a mouth (a real hole with a round edge), eyelids (the skin itself), eyebrows and soft volumes.
- Primitives: tube, ball, ring, loft, spline, join. Every part returns (vertices, quad faces).

Frame: x screen right, y backwards (the face looks towards -y), z up. s = +1 for the right side of the screen, -1 for the left.
Scale: the lengths assume a head about 0.55 unit wide. Model at that size, scale afterwards.
BASE, EYE, BROW and MOUTH are neutral demo values, not a design: read yours on the approved sheet."""
import math
import numpy as np

A = np.array
rad = np.radians


# ------------------------------------------------------------------ math
def unit(v):
    v = np.asarray(v, float)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def smooth(a, b, x):
    """soft transition from 0 to 1 between a and b (zero slope and curvature at both ends)"""
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * t * (t * (6 * t - 15) + 10)


def bump(d, c, w):
    """round hill around direction c, width w in radians"""
    return np.exp(-((1 - d @ unit(c)) * 2 / w ** 2))


def spline(P, n):
    """natural cubic curve through the points"""
    P = A(P, float)
    k = len(P)
    t = np.linspace(0, 1, k)
    h = t[1] - t[0]
    M = np.eye(k) * 4
    for i in range(1, k - 1):
        M[i, i - 1] = M[i, i + 1] = 1
    M[0] = M[-1] = 0
    M[0, 0] = M[-1, -1] = 1
    b = np.zeros_like(P)
    b[1:-1] = 6 * (P[2:] - 2 * P[1:-1] + P[:-2]) / h ** 2
    m = np.linalg.solve(M, b)
    s = np.linspace(0, 1, n)
    i = np.minimum((s / h).astype(int), k - 2)
    u, w = (s - t[i])[:, None], (t[i + 1] - s)[:, None]
    return (m[i] * w ** 3 + m[i + 1] * u ** 3) / (6 * h) + (P[i] / h - m[i] * h / 6) * w + (P[i + 1] / h - m[i + 1] * h / 6) * u


# ------------------------------------------------------------------ primitives: (vertices, faces)
def grid_faces(n, m, wrap=False):
    i, j = np.meshgrid(np.arange(n - 1), np.arange(m if wrap else m - 1), indexing='ij')
    j2 = (j + 1) % m
    return np.stack([i * m + j, i * m + j2, (i + 1) * m + j2, (i + 1) * m + j], -1).reshape(-1, 4)


def ball(c, r, F=np.eye(3), n=64):
    """ellipsoid; r = half axes, F = axes as rows"""
    t, a = np.meshgrid(np.linspace(0, math.pi, n // 2 + 1), np.linspace(0, 2 * math.pi, n, endpoint=False), indexing='ij')
    u = np.stack([np.sin(t) * np.cos(a), np.sin(t) * np.sin(a), np.cos(t)], -1).reshape(-1, 3)
    return A(c) + (u * A(r)) @ F, grid_faces(n // 2 + 1, n, True)


def tube(P, R, up=None, flat=1., k=48):
    """rod with round ends along P; R = radius per point; flat = flattening along `up`"""
    P, R = A(P, float), np.broadcast_to(A(R, float), (len(P),))
    T = unit(np.gradient(P, axis=0))
    up = np.broadcast_to(A([0, 1., .001]) if up is None else A(up, float), P.shape)
    U = unit(up - (up * T).sum(1, keepdims=True) * T)
    B = np.cross(T, U)
    t = np.linspace(0, math.pi / 2, 14)
    Q, S = [], []
    for a in t[:-1]:
        Q.append(P[0] - T[0] * R[0] * math.cos(a)), S.append(R[0] * math.sin(a))
    n0 = len(Q)
    Q += list(P)
    S += list(R)
    for a in t[:-1][::-1]:
        Q.append(P[-1] + T[-1] * R[-1] * math.cos(a)), S.append(R[-1] * math.sin(a))
    ix = np.clip(np.arange(len(Q)) - n0, 0, len(P) - 1)
    Q, S = A(Q), A(S)
    a = np.linspace(0, 2 * math.pi, k, endpoint=False)
    p = Q[:, None] + S[:, None, None] * (np.cos(a)[:, None] * B[ix][:, None] + flat * np.sin(a)[:, None] * U[ix][:, None])
    return p.reshape(-1, 3), grid_faces(len(Q), k, True)


def ring(c, T, B, D, a, b, r, k=96):
    """solid disc with a round rim: half axes a (axis B) and b (axis D), thickness 2r along T"""
    ph = np.linspace(-math.pi / 2, math.pi / 2, 25)
    rows = [(None, -r)] + [(np.cos(p), r * np.sin(p)) for p in ph] + [(None, r)]
    t = np.linspace(0, 2 * math.pi, k, endpoint=False)
    p = []
    for q, h in rows:
        x, y = (0., 0.) if q is None else (a - r + r * q, b - r + r * q)
        p.append(A(c) + h * A(T) + x * np.cos(t)[:, None] * A(B) + y * np.sin(t)[:, None] * A(D))
    return A(p).reshape(-1, 3), grid_faces(len(rows), k, True)


def loft(P, side, up, w, h_up, h_dn=None, n=2., k=96):
    """volume with oval sections along P (jaw, horn, fin, tail). side, up: axes of the sections (one, or one per point).
    w half width, h_up / h_dn half heights. Make them fall to 0 at both ends as sqrt(1 - t^2) for a round tip."""
    P = A(P, float)
    m = len(P)
    h_dn = h_up if h_dn is None else h_dn
    S, U = np.broadcast_to(A(side, float), P.shape), np.broadcast_to(A(up, float), P.shape)
    w, hu, hd = [np.broadcast_to(A(q, float), (m,))[:, None] for q in (w, h_up, h_dn)]
    a = np.linspace(0, 2 * math.pi, k, endpoint=False)
    ca, sa = np.cos(a)[None], np.sin(a)[None]
    x, z = np.sign(ca) * np.abs(ca) ** (2 / n), np.sign(sa) * np.abs(sa) ** (2 / n)
    p = P[:, None] + (w * x)[..., None] * S[:, None] + (np.where(sa > 0, hu, hd) * z)[..., None] * U[:, None]
    return p.reshape(-1, 3), grid_faces(m, k, True)


def join(L):
    v, f, o = [], [], 0
    for p, q in L:
        v.append(p), f.append(q + o)
        o += len(p)
    return np.concatenate(v), np.concatenate(f)


def mirror(vf):
    v, f = vf
    return v * [-1, 1, 1], f[:, ::-1]


# ------------------------------------------------------------------ fitted round surface
class Surface:
    def __init__(s, front, fore, back, center, deg=6, name='surface'):
        """front: [(half width, z)] from the front; fore / back: [(forward, z)], [(backward, z)] from the side, counted from center.
        Each list goes from the top (0, high z) to the bottom (0, low z). center = (0, y, z) inside the volume.
        6 to 15 points per outline, read where the outline is visible; do not follow ears, horns or hair."""
        s.C, s.deg = A(center, float), deg
        s.ex = [(i, j, k) for i in range(0, deg + 1, 2) for j in range(deg + 1) for k in range(deg + 1) if i + j + k in (deg, deg - 1)]
        s.outline, rf, rb = s.polar(front), s.polar(fore), s.polar(back)
        th, al = np.meshgrid(np.linspace(-math.pi / 2, math.pi / 2, 91), np.linspace(-math.pi, math.pi, 120, endpoint=False), indexing='ij')
        d = np.stack([np.cos(th) * np.cos(al), np.cos(th) * np.sin(al), np.sin(th)], -1).reshape(-1, 3)
        th, al = th.ravel(), al.ravel()
        r = (np.cos(al) ** 2 / s.outline(th) ** 2 + np.sin(al) ** 2 / np.where(np.sin(al) < 0, rf(th), rb(th)) ** 2) ** -.5
        w = np.sqrt(np.cos(th)) + .05
        s.co, *_ = np.linalg.lstsq(s.basis(d) * w[:, None], r * w, rcond=1e-8)
        e = np.abs(s.basis(d) @ s.co - r)
        s.err = float(e.mean()), float(e.max())
        print(f'{name}: {len(s.co)} coefficients, gap mean {s.err[0] * 1000:.1f} / max {s.err[1] * 1000:.1f} thousandths')

    def polar(s, P):
        P = A(P, float) - [0, s.C[2]]
        t, r = np.arctan2(P[:, 1], P[:, 0]), np.hypot(P[:, 0], P[:, 1])
        o = np.argsort(t)
        return lambda th: np.interp(th, t[o], r[o])

    def basis(s, d):
        return np.stack([d[..., 0] ** i * d[..., 1] ** j * d[..., 2] ** k for i, j, k in s.ex], -1)

    def r(s, d):
        return s.basis(d) @ s.co

    def on(s, x, z):
        """point of the surface seen from the front at (x, z). Only inside the front outline."""
        x, z = np.broadcast_arrays(np.asarray(x, float) - s.C[0], np.asarray(z, float) - s.C[2])
        y = np.full(x.shape, -.25)
        for _ in range(30):
            p = np.stack([x, y, z], -1)
            n = np.linalg.norm(p, axis=-1)
            y = y * s.r(p / n[..., None]) / n
        return np.stack([x, y, z], -1) + s.C

    def normal(s, p, h=1e-4):
        f = lambda q: np.linalg.norm(q - s.C, axis=-1) - s.r(unit(q - s.C))
        return unit(np.stack([f(p + e * h) - f(p - e * h) for e in np.eye(3)], -1))

    def outside(s, p):
        """(radial) distance outside the volume; negative inside"""
        q = A(p) - s.C
        return np.linalg.norm(q, axis=-1) - s.r(unit(q))

    def free_outline(s, v, margin=.002):
        """number of points of a part that pass IN FRONT of the outline seen from the front: must be 0 for an ear, a horn, a fin, a crest"""
        q = A(v) - s.C
        inside = np.hypot(q[:, 0], q[:, 2]) < s.outline(np.arctan2(q[:, 2], np.abs(q[:, 0]))) - margin
        return int((inside & (s.outside(v) > 0) & (q[:, 1] < .012)).sum())


# ------------------------------------------------------------------ face
# Expression settings. Angles in degrees, lengths in units. lu / ld: edge of the upper / lower eyelid (90 = open, 0 = mid height, -90 = very bottom)
# Demo values, close to a neutral mask.
BASE = dict(
    hw=.050, cu=.010, up=.0022, dn=.0046, mx=0., mz=0., skew=0., wave=0., lip=0.,     # mouth: half width, raised corners, opening up / down, offset, wave
    lu=58., ls=0., luL=0., luR=0., ld=-100., lds=0.,                                  # eyelids; ls tilts outwards; L / R = left / right of the screen
    bz=0., ba=0., bc=1., bzL=0., bzR=0., baL=0., baR=0.,                              # eyebrows: height, angle (- = inner end high), curvature
    gx=0., gz=0., pup=1., tong=1.)                                                    # gaze, pupil size, tongue
EYE = dict(x=.120, z=.270, a=.070, b=.036, c=.080, tilt=0., open=.945, pupil=32., nose=5., glint=(8., .20, .28), glint2=None,
           line=.0045, lashes=())                                          # glint = (angle, side, height); lashes = ((position, tilt, length), ...)
BROW = dict(x=.120, z=.385, half=.045, r=.0085, arch=.012, drop=.004, flat=.60, taper=.50)
MOUTH = dict(z=.140, depth=.080, lip_r=.010, lip_w=.040, reach=.60, tongue=(.72, .034, .50))


class Face:
    def __init__(s, surf, eye=None, mouth=None, brow=None, mounds=(), base=None, res=(1080, 680, 120)):
        """eye, mouth, brow: dictionaries of settings (completed by EYE, MOUTH, BROW), or None when this part carries none.
        mounds: soft animatable volumes [dict(at=(x, z), w=width_rad, key='cheek', mirror=True)]; key becomes an expression setting.
        A separate muzzle = a second Face on its own Surface, with mouth and without eye."""
        s.S, s.res = surf, res
        s.E = dict(EYE, **eye) if eye is not None else None
        s.B = dict(BROW, **brow) if brow is not None else None
        s.Mo = dict(MOUTH, **mouth) if mouth is not None else None
        s.mounds = list(mounds)
        s.base = dict(BASE, **{m['key']: 0. for m in mounds}, **(base or {}))
        z0 = s.Mo['z'] if s.Mo else surf.C[2]
        s.M = unit(surf.on(0, z0) - surf.C)
        s.EX = A([1., 0, 0])
        s.EZ = unit(np.cross(s.EX, s.M))
        s.EZ = s.EZ if s.EZ[2] > 0 else -s.EZ
        s.RM = float(surf.r(s.M))

    def params(s, e=None):
        P = dict(s.base)
        P.update(e or {})
        bad = set(P) - set(s.base)
        assert not bad, f'unknown settings: {bad}'
        return P

    # -------------------------------------------------------- surface
    def swell(s, d, P):
        b = 0.
        for m in s.mounds:
            for e in ((1, -1) if m.get('mirror', True) else (1,)):
                k = P[m['key']] * bump(d, s.S.on(m['at'][0] * e, m['at'][1]) - s.S.C, m['w'])
                b = b + (k if m.get('mirror', True) else k * (d[..., 1] < .5))
        return b

    def radius(s, d, P):
        return s.S.r(d) + s.swell(d, P)

    def contour(s, P, phi):
        """edge of the mouth in the tangent plane; corners always round"""
        X = np.cos(phi)
        gap = P['up'] + P['dn']
        line = lambda q: np.stack([P['mx'] + P['hw'] * q, P['mz'] + P['cu'] * (q * q - .35) + P['skew'] * q + P['wave'] * np.sin(math.pi * q)], -1)
        if gap < .008:                                         # closed: line of constant thickness, half-circle ends
            r, g = .0036, 1.12
            ln = lambda q: line(q) - np.stack([r * q, 0 * q], -1)
            t = np.clip(X * g, -1, 1)
            tg = unit(ln(t + 1e-3) - ln(t - 1e-3))
            nx = np.sign(X) * np.clip((np.abs(X) - 1 / g) / (1 - 1 / g), 0, 1)
            nz = np.sign(np.sin(phi) + 1e-12) * np.sqrt(np.clip(1 - nx * nx, 0, 1))
            c = ln(t) + r * (nx[:, None] * tg + nz[:, None] * np.stack([-tg[:, 1], tg[:, 0]], -1))
        else:
            eu, ed = np.sqrt(np.clip(1 - np.abs(X) ** 3, 0, 1)), np.sqrt(np.clip(1 - np.abs(X) ** 2.5, 0, 1))
            if P['cu'] <= 0 and P['up'] > .018:                # O-shaped mouth: pure oval
                eu = np.sqrt(np.clip(1 - X * X, 0, 1))
            c = line(X)
            c[:, 1] += np.where(np.sin(phi) >= 0, P['up'] * eu, -P['dn'] * ed)
        sg = .11 * max(0, gap - .02)
        if sg:                                                 # rounding of the corners: smoothing along the outline
            n = len(phi)
            cc = np.vstack([c, c[:1]])
            L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(cc, axis=0), axis=1))])
            u = np.linspace(0, L[-1], n, endpoint=False)
            q = np.stack([np.interp(u, L, cc[:, k]) for k in (0, 1)], -1)
            w = np.exp(-.5 * (2 * math.pi * np.fft.fftfreq(n, L[-1] / n) * sg) ** 2)
            q = np.real(np.fft.ifft(np.fft.fft(q, axis=0) * w[:, None], axis=0))
            qq = np.vstack([q, q[:1]])
            c = np.stack([np.interp(L[:-1], np.append(u, L[-1]), qq[:, k]) for k in (0, 1)], -1)
        return c[:, 0], c[:, 1]

    def skin(s, P):
        """skin in one piece -> vertices, faces, material index (0 skin, 1 inside of the mouth).
        Without a mouth: closed shell. Same number of vertices for every expression."""
        nphi, n1, n2 = s.res
        phi = np.linspace(0, 2 * math.pi, nphi, endpoint=False)
        psi = np.concatenate([.05 * np.linspace(0, 1, 18) ** 1.4, np.linspace(.05, 1.15, n1)[1:], np.linspace(1.15, math.pi, n2)[1:]])[:, None]
        qx, qz = psi * np.cos(phi), psi * np.sin(phi)
        if s.Mo:
            cx, cz = s.contour(P, phi)
            w = np.exp(-(psi / s.Mo['reach']) ** 2)            # the expression slides the skin over the form, it does not dig into it
            qx, qz = qx + w * cx / s.RM, qz + w * cz / s.RM
        a = np.hypot(qx, qz)
        k = np.where(a < 1e-6, 1, np.sin(a) / np.maximum(a, 1e-9))
        d = unit(np.cos(a)[..., None] * s.M + k[..., None] * (qx[..., None] * s.EX + qz[..., None] * s.EZ))
        r = s.radius(d, P)
        if s.Mo:
            fa = s.Mo['lip_w'] * (1 if P['up'] + P['dn'] > .008 else .5)
            k = np.clip(1 - psi / fa, 0, 1)
            r = r - s.Mo['lip_r'] * (1 - np.sqrt(np.clip(1 - k * k, 0, 1))) + P['lip'] * np.exp(-((psi - .075) / .045) ** 2)
        p = s.S.C + r[..., None] * d
        if s.E:
            p = s.eyelids(P, p)
        ns = 0
        if s.Mo:                                               # inner pocket that continues the edge
            c, sock = p[0].mean(0), []
            for t in np.linspace(0, 1, 15)[1:]:
                g = (1 + .10 * math.sin(math.pi * min(1, max(0, t * 1.5 - .35)))) * math.sqrt(max(0, 1 - t ** 4))
                sock.append(c + (p[0] - c) * g - s.M * s.Mo['depth'] * t)
            ns = len(sock)
            p = np.concatenate([A(sock)[::-1], p])
        n, m = p.shape[:2]
        return p.reshape(-1, 3), grid_faces(n, m, True), (np.repeat(np.arange(n - 1), m) < ns).astype(int)

    # -------------------------------------------------------- eyes
    def eye_plane(s, e):
        E = s.E
        p = s.S.on(E['x'] * e, E['z'])
        n = s.S.normal(p)
        X = unit(np.cross(A([0, 0, 1.]), n))
        X = X if X[0] > 0 else -X
        Z = unit(np.cross(X, n))
        Z = Z if Z[2] > 0 else -Z
        c, t = math.cos(rad(E['tilt'])), math.sin(rad(E['tilt'])) * e
        return p, n, X * c - Z * t, Z * c + X * t

    def recess(s, P):
        return s.E['b'] * (.0235 + .010 * float(np.clip((P['ld'] + 45) / 55, 0, 1))) / .044

    def lid_edges(s, P, e, xo):
        """angles of the free edges; xo: -1 nose side, +1 outer side"""
        lu = P['lu'] + (P['luR'] if e > 0 else P['luL'])
        gu = np.clip(lu + P['ls'] * xo, -80, 84)
        return rad(gu), rad(np.minimum(np.maximum(P['ld'] + P['lds'] * xo, -90), gu)), lu

    def closed(s, P, e):
        return P['ld'] >= P['lu'] + (P['luR'] if e > 0 else P['luL']) - 2

    def opening(s, P, e, qx, qz):
        """distances (eye coordinates) to the upper and lower edge; positive = on the eyelid"""
        O = s.E['open']
        xr = np.clip(qx / O, -1, 1)
        gu, gd, _ = s.lid_edges(P, e, xr * e)
        top = O * np.sqrt(np.clip(1 - xr ** 2, 0, 1))
        return qz - top * np.sin(gu), top * np.sin(gd) - qz

    def lid_height(s, P, e, qx, qz, t):
        """height of the skin above the form. Outside: it covers the eyeball and melts into the cheek. Inside: it dives behind it."""
        b = s.E['b']
        k, R = b * .0085 / .044, 1.05
        rho = np.hypot(qx, qz) / R
        r0 = .93
        e0 = math.sqrt(1 - r0 * r0)
        dome = b * R * np.where(rho < r0, np.sqrt(np.clip(1 - rho ** 2, 0, 1)), e0 - r0 / e0 * (rho - r0))
        h = dome - s.recess(P) + t
        hs = (h + np.sqrt(h * h + k * k)) / 2 * (1 - smooth(1.35, 2.1, rho))
        gu, gd = s.opening(P, e, qx, qz)
        pr = lambda u: np.sqrt(1 - (1 - np.clip(u, 0, 1)) ** 2)
        L = 1 - (1 - pr(gu / .11 + 1)) * (1 - pr(gd / .11 + 1))
        return L * hs - (1 - L) * b * .024 / .044

    def eyelids(s, P, p, step=.0275):
        """the skin itself makes the eyelids. Near the edge, vertices are lined up on curves parallel to the edge: never a notch."""
        q0 = p.copy()
        E = s.E
        for e in (1, -1):
            c, n, X, Z = s.eye_plane(e)
            v = q0 - c
            qx, qz = v @ X / E['a'], v @ Z / E['c']
            k = (np.hypot(qx, qz) < 2.2) & (v @ n > -.25)
            x, z = qx[k], qz[k]
            g = lambda x, z: np.maximum(*s.opening(P, e, x, z))
            g0 = g(x, z)
            O = E['open']                                      # only at the edge of the open eye; outside the oval, the distance has no meaning
            band = (g0 > -.11 - step / 2) & (g0 < .055) & (np.abs(x) < O) & (np.hypot(x, z) < O + .06) & (not s.closed(P, e))
            xb, zb = x[band].copy(), z[band].copy()
            goal = np.round(g0[band] / step) * step
            for _ in range(4):
                gg, h = g(xb, zb), 1e-4
                gx, gz = (g(xb + h, zb) - g(xb - h, zb)) / (2 * h), (g(xb, zb + h) - g(xb, zb - h)) / (2 * h)
                m = np.maximum(gx * gx + gz * gz, 1.)
                f = np.clip((goal - gg), -step, step) / m
                xb, zb = xb + f * gx, zb + f * gz
            dx, dz = np.zeros(x.shape), np.zeros(z.shape)
            w = 1 - smooth(.90, .99, np.abs(x[band]) / O)      # fades out towards the corners
            dx[band], dz[band] = w * np.clip(xb - x[band], -step, step), w * np.clip(zb - z[band], -step, step)
            new = q0[k] + (dx * E['a'])[:, None] * X + (dz * E['c'])[:, None] * Z
            mv = band
            d = unit(new[mv] - s.S.C)
            new[mv] = s.S.C + s.radius(d, P)[:, None] * d
            v = new - c
            H = s.lid_height(P, e, v @ X / E['a'], v @ Z / E['c'], -(v @ n))
            p[k] = p[k] + (new - q0[k]) + H[:, None] * n
        return p

    def over_eye(s, P, e, qx, qz):
        """point of the finished skin above (qx, qz), coordinates of the eye plane"""
        p, n, X, Z = s.eye_plane(e)
        pl = p + qx[..., None] * s.E['a'] * X + qz[..., None] * s.E['c'] * Z
        t = np.zeros(qx.shape)
        for _ in range(14):
            v = pl - n * t[..., None] - s.S.C
            t = t + (np.linalg.norm(v, axis=-1) - s.radius(unit(v), P)) * .95
        return pl + n * (s.lid_height(P, e, qx, qz, t) - t)[..., None]

    def eye_parts(s, P, e):
        """eyeball, pupil, glints, lash line. Closed eye: the line only."""
        E = s.E
        p, n, X, Z = s.eye_plane(e)
        c, F = p - n * s.recess(P), np.stack([X, -n, Z])
        r = A([E['a'], E['b'], E['c']])
        loc = lambda q: c + (q * r) @ F
        out = {}
        if not s.closed(P, e):
            t, a = np.meshgrid(np.linspace(0, rad(72), 60), np.linspace(0, 2 * math.pi, 160, endpoint=False), indexing='ij')      # useful cap: the rest would stick out in the mouth
            out['eye'] = loc(np.stack([np.sin(t) * np.cos(a), -np.cos(t), np.sin(t) * np.sin(a)], -1).reshape(-1, 3)), grid_faces(60, 160, True)
            gx, gz = rad(P['gx'] - E['nose'] * e), rad(P['gz'])
            fw = unit(A([math.sin(gx) * math.cos(gz), -math.cos(gx) * math.cos(gz), math.sin(gz)]))
            ux = unit(np.cross(A([0, 0, 1.]), fw))
            ux = ux if ux[0] > 0 else -ux
            uz = np.cross(ux, fw)
            uz = uz if uz[2] > 0 else -uz

            def cap(ang, R, ox=0., oz=0.):
                f2 = unit(fw + ux * ox + uz * oz)
                t, a = np.meshgrid(np.linspace(0, rad(ang), 24), np.linspace(0, 2 * math.pi, 96, endpoint=False), indexing='ij')
                q = np.cos(t)[..., None] * f2 + np.sin(t)[..., None] * (np.cos(a)[..., None] * ux + np.sin(a)[..., None] * uz)
                return loc(unit(q).reshape(-1, 3) * R), grid_faces(24, 96, True)
            out['pupil'] = cap(E['pupil'] * P['pup'], 1.006)
            g, g2 = E['glint'], E['glint2']
            caps = [cap(g[0], 1.012, -g[1] * e, g[2])] + ([cap(g2[0], 1.012, g2[1] * e, g2[2])] if g2 else [])
            out['glint'] = join(caps)
        be = np.linspace(0, math.pi, 120)
        xo = np.cos(be) * e
        gu, gd, lu = s.lid_edges(P, e, xo)
        cl = float(np.clip(P['ld'] - lu + 12, 0, 12)) / 12
        O = E['open'] * .985
        b = s.over_eye(P, e, np.cos(be) * O, np.sin(be) * np.sin(gu) * O)
        w = np.sqrt(np.clip(1 - (np.abs(xo) / (.82 if cl else .86)) ** 3, 0, 1)) * (.62 + .38 * np.clip((xo + 1) / 1.2, 0, 1))
        i = np.nonzero(w > .12)[0]
        L = [tube(b[i] + n * .0010, (E['line'] + .0022 * cl) * w[i], up=n, k=20)]
        for x0, tilt, ln in (() if cl else E['lashes']):
            j = int(np.argmin(np.abs(xo - x0)))
            u = np.linspace(0, 1, 16)[:, None]
            L.append(tube(b[j] + n * .0010 + unit(X * e + Z * tilt) * ln * u + Z * .006 * u ** 2 + n * .004 * u, np.linspace(.0042, .0013, 16), up=n, k=16))
        out['lashes'] = join(L)
        return out

    def brow(s, P, e):
        """eyebrow that rolls over the skin, eyelid included"""
        B = s.B
        t = np.linspace(-1, 1, 44)
        ba = P['ba'] + (P['baR'] if e > 0 else P['baL'])
        x = B['x'] + B['half'] * t * math.cos(rad(ba) * .7)
        z = B['z'] + P['bz'] + (P['bzR'] if e > 0 else P['bzL']) + B['arch'] * P['bc'] * (1 - t * t) - B['drop'] * t * max(P['bc'], 0) + math.tan(rad(ba)) * B['half'] * t
        p0 = s.S.on(x * e, z)
        c, n, X, Z = s.eye_plane(e)
        p = s.over_eye(P, e, (p0 - c) @ X / s.E['a'], (p0 - c) @ Z / s.E['c'])
        N = s.S.normal(p0)
        return tube(p + N * .0010, B['r'] * (1 - B['taper'] * np.abs(t) ** 2.4), up=N, flat=B['flat'], k=28)

    def tongue(s, P):
        """None when the mouth is almost closed"""
        if P['up'] + P['dn'] <= .03 or P['tong'] <= 0:
            return None
        h = max(P['dn'], .01)
        w, dp, ht = s.Mo['tongue']
        c = s.S.C + unit(s.M * s.RM + s.EX * P['mx'] + s.EZ * (P['mz'] - .35 * P['cu'] - h * .92)) * (s.RM - dp)
        return ball(c, A([P['hw'] * w, dp, h * ht]) * P['tong'], np.stack([s.EX, s.M, s.EZ]), 64)

    def blush(s, v, at, w):
        """0-1 weight of the cheek blush for each vertex"""
        d = unit(v - s.S.C)
        return sum(bump(d, s.S.on(at[0] * e, at[1]) - s.S.C, w) for e in (1, -1))


# ------------------------------------------------------------------ Blender
def linear(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c]


def matte(name, color, tint=None, amount=.55):
    """matte material without any highlight. color: '#rrggbb', a grey 0-1, or 'Col' to read the color per vertex.
    tint: color mixed in through the attribute 'blush'"""
    import bpy
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = next(k for k in nt.nodes if k.type == 'BSDF_PRINCIPLED')
    b.inputs['Roughness'].default_value = 1
    b.inputs['Specular IOR Level'].default_value = 0
    out = None
    if color == 'Col':
        a = nt.nodes.new('ShaderNodeAttribute')
        a.attribute_name = 'Col'
        out = a.outputs['Color']
    else:
        b.inputs['Base Color'].default_value = (*(linear(color) if isinstance(color, str) else [color] * 3), 1)
    if tint:
        a, mu, mx = nt.nodes.new('ShaderNodeAttribute'), nt.nodes.new('ShaderNodeMath'), nt.nodes.new('ShaderNodeMix')
        a.attribute_name, mu.operation, mu.inputs[1].default_value, mx.data_type = 'blush', 'MULTIPLY', amount, 'RGBA'
        ia, ib = [i for i in mx.inputs if i.type == 'RGBA'][:2]
        ia.default_value, ib.default_value = b.inputs['Base Color'].default_value, (*linear(tint), 1)
        if out:
            nt.links.new(out, ia)
        nt.links.new(a.outputs['Fac'], mu.inputs[0])
        nt.links.new(mu.outputs[0], mx.inputs['Factor'])
        out = next(o for o in mx.outputs if o.type == 'RGBA')
    if out:
        nt.links.new(out, b.inputs['Base Color'])
    return m


def mesh(name, vf, mats, parent=None, idx=None, attrs=None, col=None):
    """smooth object. idx: material per face; attrs: {name: value per vertex}; col: linear color (n, 3) per vertex"""
    import bpy
    v, f = vf
    f = np.asarray(f, np.int32)
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(v))
    me.vertices.foreach_set('co', np.asarray(v, np.float32).ravel())
    me.loops.add(f.size)
    me.loops.foreach_set('vertex_index', f.ravel())
    me.polygons.add(len(f))
    me.polygons.foreach_set('loop_start', np.arange(0, f.size, 4, dtype=np.int32))
    for k in (mats if isinstance(mats, (list, tuple)) else [mats]):
        me.materials.append(k)
    if idx is not None:
        me.polygons.foreach_set('material_index', np.asarray(idx, np.int32))
    for n, a in (attrs or {}).items():
        me.attributes.new(n, 'FLOAT', 'POINT').data.foreach_set('value', np.asarray(a, np.float32))
    if col is not None:
        me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', np.hstack([col, np.ones((len(col), 1))]).astype(np.float32).ravel())
    me.update(calc_edges=True)
    me.shade_smooth()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.parent = parent
    return o
