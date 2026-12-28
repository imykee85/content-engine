"""Sound for frames 29 to 37 and the desk, made with code, 48 kHz stereo. Every cue is a film picture number: at(n) = its second."""
import numpy as np, sys
from scipy.signal import butter, sosfilt, fftconvolve, sosfiltfilt
from scipy.io import wavfile
SR = 48000; F0, F1 = 557, 1150; L = (F1 - F0) / 24; N = int((L + .6) * SR); T = np.arange(N) / SR; R = np.random.default_rng(11)
at = lambda n: (n - F0) / 24
buses = {k: np.zeros((N, 2)) for k in ('engine', 'mech', 'fx', 'hit', 'air', 'room')}   # room = the desk: heard as it is, never through the laptop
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
# ================================================================== film pictures: 29 557, 30 607, 31 639, 32 675, 33 707, out of the laptop 741, the run 797, 34 987, 35 1016, 36 1048, 37 1078, end 1132
CUT = (557, 607, 639, 675, 707, 850, 1016, 1048, 1078, 1150); ls = lambda pts, n=N: np.interp(np.arange(n) / SR, [at(p[0]) for p in pts], [p[1] for p in pts])
rpm = {'you': [(557, 6800), (606, 7600), (607, 5200), (626, 5400), (638, 6900), (639, 6900), (661, 8300), (662.5, 6300), (674, 7100), (675, 5200), (692, 5600), (706, 7300), (707, 7000), (730, 8400), (731.6, 6500), (800, 8200), (802, 6600), (850, 6800), (900, 7600), (944, 8350), (946, 6700), (1015, 8300), (1016, 7300), (1045, 8500), (1048, 7700), (1077, 8650), (1078, 8300), (1097, 8700), (1102, 8500), (1108, 7300), (1114, 8100), (1121, 7200), (1128, 7700), (1137, 5600), (1149, 2700)],
       'grn': [(557, 6700), (606, 7300), (607, 5400), (638, 6400), (639, 7000), (674, 7700), (675, 4700), (706, 5300), (707, 6500), (1015, 6500), (1078, 7600), (1097, 7800), (1110, 7000), (1120, 7600), (1134, 5000), (1149, 2500)],
       'org': [(557, 7200), (639, 7100), (707, 7000), (850, 7000), (930, 7500), (1015, 8000), (1016, 7500), (1047, 8100), (1048, 7800), (1077, 8100), (1078, 7900), (1097, 8200), (1106, 7100), (1116, 7900), (1132, 5200), (1149, 2600)]}
load = {'you': [(557, 1), (606, 1), (607, .35), (622, .5), (628, 1), (661, 1), (661.5, .1), (663, .1), (663.5, 1), (674, 1), (675, .2), (690, .6), (697, 1), (730, 1), (730.4, .1), (732, .1), (732.4, 1), (1099, 1), (1102, .2), (1106, .9), (1122, .8), (1134, .5), (1142, .1), (1149, .1)], 'grn': [(557, 1), (607, .4), (625, 1), (674, 1), (675, .1), (700, .4), (706, .8), (1104, 1), (1110, .5), (1126, .8), (1140, .1), (1149, .1)], 'org': [(557, 1), (1101, 1), (1106, .3), (1112, .9), (1128, .7), (1140, .1), (1149, .1)]}
far = {'you': [(557, 210, -.05), (606, 170, .0), (607, 33, -.2), (620, 14, -.3), (627, 6, -.4), (631, 3.3, -.1), (634, 6, .6), (638, 14, .7), (639, 1.6, 0), (674, 1.6, 0), (675, 34, -.4), (690, 17, -.4), (700, 6, -.3), (704, 3.4, .2), (706, 5, .6), (707, 7.4, 0), (740, 3.0, 0), (849, 3.0, 0), (850, 2.1, -.2), (1015, 2.1, -.2), (1016, 17, -.3), (1031, 10.5, .0), (1047, 15, .3), (1048, 1.6, -.5), (1077, 1.6, -.5), (1078, 66, -.2), (1098, 38, -.15), (1108, 25, -.05), (1115, 18, .0), (1124, 12, .1), (1133, 8.5, .1), (1149, 6, .05)],
       'grn': [(557, 195, -.05), (606, 160, .0), (607, 26, -.1), (618, 8, .1), (623, 2.6, .5), (626, 6, .8), (638, 34, .5), (639, 17, .3), (674, 13.5, .3), (675, 25, .0), (686, 8, .0), (690.8, 1.5, .0), (695, 8, -.3), (706, 26, -.3), (707, 9, -.7), (740, 11, -.8), (850, 40, .5), (1047, 40, -.6), (1048, 19, 0), (1077, 19, 0), (1078, 80, -.25), (1098, 52, -.25), (1115, 34, -.3), (1133, 25, -.5), (1149, 22, -.6)],
       'org': [(557, 190, -.05), (607, 70, .3), (639, 46, .1), (675, 80, 0), (707, 34, .7), (849, 34, .7), (850, 10.5, .4), (986, 10, .4), (1015, 8.4, .4), (1016, 18, .1), (1031, 12.5, .3), (1047, 16, -.1), (1048, 1.9, .5), (1077, 2.9, .5), (1078, 69, -.1), (1098, 43, -.05), (1115, 26, -.1), (1133, 18, -.4), (1149, 16, -.5)]}
def carsound(k, seed, growl, gain, dull):
    d, p = ls([(a, b) for a, b, _ in far[k]]), ls([(a, c) for a, _, c in far[k]]); shift = np.ones(N); g = np.zeros(N)
    for a, b in zip(CUT[:-1], CUT[1:]):
        i, j = int(at(a) * SR), min(int(at(b) * SR), N) if b < F1 else N; q = sosfiltfilt(butter(2, 7, 'low', fs=SR, output='sos'), d[i:j]); v = np.gradient(q) * SR; shift[i:j] = 343 / (343 + np.clip(v, -48, 48) * 1.2); m = j - i; g[i:j] = (3.2 / np.maximum(d[i:j], 1.4)) ** .82 * np.minimum(1, np.minimum(np.arange(m) + (9999 if a in (707, 850) else 0), np.arange(m)[::-1] + (9999 if b in (850,) else 0)) / 240)
    x = v8(ls(rpm[k]) * lp(shift, 60, 1), ls(load[k]), seed, growl); near = np.clip(1 - (d - 4) / 30, 0, 1); y = x * near + lp(x, dull) * (1 - near); y = np.where(d > 100, lp(x, 900), y); th = (p + 1) * np.pi / 4; return np.stack([y * np.cos(th), y * np.sin(th)], 1) * 1.2 * (g * gain)[:, None]
buses['engine'] += carsound('you', 6, 1.35, .72, 1900) + carsound('grn', 30, 1.5, .56, 1500) + carsound('org', 31, 1.2, .60, 1600)
def span(a, b, f=200): m = int((at(b) - at(a)) * SR); return m, np.minimum(1, np.minimum(np.arange(m), np.arange(m)[::-1]) / f)
# inside the cockpit the engine sits behind the seat: darker, closer, with the gearbox whine
m, e = span(639, 675); i = int(at(639) * SR); x = buses['engine'][i:i + m].copy(); buses['engine'][i:i + m] = x * (1 - e[:, None]) + (np.stack([lp(x[:, c], 1500) for c in (0, 1)], 1) * 1.5 + x * .28) * e[:, None]; r_ = ls(rpm['you'])[i:i + m]; buses["engine"][i:i + m] *= (1 - .46 * e)[:, None]; put('mech', (np.sin(sweep(r_ / 60 * 9.4)) * .05 + np.sin(sweep(r_ / 60 * 18.9)) * .018 + lp(noise(m), 140) * 2.2) * e, at(639), .8)
# the crowd
cr = np.zeros((N, 2)); r = np.random.default_rng(9)
for c in (0, 1):
    for f, q in ((430, 180), (720, 260), (1150, 420), (2300, 900)): cr[:, c] += bp(r.normal(0, 1, N), f - q, f + q) * (1 + .5 * lp(r.normal(0, 1, N), 7) * 14)
buses['air'] += cr * lp(ls([(557, .02), (575, .30), (606, .36), (607, .24), (638, .28), (639, .05), (674, .05), (675, .16), (706, .20), (707, .32), (849, .30), (850, .24), (1015, .30), (1016, .26), (1047, .30), (1048, .24), (1077, .30), (1078, .38), (1096, .50), (1102, .92), (1122, .90), (1138, 1.05), (1149, 1.0)]), 40, 1)[:, None]
# 29: the smoke lets go: dull and white, then the open air above the stadium
w = wide(int(2.2 * SR), lambda x: lp(x, 420) * 4 + bp(x, 400, 2400) * .4); t = np.arange(len(w)) / SR; put('air', w * np.interp(t, [0, .25, .8, 2.1], [.3, .8, .35, 0])[:, None], at(557), .45); m, e = span(557, 607, 6000); put('air', wide(m, lambda x: bp(x, 150, 900) * (1 + .3 * lp(noise(len(x)), 3) * 25)) * e[:, None], at(557), .34)
# wind when the lens rides along
for a, b, g, lo, hi in ((639, 675, .20, 90, 700), (707, 741, .50, 130, 2800), (741, 850, .45, 130, 2800), (850, 1016, .55, 120, 2600), (1016, 1048, .34, 200, 2000), (1048, 1078, .72, 120, 3600)): m, e = span(a, b); put('air', wide(m, lambda x: bp(x, lo, hi) * (1 + .35 * lp(noise(len(x)), 11) * 16)) * e[:, None], at(a), g)
def squeal(a, b, f0, f1, g, p0, p1, seed):
    m, _ = span(a, b); t = np.arange(m) / SR; r = np.random.default_rng(seed); w = 1 + .05 * lp(r.normal(0, 1, m), 18) * 9 + .012 * np.sin(2 * np.pi * 31 * t); f = np.interp(t, [0, t[-1]], [f0, f1]) * w; u = np.linspace(0, 1, m); e = np.interp(u, [0, .12, .7, 1], [0, 1, .8, 0]) * (1 + .5 * lp(r.normal(0, 1, m), 25) * 9)
    put('fx', (sum(np.sin(sweep(f * q) + i) * h for i, (q, h) in enumerate(((1, .5), (1.49, .7), (2.02, .45), (2.97, .28)))) * .45 + bp(r.normal(0, 1, m), 700, 3800) * .5) * e, at(a), g, np.linspace(p0, p1, m)); put('fx', lp(r.normal(0, 1, m), 420) * 3 * e, at(a), g * .8, np.linspace(p0, p1, m))
squeal(610, 628, 640, 560, .16, .0, .4, 4); squeal(675, 698, 720, 520, .50, .1, -.3, 5)
squeal(1101, 1147, 830, 430, 1.05, -.15, .1, 21); squeal(1106, 1146, 690, 390, .42, -.1, -.5, 22); squeal(1110, 1146, 760, 440, .28, -.3, -.6, 23)          # 37: all three let go, yours the loudest
for n, g in ((623, 1.1), (631, 1.15), (690.8, 1.5), (704, 1.0)): put('air', whoosh(.42, .45, 130, 6500), at(n) - .19, g); put('hit', boom(70, 32, .12), at(n), .3 * g)
def bang(n, k, g, pan=.1):
    r = np.random.default_rng(int(n)); q = at(n)
    for i in range(k): put('hit', lp(crack(.013, 60, 3400, .16), 3000), q, 2.3 * g * r.uniform(.65, 1), pan); put('hit', boom(130, 52, .045, .3), q, .55 * g); put('fx', bp(noise(1500), 1500, 9000) * np.exp(-np.arange(1500) / SR / .006), q, .35 * g, .12); q += r.uniform(.026, .046)
bang(661.6, 3, .5); bang(730.6, 4, .75, -.4); bang(944.4, 3, .5)
# 35: the floor strikes sparks: a scrape in bursts, with hot crackle
m, e = span(1016, 1048, 900); r = np.random.default_rng(3); am = np.clip(.25 + lp(r.normal(0, 1, m), 6) * 34, 0, 1.4); put('fx', (bp(r.normal(0, 1, m), 1400, 5200) * .8 + bp(r.normal(0, 1, m), 300, 900) * .7) * am * e, at(1016), .34, np.linspace(-.3, .1, m))
for i in range(230): put('fx', bp(noise(300), 2500, 11000) * np.exp(-np.arange(300) / SR / .0016), at(r.uniform(1016, 1047.5)), r.uniform(.05, .28), r.uniform(-.7, .3))
put('air', whoosh(.5, .45, 140, 6000), at(1031) - .2, .9)
# 37: over the line and time stretches: a deep drop, the engines sink, the stands come up
put('hit', boom(92, 26, .55, 2.6), at(1098.5), 1.9); put('air', whoosh(1.5, .22, 60, 2600), at(1096), .95); m = int(at(1149) * SR) - int(at(1100) * SR); t = np.arange(m) / SR; put('fx', (np.sin(2 * np.pi * 46 * t) + .5 * np.sin(2 * np.pi * 69 * t)) * np.minimum(1, t / .3) * .20, at(1100), 1.)
# ================================================================== the desk: a quiet room at night, and small things passing close to the lens
g_ = ls([(741, 0), (750, .5), (770, 1), (955, 1), (984, .25), (987, 0)]); buses['room'] += wide(N, lambda x: lp(x, 170) * 2.4 + bp(x, 200, 900) * .10) * g_[:, None] * .17; t = np.arange(N) / SR; buses['room'] += ((np.sin(2 * np.pi * 100 * t) * .4 + np.sin(2 * np.pi * 200 * t) * .2 + np.sin(2 * np.pi * 50 * t)) * g_ * .010)[:, None]
put('hit', boom(74, 25, .42, 2.), at(743), 1.35); put('room', whoosh(1.5, .34, 60, 2400) , at(745), .85)                       # we fall back out of the screen
m, e = span(797, 832, 3000); put('room', wide(m, lambda x: bp(x, 350, 3600)) * e[:, None], at(797), .035)
for i, n in enumerate(np.arange(799, 839, 2.35)): put('room', lp(tick(1700 + 260 * (i % 3), .0022), 5200), at(n), .055, .35 * (-1) ** i)            # the gaps between the keys
put('room', lp(boom(150, 70, .05, .3), 600), at(840.5), .5)                                                                 # off the edge, onto the felt
m, e = span(838, 916, 5000); put('room', wide(m, lambda x: bp(x, 260, 1900) * (1 + .4 * lp(noise(len(x)), 9) * 18)) * e[:, None], at(838), .085)
P_ = [(844, .75, -.8, .42, 110, 2600), (853, .75, .7, .50, 160, 3600), (874, .70, .8, .34, 140, 2400), (899, .55, -.7, .55, 220, 5200), (893, .8, .4, .22, 160, 1800)]
for n, sec, pan, g, lo, hi in P_: q = whoosh(sec, .5, lo, hi).mean(1) * 1.5; put('room', q, at(n) - sec * .5, g, pan)
q = metal(1240, .9, 5, .7, 1.4) * .5; put('room', lp(q, 5200), at(899), .05, -.5)                                               # the post of the stand sings a little
put('room', whoosh(1.7, .62, 50, 1700), at(925), .55); put('hit', boom(40, 78, .34, 1.), at(976), .8); put('room', whoosh(.75, .9, 70, 5200), at(987) - .66, 1.15)      # up over the phone, and in
# ================================================================== mix: during the desk the race only comes out of small speakers
track = ir(1.45, 3000, .035, 3); rm = ir(.38, 4200, .006, 8); send = dict(engine=.26, mech=.10, fx=.24, hit=.24, air=.14); wet = ls([(557, 1.6), (606, 1.4), (607, 1.1), (638, 1.), (639, .25), (674, .25), (675, 1.1), (706, 1.), (707, .7), (1015, .7), (1016, 1.), (1048, .7), (1078, 1.), (1149, 1.5)])[:, None]; race = np.zeros((N, 2)); st = {}
hit_desk = buses['hit'].copy(); a, b = int(at(742) * SR), int(at(986.5) * SR); keep = np.zeros(N); keep[a:b] = 1; keep[int(at(944) * SR):int(at(948) * SR)] = 0; own = hit_desk * keep[:, None]; buses['hit'] = hit_desk * (1 - keep)[:, None]
for k in send: x = buses[k]; dry = np.stack([hp(x[:, c], 30) for c in (0, 1)], 1); y = dry + (verb(dry, track, 1.) - dry) * send[k] * wet; st[k] = y; race += y
k = np.clip(ls([(741, 0), (749, 1), (978, 1), (986, 0)]), 0, 1); v = ls([(741, 1), (749, .60), (770, .30), (796, .20), (797, .26), (815, .20), (845, .085), (880, .045), (900, .05), (925, .10), (950, .26), (968, .40), (980, .62), (987, 1)]); pan = ls([(741, 0), (797, -.5), (850, -.6), (880, 0), (987, 0)])
mono = race.mean(1); sml = np.tanh(hp(lp(mono, 5200, 2), 380, 2) * 1.5) ; sml = sml + bp(sml, 900, 1900) * .6; th = (pan + 1) * np.pi / 4; sml = np.stack([sml * np.cos(th), sml * np.sin(th)], 1) * 1.15; sml = verb(sml, rm, .30)
race = race * (np.cos(k * np.pi / 2) ** 1.5 * np.where(k > 0, v ** .3, 1))[:, None] + sml * (np.sin(k * np.pi / 2) * v)[:, None]; room = verb(np.stack([hp(buses['room'][:, c], 28) for c in (0, 1)], 1), rm, .22); out = race + room * 1.6 + own * .9
for nme, y in (('race', race), ('room', room), ('own', own)): print(nme, 'peak', round(float(np.abs(y).max()), 2))
e = lp(np.abs(out).max(1), 7, 1); out /= (1 + np.maximum(0, e - .55) * .55)[:, None]; out = np.tanh(out * .62) / .62; n = int(L * SR); q = int(.45 * SR); out[n - q:n] *= np.linspace(1, 0, q)[:, None] ** 1.3; out = out[:n]; wavfile.write('mix3.wav', SR, (out / np.abs(out).max() * .92 * 32767).astype('int16'))
s_ = butter(1, [200, 8000], 'band', fs=SR, output='sos'); z = np.stack([sosfilt(s_, out[:, c]) for c in (0, 1)], 1) / np.abs(out).max() * .92
for nme, a, b in (('29 air', 575, 606), ('30 kerb', 607, 638), ('31 cockpit', 639, 674), ('32 wide', 675, 706), ('33 side', 707, 740), ('pull back', 745, 770), ('desk wide', 775, 796), ('keys', 800, 835), ('mat', 850, 895), ('to phone', 905, 940), ('dive', 965, 985), ('34', 988, 1015), ('35', 1016, 1047), ('36', 1048, 1077), ('37 line', 1085, 1100), ('37 slide', 1106, 1130), ('37 rest', 1134, 1146)): q = z[int(at(a) * SR):int(at(b) * SR)]; print(f'{nme:11}{20 * np.log10(np.sqrt((q ** 2).mean()) + 1e-7):7.1f} dB')
