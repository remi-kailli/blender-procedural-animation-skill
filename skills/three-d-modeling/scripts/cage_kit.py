"""Measured cage kit: a clean low-poly cage, laid on a described shape, then subdivided and faired.

Needs numpy and scipy, runs outside Blender. Conventions: x sideways, the subject faces -y, z up.
Half models have x >= 0 and share the midline x = 0. Faces are an (m, 4) int array; a triangle ends with -1.
A field is a function (n, 3) -> (n,), negative inside, roughly a distance near the surface.

    python cage_kit.py [out.npz]     builds a small demo head and prints its checks
"""
import sys
import numpy as np
import scipy.sparse as S
import scipy.sparse.linalg as SL
from scipy.interpolate import CubicSpline, PchipInterpolator, RBFInterpolator, make_smoothing_spline
from scipy.spatial import cKDTree

FLIP = np.array([-1., 1., 1.])


# ------------------------------------------------------------------ fields
def ss(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def smin(a, b, k):
    """Smooth union. k is the fillet width; it may vary per point (sharp crease here, soft blend there)."""
    k = np.maximum(k, 1e-9)
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k * .25


def smax(a, b, k):
    return -smin(-a, -b, k)


def cone(X, a, b, ra, rb):
    """Rounded cone from a (radius ra) to b (radius rb): one muscle, one phalanx."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b - a
    h = np.clip((X - a) @ d / (d @ d + 1e-12), 0, 1)
    return np.linalg.norm(X - a - h[:, None] * d, axis=1) - (ra + (rb - ra) * h)


def ellipsoid(X, c, r):
    r = np.asarray(r, float)
    q = (X - np.asarray(c, float)) / r
    n = np.linalg.norm(q, axis=1)
    return n * (n - 1) / (np.linalg.norm(q / r, axis=1) + 1e-9)


class Tube:
    """Distance to a smooth curve of varying radius: brow ridge, lip, fold. No facet, unlike a chain of cones."""

    def __init__(self, points, radii):
        P = np.c_[np.asarray(points, float), np.asarray(radii, float)]
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, :3], axis=0), axis=1))]
        self.end, self.c = L[-1], CubicSpline(L, P)
        self.d = self.c.derivative()
        self.t = np.linspace(0, L[-1], 260)
        self.tree = cKDTree(self.c(self.t)[:, :3])

    def __call__(self, X):
        t = self.t[self.tree.query(X)[1]]
        for _ in range(2):
            c, d = self.c(t)[:, :3], self.d(t)[:, :3]
            t = np.clip(t + ((X - c) * d).sum(1) / (d * d).sum(1), 0, self.end)
        c = self.c(t)
        return np.linalg.norm(X - c[:, :3], axis=1) - c[:, 3]


def gradient(field, X, e):
    """Value and gradient in 4 evaluations (tetrahedron) instead of 7 with central differences."""
    K = np.array([(1, -1, -1), (-1, -1, 1), (-1, 1, -1), (1, 1, 1)], float)
    f = np.stack([field(X + e * k) for k in K])
    return f.mean(0), np.tensordot(f, K, (0, 0)) / (4 * e)


def cast(D, field, center, lo, hi, steps=46):
    """Outermost surface point along each direction from center. A star-shaped cage laid this way cannot fold."""
    D, center = np.asarray(D, float), np.asarray(center, float)
    n = len(D)
    a, b, done = np.full(n, lo, float), np.full(n, hi, float), np.zeros(n, bool)
    T = np.linspace(hi, lo, steps)
    for t0, t1 in zip(T[:-1], T[1:]):
        i = np.flatnonzero(~done)
        if not len(i):
            break
        k = i[field(center + t1 * D[i]) < 0]
        a[k], b[k], done[k] = t1, t0, True
    for _ in range(18):
        m = (a + b) / 2
        inside = field(center + m[:, None] * D) < 0
        a, b = np.where(inside, m, a), np.where(inside, b, m)
    return center + ((a + b) / 2)[:, None] * D


def from_front(XZ, field, y0, y1, steps=120):
    """Points read on the front view (x, z) -> visible surface point. Second result: False where nothing is hit."""
    XZ = np.asarray(XZ, float)
    n = len(XZ)
    at = lambda y: np.c_[XZ[:, 0], y, XZ[:, 1]]
    T = np.linspace(y0, y1, steps)
    a, b, hit = np.full(n, float(y0)), np.full(n, float(y0)), np.zeros(n, bool)
    for t0, t1 in zip(T[:-1], T[1:]):
        k = (~hit) & (field(at(np.full(n, t1))) < 0)
        a[k], b[k] = t0, t1
        hit |= k
    for _ in range(18):
        m = (a + b) / 2
        inside = field(at(m)) < 0
        a, b = np.where(inside, a, m), np.where(inside, m, b)
    return at((a + b) / 2), hit


# ------------------------------------------------------------------ curves
def polar(contour, center, lam=2e-5):
    """Contour [(u, z)] around center -> smooth radius as a function of elevation."""
    P = np.asarray(contour, float)
    u, v = np.abs(P[:, 0] - center[0]), P[:, 1] - center[1]
    a, r = np.arctan2(v, u), np.hypot(u, v)
    o = np.argsort(a)
    a, r = a[o], r[o]
    k = np.r_[True, np.diff(a) > 1e-3]
    return make_smoothing_spline(a[k], r[k], lam=lam)


def resample(P, n):
    P = np.asarray(P, float)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    return PchipInterpolator(L, P)(np.linspace(0, L[-1], n))


def smooth_curve(P, lam=1e3, weights=None, hold=()):
    """Smooth a drawn border. Give a low weight to points the view sees edge-on: they carry the reading noise."""
    P = np.asarray(P, float)
    n = len(P)
    w = np.ones(n) if weights is None else np.asarray(weights, float).copy()
    w[list(hold)] = 1e6
    D = np.diff(np.eye(n), 3, axis=0)
    return np.linalg.solve(np.diag(w) + lam * D.T @ D, w[:, None] * P)


# ------------------------------------------------------------------ topology
def quads(F):
    """List of triangles and quads -> (m, 4) array padded with -1."""
    if isinstance(F, np.ndarray):
        return F
    return np.array([list(f) + [-1] * (4 - len(f)) for f in F], int)


def corners(F):
    """face, vertex, next vertex, previous vertex, for every corner."""
    F = quads(F)
    tri, out = F[:, 3] < 0, []
    for k in range(4):
        i = np.flatnonzero(~tri) if k == 3 else np.arange(len(F))
        nx = np.where(tri[i] & (k == 2), F[i, 0], F[i, (k + 1) % 4])
        pv = np.where(tri[i] & (k == 0), F[i, 2], F[i, k - 1])
        out.append(np.c_[i, F[i, k], nx, pv])
    return np.concatenate(out).T


def edges(F, n):
    """unique edges (e, 2), edge leaving each corner, number of faces per edge"""
    _, a, b, _ = corners(F)
    key, inv, cnt = np.unique(np.minimum(a, b) * n + np.maximum(a, b), return_inverse=True, return_counts=True)
    return np.c_[key // n, key % n], inv.ravel(), cnt


def border(F, n):
    """Vertices on an open edge."""
    E, _, c = edges(F, n)
    return np.unique(E[c == 1])


def border_loops(F, n):
    """Open borders as ordered vertex loops, following the direction of the faces."""
    _, a, b, _ = corners(F)
    _, inv, c = edges(F, n)
    nx, loops = dict(zip(a[c[inv] == 1].tolist(), b[c[inv] == 1].tolist())), []
    while nx:
        s = next(iter(nx))
        L, q = [s], nx.pop(s)
        while q != s:
            L.append(q)
            q = nx.pop(q)
        loops.append(L)
    return loops


def adjacency(E, n):
    return S.coo_matrix((np.ones(2 * len(E)), (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), (n, n)).tocsr()


def neighbours(F, n):
    """Row-normalised adjacency: W @ X is the mean of the neighbours."""
    W = adjacency(edges(F, n)[0], n)
    return S.diags(1 / np.maximum(np.asarray(W.sum(1)).ravel(), 1)) @ W


def orient(F):
    """Same winding everywhere. Fails on a non-manifold edge or on separate pieces: both are construction errors."""
    L, E = [[int(i) for i in f if i >= 0] for f in quads(F)], {}
    for i, f in enumerate(L):
        for a, b in zip(f, f[1:] + f[:1]):
            E.setdefault((min(a, b), max(a, b)), []).append(i)
    if max(map(len, E.values())) > 2:
        raise ValueError('non-manifold edge')
    seen, stack = {0}, [0]
    while stack:
        f = L[stack.pop()]
        for a, b in zip(f, f[1:] + f[:1]):
            for k in E[min(a, b), max(a, b)]:
                if k in seen:
                    continue
                g = L[k]
                if (a, b) in zip(g, g[1:] + g[:1]):
                    L[k] = g[::-1]
                seen.add(k)
                stack.append(k)
    if len(seen) != len(L):
        raise ValueError(f'{len(L) - len(seen)} faces are not connected to the first one')
    return quads(L)


def subdivide(F, n, levels=1, tags=None):
    """Catmull-Clark as a sparse matrix: dense = M @ cage, so any weight or label follows with the same M.
    tags {name: bool array}: a new point keeps a tag only when all its parents have it (exact midline, seams).
    Returns M, F, tags."""
    F, M, tags = quads(F), S.identity(n, format='csr'), dict(tags or {})
    for _ in range(levels):
        f, a, b, p = corners(F)
        E, ce, cnt = edges(F, n)
        if cnt.max() > 2:
            raise ValueError('non-manifold edge')
        nf, ne, size, one = len(F), len(E), (F >= 0).sum(1), np.ones(len(f))
        Mf = S.csr_matrix((1 / size[f], (f, a)), (nf, n))
        ev = S.csr_matrix((np.ones(2 * ne), (np.r_[np.arange(ne), np.arange(ne)], np.r_[E[:, 0], E[:, 1]])), (ne, n))
        ef = S.csr_matrix((one, (ce, f)), (ne, nf))
        inner = (cnt == 2) * 1.
        Me = S.diags(.25 * inner + .5 * (1 - inner)) @ ev + S.diags(.25 * inner) @ ef @ Mf
        vf = S.csr_matrix((one, (a, f)), (n, nf))
        val = np.maximum(np.asarray(ev.sum(0)).ravel(), 1)
        nfa = np.maximum(np.asarray(vf.sum(1)).ravel(), 1)
        open_ = np.zeros(n, bool)
        open_[np.unique(E[cnt == 1])] = True
        used = np.asarray(vf.sum(1)).ravel() > 0
        i, o, idle = (~open_ & used) * 1., open_ * 1., (~used) * 1.
        Mv = (S.diags(i / (val * nfa)) @ vf @ Mf + S.diags(i / val ** 2) @ adjacency(E, n)
              + S.diags(i * (val - 2) / val + o * .75 + idle) + S.diags(o * .125) @ adjacency(E[cnt == 1], n))
        m = S.vstack([Mv, Mf, Me]).tocsr()
        E_of = E[:, 0] * n + E[:, 1]                    # sorted, so the edge entering each corner is a lookup
        pe = np.searchsorted(E_of, np.minimum(a, p) * n + np.maximum(a, p))
        G = np.c_[a, n + nf + ce, n + f, n + nf + pe][np.argsort(f, kind='stable')]
        for k, t in tags.items():
            t = np.asarray(t, bool)
            tags[k] = np.r_[t, np.where(F >= 0, t[F], True).all(1), t[E].all(1)]
        M, F, n = m @ M, G, m.shape[0]
    return M, F, tags


def mirror(X, F, mid):
    """Half model -> whole model, welded on mid. Returns X, F, and the source index of every added vertex."""
    F, n = quads(F), len(X)
    im = np.full(n, -1)
    im[mid] = mid
    o = np.flatnonzero(im < 0)
    im[o] = n + np.arange(len(o))
    G, tri = F[:, ::-1].copy(), F[:, 3] < 0
    G[tri] = np.c_[F[tri][:, [2, 1, 0]], np.full(tri.sum(), -1)]
    return np.r_[X, X[o] * FLIP], np.r_[F, np.where(G >= 0, im[G], -1)], o


# ------------------------------------------------------------------ cage building
class Cage:
    """Vertices, faces, labels, pinned targets. Build a grid with holes, then fill each hole with rings."""

    def __init__(self):
        self.V, self.F, self.label, self.pin, self.mid = [], [], [], set(), set()

    def add(self, p, label=0, pin=False, mid=False):
        self.V.append(np.asarray(p, float))
        self.label.append(label)
        k = len(self.V) - 1
        if pin:
            self.pin.add(k)
        if mid:
            self.mid.add(k)
        return k

    def move(self, ids, P):
        """Put existing vertices on a target and pin them (the loop around a mouth, an eye)."""
        for i, p in zip(ids, P):
            self.V[i] = np.asarray(p, float)
            self.pin.add(i)

    def grid(self, P, holes=(), midline=(True, True)):
        """P (rows, cols, k). A hole (c0, c1, r0, r1) removes the faces between those columns and rows."""
        nr, nc = P.shape[:2]
        gone, cut = np.zeros((nr, nc), bool), np.zeros((nr - 1, nc - 1), bool)
        for c0, c1, r0, r1 in holes:
            gone[r0 + 1:r1, 0 if c0 == 0 else c0 + 1:c1] = True      # a hole on the midline stays open there
            cut[r0:r1, c0:c1] = True
        G = -np.ones((nr, nc), int)
        for i, j in np.argwhere(~gone):
            G[i, j] = self.add(P[i, j], mid=(j == 0 and midline[0]) or (j == nc - 1 and midline[1]))
        for i, j in np.argwhere(~cut):
            self.F.append([G[i, j], G[i, j + 1], G[i + 1, j + 1], G[i + 1, j]])
        return G

    def rings(self, loop, targets, label=0, closed=True):
        """Pinned edge loops from loop to each target outline. Open loops start and end on the midline."""
        out, n = [list(loop)], len(loop)
        for t, P in enumerate(targets):
            if len(P) != n:
                raise ValueError(f'ring {t}: {len(P)} points for a loop of {n}')
            r = [self.add(p, label, True, not closed and k in (0, n - 1)) for k, p in enumerate(P)]
            a = out[-1]
            self.F += [[a[i], a[(i + 1) % n], r[(i + 1) % n], r[i]] for i in range(n if closed else n - 1)]
            out.append(r)
        return out

    def fill(self, loop, label=0):
        """Close an even loop with quads around one centre point."""
        n = len(loop)
        c = self.add(np.mean([self.V[i] for i in loop], 0), label, True)
        self.F += [[loop[i], loop[i + 1], loop[(i + 2) % n], c] for i in range(0, n, 2)]
        return c

    def zip_slit(self, loop):
        """Close an open lip loop (lower lip, corner, upper lip) line against line: a mouth that can open later."""
        n = len(loop)
        k = (n - 1) // 2
        self.F += [[loop[i], loop[i + 1], loop[n - 2 - i], loop[n - 1 - i]] for i in range(k - 1)]
        self.F.append([loop[k - 1], loop[k], loop[k + 1]])

    def cap(self, row, place):
        """Close a pole of a half model with a patch of quads: no fan of triangles, no spike once subdivided.
        place(point, on_midline) puts each new point back on the shape."""
        m = len(row) - 1
        p, q = m // 4, m // 2
        if 2 * p + q != m:
            raise ValueError('the last row needs 4k + 1 points')
        g = dict(zip([(0, k) for k in range(p)] + [(k, p) for k in range(q)] + [(q, k) for k in range(p, -1, -1)], row))
        at = lambda *k: self.V[g[k]]
        for x in range(1, q):
            for y in range(p):
                t, w = x / q, y / p
                a = at(0, y) * (1 - t) + at(q, y) * t
                if y:
                    a = (a + at(x, p) * w + (at(0, 0) * (1 - t) + at(q, 0) * t) * (1 - w)) / 2
                g[x, y] = self.add(place(a, y == 0), mid=y == 0)
        self.F += [[g[x, y], g[x + 1, y], g[x + 1, y + 1], g[x, y + 1]] for x in range(q) for y in range(p)]

    def arrays(self):
        """points, oriented faces, labels, midline ids, pinned ids"""
        s = lambda k: np.array(sorted(k), int)
        return np.array(self.V), orient(self.F), np.array(self.label), s(self.mid), s(self.pin)


def hole_loop(G, hole):
    """Vertices around a hole of Cage.grid, in order. On the midline: first row, side, last row (open loop)."""
    c0, c1, r0, r1 = hole
    if c0 == 0:
        return [G[r0, j] for j in range(c1)] + [G[i, c1] for i in range(r0, r1 + 1)] + [G[r1, j] for j in range(c1 - 1, -1, -1)]
    return ([G[r0, j] for j in range(c0, c1)] + [G[i, c1] for i in range(r0, r1)]
            + [G[r1, j] for j in range(c1, c0, -1)] + [G[i, c0] for i in range(r1, r0, -1)])


def match_loop(loop, P):
    """Same start and same direction as loop, so rings do not twist. Compares the first two coordinates."""
    o, P = np.asarray(loop, float)[:, :2], np.asarray(P, float)
    ang = lambda q: np.unwrap(np.arctan2(*(q[:, :2] - q[:, :2].mean(0)).T))
    u, w = ang(o), ang(P)
    if np.sign(u[-1] - u[0]) != np.sign(w[-1] - w[0]):
        P = P[::-1]
    cost = [np.abs(np.angle(np.exp(1j * (ang(np.roll(P, -k, 0)) - u)))).sum() for k in range(len(P))]
    return np.roll(P, -int(np.argmin(cost)), 0)


def grid_from_landmarks(rows, cols, marks, smoothing=1e-3):
    """marks: (col, row, *coords). Thin-plate map of the whole grid, so rows and columns flow around the features."""
    K = np.asarray(marks, float)
    st = np.array([(j, i) for i in range(rows) for j in range(cols)], float)
    return RBFInterpolator(K[:, :2], K[:, 2:], kernel='thin_plate_spline', smoothing=smoothing)(st).reshape(rows, cols, -1)


def bridge(F, A, B):
    """Join two loops of different sizes: quads, plus evenly spread triangles. Align B on A beforehand."""
    A, B = (A, B) if len(A) <= len(B) else (B, A)
    n, m, j, out = len(A), len(B), 0, []
    for i in range(n):
        out.append([A[i], A[(i + 1) % n], B[(j + 1) % m], B[j]])
        j += 1
        while j < round((i + 1) * m / n):
            out.append([A[(i + 1) % n], B[(j + 1) % m], B[j % m]])
            j += 1
    return orient([[int(i) for i in f if i >= 0] for f in quads(F)] + out)


def extend_loop(X, F, loop, target, rings=6):
    """Continue an open border to target (same count) and keep its slope: a neck that enters the skull."""
    X, F = np.asarray(X, float), quads(F)
    R, E, inside = X[loop], np.asarray(target, float), set(loop)
    P, _, _ = edges(F, len(X))
    acc = {i: [] for i in loop}
    for p, q in np.r_[P, P[:, ::-1]].tolist():
        if p in inside and q not in inside:
            acc[p].append(q)
    T = np.array([X[i] - X[acc[i]].mean(0) for i in loop])
    T /= np.linalg.norm(T, axis=1)[:, None]
    for _ in range(3):
        T = (T + np.roll(T, 1, 0) + np.roll(T, -1, 0)) / 3
    k = np.linalg.norm(E - R, axis=1)[:, None]
    V, G, prev, n, m = [X], [], list(loop), len(X), len(loop)
    for s in range(1, rings + 1):
        t = s / rings
        V.append((2 * t ** 3 - 3 * t * t + 1) * R + (t ** 3 - 2 * t * t + t) * k * T
                 + (3 * t * t - 2 * t ** 3) * E + (t ** 3 - t * t) * (E - R))
        cur = list(range(n, n + m))
        n += m
        G += [[prev[(i + 1) % m], prev[i], cur[i], cur[(i + 1) % m]] for i in range(m)]
        prev = cur
    return np.concatenate(V), np.r_[F, np.array(G)]


# ------------------------------------------------------------------ surface
def relax(X, F, field, eps, it=14, step=.5, clip=None, pinned=(), mid=()):
    """Slide the points along the surface to even them out, and put them back on the field at every step.
    eps: difference step, about 1/2000 of the subject. clip: largest move per step, 20 eps by default."""
    X, W = np.array(X, float), neighbours(F, len(X))
    pinned, mid, clip = np.asarray(pinned, int), np.asarray(mid, int), clip or 20 * eps
    P0 = X[pinned].copy()
    for i in range(it + 2):
        v, g = gradient(field, X, eps)
        g2 = (g * g).sum(1)[:, None]
        if i < it:
            d = W @ X - X
            d[mid, 0] = 0
            X = X + step * (d - (d * g).sum(1)[:, None] * g / (g2 + 1e-12))
        X = X - np.clip(v[:, None], -clip, clip) * g / (g2 + .05)
        X[mid, 0], X[pinned] = 0, P0
    return X


def fair(X, F, strength, pinned=(), mid=()):
    """Tightest surface near X (bending energy). strength per vertex: 0 leaves the shape, 1000+ gives a clean dome.
    Solved on the whole mirrored model, otherwise the midline becomes a visible seam."""
    X = np.asarray(X, float)
    n, lam, fix = len(X), np.broadcast_to(np.asarray(strength, float), len(X)), np.zeros(len(X), bool)
    fix[np.asarray(pinned, int)] = True
    V, G = X, quads(F)
    if len(mid):
        V, G, o = mirror(X, F, mid)
        lam, fix = np.r_[lam, lam[o]], np.r_[fix, fix[o]]
    m = len(V)
    L = S.eye(m) - neighbours(G, m)
    K = (S.eye(m) + L.T @ S.diags(lam) @ L).tocsr()
    a, b, Y = np.flatnonzero(~fix), np.flatnonzero(fix), V.copy()
    Y[a] = SL.splu(K[a][:, a].tocsc()).solve(V[a] - K[a][:, b] @ V[b])
    Y = Y[:n]
    if len(mid):
        Y[mid, 0] = 0
    return Y


def patch(X, F, free):
    """Rebuild only the free vertices as the smoothest link between what surrounds them: wrist, neck, seam."""
    X, free = np.array(X, float), np.asarray(free, bool)
    L = S.eye(len(X)) - neighbours(F, len(X))
    K = (L.T @ L).tocsr()
    a, b = np.flatnonzero(free), np.flatnonzero(~free)
    X[a] = SL.splu(K[a][:, a].tocsc()).solve(-(K[a][:, b] @ X[b]))
    return X


class Deformer:
    """Expressions and shape tests: impose the displacement of a few handles, the whole skin follows smoothly.
    handles: every vertex that is imposed, the fixed ones included. Factorised once, then one quick solve per pose."""

    def __init__(self, F, n, handles):
        self.n, self.handles = n, np.unique(handles)
        self.free = np.setdiff1d(np.arange(n), self.handles)
        L = S.eye(n) - neighbours(F, n)
        K = (L.T @ L).tocsr()[self.free]
        self.lu, self.K = SL.splu(K[:, self.free].tocsc()), K[:, self.handles]

    def __call__(self, displacement):
        """displacement: (len(self.handles), 3), in the order of self.handles. Returns the displacement of every vertex."""
        D = np.zeros((self.n, 3))
        D[self.handles] = displacement
        D[self.free] = self.lu.solve(-(self.K @ D[self.handles]))
        return D


# ------------------------------------------------------------------ checks
def face_vectors(X, F):
    q = quads(F).copy()
    tri = q[:, 3] < 0
    q[tri, 3] = q[tri, 2]
    return np.cross(X[q[:, 2]] - X[q[:, 0]], X[q[:, 3]] - X[q[:, 1]]), q


def normals(X, F):
    m, q = face_vectors(X, F)
    N = np.zeros_like(X)
    for k in range(4):
        np.add.at(N, q[:, k], m)
    return N / (np.linalg.norm(N, axis=1)[:, None] + 1e-12)


def flipped(X, F, field=None, eps=None, center=None):
    """Faces that look inside the target shape. Compared with the field (or a centre), never with neighbouring
    faces: two fingers side by side also have opposite normals and are not a fold."""
    m, q = face_vectors(X, F)
    c = X[q].mean(1)
    out = gradient(field, c, eps)[1] if field is not None else c - np.asarray(center, float)
    d = (m * out).sum(1)
    return np.flatnonzero(d * np.sign(np.median(d)) < 0)


def pose_report(rest, posed, F):
    """Share of the skin stretched over 2x or crushed under 1/4 in area, and the worst faces."""
    a, b = (np.linalg.norm(face_vectors(X, F)[0], axis=1) for X in (rest, posed))
    r, w = b / np.maximum(a, 1e-12), a / a.sum()
    return dict(stretched=float(w[r > 2].sum()), crushed=float(w[r < .25].sum()),
                worst=np.argsort(-np.abs(np.log(r + 1e-9)))[:8])


def penetration(A, B, FB):
    """Depth of the points A behind the closed skin (B, FB). Solve a fist or a grip on this number, then look."""
    N, used = normals(B, FB), np.unique(quads(FB)[quads(FB) >= 0])
    if ((B[used] - B[used].mean(0)) * N[used]).sum() < 0:
        N = -N
    i = used[cKDTree(B[used]).query(A)[1]]
    return np.maximum(-((A - B[i]) * N[i]).sum(1), 0)


# ------------------------------------------------------------------ demo
def demo_head(levels=2):
    """Generic head: skull, muzzle, brow ridge, one eye socket and a mouth kept as a closed slit."""
    c0, eye = np.array([0, .05, 0.]), np.array([.36, -.70, .16])
    brow = Tube([(0, -.86, .30), (.22, -.84, .38), (.46, -.70, .38), (.64, -.48, .30)], (.10, .11, .10, .08))

    def field(X):
        q = np.c_[np.abs(X[:, 0]), X[:, 1:]]
        g = ellipsoid(q, (0, .05, .1), (.80, .92, .95))
        g = smax(g, -ellipsoid(q, eye + [0, -.10, 0], (.20, .20, .17)), .06)
        g = smin(g, brow(q), .12)
        return smin(g, ellipsoid(q, (0, -.55, -.36), (.52, .55, .38)), .10)

    unit = lambda v: v / np.linalg.norm(v, axis=-1, keepdims=True)
    front = lambda XZ: unit(from_front(XZ, field, -1.6, .5)[0] - c0)
    NR, NC, EYE, MOUTH = 13, 13, (1, 4, 7, 10), (0, 3, 2, 4)
    ball = lambda j, i: (lambda a, e: (np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)))(np.pi * j / 12, np.radians(-62 + 124 * i / 12))
    # 1. landmarks: where a few grid nodes must fall, read on the front view, then the back of the head
    seen = [(1, 7, .12, .0), (4, 7, .64, .0), (1, 10, .14, .28), (4, 10, .66, .32), (0, 2, 0, -.60), (3, 2, .36, -.56),
            (0, 4, 0, -.26), (3, 4, .38, -.24), (3, 3, .42, -.40), (0, 7, 0, .0), (0, 10, 0, .30)]
    marks = [(j, i, *ball(j, i)) for j in (6, 9, 12) for i in range(0, NR, 2)] + [(j, i, *ball(j, i)) for j in (0, 3) for i in (0, 12)]
    marks += [(j, i, *d) for (j, i, _, _), d in zip(seen, front([s[2:] for s in seen]))]
    P = unit(grid_from_landmarks(NR, NC, marks))
    P[:, [0, -1], 0] = 0
    # 2. cage on the sphere of directions: grid, eye rings, lips, caps
    k = Cage()
    G = k.grid(P, (EYE, MOUTH))
    o, t = hole_loop(G, EYE), np.linspace(0, 2 * np.pi, 12, endpoint=False)
    face = lambda ids: np.array([k.V[i] for i in ids])[:, [0, 2]]
    # eye rings live in the plane of the eyeball: read on the front view they would land on the brow and fold
    in_plane = lambda XZ: unit(np.c_[XZ[:, 0], np.full(len(XZ), eye[1]), XZ[:, 1]] - c0)
    ring = lambda r: in_plane(match_loop(face(o), eye[[0, 2]] + r * np.c_[np.sin(t), np.cos(t)]))
    k.fill(k.rings(o, [ring(r) for r in (.16, .12, .07)], label=1)[-1], label=1)
    o, lip = hole_loop(G, MOUTH), resample([(0, -.47), (.16, -.455), (.30, -.40)], 4)
    slit = lambda e: front(np.r_[lip[:3] - [0, e], [lip[3] + [e * .5, -e * .8]], [lip[3] + [e, 0]],
                                 [lip[3] + [e * .5, e * .8]], lip[2::-1] + [0, e]])
    k.zip_slit(k.rings(o, [slit(.06), slit(.02)], label=2, closed=False)[-1])
    for row in (G[NR - 1], G[0]):
        k.cap(list(row), lambda a, on_mid: unit(a * [0 if on_mid else 1, 1, 1]))
    D, F, label, mid, pin = k.arrays()
    # 3. even out on the sphere, subdivide, lay on the shape, slide, fair
    D[mid, 0], W, P0 = 0, neighbours(F, len(D)), D[pin].copy()
    for _ in range(20):
        D = D + .3 * (W @ D - D)
        D[mid, 0], D[pin] = 0, P0
        D = unit(D)
    M, F2, tag = subdivide(F, len(D), levels, dict(mid=np.isin(np.arange(len(D)), mid)))
    m2, Y = np.flatnonzero(tag['mid']), M @ D
    Y[m2, 0] = 0
    Y = cast(unit(Y), field, c0, .2, 1.8)
    Y = relax(Y, F2, field, 5e-4, pinned=np.flatnonzero(M @ (label > 0) > .3), mid=m2)
    return dict(cage=cast(D, field, c0, .2, 1.8), cage_faces=F, V=fair(Y, F2, 4., mid=m2), F=F2, mid=m2, field=field, center=c0)


if __name__ == '__main__':
    h = demo_head()
    X, F, _ = mirror(h['V'], h['F'], h['mid'])
    print('cage', len(h['cage']), 'points,', len(h['cage_faces']), 'faces,', int((h['cage_faces'][:, 3] < 0).sum()), 'triangle(s),',
          len(flipped(h['cage'], h['cage_faces'], center=h['center'])), 'flipped')
    print('dense', len(X), 'points, open edge points', len(border(F, len(X))), ', flipped', len(flipped(X, F, center=h['center'])))
    print('largest distance to the field', round(float(np.abs(h['field'](h['V'])).max()), 4))
    if len(sys.argv) > 1:
        np.savez(sys.argv[1], V=X, F=F)
