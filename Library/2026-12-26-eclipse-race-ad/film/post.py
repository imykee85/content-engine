"""Film finish in the manner of Escapement's edit: act 1 grade, halation, bloom, vignette, fringing, grain."""
import sys, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, zoom
def run(src, dst, seed=0, bloom=0.30, warm=1.0):
    import subprocess
    w, h = Image.open(src).size
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb48le', '-'], capture_output=True).stdout
    x = np.frombuffer(raw, '<u2').reshape(h, w, 3).astype(np.float32) / 65535; k = w / 1920
    lin = x ** 2.2; L = lin.mean(2, keepdims=True); hi = lin * np.clip((L - 0.30) / 0.5, 0, 1)
    b1 = np.stack([gaussian_filter(hi[..., c], 10 * k) for c in range(3)], 2); b2 = np.stack([gaussian_filter(hi[..., c], 48 * k) for c in range(3)], 2)
    lin = lin + bloom * (0.55 * b1 * np.array([1.0, 0.62, 0.42]) + 1.1 * b2 * np.array([1.0, 0.7, 0.5]))
    x = np.clip(lin, 0, 1) ** (1 / 2.2)
    x = x * np.array([1.04, 1.0, 0.95]) + np.array([0.0, 0.006, 0.016]) * (1 - x)
    L = x.mean(2, keepdims=True); x = x + (1 - L) ** 2 * np.array([-0.010, 0.010, 0.022]) * np.clip(L * 6, 0.25, 1) + L ** 2 * np.array([0.03, 0.008, -0.03]) * warm
    x = np.clip(x, 0, 1); s = x * x * (3 - 2 * x); x = x + (s - x) * 0.16
    L = x.mean(2, keepdims=True); x = L + (x - L) * 1.08
    yy, xx = np.mgrid[-1:1:h * 1j, -1:1:w * 1j]; r = np.sqrt(xx ** 2 + (yy * 0.8) ** 2); x *= (1 - 0.34 * np.clip((r - 0.45) / 0.9, 0, 1) ** 1.6)[..., None]
    for c, sh in ((0, 1.0012), (2, 0.9988)):
        cols = np.clip((np.arange(w) - w / 2) * sh + w / 2, 0, w - 1).astype(int); x[..., c] = x[..., c][:, cols]
    rng = np.random.default_rng(seed); g = gaussian_filter(rng.normal(size=(h, w)), 0.75 * k) * 1.8 * k ** 0.5
    x += (g * 0.007 * (0.5 + np.sqrt(np.clip(1 - x.mean(2), 0, 1))))[..., None]
    Image.fromarray((np.clip(x, 0, 1) * 255 + 0.5).astype(np.uint8)).save(dst, quality=95, subsampling=0)
if __name__ == '__main__': run(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 0)
