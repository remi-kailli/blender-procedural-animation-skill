"""clearance_check: find objects that pass through each other, frame by frame, on the evaluated geometry (Blender, numpy).

Principle: the surfaces of two groups are shrunk by the tolerance, then intersected. If a crossing remains, the penetration exceeds the tolerance.
An object fully enclosed in the matter of another is reported too; an object in a hollow (a ball in a bowl) is not.

Command line:
  blender -b scene.blend --python clearance_check.py -- config.json report.json [first last [step]]
  exit code 1 if a crossing remains, 2 if the configuration cannot be used.
config.json:
  {"groups": {"character": {"root": "RIG_ROOT"}, "prop": {"collection": "PROP"}, "table": {"objects": ["Table"]}},
   "tolerance": 0.004,                           scene units; choose it from the scale and the framing
   "allowed": [["character", "prop", 0.012]],    intended contact: tolerance of that pair; null = pair ignored, to be justified
   "ignore_objects": ["marker"]}
From Python: check(groups, tolerance, allowed) with groups = {name: [objects]} -> list of dict.
Test: blender -b --factory-startup --python-exit-code 3 --python clearance_check.py -- --selftest

Limits: every frame must be checked, passages included; a part thinner than twice the tolerance can give a false alert;
the parts of one group are not compared with each other (split them into two groups to check an arm against a belly)."""
import json, sys
import bpy, bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

LEVELS = (1, 2.5, 5, 10)                                       # steps used to estimate the depth, in tolerances
_flip = {}


def _outward(key, v, t):
    """+1 or -1 per triangle: signed volume of each separate piece. Computed once per topology"""
    if key not in _flip:
        lab = np.arange(len(v))
        while True:                                            # connected pieces: smallest index propagated, with shortcuts
            m = lab[t].min(1)
            new = lab.copy()
            for k in range(3):
                np.minimum.at(new, t[:, k], m)
                np.minimum.at(new, lab[t[:, k]], m)
            new = new[new]
            if (new == lab).all():
                break
            lab = new
        c = lab[t[:, 0]]
        n = np.maximum(np.bincount(lab, minlength=len(v)), 1)
        ctr = np.stack([np.bincount(lab, v[:, a], len(v)) / n for a in range(3)], -1)
        a, b, d = (v[t[:, k]] - ctr[c] for k in range(3))
        vol = np.bincount(c, (a * np.cross(b, d)).sum(1), len(v))
        _flip[key] = np.where(vol[c] < 0, -1., 1.)
    return _flip[key]


def world_mesh(ob, dg):
    """world vertices, triangles; normals computed later, when needed"""
    e = ob.evaluated_get(dg)
    me = e.to_mesh()
    n = len(me.vertices)
    if not n or not len(me.polygons):
        e.to_mesh_clear()
        return None
    v = np.empty(n * 3, np.float32)
    me.vertices.foreach_get('co', v)
    me.calc_loop_triangles()
    t = np.empty(len(me.loop_triangles) * 3, np.int32)
    me.loop_triangles.foreach_get('vertices', t)
    e.to_mesh_clear()
    M = np.array(e.matrix_world)
    t = t.reshape(-1, 3)
    return v.reshape(-1, 3).astype(float) @ M[:3, :3].T + M[:3, 3], t, None


def _normals(ob, m):
    """outward vertex normals; only for objects that come near another one"""
    v, t, vn = m
    if vn is None:
        sign = _outward((ob.name, len(v), len(t)), v, t)
        fn = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]) * sign[:, None]
        vn = np.stack([sum(np.bincount(t[:, k], fn[:, a], len(v)) for k in range(3)) for a in range(3)], -1)
        vn /= np.maximum(np.linalg.norm(vn, axis=1), 1e-20)[:, None]
    return v, t, vn


def _crop(m, lo, hi):
    v, t, n = m
    a = v[t]
    k = ((a.max(1) >= lo) & (a.min(1) <= hi)).all(1)
    return v, t[k], n


def _tree(m, shrink):
    v, t, n = m
    u, inv = np.unique(t, return_inverse=True)
    q = v[u] - n[u] * shrink
    return BVHTree.FromPolygons(q.tolist(), inv.reshape(-1, 3).tolist(), all_triangles=True), q, inv.reshape(-1, 3)


def _crossing(A, B, tol):
    ta, qa, fa = _tree(A, tol)
    tb, _, _ = _tree(B, tol)
    hit = ta.overlap(tb)
    if not hit:
        return None
    return qa[fa[np.unique([i for i, _ in hit])]].reshape(-1, 3)


def _enclosed(A, B, tries=24):
    """true if A is buried in the matter of B: parity of the number of surfaces a ray goes through"""
    tb, _, _ = _tree(B, 0)
    used = np.unique(A[1])
    votes = 0
    for i in used[np.linspace(0, len(used) - 1, tries).astype(int)]:
        o, d, n = Vector(A[0][i]), Vector((.3713, .5291, .7629)).normalized(), 0
        while n < 400:
            h = tb.ray_cast(o, d)
            if h[0] is None:
                break
            o, n = h[0] + d * 1e-5, n + 1
        votes += n % 2
    return votes > tries * .6


def check(groups, tolerance=.004, allowed=(), dg=None):
    """crossings of the scene in its current state"""
    dg = dg or bpy.context.evaluated_depsgraph_get()
    al = {frozenset(a[:2]): a[2] for a in allowed}
    G = {g: [[o.name, m, o] for o in obs if o.type in ('MESH', 'CURVE', 'SURFACE', 'META') for m in [world_mesh(o, dg)] if m] for g, obs in groups.items()}
    box = lambda m: (m[0].min(0), m[0].max(0))
    B0 = {id(e): box(e[1]) for L in G.values() for e in L}
    names, out = list(G), []
    for i, ga in enumerate(names):
        for gb in names[i + 1:]:
            tol = al.get(frozenset((ga, gb)), tolerance)
            if tol is None:
                continue
            for ea in G[ga]:
                la, ha = B0[id(ea)]
                for eb in G[gb]:
                    lb, hb = B0[id(eb)]
                    lo, hi = np.maximum(la, lb), np.minimum(ha, hb)
                    if (hi - lo < 2 * tol).any():
                        continue
                    for e in (ea, eb):
                        e[1] = _normals(e[2], e[1])
                    na, ma, nb, mb = *ea[:2], *eb[:2]
                    A, B = _crop(ma, lo - tol, hi + tol), _crop(mb, lo - tol, hi + tol)
                    p = _crossing(A, B, tol) if len(A[1]) and len(B[1]) else None
                    if p is not None:
                        d = tol
                        for k in LEVELS[1:]:
                            if _crossing(A, B, tol * k) is None:
                                break
                            d = tol * k
                        out.append(dict(a=ga, b=gb, object_a=na, object_b=nb, kind='crossing', depth_over=round(d, 5), at=[round(float(x), 3) for x in p.mean(0)], size=[round(float(x), 3) for x in np.ptp(p, axis=0)]))
                    elif ((la > lb) & (ha < hb)).all() and _enclosed(ma, mb) or ((lb > la) & (hb < ha)).all() and _enclosed(mb, ma):
                        out.append(dict(a=ga, b=gb, object_a=na, object_b=nb, kind='enclosed', depth_over=tol, at=[round(float(x), 3) for x in (lo + hi) / 2], size=[round(float(x), 3) for x in hi - lo]))
    return out


def resolve(spec, ignore=()):
    """{'root'|'collection'|'objects': ...} -> objects visible in the render"""
    if 'root' in spec:
        r = bpy.data.objects[spec['root']]
        L = [r, *r.children_recursive]
    elif 'collection' in spec:
        L = list(bpy.data.collections[spec['collection']].all_objects)
    else:
        L = [bpy.data.objects[n] for n in spec['objects']]
    L = [o for o in L if not o.hide_render and o.name not in ignore]
    if not any(o.type in ('MESH', 'CURVE', 'SURFACE', 'META') for o in L):
        raise ValueError(f'group without visible geometry: {spec}')
    return L


def selftest():
    def ball(x, r=.1, flip=False, name='b'):
        me = bpy.data.meshes.new(name)
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=r)
        if flip:
            bmesh.ops.reverse_faces(bm, faces=bm.faces)
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(o)
        o.location = (x, 0, 0)
        return o

    def bowl(R=.2, r=.17):
        P = [(R * np.sin(a), -R * np.cos(a)) for a in np.linspace(.02, np.pi / 2, 24)] + [(r * np.sin(a), -r * np.cos(a)) for a in np.linspace(np.pi / 2, .02, 24)]
        k = 60
        v = [(x * np.cos(t), x * np.sin(t), z) for x, z in P for t in np.linspace(0, 2 * np.pi, k, endpoint=False)]
        f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(47) for j in range(k)]
        me = bpy.data.meshes.new('bowl')
        me.from_pydata(v, [], f + [tuple(range(k))[::-1], tuple(47 * k + j for j in range(k))])
        o = bpy.data.objects.new('bowl', me)
        bpy.context.scene.collection.objects.link(o)
        return o
    a = ball(0)
    cases = [('apart', [a], [ball(.25)], False), ('contact 2 mm', [a], [ball(.198)], False), ('penetration 12 mm', [a], [ball(.188)], True), ('flipped normals, 12 mm', [a], [ball(.188, flip=True)], True),
             ('flipped normals, contact', [a], [ball(.198, flip=True)], False), ('buried', [a], [ball(.01, .03)], True), ('in the hollow of the bowl', [ball(0, .15)], [bowl()], False), ('through the bowl', [ball(.05, .15)], [bowl()], True)]
    bpy.context.view_layer.update()
    ok = True
    for n, A, B, want in cases:
        r = check(dict(a=A, b=B))
        good = bool(r) == want
        ok &= good
        print('TEST', 'ok   ' if good else 'FAIL ', n, r[:1])
    r = check(dict(a=[a], b=cases[2][2]), allowed=[['a', 'b', .02]])
    ok &= not r
    print('TEST', 'ok   ' if not r else 'FAIL ', 'intended contact with its own tolerance')
    assert ok, 'self-test failed'


if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]
    if a[0] == '--selftest':
        selftest()
    else:
        try:
            cfg = json.load(open(a[0], encoding='utf-8'))
            grp = {n: resolve(s, cfg.get('ignore_objects', ())) for n, s in cfg['groups'].items()}
            sc = bpy.context.scene
            f0, f1, st = ([int(x) for x in a[2:5]] + [1])[:3] if len(a) > 3 else (sc.frame_start, sc.frame_end, 1)
        except (KeyError, ValueError, OSError) as e:
            print('UNUSABLE CONFIGURATION', repr(e))
            sys.exit(2)
        rep = []
        for f in range(f0, f1 + 1, st):
            sc.frame_set(f)
            rep += [dict(frame=f, **r) for r in check(grp, cfg.get('tolerance', .004), cfg.get('allowed', ()))]
        json.dump(dict(frames=[f0, f1, st], tolerance=cfg.get('tolerance', .004), allowed=cfg.get('allowed', []), hits=rep), open(a[1], 'w', encoding='utf-8'), indent=1)
        for r in rep[:40]:
            print('CROSSING', r)
        print(f"SUMMARY {len(rep)} crossing(s), frames {f0} to {f1}, step {st}")
        sys.exit(1 if rep else 0)
