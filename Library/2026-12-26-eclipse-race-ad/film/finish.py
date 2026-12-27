"""The finish on every picture, then the film. Engine: post.py; showroom: the approved showroom grade; track: morning grade."""
import sys, os, glob, subprocess, numpy as np, cv2
from concurrent.futures import ProcessPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
src, dst = sys.argv[1:3]; os.makedirs(dst, exist_ok=True)
def track(f, o, n):
    a = cv2.imread(f).astype(np.float32) / 255; h, w = a.shape[:2]; k = w / 1600; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    b = np.clip(a - .74, 0, None); a = a * 1.04 + sum(cv2.GaussianBlur(b, (0, 0), s * k) * q for s, q in ((5, .5), (18, .45), (60, .5))) * .5
    Y = (a @ np.array([.114, .587, .299], np.float32))[..., None]; s = np.clip(1 - Y / .45, 0, 1) ** 1.4; a = a * (1 - s * .35) + (a * .55 + Y * .45) * np.array([1.12, 1.04, .86], np.float32) * s * .35; hi = np.clip((Y - .5) / .5, 0, 1); a *= 1 + hi * np.array([.01, .01, 0], np.float32); a = np.clip(a, 0, None)
    a = np.where(a > .8, .8 + .2 * (1 - np.exp(-(a - .8) / .2)), a); c = np.clip(a, 0, 1); a = a + (c * c * (3 - 2 * c) - c) * .30; m = a.mean(2, keepdims=True); a = m + (a - m) * 1.08
    a *= (1 - .28 * np.clip(((xx / w - .5) ** 2 * 3.2 + (yy / h - .5) ** 2 * 3.2), 0, 1))[..., None]; a += cv2.GaussianBlur(np.random.default_rng(n).normal(0, 1, (h, w)).astype(np.float32), (0, 0), .6 * k)[..., None] * .012; cv2.imwrite(o, (np.clip(a, 0, 1) * 255).astype(np.uint8), [1, 96])
def one(f):
    n = int(os.path.basename(f)[:4]); o = f'{dst}/{n:04d}.jpg'
    if os.path.exists(o) and os.path.getmtime(o) > os.path.getmtime(f): return
    if n <= 156: subprocess.run([sys.executable, '-c', f'import sys;sys.argv=["x"];sys.path.insert(0,{H!r});import post;post.run({f!r},{o!r},{n})'], check=True)
    elif n <= 316: subprocess.run([sys.executable, H + '/../car/grade.py', f, o, str(n)], check=True)
    else:
        track(f, o, n)
        if n < 328:                                                # hand over from the showroom's finish to the track's
            subprocess.run([sys.executable, H + '/../car/grade.py', f, o + '.g.jpg', str(n)], check=True); a, b = cv2.imread(o + '.g.jpg').astype('f4'), cv2.imread(o).astype('f4'); k = min(1, max(0, (n - 318) / 9)); cv2.imwrite(o, (a * (1 - k) + b * k).astype('u1'), [1, 96]); os.remove(o + '.g.jpg')
if __name__ == '__main__':
    fs = sorted(glob.glob(src + '/*.png'))
    with ProcessPoolExecutor(4) as p: list(p.map(one, fs))
    print(len(fs), 'finished')
