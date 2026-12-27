"""Sound for frames 19 to 28 (the chase), made with code, 48 kHz stereo. Every cue is a film picture number: at(n) = its second."""
import numpy as np, sys
from scipy.signal import butter, sosfilt, fftconvolve, sosfiltfilt
from scipy.io import wavfile
SR = 48000; L = 200 / 24; N = int((L + .6) * SR); T = np.arange(N) / SR; R = np.random.default_rng(11)
at = lambda n: (n - 357) / 24
buses = {k: np.zeros((N, 2)) for k in ('engine', 'mech', 'fx', 'hit', 'air', 'room')}
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, min(hi, 23000)], 'band', fs=SR, output='sos'), x)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def env(pts, n=None): n = N if n is None else n; t = np.arange(n) / SR; return np.interp(t, [p[0] for p in pts], [p[1] for p in pts])
def put(bus, x, t, g=1., pan=0.):
    """x mono or stereo starting at second t; pan a number or an array, -1 left to 1 right"""
    i = int(round(t * SR)); x = np.asarray(x); a = max(0, -i); i = max(i, 0); n = min(len(x) - a, N - i)
    if n <= 0: return
    x = x[a:a + n]
    if x.ndim == 1: p = (np.broadcast_to(pan, (a + n,))[a:] if np.ndim(pan) == 0 else np.asarray(pan)[a:a + n]); th = (p + 1) * np.pi / 4; x = np.stack([x * np.cos(th), x * np.sin(th)], 1) * 1.2
    buses[bus][i:i + n] += x * g
def noise(n): return R.normal(0, 1, n)
def wide(n, f=lambda x: x): return np.stack([f(noise(n)), f(noise(n))], 1)
def norm(x): return x / (np.abs(x).max() + 1e-9)
def ir(sec, bright, pre=.0, seed=1):
    r = np.random.default_rng(seed); n = int(sec * SR); t = np.arange(n) / SR; x = r.normal(0, 1, (n, 2)) * np.exp(-t * 6.9 / sec)[:, None]
    d = np.stack([lp(x[:, c], bright) * np.exp(-t * 2.5 / sec) + lp(x[:, c], bright * .3) for c in (0, 1)], 1); d = np.concatenate([np.zeros((int(pre * SR), 2)), d]); return d / np.sqrt((d ** 2).sum(0)).max()
def verb(x, h, wet): w = np.stack([fftconvolve(x[:, c], h[:, c])[:len(x)] for c in (0, 1)], 1); return x + w * wet
def sweep(f): return 2 * np.pi * np.cumsum(f) / SR
# ------------------------------------------------------------------ a flat-plane V8, one bang at a time
def v8(rpm, load, seed=0, growl=1.):
    """rpm, load: a value for every sample. Every cylinder fires on its own beat with its own weight, through a pipe, into the air."""
    n = len(rpm); r = np.random.default_rng(seed); cyc = np.cumsum(rpm / 60 / 2) / SR * 8; k = np.floor(cyc).astype(int); hits = np.flatnonzero(np.diff(k, prepend=k[0])); w = np.array([1., .86, .95, .80, 1.05, .84, .92, .88]); src = np.zeros(n + 4000)
    for h in hits:
        j = h + int(r.normal(0, .00016 * SR)); j = min(max(j, 0), n - 1); ld = load[h]; m = int(SR * .012); t = np.arange(m) / SR
        p = np.exp(-t / .0011) * 1.0 - np.exp(-t / .0034) * .42; p = p + r.normal(0, 1, m) * np.exp(-t / .0022) * (.10 + .30 * ld); src[j:j + m] += p * w[k[h] % 8] * (.45 + .75 * ld) * r.uniform(.88, 1.12)
    src = src[:n]; t = np.arange(int(.20 * SR)) / SR; h = np.zeros(len(t)); h[0] = .8
    for f, d, g in ((72, .040, .9), (118, .034, .75), (196, .026, .8), (315, .020, .62), (520, .014, .50), (870, .010, .36), (1450, .007, .26), (2400, .0045, .18), (3900, .003, .10)): h += np.sin(2 * np.pi * f * t + f) * np.exp(-t / d) * g * .06
    h[int(.0061 * SR)] -= .30; h[int(.0127 * SR)] += .16; y = fftconvolve(src, h)[:n]; y = y / (np.percentile(np.abs(y), 99.5) + 1e-9); y = np.tanh(y * (1.1 + 1.7 * growl * load)) ; sub = np.sin(np.pi * 2 * cyc) * .22 + np.sin(np.pi * cyc) * .16
    hiss = bp(r.normal(0, 1, n), 900, 5200) * (.5 + .5 * np.sin(2 * np.pi * cyc)) * load * .10
    return hp(y * .8 + sub * (.5 + .5 * load) + hiss, 32)
def turbo(f, lev): n = len(f); ph = sweep(f); j = np.cumsum(lp(noise(n), 14)) / SR * 60; return (np.sin(ph + j) * .55 + np.sin(ph * 2.01 + 1) * .16 + np.sin(ph * .25) * .22 + np.sin(ph * .5) * .20 + np.sin(ph * 1.337) * .06 + bp(noise(n), 2500, 11000) * .10) * lev
# ------------------------------------------------------------------ hits, metal, glass
def boom(f0, f1, d, n=1.6): m = int(n * SR); t = np.arange(m) / SR; f = f1 + (f0 - f1) * np.exp(-t / .045); return np.sin(sweep(f)) * np.exp(-t / d) * np.minimum(1, t / .0015)
def metal(base, d, seed, bright=1., n=1.4):
    r = np.random.default_rng(seed); m = int(n * SR); t = np.arange(m) / SR; x = np.zeros(m)
    for i, q in enumerate((1, 1.483, 1.932, 2.546, 2.63, 3.41, 4.27, 5.19, 6.83, 8.21, 10.4)): f = base * q * r.uniform(.985, 1.015); x += np.sin(2 * np.pi * f * t + r.uniform(0, 6)) * np.exp(-t / (d / (1 + i * .42))) * (bright ** i) / (1 + i * .35) if f < 16000 else 0
    return x * np.minimum(1, t / .0006)
def crack(d, lo, hi, n=.5): m = int(n * SR); t = np.arange(m) / SR; return bp(noise(m), lo, hi) * np.exp(-t / d)
def whoosh(sec, peak, lo, hi, g=1.):
    m = int(sec * SR); t = np.arange(m) / m; e = np.where(t < peak, (t / peak) ** 2.4, np.exp(-(t - peak) / (1 - peak) * 4.2)); a = wide(m, lambda x: bp(x, lo, hi * .45)); b = wide(m, lambda x: bp(x, hi * .4, hi)); return (a * e[:, None] + b * (e ** 2.2)[:, None] * .8) * g
def shard(r): m = int(r.uniform(.04, .22) * SR); t = np.arange(m) / SR; f = r.uniform(1800, 9500); return (np.sin(2 * np.pi * f * t) + .6 * np.sin(2 * np.pi * f * r.uniform(1.3, 1.9) * t) + .3 * r.normal(0, 1, m)) * np.exp(-t / r.uniform(.006, .045))
def rock(r): m = int(r.uniform(.10, .35) * SR); t = np.arange(m) / SR; return (lp(r.normal(0, 1, m), r.uniform(500, 2200)) * 3 * np.exp(-t / r.uniform(.012, .05)) + np.sin(2 * np.pi * r.uniform(70, 230) * t) * np.exp(-t / r.uniform(.02, .06)) * .8)
def slab(r):
    """a lump of concrete landing: a dull knock with dry grit, no ring"""
    m = int(r.uniform(.18, .55) * SR); t = np.arange(m) / SR; f = r.uniform(48, 150); return np.sin(sweep(f * (1 + .7 * np.exp(-t / .012)))) * np.exp(-t / r.uniform(.03, .08)) * 1.1 + lp(r.normal(0, 1, m), r.uniform(700, 1900)) * 3.2 * np.exp(-t / r.uniform(.010, .035)) + bp(r.normal(0, 1, m), 900, 3800) * .5 * np.exp(-t / r.uniform(.04, .14))
def panel(r):
    """a wall board snapping and tearing off: a crack, then a rough low flap"""
    m = int(r.uniform(.14, .40) * SR); t = np.arange(m) / SR; f = r.uniform(140, 420); tear = np.maximum(0, lp(r.normal(0, 1, m), r.uniform(60, 160)) * 9) ; return bp(r.normal(0, 1, m), 350, 3400) * (np.exp(-t / .007) * 2.2 + tear * np.exp(-t / r.uniform(.05, .12)) * .9) + (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 1.71 * t)) * np.exp(-t / .022) * .7
def grit(r): m = int(r.uniform(.02, .07) * SR); t = np.arange(m) / SR; return bp(r.normal(0, 1, m), r.uniform(500, 1200), r.uniform(2200, 4600)) * np.exp(-t / r.uniform(.003, .012)) * 1.6
def tick(f, d=.004): m = int(.05 * SR); t = np.arange(m) / SR; return (np.sin(2 * np.pi * f * t) + .5 * noise(m)) * np.exp(-t / d)
# ================================================================== the chase. One continuous run per car, heard from where each shot's camera is
CUT = (357, 373, 387, 417, 441, 461, 473, 501, 557); ls = lambda pts, n: np.interp(np.arange(n) / SR, [at(p[0]) for p in pts], [p[1] for p in pts])
rpm = {'you': [(357, 7000), (372, 8300), (373, 6500), (386, 7700), (387, 7900), (396, 8200), (399, 6100), (402, 7000), (403, 5000), (410, 5300), (416, 7000), (417, 6300), (440, 7300), (441, 7600), (460, 8400), (461, 8300), (462.4, 8500), (463, 6700), (468.5, 7600), (469, 6500), (472, 7100), (473, 6000), (485, 6600), (500, 7500), (501, 7800), (520, 8500), (556, 8700)],
       'grn': [(357, 6300), (386, 7100), (387, 5600), (416, 5900), (417, 5900), (440, 6900), (441, 7200), (460, 7900), (461, 7000), (500, 6900), (501, 7300), (556, 8000)],
       'org': [(357, 6900), (386, 7000), (387, 6300), (392, 5100), (404, 6500), (416, 7100), (417, 6700), (440, 7100), (441, 7600), (500, 7200), (501, 7700), (556, 8300)]}
load = {'you': [(357, 1), (396, 1), (397, .15), (403, .3), (408, .9), (416, 1), (462, 1), (462.6, .1), (464.5, .1), (465, 1), (468.6, 1), (469, .1), (471.5, .1), (472, 1), (556, 1)], 'grn': [(357, 1), (556, 1)], 'org': [(357, 1), (387, .3), (394, .6), (400, 1), (556, 1)]}
# how far each car is from the lens, metres, and on which side: (picture, metres, pan)
far = {'you': [(357, 1.7, -.5), (372, 1.3, -.5), (373, 2.0, .3), (386, 2.0, .3), (387, 34, .5), (396, 20, .5), (401, 11, .8), (404.5, 7, .4), (408, 7.5, -.1), (412, 13, -.2), (416, 25, .0), (417, 34, .1), (440, 34, .1), (441, 26, .1), (446, 11, .1), (449, 4.4, .2), (450.8, 3.4, -.3), (453, 6, -.8), (457, 15, -.4), (460, 22, -.3), (461, 2.3, .15), (472, 2.3, .15), (473, 7, .1), (500, 7, .2), (501, 22, -.3), (506, 11, -.2), (508.5, 6.3, .1), (510.3, 4.6, .5), (513, 9, .5), (520, 25, .2), (535, 60, .0), (556, 110, .0)],
       'grn': [(357, 7, .5), (372, 9, .5), (373, 10, .4), (386, 7.5, .4), (387, 44, 0), (416, 30, .1), (417, 33, -.1), (440, 33, -.1), (441, 11, .0), (444, 4.6, .0), (446.3, .9, .0), (448, 4, .2), (451, 10, .5), (460, 28, .1), (461, 17, .2), (472, 17, .2), (473, 18, -.3), (500, 16, -.2), (501, 14, .0), (506, 5.6, .3), (508, 4.4, .6), (511, 9, .6), (520, 27, .2), (556, 120, 0)],
       'org': [(357, 22, -.2), (386, 32, -.2), (387, 9, -.1), (391.5, 6, -.3), (395, 8.5, -.2), (400, 20, -.1), (416, 50, -.6), (417, 35, 0), (440, 35, 0), (441, 22, 0), (446, 24, .1), (460, 46, .1), (461, 28, .1), (472, 28, .1), (473, 32, -.2), (500, 24, -.1), (501, 9, .2), (504.5, 4.4, .5), (507, 7, .7), (520, 32, .3), (556, 130, 0)]}
def carsound(k, seed, growl, gain, dull):
    d, p = ls([(a, b) for a, b, _ in far[k]], N), ls([(a, c) for a, _, c in far[k]], N); shift = np.ones(N); g = np.zeros(N)
    for a, b in zip(CUT[:-1], CUT[1:]):                              # every cut is a new listening place: no slide between them
        i, j = int(at(a) * SR), min(int(at(b) * SR), N) if b < 557 else N; q = sosfiltfilt(butter(2, 9, 'low', fs=SR, output='sos'), d[i:j]) if j - i > 4000 else d[i:j]; v = np.gradient(q) * SR; shift[i:j] = 343 / (343 + np.clip(v, -52, 52) * 1.25); m = j - i; g[i:j] = (3.2 / np.maximum(d[i:j], 1.4)) ** .82 * np.minimum(1, np.minimum(np.arange(m), np.arange(m)[::-1]) / 240 + .0)
    g[int(at(501) * SR) + 300:] = ((3.2 / np.maximum(d, 1.4)) ** .82)[int(at(501) * SR) + 300:]
    x = v8(ls(rpm[k], N) * lp(shift, 60, 1), ls(load[k], N), seed, growl); near = np.clip(1 - (d - 4) / 30, 0, 1); y = x * near + lp(x, dull) * (1 - near); th = (p + 1) * np.pi / 4; return np.stack([y * np.cos(th), y * np.sin(th)], 1) * 1.2 * (g * gain)[:, None]
buses['engine'] += carsound('you', 6, 1.35, .72, 1900) + carsound('grn', 30, 1.5, .56, 1500) + carsound('org', 31, 1.2, .60, 1600)
def span(a, b, f=200): m = int((at(b) - at(a)) * SR); return m, np.minimum(1, np.minimum(np.arange(m), np.arange(m)[::-1]) / f)
# the crowd: near on the straights, thin on the far side; always there
cr = np.zeros((N, 2)); r = np.random.default_rng(9)
for c in (0, 1):
    for f, q in ((430, 180), (720, 260), (1150, 420), (2300, 900)): cr[:, c] += bp(r.normal(0, 1, N), f - q, f + q) * (1 + .5 * lp(r.normal(0, 1, N), 7) * 14)
buses['air'] += cr * lp(ls([(357, .24), (372, .24), (373, .34), (386, .34), (387, .20), (416, .28), (417, .07), (440, .07), (441, .20), (460, .22), (461, .22), (472, .22), (473, .12), (500, .14), (501, .38), (512, .42), (524, .28), (540, .06), (556, 0)], N), 40, 1)[:, None]
# wind on the lens when it rides with the car; the drone's air
for a, b, g, lo, hi in ((357, 373, .62, 120, 2600), (373, 387, .80, 180, 4200), (461, 473, .55, 90, 1800), (473, 501, .50, 140, 2400), (417, 441, .30, 200, 1500)): m, e = span(a, b); put('air', wide(m, lambda x: bp(x, lo, hi) * (1 + .35 * lp(noise(len(x)), 11) * 16)) * e[:, None], at(a), g)
# the front wheel beside the lens: tyre roar, the hub's whirr rising
m, e = span(357, 373); t = np.arange(m) / SR; put('mech', (bp(noise(m), 160, 900) * .9 + np.sin(sweep(np.interp(t, [0, t[-1]], [410, 520]))) * .05) * e, at(357), .55, -.6)
# side mirror: gusts slap past the posts of the fence
for i, n in enumerate(np.arange(373.6, 386.5, 1.9)): put('air', whoosh(.085, .45, 400, 6000), at(n), .42)
# the hairpin: both cars slide. Rubber: a few unsteady tones, never a clean note
def squeal(a, b, f0, f1, g, p0, p1, seed):
    m, _ = span(a, b); t = np.arange(m) / SR; r = np.random.default_rng(seed); w = 1 + .05 * lp(r.normal(0, 1, m), 18) * 9 + .012 * np.sin(2 * np.pi * 31 * t); f = np.interp(t, [0, t[-1]], [f0, f1]) * w; u = np.linspace(0, 1, m); e = np.interp(u, [0, .12, .7, 1], [0, 1, .8, 0]) * (1 + .5 * lp(r.normal(0, 1, m), 25) * 9)
    put('fx', (sum(np.sin(sweep(f * q) + i) * h for i, (q, h) in enumerate(((1, .5), (1.49, .7), (2.02, .45), (2.97, .28)))) * .45 + bp(r.normal(0, 1, m), 700, 3800) * .5) * e, at(a), g, np.linspace(p0, p1, m)); put('fx', lp(r.normal(0, 1, m), 420) * 3 * e, at(a), g * .8, np.linspace(p0, p1, m))
squeal(387, 401, 700, 560, .34, .0, -.3, 1); squeal(400, 416.6, 760, 560, .46, .7, -.1, 2); squeal(417, 433, 640, 600, .035, .1, .1, 3)
put('air', whoosh(.42, .45, 160, 5200), at(391.5) - .19, .55); put('air', whoosh(.44, .45, 160, 6000), at(405.5) - .20, .85)
for n in (397.4, 398.6, 400.1): put('engine', lp(crack(.010, 90, 2600, .1), 2200), at(n), .9, .6)
# over the lens: the air is pushed down, a black half second of belly, then ours
put('hit', boom(84, 27, .30), at(444.8), 1.35); put('air', whoosh(.40, .52, 60, 7000), at(446.2) - .21, 1.7); m, e = span(445.2, 448.2, 700); put('mech', (lp(noise(m), 260) * 6 + bp(noise(m), 300, 1800) * .7) * e, at(445.2), .60); put('air', whoosh(.46, .45, 110, 7000), at(450.6) - .21, 1.25); put('hit', boom(66, 30, .16), at(450.2), .6)
# the exhaust fires: flat bangs, not a note
for a, k in ((462.5, 4), (468.7, 5)):
    r = np.random.default_rng(int(a)); q = at(a)
    for i in range(k): put('hit', lp(crack(.013, 60, 3400, .16), 3000), q, 2.3 * r.uniform(.65, 1), .12); put('hit', boom(130, 52, .045, .3), q, .55); put('fx', bp(noise(1500), 1500, 9000) * np.exp(-np.arange(1500) / SR / .006), q, .35, .12); q += r.uniform(.026, .046)
# three past the gantry, one after another
for n, g in ((504.6, 1.05), (508, 1.0), (510.2, 1.5)): put('air', whoosh(.44, .44, 120, 7000), at(n) - .19, g); put('hit', boom(70, 32, .12), at(n), .35 * g)
# their smoke rolls over the lens; everything drowns in white
m = N - int(at(511) * SR); t = np.arange(m) / SR; sm_ = np.interp(t, [0, .5, 1.25, 1.45, 1.9, 2.3], [0, .35, 1., .85, .25, 0]); w = wide(m, lambda x: lp(x, 520) * 4 + bp(x, 500, 3400) * .5 * np.interp(t, [0, .8, 1.4, 1.9], [0, .4, 1, .2])); put('air', w * sm_[:, None], at(511), .42)
# ================================================================== mix
track = ir(1.45, 3000, .035, 3); out = np.zeros((N, 2)); send = dict(engine=.26, mech=.10, fx=.24, hit=.24, air=.14, room=0); wet = ls([(357, .8), (386, .7), (387, 1.1), (416, 1.1), (417, 1.3), (440, 1.3), (441, .9), (460, 1.), (461, .7), (501, .9), (556, 1.6)], N)[:, None]
for k, x in buses.items(): dry = np.stack([hp(x[:, c], 30) for c in (0, 1)], 1); y = dry + (verb(dry, track, 1.) - dry) * send[k] * wet; out += y; print(k, 'peak', round(float(np.abs(y).max()), 2)); wavfile.write(f'stem_{k}.wav', SR, (np.clip(y / 3, -1, 1) * 32767).astype('int16'))
f = ls([(357, 20000), (522, 20000), (540, 900), (556, 180)], N); white = np.interp(np.arange(N) / SR, [at(520), at(541)], [0, 1])[:, None]; out = out * (1 - white) + np.stack([lp(out[:, c], 420) for c in (0, 1)], 1) * white * 1.1      # the race goes dull inside the smoke
e = lp(np.abs(out).max(1), 7, 1); out /= (1 + np.maximum(0, e - .55) * .55)[:, None]; out = np.tanh(out * .62) / .62; n = int(L * SR); out[n - 14400:n] *= np.linspace(1, 0, 14400)[:, None] ** 1.4; out = out[:n]; wavfile.write('mix.wav', SR, (out / np.abs(out).max() * .92 * 32767).astype('int16'))
