"""post.py in_dir out_dir : soft LED bloom + gentle glow + warm vignette + fine grain (the 'photographed miniature' finish)"""
import sys, os, glob, cv2, numpy as np
from concurrent.futures import ProcessPoolExecutor
src, dst = sys.argv[1], sys.argv[2]; os.makedirs(dst, exist_ok=True)


def job(p):
    x = cv2.imread(p, cv2.IMREAD_UNCHANGED).astype(np.float32) / 65535.0     # BGR display-referred
    lin = x ** 2.2
    H, W = x.shape[:2]
    B, G, R = lin[..., 0], lin[..., 1], lin[..., 2]
    pink = np.clip((np.minimum(R, B) - G * 1.6) / 0.25, 0, 1) * np.clip((R - 0.35) / 0.3, 0, 1)   # LED pixels only
    hot = lin * pink[..., None]
    b1 = cv2.GaussianBlur(hot, (0, 0), W / 260); b2 = cv2.GaussianBlur(hot, (0, 0), W / 70)
    soft = cv2.GaussianBlur(lin, (0, 0), W / 120)                           # overall halation (soft diffusion filter)
    lin = lin * 0.975 + soft * 0.025 + b1 * 0.6 + b2 * 0.25
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.75)) ** 2)
    lin *= (1 - 0.22 * np.clip(r - 0.45, 0, 1) ** 1.5)[..., None]
    y = np.clip(lin, 0, 1) ** (1 / 2.2)
    idx = int(p[-8:-4]); g = np.random.default_rng(idx).normal(size=(H, W, 1)).astype(np.float32)
    y = np.clip(y + cv2.GaussianBlur(g, (0, 0), 0.6)[..., None] * 0.006, 0, 1)
    cv2.imwrite(os.path.join(dst, os.path.basename(p)), (y * 65535 + 0.5).astype(np.uint16))
    return idx


if __name__ == '__main__':
    files = sorted(glob.glob(os.path.join(src, 'f_*.png')))
    with ProcessPoolExecutor(6) as ex: n = len(list(ex.map(job, files, chunksize=4)))
    print('post', n)
