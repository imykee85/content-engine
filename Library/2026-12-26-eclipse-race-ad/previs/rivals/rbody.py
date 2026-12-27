"""Rival bodies: python3 rbody.py green|orange -> <car>.npz (mesh, uv) + <car>_col.png + <car>_em.png. Shape from the sheet's measurements, paint and lettering projected from its photographs. Metres, +y forward, +x the car's right."""
import sys, numpy as np, cv2
from scipy.interpolate import PchipInterpolator as PC
from scipy.ndimage import gaussian_filter1d as G1, gaussian_filter as GF
from views import V as VW, K
tab = lambda s: np.array([[float(q) for q in l.split()] for l in s.strip().splitlines()])
CARS = dict(
green=dict(A=tab("""
-2.05 .90 .36 .99 .70 .840 .40 .915 .930
-1.85 .96 .34 .99 .74 .880 .44 .935 .950
-1.60 .995 .30 1. .78 .890 .48 .940 .955
-1.35 1.0 .25 1. .80 .895 .50 .940 .950
-1.05 .985 .20 1. .80 .885 .55 .930 .940
-.70 .955 .13 1. .80 .870 .58 .920 .920
-.30 .940 .12 1. .80 .865 .60 .900 .900
.10 .940 .12 1. .80 .860 .60 .890 .890
.50 .945 .12 1. .80 .850 .60 .880 .890
.85 .965 .13 1. .80 .835 .50 .855 .875
1.10 .985 .20 1. .80 .825 .48 .835 .860
1.35 .990 .25 1. .79 .800 .46 .805 .825
1.60 .975 .25 1. .76 .745 .44 .755 .775
1.80 .940 .16 1. .71 .660 .42 .675 .690
1.95 .880 .13 1. .64 .575 .38 .590 .605
2.05 .800 .12 1. .55 .495 .33 .505 .515
2.10 .720 .12 1. .46 .440 .29 .450 .455"""), B=tab("""
-1.9 .47 .945
-1.6 .58 1.00
-1.4 .64 1.06
-1.2 .685 1.13
-1.0 .72 1.19
-.8 .755 1.235
-.6 .775 1.265
-.4 .785 1.275
-.2 .785 1.27
0 .785 1.235
.2 .775 1.15
.4 .755 1.05
.6 .74 .95
.8 .69 .87
1.0 .5 .78"""), arch=((1.35, .375), (-1.36, .38)), paint=(.42, .62, .012), hue=(28, 45), D=8.3, hc=(.98, .90)),
orange=dict(A=tab("""
-1.98 .88 .30 .99 .74 .870 .42 .890 .900
-1.80 .95 .25 .99 .78 .900 .46 .920 .925
-1.55 .985 .20 1. .80 .915 .50 .930 .935
-1.30 .985 .20 1. .80 .915 .55 .935 .940
-1.00 .965 .16 1. .79 .900 .60 .930 .930
-.60 .930 .14 1. .78 .865 .60 .900 .900
-.20 .915 .14 1. .78 .835 .60 .870 .870
.20 .915 .14 1. .78 .815 .60 .850 .850
.60 .925 .14 1. .78 .800 .58 .830 .830
.95 .955 .15 1. .79 .800 .52 .800 .810
1.20 .970 .20 1. .79 .815 .48 .775 .785
1.40 .965 .20 1. .77 .800 .46 .745 .755
1.65 .945 .17 1. .73 .735 .44 .690 .700
1.85 .910 .14 1. .68 .650 .42 .620 .630
2.05 .850 .13 1. .61 .550 .38 .530 .540
2.18 .780 .13 1. .53 .475 .34 .465 .470
2.25 .700 .13 1. .45 .420 .30 .415 .420"""), B=tab("""
-1.75 .42 .94
-1.5 .50 .955
-1.25 .60 .99
-1.0 .68 1.045
-.75 .745 1.10
-.5 .79 1.155
-.25 .815 1.19
0 .83 1.205
.2 .83 1.20
.4 .82 1.165
.6 .80 1.08
.8 .77 .98
1.0 .69 .885
1.2 .50 .78"""), arch=((1.32, .365), (-1.34, .37)), paint=(.86, .185, .010), hue=(3, 16), D=8.3, hc=(.78, .78)))
NT = 420; th = np.linspace(-np.pi / 2, np.pi / 2, NT); S = lambda t: (lambda q: q * q * (3 - 2 * q))(np.clip(t, 0, 1))
def shape(c):
    A, B = c['A'], c['B']; v = np.linspace(A[0, 0], A[-1, 0], 860); n = len(v); Zc = G1(np.interp(v, [-2.2, .9, 1.5, 1.9, 2.3], [.50, .48, .44, .36, .29]), 30, mode='nearest'); col = lambda T, i, s=14: G1(PC(T[:, 0], T[:, i], extrapolate=True)(np.clip(v, T[0, 0], T[-1, 0])), s, mode='nearest')
    w, zb, mx, cx, cz, ix, iz, zt = [col(A, i) for i in range(1, 9)]; R = np.zeros((n, NT))
    for i in range(n):
        Z0 = Zc[i]; zs = cz[i] - np.interp(cz[i], [.37, .8], [.045, .12]); zm = np.interp(cz[i], [.37, .8], [.24, .52])
        P = np.array([(q, zb[i]) for q in np.linspace(0, w[i] - .10, 24)] + [(w[i] - .022, zb[i] + .045), (w[i] * mx[i], zb[i] + (zm - zb[i]) * .55), (w[i], zm), (w[i] - .012, zm + (zs - zm) * .6), (w[i] - .055, zs + .03), (cx[i] + .06, cz[i] - .022), (cx[i], cz[i]), (ix[i] + .12, (iz[i] + cz[i]) / 2 - .004), (ix[i], iz[i])] + [(q * ix[i], zt[i] + (iz[i] - zt[i]) * q * q * (3 - 2 * q)) for q in (.75, .5, .25, .12, 0)])
        t = np.arctan2(P[:, 1] - Z0, P[:, 0]); r = np.hypot(P[:, 0], P[:, 1] - Z0); o = np.argsort(t); t, r = t[o], r[o]; k = np.r_[True, np.diff(t) > .004]; R[i] = PC(t[k], r[k])(th)
    R = GF(R, (12, 4.5), mode=('nearest', 'mirror'))
    wb, zr = col(B, 1), col(B, 2); h = np.maximum(zr - Zc, .03)[:, None]; wb = np.maximum(wb, .03)[:, None]; cc, s = np.cos(th)[None], np.maximum(np.sin(th), 1e-3)[None]; lo, hi = np.zeros((n, NT)), np.full((n, NT), 1.6)
    for _ in range(40): m = (lo + hi) / 2; f = (m * cc / wb) ** 2.3 + (m * s / h) ** 2.2; lo = np.where(f < 1, m, lo); hi = np.where(f < 1, hi, m)
    RB = np.where(th[None] > 0, lo, 0) - np.interp(v, [B[0, 0] - .1, B[0, 0] + .25, B[-1, 0] - .15, B[-1, 0]], [.25, 0, 0, .3])[:, None]; k = .035; q = np.clip(.5 + .5 * (RB - R) / k, 0, 1); R = R * (1 - q) + RB * q + k * q * (1 - q)
    bend = lambda V: .34 * np.clip((np.abs(V) - 1.15) / .95, 0, 1) ** 1.5; x = R * np.cos(th)[None]; z = Zc[:, None] + R * np.sin(th)[None]; Vv = v[:, None]; y = Vv - np.sign(Vv) * bend(Vv) * x ** 2
    for yc, ra in c['arch']: d = np.hypot(y - yc, z - .345) - ra; x = x + (.012 + .02 * S((z - .50) / .20)) * np.exp(-(np.maximum(d, 0) / .05) ** 2) * S((.84 - z) / .10) * (x > .5) * S((z - .12) / .1)
    def cap(i, sg, m, rnd):
        X, Z = x[i], z[i]; zc = Zc[i]; Y0 = v[i] * np.ones(NT); ext = np.maximum(np.hypot(X, Z - zc), .02); rows = [(1 - rnd * (1 - np.cos(q)) / ext, sg * rnd * np.sin(q)) for q in np.linspace(0, np.pi / 2, 22)[1:]] + [((1 - rnd / ext) * (1 - q), sg * rnd) for q in np.linspace(0, 1, m)[1:]]
        return [np.array([[X * t, Y0 + dy - sg * bend(v[i]) * (X * t) ** 2, zc + (Z - zc) * t][j] for t, dy in rows]) for j in range(3)]
    f, r = cap(-1, 1, 150, .05), cap(0, -1, 170, .03); P = np.stack([np.concatenate([r[j][::-1], (x, y, z)[j], f[j]]) for j in range(3)], -1); P[:, [0, -1], 0] = 0
    N = np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)); N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-12
    if N[len(r[0]) + n // 2, NT // 2, 0] < 0: N = -N
    zone = np.concatenate([np.full(len(r[0]), -1.), np.zeros(n), np.full(len(f[0]), 1.)]); return P, N, zone
def paint(name, c, P, N, sx):
    """colour of every point of one half (sx +1 right, -1 left): which photograph sees it best"""
    im = cv2.imread(VW[name]['file']).astype(np.float32) / 255; im = im ** 2.2; tr = (P[-1, 0, 1], P[0, 0, 1]); X, Y, Z = sx * P[..., 0], P[..., 1], P[..., 2]
    def smp(v, a, b): _, ox, oz, s, sg = VW[name][v]; return cv2.remap(im, ((ox + sg * a * s) * K).astype('f4'), ((oz - b * s) * K).astype('f4'), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    side = smp('R' if sx > 0 else 'L', Y, Z); D = c['D']; hf, hb = c['hc']; k = D / (D + tr[0] - Y); front = smp('F', X * k, hf + (Z - hf) * k); k = D / (D + Y - tr[1]); rear = smp('B', X * k, hb + (Z - hb) * k)
    pc = np.array(c['paint'][::-1], np.float32); nx, ny, nz = np.abs(N[..., 0]), N[..., 1], N[..., 2]; top = np.ones_like(side) * pc; blk = np.array([.008, .007, .007], np.float32)
    def mask(m, w=.004): return np.clip(m / w + .5, 0, 1)[..., None]
    ax = np.abs(X); st = mask(.085 - ax)
    wf = S((ny - .30) / .35) + S((nz - .55) / .25) * S((Y - .02) / .12); wr = S((-ny - .35) / .3) + S((nz - .55) / .25) * S((-.72 - Y) / .12); cab = S((Z - .87) / .03) * S((nx - .16) / .10) * S((Y + 1.35) / .1) * S(((.52 if name == 'green' else .95) - Y) / .06) * S((.90 - ny) / .1); ws = S((nx - .45) / .25) * (1 - .9 * S((np.abs(ny) - .55) / .2)); ws = np.maximum(ws, 2.2 * cab); wt = S((nz - .80) / .12) * S((Y + .80) / .1) * S((.10 - Y) / .1) * 1.5 + 1e-3
    if name == 'green':
        roof = top * (1 - st) + blk * st; bon = (Y > .80) & (nz > .5); front = np.where((bon & (ax < .30) & (Y > .84) & (Y < 1.75))[..., None], top, front); f = mask(np.minimum(.085 - ax, np.minimum(Y - .80, 2.02 - Y))) * (Z > .42)[..., None]; front = front * (1 - f) + blk * f; f = mask(np.minimum(.072 - ax, Z - .46)) * (Y < -1.5)[..., None]; rear = rear * (1 - f) + blk * f
    else: roof = top * 1.; f = mask(.42 - ax) * mask(np.minimum(Y + .62, .20 - Y)); roof = roof * (1 - f) + blk * f
    fl = S((nz - .45) / .15) * S((Y - .9) / .08) * S((ax - (.60 if name == 'green' else .83)) / .04); front = front * (1 - fl[..., None]) + top * fl[..., None]; fl = S((nz - .45) / .15) * S((-1.0 - Y) / .08) * S((ax - .60) / .05); rear = rear * (1 - fl[..., None]) + top * fl[..., None]
    if name == 'green':                                                 # the studio's blurred highlights on the nose are paint too
        kf = D / (D + tr[0] - Y); xf, zf = ax * kf, hf + (Z - hf) * kf; g = cv2.cvtColor((np.clip(front, 0, 1) ** (1 / 2.2)).astype('f4'), cv2.COLOR_BGR2HSV); q = (g[..., 2] > .42) & (g[..., 1] < .55) & (Y > .95) & (zf > .36) & ~((xf > .50) & (zf < .61)); q = cv2.GaussianBlur(cv2.dilate(q.astype('f4'), np.ones((5, 5))), (0, 0), 2)[..., None]; front = front * (1 - q) + top * q
    W = np.stack([wf, wr, ws, wt], -1) ** 2.; W = GF(W, (3, 3, 0)); W /= W.sum(-1, keepdims=True); C = front * W[..., :1] + rear * W[..., 1:2] + side * W[..., 2:3] + roof * W[..., 3:]
    # paint is paint: flatten the studio's light out of the coloured areas, keep lettering, glass and black parts
    h = cv2.cvtColor((np.clip(C, 0, 1) ** (1 / 2.2)).astype('f4'), cv2.COLOR_BGR2HSV); H = h[..., 0] / 2; a, b = c['hue']; p = np.clip((h[..., 1] - .42) / .15, 0, 1) * np.clip((h[..., 2] - .30) / .15, 0, 1) * np.clip((H - a) / 2 + 1, 0, 1) * np.clip((b - H) / 2 + 1, 0, 1); p = cv2.GaussianBlur(p.astype('f4'), (0, 0), .7)[..., None]; lum = np.clip(h[..., 2:3] / .85, .72, 1.05) ** 1.2; dk = np.clip((.60 - h[..., 2:3]) / .15, 0, 1) * np.clip((.35 - h[..., 1:2]) / .1, 0, 1); C = C * (1 - p) * (.9 - .72 * dk) + pc * lum * p
    und = S((.16 - Z) / .03)[..., None] * S((.5 - nx) / .2)[..., None]; C = C * (1 - und) + blk * und; C = np.where((N[..., 2:3] < -.6), blk, C)
    E = np.zeros_like(C); red = np.array([.004, .022, 1.], np.float32); wht = np.array([1., .93, .86], np.float32); tail = P[..., 1] < -1.5; nose = P[..., 1] > 1.2; kb = D / (D + Y - tr[1]); xb, zb = np.abs(X) * kb, hb + (Z - hb) * kb; kf = D / (D + tr[0] - Y); xf, zf = np.abs(X) * kf, hf + (Z - hf) * kf
    box = lambda a, b, p: np.minimum.reduce([a - p[0], p[1] - a, b - p[2], p[3] - b])
    if name == 'green': e = mask(box(xb, zb - .06 * (xb - .42) * -.6, (.43, .79, .755, .805))) * tail[..., None] * (N[..., 1:2] < -.2); E += e * red; q = np.minimum(np.hypot((xf - .66) / 1.4, zf - .505), np.hypot((xf - .79) / 1.2, zf - .525)); e = mask(.030 - q) * nose[..., None]; E += e * wht
    else: r = np.hypot(xb - .805, zb - .755); e = mask(np.minimum(.083 - r, r - .052)) * tail[..., None] * (N[..., 1:2] < -.05); E += e * red; e = mask(np.minimum(.016 - np.abs(xf - (.845 - (.68 - zf) * .12)), np.minimum(zf - .50, .70 - zf))) * ((Y > 1.72) & (Y < 2.12) & (nx < .8))[..., None]; E += e * wht
    return np.clip(C, 0, 1), np.clip(E, 0, 1)
if __name__ == '__main__':
    n = sys.argv[1]; c = CARS[n]; P, N, zone = shape(c); a, b = P.shape[:2]; out = {}
    big = lambda q: np.stack([cv2.resize(q[..., j].astype('f4'), (b * 3, a * 3), interpolation=cv2.INTER_LINEAR) for j in range(3)], -1); PB, NB = big(P), big(N); T = [paint(n, c, PB, NB, s) for s in (1, -1)]; col = np.concatenate([T[0][0], T[1][0]], 1); em = np.concatenate([T[0][1], T[1][1]], 1); cv2.imwrite(n + '_col.png', (col ** (1 / 2.2) * 255).astype('u1')); cv2.imwrite(n + '_em.png', (em ** (1 / 2.2) * 255).astype('u1'))
    st = 2; Q = P[::st, ::st]; Q[:, -1] = P[:len(P), -1][::st]; M = N[::st, ::st]; a2, b2 = Q.shape[:2]; u, w = np.meshgrid(np.arange(a2) * st / (a - 1), np.arange(b2) * st / (b - 1), indexing='ij'); i = np.arange(a2 - 1)[:, None] * b2 + np.arange(b2 - 1)[None]; F = np.stack([i, i + b2, i + b2 + 1, i + 1], -1).reshape(-1, 4); ctr = Q.reshape(-1, 3)[F].mean(1); hole = np.zeros(len(F), bool)
    for yc, ra in c['arch']: hole |= (np.hypot(ctr[:, 1] - yc, ctr[:, 2] - .345) < ra) & (ctr[:, 0] > .58) & (ctr[:, 2] < .9)
    F = F[~hole]; q = Q.reshape(-1, 3); fn = np.cross(q[F[0, 1]] - q[F[0, 0]], q[F[0, 2]] - q[F[0, 0]]); fc = np.cross(q[F[:, 1]] - q[F[:, 0]], q[F[:, 2]] - q[F[:, 0]]); F = F if (fc * M.reshape(-1, 3)[F[:, 0]]).sum() > 0 else F[:, ::-1]
    np.savez_compressed(n + '.npz', V=q.astype('f4'), N=M.reshape(-1, 3).astype('f4'), F=F.astype('i4'), UV=np.stack([w, 1 - u], -1).reshape(-1, 2).astype('f4'), arch=np.array(c['arch'])); print(n, q.min(0), q.max(0), len(F))
