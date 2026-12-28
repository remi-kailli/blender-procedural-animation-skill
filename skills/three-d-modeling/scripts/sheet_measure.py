"""Measure a reference sheet and a render with the SAME tool, and list what could not be measured.

Needs numpy, scipy and pillow. One JSON file describes the sheet, in pixels of the sheet:

{"sheet": "ref/head.png", "unit": 400,
 "views":  {"front": [0, 200, 500, 700], "side": [500, 200, 1000, 700]},
 "colors": {"skin": {"rgb": [200, 160, 140], "tol": 40, "shade": 0.5}, "dark": {"rgb": [20, 20, 20], "tol": 40}},
 "items":  [{"name": "face",  "color": "skin", "views": ["front", "side"], "rows": [400, 600]},
            {"name": "eye L", "color": "dark", "box": {"front": [130, 400, 210, 460]}},
            {"name": "mouth", "color": "dark", "box": {"front": [150, 540, 350, 600]}, "skip": ["y"]}],
 "landmarks": {"eye": {"front": [330, 430], "side": [650, 430], "quarter": [1300, 430]}},
 "axis": {"front": 250}}

unit: the length that makes 100 %, usually the head width. An item is the largest blob of its color in the view,
or in its box. shade: darkest light level accepted for that color, so a shadow on the sheet is not read as an
edge. skip: values the sheet cannot give; they are listed as not measured. The render must use the layout of the sheet: same size, same view positions, flat colors.

    python sheet_measure.py agree   sheet.json               do the views show the same object? run before modeling
    python sheet_measure.py read    sheet.json               what the tool reads on the sheet
    python sheet_measure.py compare sheet.json render.png [overlay.png]
"""
import json
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as N


def load(path):
    return np.array(Image.open(path).convert('RGB')).astype(int)


def blob(A, cfg, item, view):
    c = cfg['colors'][item['color']]
    x0, y0, x1, y1 = item.get('box', {}).get(view) or cfg['views'][view]
    m = np.zeros(A.shape[:2], bool)
    part = A[y0:y1, x0:x1]
    ref = np.array(c['rgb'], float)
    light = np.clip(part @ ref / (ref @ ref), c.get('shade', 1), 1)[..., None]     # same hue, darker: still this color
    m[y0:y1, x0:x1] = np.abs(part - light * ref).max(2) <= c.get('tol', 40)
    if item.get('fill', False):
        m = N.binary_fill_holes(m)
    L, n = N.label(m, np.ones((3, 3)))
    if not n:
        return None
    size = N.sum(m, L, range(1, n + 1))
    return L == int(np.argmax(size)) + 1 if size.max() >= item.get('min', 25) else None


def measure(A, cfg):
    """{(view, item, value): pixels}, None when the item is not found. Nothing is dropped silently."""
    out = {}
    for it in cfg['items']:
        for view in it.get('views') or it['box']:
            m = blob(A, cfg, it, view)
            keys = ['x', 'y', 'width', 'height', 'left', 'right', 'top', 'bottom']
            rows = [f'{side} at y{y}' for y in it.get('rows', []) for side in ('left', 'right')]
            if m is None:
                out.update({(view, it['name'], k): None for k in keys + rows})
                continue
            ys, xs = np.nonzero(m)
            v = dict(x=xs.mean(), y=ys.mean(), width=np.ptp(xs) + 1, height=np.ptp(ys) + 1,
                     left=xs.min(), right=xs.max(), top=ys.min(), bottom=ys.max())
            for y in it.get('rows', []):
                q = np.flatnonzero(m[y])
                v[f'left at y{y}'], v[f'right at y{y}'] = (q[0], q[-1]) if len(q) else (None, None)
            out.update({(view, it['name'], k): None if v[k] is None else float(v[k]) for k in keys + rows})
    return out


def compare(cfg, ref, new):
    a, b, u = measure(ref, cfg), measure(new, cfg), cfg['unit']
    skip = {(i['name'], k) for i in cfg['items'] for k in i.get('skip', [])}
    rows, missing = [], []
    for k in a:
        if k[1:] in skip:
            missing.append((*k, 'skipped in the config'))
        elif a[k] is None or b[k] is None:
            missing.append((*k, 'not found on the ' + ('sheet' if a[k] is None else 'render')))
        else:
            rows.append((100 * (b[k] - a[k]) / u, *k))
    return rows, missing


def agree(cfg):
    """Front gives x and height, side gives depth and height. Predict the three-quarter view from both, and check
    that heights match. Solves the angle and the offset, returns the residuals in % of the unit."""
    L, c0, u, out = cfg['landmarks'], cfg['axis']['front'], cfg['unit'], []
    for n, p in L.items():
        if 'front' in p and 'side' in p:
            out.append((n, 'height, front / side', 100 * (p['front'][1] - p['side'][1]) / u))
    Q = [(n, p['front'][0] - c0, p['side'][0], p['quarter'][0]) for n, p in L.items() if {'front', 'side', 'quarter'} <= set(p)]
    angle = None
    if len(Q) >= 4:                                     # 2 unknowns: fewer points would always look perfect
        X, D, q = (np.array([r[k] for r in Q], float) for k in (1, 2, 3))
        best = None
        for t in np.radians(np.arange(-80, 80.05, .1)):
            r = q - (X * np.cos(t) + D * np.sin(t))
            e = np.abs(r - np.median(r)).sum()          # median: one wrong landmark must not bend the angle
            if best is None or e < best[0]:
                best = (e, t, r - np.median(r))
        angle = abs(float(np.degrees(best[1])))
        out += [(r[0], 'three-quarter x, read minus predicted', 100 * float(e) / u) for r, e in zip(Q, best[2])]
    return angle, out


def overlay(cfg, ref, new, path):
    """Outline of every sheet item, in red, on the render."""
    O = new.copy()
    for it in cfg['items']:
        for view in it.get('views') or it['box']:
            m = blob(ref, cfg, it, view)
            if m is not None:
                O[m & ~N.binary_erosion(m)] = (255, 40, 40)
    Image.fromarray(O.astype('uint8')).save(path)


def main(argv):
    if len(argv) < 2 or argv[0] not in ('agree', 'read', 'compare') or (argv[0] == 'compare' and len(argv) < 3):
        print(__doc__)
        return 2
    path = Path(argv[1])
    cfg = json.loads(path.read_text(encoding='utf-8'))
    if argv[0] == 'agree':
        angle, rows = agree(cfg)
        print('three-quarter angle', f'{angle:.1f} deg' if angle is not None else 'NOT CHECKED: needs 4 landmarks seen in front, side and quarter')
        for n, what, e in sorted(rows, key=lambda r: -abs(r[2])):
            print(f'  {e:+5.1f} %  {n} : {what}')
        return 0
    ref = load(path.parent / cfg['sheet'])
    if argv[0] == 'read':
        for k, v in measure(ref, cfg).items():
            print(*k, 'NOT FOUND' if v is None else round(v, 1), sep=' | ')
        return 0
    new = load(argv[2])
    if new.shape != ref.shape:
        print(f'render {new.shape[1]}x{new.shape[0]} but sheet {ref.shape[1]}x{ref.shape[0]}: same layout required')
        return 2
    rows, missing = compare(cfg, ref, new)
    for view in cfg['views']:
        e = [abs(r[0]) for r in rows if r[1] == view]
        print(f'{view:10s} {len(e):3d} values' + (f' | mean {np.mean(e):.1f} % | worst {max(e):.1f} %' if e else ' | NOTHING MEASURED'))
    print('LARGEST GAPS')
    for r in sorted(rows, key=lambda r: -abs(r[0]))[:15]:
        print(f'  {r[0]:+5.1f} %  {r[1]} : {r[2]} {r[3]}')
    print(f'NOT MEASURED ({len(missing)}): say it in the report')
    for m in missing:
        print('  ', m[0], ':', m[1], m[2], '-', m[3])
    if len(argv) > 3:
        overlay(cfg, ref, new, argv[3])
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
