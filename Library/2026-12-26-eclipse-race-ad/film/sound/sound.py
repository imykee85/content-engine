"""Sound for frames 1 to 18, made with code, 48 kHz stereo. Every cue is a film picture number: at(n) = its second."""
import numpy as np, sys
from scipy.signal import butter, sosfilt, fftconvolve, sosfiltfilt
from scipy.io import wavfile
SR = 48000; L = 356 / 24; N = int((L + .6) * SR); T = np.arange(N) / SR; R = np.random.default_rng(11)
at = lambda n: (n - 1) / 24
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
# ================================================================== 1. the engine wakes (pictures 1 to 48)
put('room', lp(noise(N), 70) * 6 * env([(0, 0), (.8, .5), (1.3, .3), (1.5, 0), (L, 0)]), 0, .10); m = int(1.45 * SR); t = np.arange(m) / SR
rate = np.interp(t, [0, .45, .55, 1.35], [0, 0, 8.5, 11.5]); cr = np.cumsum(rate) / SR; lug = .55 + .45 * np.abs(np.sin(np.pi * cr)) ** .6; fs_ = np.interp(t, [0, .45, .62, 1.35], [60, 60, 255, 330]) * (.90 + .10 * lug); g = np.interp(t, [0, .44, .47, 1.30, 1.42], [0, 0, 1, 1, 0]); saw = sum(np.sin(sweep(fs_ * k)) / k for k in range(1, 9))
put('mech', (bp(saw, 180, 4200) * .5 * lug + bp(noise(m), 700, 3800) * .22 * lug) * g, 0, .34, -.1); put('mech', tick(1900, .01), .45, .5); put('hit', boom(110, 60, .05), .45, .30)
for i in range(1, 9): put('mech', lp(crack(.02, 90, 900, .12), 800), .45 + i * .108, .5, -.1)
catch = at(33.6); m = int((at(49) - catch) * SR) + 2400; t = np.arange(m) / SR; rpm = np.interp(t, [0, .05, .22, .42, .64], [420, 900, 2650, 2250, 2050]); ld = np.interp(t, [0, .03, .20, .40, .64], [.6, 1, .85, .40, .35]); fade = np.minimum(1, t / .006) * np.interp(t, [0, .60, .645], [1, 1, .0]); put('engine', v8(rpm, ld, 1) * fade, catch, .80); put('hit', boom(95, 42, .16), catch, .70); put('hit', crack(.05, 60, 900), catch, .8)
for i, q in enumerate(np.cumsum(np.interp(np.arange(40), [0, 12, 40], [.034, .019, .013]))):
    if catch + q < at(48.6): put('mech', tick(2600 + 300 * (i % 3), .003), catch + q, .10, .25)
# the engine carries on under the close-ups, heard from inside the metal
def inside(a, b, rp, load, g, cut, seed): m = int((at(b) - at(a)) * SR); t = np.linspace(0, 1, m); e = np.minimum(1, np.minimum(np.arange(m), np.arange(m)[::-1]) / 260); put('engine', lp(v8(np.interp(t, [0, 1], rp), np.full(m, load), seed), cut) * e, at(a), g)
inside(49, 63, (2050, 2150), .35, .42, 620, 2); inside(63, 77, (2100, 2100), .3, .28, 380, 3)
# 2. fuel and air: hiss, two valves landing
m = int((at(63) - at(51.4)) * SR); t = np.arange(m) / SR; e = np.minimum(1, t / .012) * np.interp(t, [0, .10, .40, .49], [1, .8, .7, .0]); put('fx', (hp(noise(m), 4200) * .55 + bp(noise(m), 1500, 5200) * .30) * e, at(51.4), .40, .30); put('mech', tick(3400, .004), at(51.4), .6, .35)
for k, d in ((55.6, 0), (56.1, .02)): put('mech', metal(1150 + 260 * d * 10, .055, 5 + int(d * 100), .82, .5), at(k), .30, -.35 + d * 25); put('mech', lp(crack(.012, 120, 1800, .1), 1500), at(k), .9, -.2)
# 3. spark and flame
for k in (66, 67, 68, 69, 70, 71): m = int(.036 * SR); x = np.sign(np.sin(2 * np.pi * R.uniform(95, 180) * np.arange(m) / SR)) * noise(m); put('fx', bp(x, 1800, 14000) * np.exp(-np.arange(m) / SR / .016), at(k) + R.uniform(-.004, .004), .62 if k in (66, 68, 70) else .34, .18)
ig = at(67.3); put('hit', boom(120, 34, .24), ig, 1.4); put('hit', lp(crack(.10, 40, 1200, .7), 900), ig, 1.5); m = int(.42 * SR); t = np.arange(m) / SR; put('fx', np.stack([lp(noise(m), 1400), lp(noise(m), 1400)], 1) * (np.minimum(1, t / .05) * np.interp(t, [0, .3, .41], [1, .9, 0]) * (1 + .35 * lp(noise(m), 22) * 8))[:, None], ig, .60)
# 4. crank and pistons: the loud one
m = int((at(101) - at(77)) * SR); u = np.linspace(0, 1, m); e = np.minimum(1, np.arange(m) / 200) * np.minimum(1, np.arange(m)[::-1] / 300); x = v8(np.interp(u, [0, .75, 1], [2500, 3700, 4300]), np.interp(u, [0, 1], [.75, 1.]), 4, 1.2); put('engine', x * e, at(77), .86); q = np.interp(u, [0, 1], [820, 1360]); put('mech', bp(np.sin(sweep(q)) + .5 * np.sin(sweep(q * 2)) + .25 * noise(m), 500, 6000) * e, at(77), .10, np.linspace(-.6, .3, m))
for i in range(13): put('mech', lp(crack(.014, 90, 1500, .12), 1300), at(77) + i * .0765, .75, -.5 if i % 2 else .5)
put('hit', boom(90, 45, .12), at(77), .5)
# 5. the flight into the turbo
fl = at(101); m = int((at(157) - fl) * SR); t = np.arange(m) / SR; q = np.interp(t, [0, .5, 1.33, 1.75, 2.333], [430, 900, 2300, 3600, 6400]); lev = np.interp(t, [0, .3, 1.3, 1.36, 2.0, 2.31, 2.333], [.0, .10, .55, .42, .95, 1.25, 0]); put('fx', turbo(q, lev), fl, .60)
m2 = int((at(133) - fl) * SR); u = np.linspace(0, 1, m2); e = np.minimum(1, np.arange(m2) / 400) * np.minimum(1, np.arange(m2)[::-1] / 200); put('engine', lp(v8(np.interp(u, [0, 1], [4300, 7300]), np.full(m2, 1.), 5, 1.3), 2600) * e, fl, .52); rush = np.stack([bp(noise(m2), 120, 1500), bp(noise(m2), 120, 1500)], 1) * (u ** 1.5 * e)[:, None]; put('air', rush, fl, .62)
for i, k in enumerate((104, 109, 113.5, 117.5, 121, 124, 127, 129.5)): put('air', whoosh(.30, .5, 250, 5200), at(k) - .15, .42 + .035 * i)
put('hit', boom(140, 38, .22), at(133), .75); put('air', whoosh(.55, .22, 200, 7000), at(133) - .12, .9); m3 = int((at(157) - at(133)) * SR); u = np.linspace(0, 1, m3); put('air', np.stack([bp(noise(m3), 300, 3200), bp(noise(m3), 300, 3200)], 1) * (u ** 2.2 * np.minimum(1, np.arange(m3)[::-1] / 90) * (.7 + .3 * np.sin(sweep(np.interp(u, [0, 1], [9, 78])))))[:, None], at(133), .75)
# ================================================================== showroom
m = int((at(326) - at(157)) * SR); t = np.arange(m) / SR; e = np.minimum(1, t / .4) * np.interp(t, [0, t[-1] - .30, t[-1]], [1, 1, 0]); hum = sum(np.sin(2 * np.pi * f * t + i) * g for i, (f, g) in enumerate(((50, .5), (100, .7), (150, .25), (200, .22), (300, .10)))); put('room', np.stack([hum + lp(noise(m), 220) * 2.2, hum + lp(noise(m), 220) * 2.2], 1) * e[:, None], at(157), .035)
m = int(1.05 * SR); t = np.arange(m) / SR; f = 31.2 * np.exp(-np.maximum(0, t - .09) / .55); bl = np.maximum(0, np.sin(sweep(f))) ** 3; put('air', bp(noise(m), 160, 2400) * (.25 + bl) * np.interp(t, [0, .02, .6, 1.05], [0, 1, .5, 0]), at(157), .62); put('hit', boom(64, 36, .5, 1.8), at(157), .62)
put('air', whoosh(1.05, .62, 90, 4200), at(165), 1.15); put('hit', boom(52, 31, .5, 1.8), at(182), .42)
for k in (187, 190.5, 194, 201, 205): put('mech', metal(R.uniform(900, 2100), .30, int(k), .7), at(k), .035, R.uniform(-.8, .8))
# five slams: the pull in, the hit, the ring
SL = (198, 210, 222, 234, 246); base = (150, 118, 172, 236, 300)
for i, (n, b) in enumerate(zip(SL, base)):
    s = at(n); w = whoosh(.36, .92, 300, 6500); put('air', w, s - .335, 1.05 + .15 * (i == 2)); put('hit', boom(150 - 8 * i, 38 + 3 * i, .26 + .05 * (i == 2)), s, 1.55 if i in (0, 2) else 1.35); put('hit', lp(crack(.030, 60, 3200, .4), 2600), s, 2.8); put('hit', crack(.008, 1500, 12000, .1), s, .55); put('mech', metal(b, .42, 20 + i, .86, 2.), s, .22, (-.25, .3, 0, .2, -.1)[i]); put('mech', metal(b * 2.76, .16, 40 + i, .8, 1.), s + .012, .11, (.3, -.3, .15, -.2, .25)[i])
    if i == 1:
        for d in (.016, .031, .049): put('mech', metal(420, .09, 60 + int(d * 1000), .8, .5), s + d, .14, R.uniform(-.7, .7))
    r = np.random.default_rng(80 + i)
    for _ in range(26): put('fx', shard(r) * .5, s + abs(r.normal(0, .09)), .05, r.uniform(-.8, .8))
put('hit', boom(46, 28, .8, 2.4), at(246), .55); put('mech', metal(82, 1.1, 90, .7, 2.4), at(246), .10)
# the nut: glides in, threads up, stops dead
put('air', whoosh(.24, .7, 900, 9000), at(259) - .02, .42)
x = 263.2
while x < 266.4: put('mech', tick(3100, .0028), at(x), .50, .12); put('mech', metal(2350, .018, 7, .8, .1), at(x), .10, .12); x += max(.18, .42 - (x - 263.2) * .09)
s = at(266.6); put('hit', boom(170, 70, .06), s, .75); put('mech', metal(780, .34, 71, .84, 1.6), s, .20, .08); put('mech', metal(2140, .12, 72, .8), s, .09, .08); put('hit', crack(.006, 1200, 13000, .1), s, 1.0)
# tail lights, headlight
s = at(273.6); m = int(.42 * SR); t = np.arange(m) / SR; put('hit', boom(88, 52, .13), s, .55); put('fx', (bp(np.sign(np.sin(2 * np.pi * 100 * t)) + .5 * noise(m), 180, 4200) * np.exp(-t / .10) + np.sin(sweep(np.interp(t, [0, .10, .42], [380, 920, 940]))) * np.exp(-t / .13) * .35), s, .42, np.linspace(-.1, .5, m)); put('mech', tick(1500, .005), s, .55)
for k, g, d in ((284, .8, .030), (287, .6, .036), (289, 1.1, .13)): m = int(d * 3 * SR); t = np.arange(m) / SR; put('fx', bp(np.sign(np.sin(2 * np.pi * 120 * t)) * (1 + noise(m)), 900, 11000) * np.exp(-t / d), at(k), .46 * g, -.1); put('mech', tick(4300, .003), at(k), .7 * g, -.1)
s = at(289); m = int(.5 * SR); t = np.arange(m) / SR; put('fx', np.sin(2 * np.pi * 2093 * t) * np.exp(-t / .16) * .4 + np.sin(2 * np.pi * 3136 * t) * np.exp(-t / .09) * .2, s, .20)
# our engine: two blips at the low hero, holds, launches, passes the lens, drives away
t0 = at(291.5); m = N - int(t0 * SR); t = np.arange(m) / SR; F = lambda n: at(n) - t0
rpm = np.interp(t, [0, F(294), F(298), F(300.5), F(304), F(309), F(316), F(321), F(323.5), F(327), F(334), F(341), F(343), F(350), F(356), F(370)], [950, 1150, 5600, 3300, 6500, 2300, 1900, 3600, 5400, 6700, 6400, 8300, 6300, 7600, 8300, 8600]); ld = np.interp(t, [0, F(294), F(297), F(299.5), F(302), F(306), F(316), F(321), F(324), F(370)], [.2, .3, 1, .4, 1, .2, .15, .7, 1, 1]); dist = np.interp(t, [0, F(317) - .001, F(317), F(326), F(334), F(340), F(345), F(348), F(352), F(356), F(370)], [4.3, 4.2, 8.4, 7.6, 6.2, 3.6, 1.5, 3.6, 8, 13, 26])
vel = np.gradient(lp(dist, 6, 1), 1 / SR); dop = np.clip(343 / (343 + np.clip(vel, -26, 34) * 1.6), .82, 1.13) * (t > F(326)) + 1. * (t <= F(326)); e = v8(rpm * dop, ld, 6, 1.35) * np.minimum(1, t / .10); g = np.clip(3.4 / dist, .24, 1.35); g *= np.interp(t, [0, F(293), F(310), F(317), F(323), F(326), F(370)], [1.1, 2.1, 1.7, 1.2, 1.3, 1.7, 1.35]); pan = np.interp(t, [0, F(317), F(338), F(344), F(347), F(352), F(370)], [.1, .1, .25, .1, -.35, -.18, -.1]); far = lp(e, 2100); k = np.clip((dist - 5) / 14, 0, .7) * (t > F(345)); put('engine', (e * (1 - k) + far * k) * g, t0, .66, pan)
for n in (300.2, 307): r = np.random.default_rng(int(n)); [put('engine', lp(crack(.010, 90, 2600, .1), 2400), at(n) + d, 1.7 * r.uniform(.5, 1)) for d in (0, .043, .071, .118)]
# ================================================================== the showroom breaks, the race
br = at(317); put('hit', boom(120, 30, .45, 2.), br, 1.15); put('hit', lp(crack(.14, 40, 4500, 1.), 3200), br, 1.8); r = np.random.default_rng(5); dens = lambda u: np.interp(u, [0, .12, .45, .9, 1.25, 1.45], [.35, .6, 1., .8, .35, 0.])
for _ in range(1300):
    u = r.uniform(0, 1.42)
    if r.random() > dens(u): continue
    p = r.uniform(-1, 1); q = r.random(); big = r.random() < .06; x = grit(r) if q < .50 else rock(r) if q < .78 else panel(r) if q < .90 else slab(r); put('fx', x, br + u, r.uniform(.03, .13) * (2.8 if big else 1), p)
m = int(1.55 * SR); t = np.arange(m) / SR; put('air', np.stack([lp(noise(m), 380), lp(noise(m), 380)], 1) * 4. * (np.interp(t, [0, .10, .5, 1.05, 1.5], [.2, .7, 1., .7, 0]) * (1 + .5 * lp(noise(m), 16) * 9))[:, None], br, .30)
r = np.random.default_rng(21)
for n, x, g in ((317, panel, .75), (318, slab, .6), (319.4, panel, .55), (320.6, slab, .7), (321.8, panel, .6), (323.4, slab, .8), (325.5, slab, .55), (328, panel, .45), (330.5, slab, .5), (334, slab, .4)): put('fx', x(r), at(n), g, r.uniform(-.7, .7))
for n, g in ((319.2, .7), (321.6, .9), (323, .8)): put('hit', boom(100, 34, .16), at(n), g); put('hit', lp(crack(.05, 50, 3000, .4), 2400), at(n), 1.1 * g)
m = int(.80 * SR); t = np.arange(m) / SR; w = 1 + .035 * np.sin(2 * np.pi * 27 * t) + .02 * lp(noise(m), 40) * 6; sq = sum(np.sin(sweep(f * w * np.interp(t, [0, .8], [1.05, .90])) + i) * g for i, (f, g) in enumerate(((640, .5), (955, .8), (1290, .55), (1910, .35), (2570, .2)))); sq = np.tanh(sq * 1.6) * .45 + bp(noise(m), 700, 4200) * .35; put('fx', sq * np.interp(t, [0, .03, .35, .8], [0, 1, .7, 0]), at(323.6), .30, np.interp(t, [0, .7, .8], [.2, .1, -.2]))
put('air', whoosh(.62, .55, 70, 6500), at(345) - .34, 1.35); put('hit', boom(70, 30, .25), at(344.6), .85)
# morning air: the crowd and two rivals ahead
s = at(341); m = N - int(s * SR); t = np.arange(m) / SR; cr = np.zeros((m, 2)); r = np.random.default_rng(9)
for c in (0, 1):
    for f, q in ((430, 180), (720, 260), (1150, 420), (2300, 900)): cr[:, c] += bp(r.normal(0, 1, m), f - q, f + q) * (1 + .5 * lp(r.normal(0, 1, m), 7) * 14)
put('air', cr * np.interp(t, [0, .22, .6, 1.], [0, .8, 1., 1.])[:, None], s, .26)
for k, (rv, p, d, dl) in enumerate(((7300, .55, 1., 0.), (6500, .15, .8, .05))): rp = np.interp(t, [0, .3, .62, .70, 1.4], [rv * 1.07, rv, rv * 1.05, rv * .80, rv * .98]); put('engine', lp(v8(rp, np.full(m, 1.), 30 + k, 1.4), 3000) * np.interp(t, [0, .12, .25, .7, 1.4], [0, .5, 1, .75, .5]), s + dl, .50 * d, p)
# ================================================================== mix
inside_, hall, track = ir(.32, 5200, .003, 1), ir(1.7, 4200, .014, 2), ir(1.25, 3000, .035, 3); a = np.interp(T, [0, at(157) - .004, at(157), at(328), at(342), L], [1, 1, 0, 0, 0, 0]); c = np.interp(T, [0, at(326), at(342), L + 1], [0, 0, 1, 1]); b = np.clip(1 - a - c, 0, 1); out = np.zeros((N, 2)); send = dict(engine=.55, mech=1., fx=.8, hit=.75, air=.35, room=.2)
for k, x in buses.items():
    dry = x.copy()
    if k == 'engine': dry[:int(at(157) * SR)] = np.stack([hp(dry[:int(at(157) * SR), ch], 40) for ch in (0, 1)], 1)
    w = send[k]; y = dry + sum((verb(dry * z[:, None], h, 1.) - dry * z[:, None]) * g for z, h, g in ((a, inside_, .30 * w), (b, hall, .34 * w), (c, track, .24 * w))); out += y; print(k, 'peak', round(float(np.abs(y).max()), 2)); wavfile.write(f'stem_{k}.wav', SR, (np.clip(y / 3, -1, 1) * 32767).astype('int16'))
# hits push everything else down for a moment, then a soft ceiling
i = int(at(157) * SR); gate = np.ones(N); gate[i - 480:i] = np.linspace(1, .0, 480); gate[i:i + 60] = np.linspace(0, 1, 60); out *= gate[:, None]
pk = np.abs(out).max(1); e = lp(pk, 7, 1); out /= (1 + np.maximum(0, e - .55) * .55)[:, None]; duck = np.ones(N)
for n in SL + (317,): i = int((at(n) - .055) * SR); q = np.arange(int(.075 * SR)); duck[i:i + len(q)] = np.minimum(duck[i:i + len(q)], np.interp(q / SR, [0, .025, .054, .056], [1, .18, .18, 1]))   # a breath of silence just before each blow
out = np.tanh(out * duck[:, None] * .62) / .62; out[int(L * SR) - 3600:int(L * SR)] *= np.linspace(1, 0, 3600)[:, None]; out = out[:int(L * SR)]
wavfile.write('mix.wav', SR, (out / np.abs(out).max() * .92 * 32767).astype('int16'))
