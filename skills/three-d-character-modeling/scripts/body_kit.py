"""body_kit: body parts that are smooth by construction, on top of face_kit (numpy only; face_kit.py must be in the same folder).

- Body: Surface with fast evaluation, for the torso; Fused: torso merged with another volume; thicker: the same one, inflated
- blend: rounded union of two volumes described by a distance (natural fillet, no grid, no remeshing)
- limb: arm, leg, wing or sleeve whose root melts into the torso. Round end, or open with a round edge through lip=
- flat_field: flattened limb volume (wing, fin); axis_param: position along a limb, for a color zone
- garment: clothing = thickened torso surface, rounded edges that follow a curve, closed or open at the bottom
- boot: foot or leg with a flat sole; loop: closed roll on an ellipse (hem), loop_on: along a curve (collar, belt, with ring_at); ribbon: thick band laid on a surface; patch: applied panel
- paint: color per vertex between two hues, for a 'Col' material
Lengths assume the unit of face_kit (head about 0.55 wide); default values are demo starting points."""
import copy, math
import numpy as np
from face_kit import *


def blend(a, b, k):
    """softened minimum: k = width of the fillet"""
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h ** 3 * k / 6


class Body(Surface):
    """Surface with fast evaluation (powers computed only once)"""
    def basis(s, d):
        pw = []
        for a in range(3):
            q = [np.ones(d.shape[:-1])]
            for _ in range(s.deg):
                q.append(q[-1] * d[..., a])
            pw.append(q)
        return np.stack([pw[0][i] * pw[1][j] * pw[2][k] for i, j, k in s.ex], -1)


TETRA = A([[1, -1, -1], [-1, -1, 1], [-1, 1, -1], [1, 1, 1.]])


def project(p, F, n=9, step=.02, h=1e-4):
    """brings points back to the surface F = 0 by following the slope"""
    for _ in range(n):
        f = F(p)
        g = sum(F(p + e * h)[..., None] * e for e in TETRA) / (4 * h)
        p = p - (np.clip(f, -step, step) / np.maximum((g * g).sum(-1), .05))[..., None] * g
    return p


def tube_field(C, R, coarse=8):
    """distance to a curved rod of variable radius: coarse search, then exact around the nearest"""
    A0, D, dR = C[:-1], np.diff(C, axis=0), np.diff(R)
    L2, m = (D * D).sum(1), len(C) - 1
    K = np.arange(0, m + 1, coarse)
    W = np.arange(-coarse, coarse)

    def F(p):
        q = p.reshape(-1, 3)
        near = K[(((q[:, None] - C[K][None]) ** 2).sum(-1)).argmin(1)]
        ix = np.clip(near[:, None] + W, 0, m - 1)
        v, d = q[:, None] - A0[ix], D[ix]
        t = np.clip((v * d).sum(-1) / L2[ix], 0, 1)
        return (np.sqrt(((v - t[..., None] * d) ** 2).sum(-1)) - R[ix] - t * dR[ix]).min(1).reshape(p.shape[:-1])
    return F


def thicker(S, t):
    """the same surface, inflated by t"""
    G = copy.copy(S)
    G.r = lambda d: S.r(d) + t
    return G


def flat_field(C, R, n, f):
    """flattened limb: thickness multiplied by f in direction n (constant). R stays the half width."""
    C, n = A(C, float), unit(n)
    c0 = C[-1]
    M = np.eye(3) + (1 / f - 1) * np.outer(n, n)
    G = tube_field(c0 + (C - c0) @ M, R)
    return lambda p: G(c0 + (p - c0) @ M) * f ** .5


def axis_param(C):
    """function p -> position 0-1 of the nearest point on axis C"""
    C = A(C, float)
    ln = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))])
    T = unit(np.gradient(C, axis=0))

    def f(p):
        q = p.reshape(-1, 3)
        i = np.concatenate([((x[:, None] - C[None]) ** 2).sum(-1).argmin(1) for x in np.array_split(q, max(1, len(q) // 4000))])
        return ((ln[i] + ((q - C[i]) * T[i]).sum(1)) / ln[-1]).reshape(p.shape[:-1])
    return f


def limb_field(S, C, R, extra=None, k=.07, sink=.0008, field=None):
    """volume of a limb merged into the torso: (distance function, index where the axis leaves the torso)"""
    body, own = S.outside, field or tube_field(C, R)
    i0 = int(np.argmax(body(C) > 0))
    X = C[i0]

    def F(p):
        a = own(p)
        if extra:
            a = blend(a, extra[0](p), extra[1])
        kk = .006 + (k - .006) * (1 - smooth(.07, .16, np.linalg.norm(p - X, axis=-1)))      # fillet near the root only: the hand does not stick to the belly
        return blend(a, body(p) + sink, kk)
    return F, i0


def limb(S, C, R, extra=None, k=.07, foot=.230, sink=.0008, m=128, n=70, reach=.105, step=.003, field=None, lip=None, inside=.05, dive=0.):
    """limb: axis C (root inside torso S -> end), radii R. extra = another volume to merge (thumb): (distance function, fillet).
    The root is traced step by step along the fillet, in the plane of each generating line: no crease possible at the armpit.
    field: own volume instead of the round tube (flat_field, blend of several). lip: open end (sleeve), half thickness of the fabric.
    dive: gradual sinking under the torso after the joint. VISIBLE joint (sleeve on a top, bare thigh on a belly): sink=.00003, dive=.0015,
    otherwise a thin ridge marks the joint. Joint hidden under clothing: default settings.
    The axis must start inside the torso and leave it only once: root fixed at the core of the torso.
    Returns (part, F); F is used to lay a band over it, F.open must stay below .001 (otherwise a gap is visible at the root)."""
    body = S.outside
    C, R = A(C, float), np.broadcast_to(A(R, float), (len(C),))
    F, i0 = limb_field(S, C, R, extra, k, sink, field)
    ln = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))])
    l1 = min(ln[i0] + reach, ln[-1] - .012)
    at = lambda q, Y: np.stack([np.interp(q, ln, Y[:, c]) for c in range(3)], -1)
    T = unit(np.gradient(C, axis=0))
    a = np.linspace(0, 2 * math.pi, m, endpoint=False)

    def ring(t):
        U = A([0, 1., .001]) - t * (A([0, 1., .001]) @ t)
        U = unit(U)
        return np.cos(a)[:, None] * np.cross(t, U) + np.sin(a)[:, None] * U
    rows = []
    for t in np.linspace(0, math.pi / 2, 28)[:-1] if lip is None else ():      # round end
        rows.append(C[-1] + R[-1] * (math.cos(t) * T[-1] + math.sin(t) * ring(T[-1])))
    for q in np.linspace(ln[-1], l1, n):
        t = unit(at(q, T))
        rows.append(at(q, C) + np.interp(q, ln, R) * ring(t))
    P = project(A(rows), F)
    if lip is not None:                                        # near the opening, the sleeve keeps its own shape and enters the flank frankly
        w = smooth(.25, 1., np.linspace(0, 1, len(P)))[:, None, None]
        P = project(A(rows), field or tube_field(C, R)) * (1 - w) + P * w
    t1 = unit(at(l1, T))
    e = ring(t1)
    p, more = P[-1], []

    def plane(p, h=1e-4):
        f0 = F(p)
        gs, gr = (F(p + h * t1) - F(p - h * t1)) / (2 * h), (F(p + h * e) - F(p - h * e)) / (2 * h)
        return f0, gs, gr, np.maximum(np.hypot(gs, gr), .2)
    depth = []
    done = np.zeros(len(p))                                    # path travelled since contact with the torso: each line stops by itself
    for _ in range(int((reach + foot + .03) / step)):
        f0, gs, gr, g = plane(p)
        done += step * (np.abs(body(p) + sink) < min(3e-4, 2 * sink))
        p = p + (step * np.clip(1 - done / .03, 0, 1))[:, None] * ((-gr / g)[:, None] * t1 + (gs / g)[:, None] * e)
        for _ in range(2):
            f0, gs, gr, g = plane(p)
            c = np.clip(f0 / g, -step, step) / g
            p = p - (c * gs)[:, None] * t1 - (c * gr)[:, None] * e
        more.append(p)
        depth.append(done.copy())
    P = np.concatenate([P, A(more)])
    if dive:
        k0 = len(P) - len(more)
        P[k0:] -= S.normal(P[k0:]) * (dive * smooth(0, .025, A(depth)))[..., None]
    if lip is not None:                                        # open end: half-round hem, then lining
        E, tn = P[0], T[-1]
        rd = E - C[-1]
        rd = unit(rd - (rd @ tn)[:, None] * tn)
        hem = [E - rd * lip * (1 - math.cos(q)) + tn * lip * math.sin(q) for q in np.linspace(0, math.pi, 17)[1:]]
        lin = [hem[-1] - tn * q for q in np.linspace(0, inside, 8)[1:]]
        P = np.concatenate([A((hem + lin)[::-1]), P])
    F.open = float(np.maximum(body(P[-1]) + sink, 0).max())           # 0 = the root has joined the torso everywhere, otherwise a hole is visible
    return (P.reshape(-1, 3), grid_faces(len(P), m, True)), F


class Fused(Body):
    """surface S merged with another volume (distance function), still seen as r(direction)"""
    def __init__(s, S, G, k):
        s.__dict__.update(S.__dict__)
        s.S0, s.G, s.k = S, G, k

    def r(s, d):
        r0 = s.S0.r(d)
        low = d[..., 2] < .15
        if not np.any(low):
            return r0
        dl, b = d[low], r0[low]
        q = b + .06
        for _ in range(45):
            q = q - .7 * blend(q - b, s.G(s.C + q[..., None] * dl), s.k)
        r0 = r0.copy()
        r0[low] = q
        return r0


def garment(S, t, top, res=(720, 260), edge=.014, tuck=.005, thin=None, bottom=None, neck=None):
    """clothing closed at the bottom, open at the top. top(azimuth) = height of the edge, azimuth 0 in front, pi behind.
    neck: horizontal radius of the neckline (replaces top); use it as soon as the edge passes over the shoulders, where a height no longer defines anything.
    bottom(azimuth) = height of the lower edge of an open garment (T-shirt, skirt); None = closed.
    thin(azimuth) = share of thickness removed near the edge (0 to 1): avoids a step under the armpit"""
    nphi, nth = res
    phi = np.linspace(0, 2 * math.pi, nphi, endpoint=False)
    d = lambda th, ph: np.stack(np.broadcast_arrays(np.cos(th) * np.sin(ph), -np.cos(th) * np.cos(ph), np.sin(th)), -1)
    G = thicker(S, t)
    ths = np.linspace(-1.2, 1.45, 400)
    D = d(ths[:, None], phi[None])
    Z = S.C[2] + G.r(D) * D[..., 2]
    az = np.abs((phi + math.pi) % (2 * math.pi) - math.pi)
    zt = top(az) if top else None
    cut = thin(az) if thin else np.zeros(nphi)
    te = t * (1 - cut)
    if neck:
        H = np.hypot(G.r(D) * D[..., 0], G.r(D) * D[..., 1])
        up = ths > .5
        tt = A([np.interp(-neck, -H[up, j], ths[up]) for j in range(nphi)])
    else:
        tt = A([np.interp(zt[j], Z[:, j], ths) for j in range(nphi)])
    u = np.linspace(0, 1, nth)[:, None]
    dr = edge / G.r(d(tt, phi))
    b0 = np.full(nphi, -math.pi / 2)
    if bottom:
        zb = np.broadcast_to(A(bottom(az), float), (nphi,))
        b0 = A([np.interp(zb[j], Z[:, j], ths) for j in range(nphi)])
        db = edge / G.r(d(b0, phi))
        b0 = b0 + db
    th = b0 + (tt - dr - b0) * u
    rows, hh = [th], [t * (1 - cut * smooth(.70, .97, u))]
    for a in np.linspace(0, math.pi / 2, 18)[1:]:              # quarter-round edge, then tucked under the surface
        rows.append((tt - dr + dr * math.sin(a))[None]), hh.append(((te + tuck) * math.cos(a) - tuck)[None])
    if bottom:                                                 # same round edge at the bottom
        low = [((b0 - db * math.sin(a))[None], np.full((1, nphi), (t + tuck) * math.cos(a) - tuck)) for a in np.linspace(0, math.pi / 2, 18)[1:]][::-1]
        rows, hh = [x for x, _ in low] + rows, [y for _, y in low] + hh
    th, hh = np.concatenate(rows), np.concatenate(hh)
    D = d(th, phi[None])
    p = S.C + (S.r(D) + hh)[..., None] * D
    return p.reshape(-1, 3), grid_faces(len(th), nphi, True)


def loop(c, X, Y, Z, a, b, w, h, k=40, m=240, n=2.4):
    """closed roll on an ellipse (axes X, Y; normal Z); w, h = half thickness and half height"""
    t = np.linspace(0, 2 * math.pi, m, endpoint=False)[:, None]
    P = A(c) + a * np.cos(t) * X + b * np.sin(t) * Y
    N = unit(np.cos(t) / a * X + np.sin(t) / b * Y)
    s = np.linspace(0, 2 * math.pi, k, endpoint=False)
    cs, sn = np.sign(np.cos(s)) * np.abs(np.cos(s)) ** (2 / n), np.sign(np.sin(s)) * np.abs(np.sin(s)) ** (2 / n)
    p = P[:, None] + w * cs[None, :, None] * N[:, None] + h * sn[None, :, None] * A(Z)
    f = grid_faces(m + 1, k, True)
    return p.reshape(-1, 3), f % (m * k)


def loop_on(P, N, w, h, k=32, n=2.):
    """closed roll along a closed curve P (m, 3) laid on a support with normals N: collar, belt"""
    T = unit(np.roll(P, -1, 0) - np.roll(P, 1, 0))
    N = unit(N - (N * T).sum(1, keepdims=True) * T)
    B = np.cross(T, N)
    s = np.linspace(0, 2 * math.pi, k, endpoint=False)
    c, q = np.sign(np.cos(s)) * np.abs(np.cos(s)) ** (2 / n), np.sign(np.sin(s)) * np.abs(np.sin(s)) ** (2 / n)
    p = P[:, None] + w * c[None, :, None] * B[:, None] + h * q[None, :, None] * N[:, None]
    return p.reshape(-1, 3), grid_faces(len(P) + 1, k, True) % (len(P) * k)


def ring_at(S, rho, m=240):
    """closed curve of S at horizontal distance rho from the axis, at the top of the volume (neckline): points, normals"""
    a = np.linspace(0, 2 * math.pi, m, endpoint=False)
    lo, hi = np.full(m, .5), np.full(m, math.pi / 2)
    d = lambda t: np.stack([np.cos(t) * np.sin(a), -np.cos(t) * np.cos(a), np.sin(t)], -1)
    for _ in range(40):
        t = (lo + hi) / 2
        far = S.r(d(t)) * np.cos(t) > rho
        lo, hi = np.where(far, t, lo), np.where(far, hi, t)
    p = S.C + S.r(d(lo))[:, None] * d(lo)
    return p, S.normal(p)


def ribbon(P, N, w, h, n=3.2, end=.018, k=64):
    """thick band with round edges laid along P; N = normal of the support"""
    T = unit(np.gradient(P, axis=0))
    ln = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    q = np.clip(np.minimum(ln, ln[-1] - ln) / end, 0, 1)
    f = (1 - (1 - q) ** n) ** (1 / n)
    N = unit(N - (N * T).sum(1, keepdims=True) * T)
    return loft(P, np.cross(T, N), N, w * (.55 + .45 * f) * (f > 0), h * f, n=n, k=k)


def patch(S, z, w, up, dn, h, n_up=6., n_dn=2.3, edge=.010, tuck=.004, m=240):
    """panel applied on S, seen from the front: centre (0, z), half width w, heights up / dn, thickness h, round edge"""
    a = np.linspace(0, 2 * math.pi, m, endpoint=False)
    n = np.where(np.sin(a) > 0, n_up, n_dn)
    x = w * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** (2 / n)
    y = np.where(np.sin(a) > 0, up, dn) * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** (2 / n)
    q = edge / min(w, up + dn)
    s = np.concatenate([np.linspace(0, 1 - q, 40), 1 - q + q * np.sin(np.linspace(0, math.pi / 2, 18))[1:]])
    hh = np.concatenate([np.full(40, h), (h + tuck) * np.cos(np.linspace(0, math.pi / 2, 18))[1:] - tuck])
    p = S.on(s[:, None] * x, z + s[:, None] * y)
    return (p + hh[:, None, None] * S.normal(p)).reshape(-1, 3), grid_faces(len(s), m, True)


def boot(x, top, w, front, back, flare=(.0125, .035, .012), r=.030, bulge=.112, n=2.25, k=160):
    """foot or short leg in a single volume, flat sole at z = 0. x: distance from the centre; top: height;
    w, front, back: half width, forward and backward reach at the top; flare: what the foot adds at the bottom; bulge: height of the instep"""
    a = np.linspace(0, math.pi / 2, 20)
    z = np.concatenate([np.zeros(8), r * (1 - np.cos(a)), np.linspace(r, top, 90)[1:], top + .02 * np.sin(a[1:])])
    ins = np.concatenate([np.full(8, r), r * (1 - np.sin(a)), np.zeros(89), .06 * (1 - np.cos(a[1:]))])
    q = np.concatenate([np.linspace(0, 1, 9)[:-1], np.ones(len(z) - 8)])
    lo = lambda h: 1 - smooth(.15 * h, h, z)
    W, Fr, Bk = w + flare[0] * lo(bulge * 1.2), front + flare[1] * lo(bulge), back + flare[2] * lo(bulge * 1.07)
    P = np.stack([np.full(len(z), float(x)), np.zeros(len(z)), z], -1)
    return loft(P, [1., 0, 0], [0, -1., 0], np.maximum(q * (W - ins), 0), np.maximum(q * (Fr - ins), 0), np.maximum(q * (Bk - ins), 0), n=n, k=k)


def paint(w, a, b):
    """linear colors per vertex: hue a where w = 0, hue b where w = 1"""
    w = np.clip(A(w, float), 0, 1)[:, None]
    return A(linear(a)) * (1 - w) + A(linear(b)) * w


def ball_on(S, n=240):
    """whole surface S as a closed mesh"""
    v, f = ball((0, 0, 0), (1, 1, 1), n=n)
    d = unit(v)
    return S.C + S.r(d)[:, None] * d, f
