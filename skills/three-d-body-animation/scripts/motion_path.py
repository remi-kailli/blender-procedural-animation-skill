"""See spacing and arcs: one dot per frame along the path of any bone or object, plus its speed per frame. Two steps, any rig.
1. Sample, in Blender (nothing is saved):
   blender -b shot.blend --python-exit-code 3 --python motion_path.py -- sample OUT.json 1-80 --point pelvis=RIG:hips --point hand=RIG:hand.R:tail --point ball=Ball
       [--axes camera|xz|yz|xy] [--keep-geometry]
   POINT is NAME=OBJECT, NAME=RIG:BONE (head of the bone) or NAME=RIG:BONE:tail. The first point is the reference for speeds: give the hips.
   --axes: plane of the drawing. camera (default when the scene has one) = the camera at the middle of the range, then held still, so camera moves never bend a path.
   Meshes, hair and volumes are switched off while sampling; --keep-geometry when a sampled point depends on one (shrinkwrap, vertex parent).
2. Draw and measure, plain Python with Pillow:
   python motion_path.py draw OUT.png NEW.json [OLD.json ...] [--phase load=1-22 --phase push=23-30 ...] [--points pelvis,hand] [--turn 35]
   One row per point, one column per file: dots coloured by phase on the path, bars = distance covered at each frame. Same scale in every column.
   Printed: frame and size of the speed peak, peak compared with the first point, plateaus inside a phase, sharp turns taken at speed.
3. Order of the supports, plain Python:
   python motion_path.py contacts NEW.json [OLD.json ...] --points hand.R,hand.L,foot.R,foot.L [--body pelvis] [--still 0.02]
   For every extremity, the ranges where it stays put (3 frames or more, moving less than --still x its own top speed), then the landings in order,
   the gap in frames and seconds, and how far each one still was from its landing spot when the first one touched.
   Everything landing within a frame or two, or already close at the first touch = one block. Give the ends of the limbs, sampled on the part that touches.
A printed line is a place to look at, not a proven fault: a contact stops short and turns on purpose."""
import json, math, sys


def fail(m): sys.exit(f'motion_path: {m}')


def options(a, many, flags=()):
    pos, o, i = [], {k: [] for k in many}, 0
    while i < len(a):
        if not a[i].startswith('--'): pos.append(a[i]); i += 1; continue
        k = a[i][2:]
        if k in flags: o[k] = True; i += 1; continue
        if k not in many or i + 1 >= len(a): fail(f'unknown or incomplete option {a[i]}')
        o[k].append(a[i + 1]); i += 2
    return pos, o


def span(s):
    try: p = [int(q) for q in s.split('-')]
    except ValueError: fail(f'bad range {s!r}, expected 1-80')
    if p[-1] < p[0]: fail(f'empty range {s!r}')
    return p[0], p[-1]


def sample(a):
    import bpy
    pos, o = options(a, ('point', 'axes'), ('keep-geometry',))
    if len(pos) != 2 or not o['point']: fail('sample OUT.json FIRST-LAST --point NAME=OBJECT[:BONE[:tail]]')
    sc = bpy.context.scene; f0, f1 = span(pos[1]); pts = []
    for p in o['point']:
        n, _, t = p.partition('='); t = t.split(':'); ob = bpy.data.objects.get(t[0])
        if not ob: fail(f'no object {t[0]!r}; armatures here: {[x.name for x in sc.objects if x.type == "ARMATURE"]}')
        if len(t) > 1 and (ob.type != 'ARMATURE' or t[1] not in ob.pose.bones): fail(f'no bone {t[1]!r} in {t[0]!r}; bones: {[b.name for b in ob.pose.bones][:80] if ob.type == "ARMATURE" else "not an armature"}')
        pts.append((n, ob, t[1] if len(t) > 1 else None, len(t) > 2 and t[2] == 'tail'))
    if not o.get('keep-geometry'):
        for ob in sc.objects:
            if ob.type in {'MESH', 'CURVES', 'VOLUME', 'POINTCLOUD'} and ob not in [p[1] for p in pts]: ob.hide_viewport = True
    axes = o['axes'][-1] if o['axes'] else ('camera' if sc.camera else 'xz'); plane = {'xz': ((1, 0, 0), (0, 0, 1)), 'yz': ((0, 1, 0), (0, 0, 1)), 'xy': ((1, 0, 0), (0, 1, 0))}
    if axes == 'camera':
        if not sc.camera: fail('no camera in the scene: use --axes xz, yz or xy')
        sc.frame_set((f0 + f1) // 2); m = sc.camera.evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world.to_3x3().normalized(); ax = (tuple(m.col[0]), tuple(m.col[1]))
    elif axes in plane: ax = plane[axes]
    else: fail(f'unknown --axes {axes!r}')
    P = {p[0]: [] for p in pts}
    for f in range(f0, f1 + 1):
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        for n, ob, bone, tail in pts:
            e = ob.evaluated_get(dg); M = e.matrix_world; b = e.pose.bones[bone] if bone else None
            P[n].append(list(M @ (b.tail if tail else b.head) if b else M.translation))
    json.dump(dict(first=f0, axes=ax, fps=sc.render.fps / sc.render.fps_base, points=P), open(pos[0], 'w')); print('sampled', f1 - f0 + 1, 'frames:', ', '.join(P))


sub = lambda a, b: [x - y for x, y in zip(a, b)]
dot = lambda a, b: sum(x * y for x, y in zip(a, b))
norm = lambda a: math.sqrt(dot(a, a))


def measure(L, first, phases, turn):
    """v[i] = distance from frame first+i to the next one"""
    d = [sub(q, p) for p, q in zip(L, L[1:])]; v = [norm(x) for x in d]; top = max(v, default=0.); out = dict(v=v, top=top, peak=first + v.index(top) + 1 if top else None, turns=[], flat=[])
    if not top: return out
    for i in range(1, len(d)):
        if min(v[i - 1], v[i]) > .25 * top:
            g = math.degrees(math.acos(max(-1., min(1., dot(d[i - 1], d[i]) / (v[i - 1] * v[i])))))
            if g > turn: out['turns'].append((first + i, round(g)))
    for n, a, b in phases:                                    # plateau: three intervals or more within 6 % of each other, moving
        k = max(0, a - first); e = min(len(v), b - first)
        while k < e:
            j = k
            while j < e and max(v[k:j + 1]) - min(v[k:j + 1]) <= .06 * max(v[k:j + 1]) and min(v[k:j + 1]) > .15 * top: j += 1
            if j - k >= 3: out['flat'].append((n, first + k, first + j))
            k = max(j, k + 1)
    return out


def draw(a):
    from PIL import Image, ImageDraw, ImageFont
    pos, o = options(a, ('phase', 'points', 'turn'))
    if len(pos) < 2: fail('draw OUT.png NEW.json [OLD.json ...]')
    J = [json.load(open(p)) for p in pos[1:]]; turn = float(o['turn'][-1]) if o['turn'] else 35.; names = o['points'][-1].split(',') if o['points'] else list(J[0]['points'])
    for p, j in zip(pos[1:], J):
        if [n for n in names if n not in j['points']]: fail(f'{p} lacks {[n for n in names if n not in j["points"]]}')
    ph = [(n, *span(r)) for n, _, r in (p.partition('=') for p in o['phase'])] or [('all', min(j['first'] for j in J), max(j['first'] + len(j['points'][names[0]]) - 1 for j in J))]
    C = [(70, 110, 200), (225, 165, 30), (215, 55, 40), (40, 155, 90), (165, 50, 165), (90, 90, 90), (30, 160, 180), (170, 110, 60)]; col = lambda f: next((C[i % 8] for i, (n, a, b) in enumerate(ph) if a <= f <= b), (170, 170, 170))
    font = lambda s: ImageFont.load_default(size=s); W, H, B = 1000, 520, 170; im = Image.new('RGB', (W * len(J), 60 + (H + B) * len(names)), 'white'); d = ImageDraw.Draw(im); x = 20
    for i, (n, *_) in enumerate(ph): d.ellipse((x, 22, x + 16, 38), fill=C[i % 8]); d.text((x + 24, 18), n, font=font(20), fill=(40, 40, 40)); x += 50 + d.textlength(n, font=font(20))
    for r, n in enumerate(names):
        y0 = 60 + r * (H + B); Q = [[(dot(p, j['axes'][0]), dot(p, j['axes'][1])) for p in j['points'][n]] for j in J]; M = [measure(j['points'][n], j['first'], ph, turn) for j in J]
        box = [(min(q[0] for q in L), max(q[0] for q in L), min(q[1] for q in L), max(q[1] for q in L)) for L in Q]; w = max(b[1] - b[0] for b in box); h = max(b[3] - b[2] for b in box); s = min((W - 100) / max(w, 1e-9), (H - 110) / max(h, 1e-9)); top = max(m['top'] for m in M) or 1.
        for c, (j, L, m, b) in enumerate(zip(J, Q, M, box)):
            x0 = c * W; f0 = j['first']; d.rectangle((x0 + 4, y0, x0 + W - 5, y0 + H + B - 8), fill=(247, 247, 245)); d.text((x0 + 16, y0 + 8), f"{n}  |  {pos[1 + c].replace(chr(92), '/').split('/')[-1]}", font=font(22), fill='black')
            P = [(x0 + W / 2 + (q[0] - (b[0] + b[1]) / 2) * s, y0 + 50 + (H - 60) / 2 - (q[1] - (b[2] + b[3]) / 2) * s) for q in L]
            if len(P) > 1: d.line(P, fill=(185, 185, 185), width=2)
            sharp = {f for f, _ in m['turns']}; last = None
            for i, p in enumerate(P):
                f = f0 + i; d.ellipse((p[0] - 6, p[1] - 6, p[0] + 6, p[1] + 6), fill=col(f))
                if f in sharp: d.ellipse((p[0] - 12, p[1] - 12, p[0] + 12, p[1] + 12), outline=(0, 0, 0), width=2)
                if last is None or math.dist(p, last) > 46: d.text((p[0] + 8, p[1] - 24), str(f), font=font(15), fill=(60, 60, 60)); last = p
            bw = (W - 60) / max(1, len(m['v'])); base = y0 + H + B - 34
            for i, q in enumerate(m['v']):
                f = f0 + i + 1; X = x0 + 30 + i * bw; d.rectangle((X, base - q / top * (B - 50), X + max(1, bw - 2), base), fill=col(f))
                if f % 10 == 0: d.text((X, base + 3), str(f), font=font(14), fill=(80, 80, 80))
            ref = measure(j['points'][names[0]], f0, ph, turn)['top']
            print(f"{pos[1 + c]} | {n}: peak {m['top']:.3f}/frame at {m['peak']}" + (f", {m['top'] / ref:.1f}x {names[0]}" if n != names[0] and ref else '') + f" | turns {m['turns'] or 'none'} | plateaus {m['flat'] or 'none'}")
    im.save(pos[0]); print('drawn', pos[0])


def contacts(a):
    pos, o = options(a, ('points', 'body', 'still'))
    if not pos or not o['points']: fail('contacts NEW.json --points hand.R,foot.R ...')
    names = o['points'][-1].split(','); eps = float(o['still'][-1]) if o['still'] else .02
    for p in pos:
        j = json.load(open(p)); f0 = j['first']; fps = j.get('fps') or 24; land = []; print(p)
        if [n for n in names + o['body'] if n not in j['points']]: fail(f"{p} has only {list(j['points'])}")
        for n in names:
            L = j['points'][n]; v = [norm(sub(b, c)) for b, c in zip(L[1:], L)]; top = max(v, default=0.); runs = []; k = 0
            while k < len(v):
                e = k
                while e < len(v) and v[e] <= eps * top: e += 1
                if e - k >= 2: runs.append((f0 + k, f0 + e))
                k = max(e, k + 1)
            print(f"  {n}: still {', '.join(f'{x}-{y}' for x, y in runs) or 'never'}"); land += [(x, n) for x, y in runs if x > f0]
        moves = max((max(norm(sub(b, c)) for b, c in zip(j['points'][n][1:], j['points'][n])) for n in names), default=0.)
        if not land or not moves: print('  no landing'); continue
        land.sort(); t0 = land[0][0]
        for t, n in land:
            L = j['points'][n]; print(f"  lands {t} {n}: +{t - t0} frames ({(t - t0) / fps:.2f} s) after the first; {norm(sub(L[t0 - f0], L[t - f0])):.2f} from its spot at frame {t0}")
        for n in o['body']: L = j['points'][n]; t1 = land[-1][0]; print(f"  {n}: travels {norm(sub(L[t1 - f0], L[t0 - f0])):.2f} between the first and the last landing")


def main():
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    if not a or a[0] not in ('sample', 'draw', 'contacts'): sys.exit(__doc__)
    dict(sample=sample, draw=draw, contacts=contacts)[a[0]](a[1:])


if __name__ == '__main__': main()
