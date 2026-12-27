"""python3 assemble.py : grade raw/ into done/, join it to the first film (picture and sound)"""
import cv2, os, sys, glob, subprocess, numpy as np
from concurrent.futures import ProcessPoolExecutor
from scipy.io import wavfile
import importlib.util as u
FIRST = '../film/done'; SRC = 'raw'; a_ = sys.argv; sys.argv = ['x', 'raw', 'done']; sp = u.spec_from_file_location('f', 'finish_film.py'); m = u.module_from_spec(sp); sp.loader.exec_module(m); sys.argv = a_
def one(f):
    n = int(os.path.basename(f)[:4]); o = f'done/{n:04d}.jpg'
    if os.path.exists(o) and os.path.getmtime(o) > os.path.getmtime(f): return
    p = f
    if n >= 501: p = f'done/_{n}.png'; cv2.imwrite(p, (np.clip((cv2.imread(f).astype('f4') / 255) ** .80, 0, 1) * 255).astype('u1'))
    m.track(p, o, n)
    if n >= 501: os.remove(p)
    if n >= 534:                                                     # inside the smoke the lens no longer darkens: pure warm white
        k = min(1, max(0, (n - 534) / 10)); k = k * k * (3 - 2 * k); a = cv2.imread(o).astype('f4'); g = cv2.GaussianBlur(np.random.default_rng(n).normal(0, 1, a.shape[:2]).astype('f4'), (0, 0), .6)[..., None] * 3; cv2.imwrite(o, np.clip(a * (1 - k) + (np.array([226, 236, 245], 'f4') + g) * k, 0, 255).astype('u1'), [1, 96])
if __name__ == '__main__':
    os.makedirs('done', exist_ok=True); F = sorted(glob.glob(SRC + '/*.png'))
    with ProcessPoolExecutor(4) as p: list(p.map(one, F))
    miss = [n for n in range(357, 557) if not os.path.exists(f'done/{n:04d}.jpg')]; print(len(F), 'graded; missing', miss[:9], len(miss))
    if miss: sys.exit()
    a = wavfile.read('snd/first.wav')[1].astype('f8') / 32767; b = wavfile.read('snd/mix.wav')[1].astype('f8') / 32767 * .78; A = round(356 / 24 * 48000); a = a[:A]; a[-3600:] *= (1 / np.maximum(np.linspace(1, 0, 3600), .25))[:, None]; q = 700; a[-q:] *= np.linspace(1, 0, q)[:, None] ** .5; b[:q // 2] *= np.linspace(.3, 1, q // 2)[:, None]
    wavfile.write('snd/chase.wav', 48000, (b * 32767).astype('int16')); wavfile.write('snd/all.wav', 48000, (np.concatenate([a, b]) * 32767).astype('int16'))
    v = ['-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-shortest']
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '24', '-start_number', '357', '-i', 'done/%04d.jpg', '-i', 'snd/chase.wav', *v, 'chase-19-28.mp4'], check=True)
    os.makedirs('all', exist_ok=True)
    for n in range(1, 557):
        s = os.path.abspath(f'{FIRST}/{n:04d}.jpg' if n < 357 else f'done/{n:04d}.jpg'); t = f'all/{n:04d}.jpg'
        if not os.path.lexists(t): os.symlink(s, t)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '24', '-start_number', '1', '-i', 'all/%04d.jpg', '-i', 'snd/all.wav', *v, 'race-1-28.mp4'], check=True); print('made')
