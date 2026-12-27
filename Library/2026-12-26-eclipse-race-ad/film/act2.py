"""Film frames 157 to 316, the showroom: Escapement 2A to 2F. blender -b -P act2.py -- out frames width samples device"""
import bpy, bmesh, sys, os, math, random; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from mathutils import Vector, Matrix
from fr import *
import ecar, room, guts
A = sys.argv[sys.argv.index('--') + 1:]; OUT, FR, W, SA, DEV = A[0], frames_of(A[1]), int(A[2]), int(A[3]), A[4]; D = math.radians; V = Vector
SL = (18, 30, 42, 54, 66)
def orbit(C, R, p, h): p = D(p); return V((C[0] + R * math.cos(p), C[1] + R * math.sin(p), h))
def seq(t, k):
    for (a, x), (b, y) in zip(k, k[1:]):
        if a <= t <= b: return lerp(x, y, (t - a) / (b - a))
    return k[0][1] if t < k[0][0] else k[-1][1]
class Set:
    def __init__(s, apart):
        bpy.ops.wm.read_factory_settings(use_empty=True); s.sc = bpy.context.scene; s.root, s.P = ecar.build(); s.G = guts.build(s.root); room.build(); s.LT = room.paint_light(s.root); s.H = guts.groups(s.root, s.P, s.G); P = s.P
        s.E = {o.name: o.data.energy for o in s.sc.objects if o.type == 'LIGHT'}; s.apart = apart; s.cover(not apart)
        c = bpy.data.cameras.new('c'); s.cam = ecar.link(bpy.data.objects.new('c', c)); c.clip_start = .02; c.clip_end = 200; c.dof.use_dof = True; s.fo = ecar.link(bpy.data.objects.new('fo', None)); c.dof.focus_object = s.fo; s.c = c
        s.em = {}
        for m in bpy.data.materials:
            p = m.node_tree.nodes.get('Principled BSDF') if m.node_tree else None
            if p and p.inputs['Emission Strength'].default_value > 0: s.em[m.name] = (p.inputs['Emission Strength'], p.inputs['Emission Strength'].default_value)
        s.lock = [q for q in P['wheel_FR'].children if q.name.endswith(('_lock', '_cap'))]; s.tail = s.edge('tail'); s.fogm = s.edge('fog'); s.lamps(0.05, 0.05)
        cy = s.sc.cycles; cy.max_bounces = 6; cy.sample_clamp_indirect = 6; v = s.sc.view_settings; v.view_transform = 'AgX'; v.look = 'AgX - High Contrast'; s.spm = None
    def cover(s, on):
        for k, o in s.P.items():
            if k.startswith(('hull', 'liner')): o.hide_render = not on
    def edge(s, name):
        """light only where |x| is inside the sweep"""
        t = bpy.data.materials[name].node_tree; p = t.nodes['Principled BSDF']; N = t.nodes.new; g = N('ShaderNodeNewGeometry'); x = N('ShaderNodeSeparateXYZ'); a = N('ShaderNodeMath'); a.operation = 'ABSOLUTE'; l = N('ShaderNodeMapRange'); m = N('ShaderNodeMath'); m.operation = 'MULTIPLY'; t.links.new(g.outputs['Position'], x.inputs[0]); t.links.new(x.outputs[0], a.inputs[0]); t.links.new(a.outputs[0], l.inputs[0]); l.inputs[1].default_value = 5.; l.inputs[2].default_value = 5.08; l.inputs[3].default_value = 1; l.inputs[4].default_value = 0; t.links.new(l.outputs[0], m.inputs[0]); m.inputs[1].default_value = p.inputs['Emission Strength'].default_value; t.links.new(m.outputs[0], p.inputs['Emission Strength']); s.em[name] = (m.inputs[1], m.inputs[1].default_value); return l
    def e(s, name, k): q, v = s.em[name]; q.default_value = v * k
    def lamps(s, tail, drl): s.e('tail', tail); s.e('fog', tail); s.e('drl', drl)
    def roomlight(s, k, dip=1.):
        for n in ('ringred', 'amber', 'ledwarm', 'glowwall', 'redline'): s.e(n, k)
        for n in ('panel', 'stripwhite'): s.e(n, k * dip)
        for o in s.sc.objects:
            if o.name in s.E and o not in s.LT: o.data.energy = s.E[o.name] * k * (dip if o.name.startswith(('panel', 'strip')) else 1)
    def paint(s, k):
        for o in s.LT: o.data.energy = s.E[o.name] * k
    def side(s, on):
        for o in s.sc.objects:
            if o.name.startswith(('pan1', 'strip1', 'curtain1')): o.visible_camera = on; o.visible_shadow = False
    def floats(s, cam):
        s.F = room.float_light(s.root, cam); s.FE = [o.data.energy for o in s.F]; s.piv = ecar.link(bpy.data.objects.new('piv', None)); s.piv.location = (0, -.1, 1.2); bpy.context.view_layer.update()
        for o in s.F:
            if 'wash' not in o.name: mw = o.matrix_world.copy(); o.parent = s.piv; o.matrix_parent_inverse = s.piv.matrix_world.inverted(); o.matrix_world = mw
    def floatk(s, k):
        for o, e in zip(s.F, s.FE): o.data.energy = e * k
    def area(s, l, t, p, col, sx, sy, only=None, gloss=True):
        L = bpy.data.lights.new('x', 'AREA'); L.shape = 'RECTANGLE'; L.size = sx; L.size_y = sy; L.energy = p; L.color = col; o = ecar.link(bpy.data.objects.new('x', L)); o.location = l; o.rotation_euler = (V(t) - V(l)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; o.visible_glossy = gloss
        if only: o.light_linking.receiver_collection = only
        return o
    def sparks(s, t, bursts):
        """each streak is the path a spark really covers while the shutter is open"""
        for o in [q for q in s.sc.objects if q.name.startswith('sprk')]: bpy.data.objects.remove(o)
        if not s.spm: s.spm = ecar.mat('spark', (0, 0, 0), .5, em=(1, .42, .10), es=40)
        bm = bmesh.new(); n_ = 0
        for i, (f0, p, n, sp, sz) in enumerate(bursts):
            if not 0 <= t - f0 <= 13: continue
            R = random.Random(i * 31 + 5)
            for _ in range(n):
                d = V((R.gauss(0, 1), R.gauss(0, 1), R.gauss(.45, .8))).normalized(); v = d * R.uniform(2., 6.5) * sp; life = R.uniform(4, 12); w = R.uniform(.5, 1.2); a = (t - f0 - .25) / 24; b = (t - f0 + .25) / 24
                if t - f0 > life: continue
                def x(q): q = max(q, 0); g = (1 - math.exp(-3.2 * q)) / 3.2; z = V(p) + v * g + V((0, 0, -4.9 * q * q)); z.z = max(z.z, .01); return z
                q0, q1 = x(a), x(b)
                if (q1 - q0).length < 1e-4: continue
                k = .0034 * sz * w * (1 - (t - f0) / life) ** .5; u = (q1 - q0).cross(V((.3, 1, .2))).normalized() * k; z = (q1 - q0).cross(u).normalized() * k; B = [bm.verts.new(c) for c in (q0 + u * .3, q0 - u * .3, q1 - u, q1 + u, q0 + z * .3, q0 - z * .3, q1 - z, q1 + z)]; bm.faces.new(B[:4]); bm.faces.new(B[4:]); n_ += 1
        if n_: me = bpy.data.meshes.new('sprk'); bm.to_mesh(me); me.materials.append(s.spm); o = ecar.link(bpy.data.objects.new('sprk', me)); o.visible_shadow = False
        bm.free()
    def handles(s): return [q[0] for q in s.H.values()]
    def spread(s, f, k):
        """k(group) -> (how far out 0..1, overshoot in metres)"""
        for i, (h, (e, c, g, off, rot)) in enumerate(s.H.items()):
            u, a = k(g); d = off.normalized() if off.length > 1e-6 else V((0, 0, 0)); b = u * .012; e.location = c + off * u + d * a + V((0, 0, b * math.sin(f * .11 + i * 1.7))); e.rotation_euler = [rot[j] * u + b * .8 * math.sin(f * .09 + i * 2.3 + j) for j in range(3)]
    def focus(s, p): s.fo.location = p
SPINTAU, WR = .55, 26 * 24
def spinA(f, w0=26 * 24., tau=.55, hold=8):
    th = min(f - 1, hold) / 24; t = max(0, f - 1 - hold) / 24; return D(w0) * (th + tau * (1 - math.exp(-t / tau)))
SHOTS = {}
def shot(first, n, start):
    def d(f): SHOTS[first] = (n, start, f); return f
    return d
@shot(157, 30, 7)
def a2A():
    s = Set(True); P = s.P; h = s.H['corner_R_R']; WC = h[1] + h[3]; EC = V((0, -.1, 1.)); face = WC.x + .15; D0 = 1.80; end = orbit(EC, 9.4, 20, 2.3); s.side(False); s.floats(end); s.focus(WC + V((.12, 0, 0))); wc = bpy.data.collections.new('wheelonly')
    for o in P['wheel_RR'].children_recursive: wc.objects.link(o)
    K = [s.area(WC + V((1.9, -1.2, .9)), WC, 26, (1, .60, .30), .5, .9, wc), s.area(WC + V((1.6, 1.3, .8)), WC, 30, (.70, .88, 1), .6, .6, wc), s.area(WC + V((-.9, 0, 1.1)), WC, 60, (1, .50, .20), .4, 1.4, wc)]; KE = [k.data.energy for k in K]
    for q in s.lock: q.hide_render = True
    ws = [P['wheel_' + n] for n in ('RR', 'FR', 'FL', 'RL')]
    def pose(f):
        s.spread(f, lambda g: (1., 0)); u = eio((f - 15) / 21, 2.6); p = V((face + D0, WC.y, WC.z)).lerp(end, u); p.z += .3 * math.sin(math.pi * u); look(s.cam, p, WC.lerp(EC, eio((f - 15) / 21, 2.2))); s.c.lens = lerp(50, 29, max(0, min(1, (f - 15) / 21))); s.c.dof.aperture_fstop = lerp(1.4, 4, ease((f - 15) / 16))
        ws[0].rotation_euler.x = .35 - spinA(f)
        for i, w in enumerate(ws[1:]): w.rotation_euler.x = (1 if w.name.endswith('L') else -1) * f * .06 + i
        s.focus((WC + V((.12, 0, 0))).lerp(V((.3, 0, .9)), ease((f - 20) / 12)))
        s.roomlight(.04 + .96 * ease((f - 14) / 15)); s.paint(.75 * ease((f - 15) / 14)); s.floatk(ease((f - 15) / 13))
        for k, e in zip(K, KE): k.data.energy = e * lerp(2.4, .5, ease((f - 9) / 16))
    return s, pose, s.handles() + ws, list(ws[0].children_recursive), (lambda f: lerp(1.25, .5, ease((f - 9) / 9))), None
C0 = V((0, -.1, .75))
def phiB(f): u = (f - 1) / 77; return -62 + 150 * eio(u, 1.5), 8.6 - 2.4 * u, .6 + .55 * math.sin(math.pi * max(0, min(1, u * 1.15))) - .1 * u
IMP = {}
_r = random.Random(9)
for _s in SL: IMP[_s] = V((_r.uniform(-1, 1), _r.uniform(-1, 1), _r.uniform(-.3, 1))).normalized()
def shakeB(f, amp):
    o = V()
    for a, v in IMP.items():
        k = f - a
        if 0 <= k < 5: i = int(k); q = (1., -.6, .35, -.15, .05, 0.); o += v * amp * lerp(q[i], q[i + 1], k - i)
    return o
def flyk(f, a):
    """hover, then the slam: slow drift to 0.94, home in seven frames on an exponential, 2.5 cm past, back, settled"""
    if f < a - 7: return lerp(1, .94, (f - 1) / (a - 8)), 0
    if f < a: q = 2 ** (10 * ((f - a + 7) / 7 - 1)) - .000977; return .94 * (1 - q), -.025 * q
    return 0, seq(f, ((a, -.025), (a + 1, .008), (a + 3, 0)))
PTS = {0: ((.45, -1, .5), (-.45, -1, .5), (.2, .5, .3)), 1: ((.95, 1.35, .3), (.95, -1.35, .3), (-.95, 1.35, .3), (-.95, -1.35, .3)), 2: ((.6, 1.7, .75), (-.6, 1.7, .75), (.95, -.5, .5), (-.95, -.5, .5), (.3, -1.6, .95)), 3: ((.5, .5, 1.05), (-.5, .5, 1.05), (.6, -1.4, .95), (0, 2.1, .2)), 4: ((.62, 1.8, .62), (-.62, 1.8, .62), (.9, .45, .85), (-.9, .45, .85), (.6, -1.9, .65))}
@shot(187, 72, 7)
def a2B():
    s = Set(True); P = s.P; p0, R0, h0 = phiB(7); s.floats(orbit(C0, R0, p0, h0)); B = [(SL[g], p, 16, 1., 1.) for g, q in PTS.items() for p in q]; L = bpy.data.lights.new('flash', 'POINT'); L.color = (1, .62, .32); L.shadow_soft_size = .15; fl = ecar.link(bpy.data.objects.new('flash', L)); ws = [P['wheel_' + n] for n in ('RR', 'FR', 'FL', 'RL')]
    for q in s.lock: q.hide_render = True
    bars = [(o, V((x * m, y, .8))) for m in (-1, 1) for x, y in ((2.75, -6.), (2.05, -7.7)) for o in s.sc.objects if o.name in (f'bar{m}{y}', f'barfoot{m}{y}')]
    def off(p, f): ph, R, h = phiB(f); c = orbit(C0, R, ph, 0); a = V((p.x, p.y, 0)) - c; b = V((C0.x, C0.y, 0)) - c; return D(41) < a.angle(b), a.length
    clear = {}
    for o, p in bars:
        blocked = [f for f in range(7, 79) if off(p, f)[1] < 5.2 and not off(p, f)[0]]; clear[o.name] = max(blocked) + 1 if blocked else 0
        if blocked:
            while clear[o.name] < 78 and not off(p, clear[o.name])[0]: clear[o.name] += 1
    def once(f):
        ph = phiB(f)[0]; s.side(abs(ph) > 55.3); s.sparks(f, B); s.cover(f >= SL[3])
        for o, p in bars: o.hide_render = f < clear[o.name]
        g = max([i for i, a in enumerate(SL) if f >= a], default=None); fl.data.energy = 0
        if g is not None: fl.location = V(PTS[g][0]) + V((0, 0, .15)); fl.data.energy = 130 * math.exp(-(f - SL[g]) / 1.3)
    def pose(f):
        s.spread(f, lambda g: flyk(f, SL[g])); ph, R, h = phiB(f); look(s.cam, orbit(C0, R, ph, h) + shakeB(f, .06), C0 + V((0, 0, .55 - .3 * eio((f - 1) / 78, 1.4))) + shakeB(f, .035)); s.c.lens = 26; s.c.dof.aperture_fstop = 4; s.focus((0, 0, .75)); s.piv.rotation_euler.z = D(ph - p0)
        for i, w in enumerate(ws): w.rotation_euler.x = (1 if w.name.endswith('L') else -1) * (D(90) * .5 * (1 - math.exp(-f / 24 / .5))) + i * .7
        dip = 1.
        for a in SL: dip *= seq(f, ((a - 1, 1), (a, .3), (a + 1, 1.22), (a + 3, 1)))
        s.roomlight(1, dip); k = ease((f - 54) / 16); s.floatk((1.25 - .25 * ease((f - 20) / 20)) * (1 - k) * lerp(dip, 1, .5)); s.paint(lerp(1, 1.35, k)); r = seq(f, ((66, .05), (67, 1.1), (68, .3), (69, 1.))) if f > 66 else .05; s.lamps(r * .0 + .05, .05)
    return s, pose, s.handles() + ws + [s.piv], [], None, once
@shot(259, 12, 0)
def a2C():
    s = Set(False); w = s.P['wheel_FR']; w.rotation_euler.x = .35; base = [(q, q.location.x) for q in s.lock]; s.roomlight(1); T = V((.97, 1.33, .345)); s.focus((1., 1.35, .335)); s.c.lens = 60; s.c.dof.aperture_fstop = 2.2; key = s.area((1.75, 1.75, .95), (1., 1.35, .34), 16, (.75, .92, 1), .5, .18); s.area((1.6, .75, .25), (1., 1.35, .34), 9, (1, .55, .28), .25, .5); k0 = key.location.copy()
    B = [(7.6, (.985, 1.35 + .04 * math.cos(a), .335 + .04 * math.sin(a)), 7, .34, .24) for a in (0, 1.3, 2.5, 3.8, 5.1)]
    def pose(f):
        x = lerp(.25, .062, 1 - (1 - max(0, min(1, f / 4.2))) ** 2.2) if f < 4.2 else lerp(.062, 0, ease((f - 4.2) / 3.4) ** .8); a = -(.18 * min(f, 4.2) + max(0, min(f, 7.6) - 4.2) * .85) + (.05 * math.exp(-(f - 7.6) / .8) * math.sin((f - 7.6) * 3) if f > 7.6 else 0)
        for q, b in base: q.location.x = b + x; q.rotation_euler.x = a
        j = V((0, 0, .0022 * math.exp(-(f - 7.6) / .9) * math.cos((f - 7.6) * 3.2))) if f > 7.6 else V(); look(s.cam, V((1.66, 1.00, .435)).lerp(V((1.55, 1.05, .425)), f / 11) + j, T + j * .5); s.focus((1.0 + x * .9, 1.35, .335)); key.location = k0 + V((0, lerp(-.9, .55, ease((f - 6.6) / 5)), 0)); key.data.energy = 16 * (1 + 1.6 * math.exp(-((f - 8.4) / 1.6) ** 2)); key.rotation_euler = (V((1., 1.35, .34)) - key.location).to_track_quat('-Z', 'Y').to_euler()
    return s, pose, s.lock, s.lock, None, lambda f: s.sparks(f, B)
@shot(271, 12, 7)
def a2D():
    s = Set(False); s.roomlight(1); s.c.lens = 35; s.c.dof.aperture_fstop = 2; s.focus((.3, -2.0, .6)); s.area((1.9, -3.4, 1.5), (.7, -1.9, .6), 40, (.70, .90, 1), 1.6, .25); s.area((-2.2, -3.2, 1.3), (-.5, -1.95, .6), 26, (1, .62, .36), .3, 1.1); s.area((3.2, -1.2, 1.6), (1., -1.2, .6), 70, (.72, .90, 1), 1.8, .5); L = [s.area((x, -2.12, .60), (x, -4, 0), 7, (1, .02, .01), .34, .05, None, False) for x in (-.66, .66)]
    def pose(f):
        k = seq(f, ((9, 0), (9.6, .5), (10.4, 1.9), (11.4, .8), (13, 1.2), (18, 1.))); e = lerp(.30, 1.0, ease((f - 9) / 2.6)); [setattr(m.inputs[1], 'default_value', e) or setattr(m.inputs[2], 'default_value', e + .06) for m in (s.tail, s.fogm)]; s.lamps(max(.0, k), .05)
        for l in L: l.data.energy = 7 * k
        g = f - 7; look(s.cam, V((1.80 - .026 * g, -4.95 + .02 * g, .16 + .0012 * g)), V((-.26 - .004 * g, -1.95, .14)))
    return s, pose, [], [], None, None
@shot(283, 10, 7)
def a2E():
    s = Set(False); s.roomlight(1); s.lamps(1, 0); hm = V((.74454, 1.70579, .50836))
    for im in bpy.data.images:
        if im.filepath.endswith('liv_R.png'): im.filepath = im.filepath.replace('liv_R', 'livs_R'); im.reload()
    s.area((3.0, .9, 1.7), hm, 5, (.80, .93, 1), .05, 1.8); s.area((-.6, 2.4, 2.9), hm, 7, (.80, .93, 1), 2.4, .10); s.c.lens = 128; s.c.dof.aperture_fstop = 2.; s.focus(hm)
    def pose(f): s.e('drl', seq(f, ((7, .03), (8, 1.3), (9, .05), (10, 0.02), (11, .75), (12, .1), (13, 1.5), (14, .58), (15, 1.17), (16, 1.)))); g = f - 7; look(s.cam, hm + V((.95 - .010 * g, 1.55 - .012 * g, .62 + .0006 * g)), hm + V((-.035, -.09, .075)), D(24))
    return s, pose, [], [], None, None
@shot(293, 24, 13)
def a2F():
    s = Set(False); s.roomlight(1); s.lamps(1, 1); s.c.lens = 28; s.c.dof.aperture_fstop = 2.8; s.focus((.9, 1.5, .5)); R = s.root
    def n(t, k): return math.sin(t * 2.3 + k) * .6 + math.sin(t * 3.7 + k * 2.1) * .4
    def pose(f):
        r = math.sin(math.pi * max(0, min(1, (f - 14) / 12))) if f < 26 else 0; b = math.exp(-max(0, f - 15) / 6.) if f > 15 else 0; R.rotation_euler = (D(.30 * r * n(f, 1) - .35 * b * math.sin((f - 15) * .55)), D(.85 * b * math.sin((f - 15) * .62) + .12 * r * n(f, 4)), 0); R.location.z = .0022 * r * n(f * 1.6, 2)
        u = eio((f - 1) / 35, 1.5); sh = V((n(f, 3), n(f, 5), n(f, 7))) * (.0015 + .0065 * r); look(s.cam, V((3.5, 4.4, .27)).lerp(V((2.75, 3.45, .33)), u) + sh, V((.1, .6, .5)) + sh * .4); s.lamps(1 + .25 * r, 1)
    return s, pose, [R], [], None, None
os.makedirs(OUT, exist_ok=True)
for first, (n, st, fn) in SHOTS.items():
    fr = [f for f in FR if first <= f < first + n]
    if fr: s, pose, mv, steps, sh, once = fn(); shoot(pose, mv, s.cam, fr, first, OUT, W, SA, DEV, st, steps, sh, once)
