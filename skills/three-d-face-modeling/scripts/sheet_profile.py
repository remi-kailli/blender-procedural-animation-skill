"""Reads a grey sheet with several views and gives, view by view, the edges of the silhouette row by row.
python sheet_profile.py sheet.png [--views 3] [--rows 28] [--threshold 14]
Output: box of each view, then "y: start-end" for every solid run. Choose the scale px (pixels per unit) from the width
of the head, then convert: x = (column - centre) / px, z = (ground - y) / px. Keep only the rows where the edge is that of the
wanted form: an ear, a lock of hair or a muzzle in front of it falsifies the outline; complete it with an even curve."""
import argparse
import numpy as np
from PIL import Image
from scipy import ndimage as nd

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('image')
ap.add_argument('--views', type=int, default=3)
ap.add_argument('--rows', type=int, default=28)
ap.add_argument('--threshold', type=float, default=14)
a = ap.parse_args()
im = np.asarray(Image.open(a.image).convert('RGB')).astype(float)
bg = np.median(im[:12].reshape(-1, 3), axis=0)
m = nd.binary_opening(nd.binary_fill_holes(np.abs(im - bg).max(-1) > a.threshold), iterations=3)
l, n = nd.label(m)
size = nd.sum(m, l, range(1, n + 1))
keep = sorted([int(i) + 1 for i in np.argsort(size)[::-1][:a.views]], key=lambda i: nd.center_of_mass(l == i)[1])
print(f'image {im.shape[1]}x{im.shape[0]}, background {bg.astype(int).tolist()}')
if len(keep) < a.views:
    print(f'WARNING: only {len(keep)} separate views; views that touch, or threshold to change')
for v, i in enumerate(keep):
    q = l == i
    ys, xs = np.nonzero(q)
    print(f'== view {v}: x {xs.min()}-{xs.max()}, y {ys.min()}-{ys.max()}, centre x {(xs.min() + xs.max()) / 2:.1f}')
    for y in np.linspace(ys.min() + 2, ys.max() - 2, a.rows).astype(int):
        r = np.nonzero(q[y])[0]
        runs = np.split(r, np.nonzero(np.diff(r) > 3)[0] + 1)
        print(f'  y {y}:', ' '.join(f'{t[0]}-{t[-1]}' for t in runs if len(t)))
