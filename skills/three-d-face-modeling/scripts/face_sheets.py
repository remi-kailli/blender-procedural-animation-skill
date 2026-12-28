"""Check sheets to look at (numpy, pillow, scipy; outside Blender).
python face_sheets.py MODULE.py mode [mode ...]     modes: forms, bands, expressions, color, closeup
The MODULE is the one of face_render.py, plus:
  REF = dict(grey=image, px=pixels per unit, ground=row y of the bottom of the head, cx={view: x of the centre}, expressions=optional image)
Refuses (code 4) a sheet whose images do not all come from the current version of the sources, or from the one given by --version.
--accept-stale: makes it anyway, with a banner.
Output in OUT: sheet_<mode>.png. `closeup` shows on the right the boosted local contrast: any hidden edge or notch stands out."""
import argparse, hashlib, importlib.util, json, os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('module')
ap.add_argument('modes', nargs='+')
ap.add_argument('--version')
ap.add_argument('--accept-stale', action='store_true')
ARGS = ap.parse_args()
OLD, WANT, MODES = ARGS.accept_stale, ARGS.version, ARGS.modes
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.abspath(ARGS.module))]
spec = importlib.util.spec_from_file_location('head_module', ARGS.module)
T = importlib.util.module_from_spec(spec)
spec.loader.exec_module(T)
W, H = 1000, 720
GREY, CREAM = (247, 247, 247), (254, 248, 241)
P = lambda n: os.path.join(T.OUT, n + '.png')

try:
    REC = json.load(open(os.path.join(T.OUT, 'renders.json'), encoding='utf-8'))
except (OSError, ValueError):
    REC = None
stale = []


def current(version):
    """are the files of this version still the ones on disk?"""
    src = REC['versions'].get(version, {})
    return bool(src) and all(os.path.isfile(p) and hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16] == h for p, h in src.items())


def fresh(n):
    if not os.path.isfile(P(n)):
        return False
    if REC is None:                                            # images from before the record: the time of the module decides
        return os.path.getmtime(P(n)) >= os.path.getmtime(ARGS.module)
    v = REC['images'].get(n)
    return v == WANT if WANT else v is not None and current(v)


def names_of(m):
    E = list(T.EXPR)
    if m in ('forms', 'bands'):
        return [('grey_' if m == 'forms' else 'bands_') + v for v, _ in T.VIEWS]
    return {'expressions': ['expr_' + e for e in E], 'color': ['color_' + e for e in E] + ['color_three_quarter', 'color_side'],
            'closeup': ['closeup_' + e for e in T.CLOSEUP['expr']]}.get(m) or sys.exit('unknown mode: ' + m)


for m in MODES:
    stale += [n for n in names_of(m) if not fresh(n)]
if stale:
    print(f"STALE: {len(stale)} image(s) from another version or missing: {', '.join(stale)}")
    if not OLD or any(not os.path.isfile(P(n)) for n in stale):
        print('No sheet written. Render these modes again.')
        sys.exit(4)


def save(im, name):
    if stale:
        d = ImageDraw.Draw(im)
        d.rectangle((0, 0, im.width, 46), fill=(200, 30, 30))
        d.text((14, 6), "CONTAINS IMAGES FROM AN OLDER VERSION", fill='white', font_size=30)
    im.save(P(name))


def load(n, bg):
    im = Image.open(P(n)).convert('RGBA')
    return Image.alpha_composite(Image.new('RGBA', im.size, bg + (255,)), im).convert('RGB'), np.asarray(im)[..., 3] > 128


def ref_view(v):
    """view of the grey sheet, cropped to the scale of the render, neighbouring views erased"""
    ref = Image.open(T.REF['grey']).convert('RGB')
    bgc = tuple(int(x) for x in np.median(np.asarray(ref)[:12].reshape(-1, 3), axis=0))
    k = W / T.FRAME['scale'] / T.REF['px']
    hw, hh = W / 2 / k, H / 2 / k
    cx, cz, o = T.REF['cx'][v], T.REF['ground'] - T.FRAME['z'] * T.REF['px'], 1500
    big = Image.new('RGB', (ref.width + 2 * o, ref.height + 2 * o), bgc)
    big.paste(ref, (o, o))
    c = big.crop(tuple(int(q) + o for q in (cx - hw, cz - hh, cx + hw, cz + hh))).resize((W, H), Image.LANCZOS)
    q = np.asarray(c).copy()
    g = nd.binary_opening(nd.binary_fill_holes(np.abs(q.astype(float) - bgc).max(-1) > 14), iterations=2)
    l, _ = nd.label(g)
    g = l == l[H // 2, W // 2]
    q[~nd.binary_dilation(g, iterations=3)] = GREY
    return Image.fromarray(q), g


def grid(names, bg):
    c = 4
    o = Image.new('RGB', (c * 700, -(-len(names) // c) * 504), bg)
    for i, n in enumerate(names):
        o.paste(load(n, bg)[0].resize((700, 504), Image.LANCZOS), (700 * (i % c), 504 * (i // c)))
    return o


for m in MODES:
    if m in ('forms', 'bands'):
        o = Image.new('RGB', (W * len(T.VIEWS), H * 2), GREY)
        for i, (v, _) in enumerate(T.VIEWS):
            c, g = ref_view(v)
            im, a = load(('grey_' if m == 'forms' else 'bands_') + v, GREY)
            o.paste(c, (W * i, 0))
            o.paste(im, (W * i, H))
            if m == 'forms':
                print(f'silhouette {v}: overlap {100 * (g & a).sum() / (g | a).sum():.1f} %')
    elif m == 'expressions':
        o = grid(['expr_' + e for e in T.EXPR], GREY)
    elif m == 'color':
        o = grid(['color_' + e for e in T.EXPR], CREAM)
        if T.REF.get('expressions'):                           # reference on top, same order
            r = Image.open(T.REF['expressions']).convert('RGB')
            r = r.resize((o.width, round(r.height * o.width / r.width)), Image.LANCZOS)
            q = Image.new('RGB', (o.width, r.height + o.height), CREAM)
            q.paste(r, (0, 0))
            q.paste(o, (0, r.height))
            save(q, 'sheet_color_ref')
        q = Image.new('RGB', (W * 3, H), CREAM)
        for i, n in enumerate(('color_' + next(iter(T.EXPR)), 'color_three_quarter', 'color_side')):
            q.paste(load(n, CREAM)[0], (W * i, 0))
        save(q, 'color_large')
    elif m == 'closeup':
        E = T.CLOSEUP['expr']
        o = Image.new('RGB', (2 * W, H * len(E)), GREY)
        for i, n in enumerate(E):
            im = load('closeup_' + n, GREY)[0]
            g = np.asarray(im.convert('L')).astype(float)
            d = 128 + 14 * (nd.gaussian_filter(g, 1.2) - nd.gaussian_filter(g, 9))
            o.paste(im, (0, H * i))
            o.paste(Image.fromarray(np.clip(d, 0, 255).astype(np.uint8)).convert('RGB'), (W, H * i))
    else:
        raise SystemExit('unknown mode: ' + m)
    save(o, 'sheet_' + m)
    print('written', P('sheet_' + m))
