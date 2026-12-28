"""The whole circuit of stadium/07-morning-from-above.png in 3D, with the parts of stadium.py. Metres, x right, y away in that picture.
Race direction: down the pit straight, right at the bottom hairpin, up the left straight, the bends, back to the pits."""
import bpy, math, os, sys, random, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector, Matrix
from mathutils.geometry import tessellate_polygon
import stadium as S
from stadium import mat, Mesh, link, M
import plan
SC = 1.27; HW = 7.0; V = Vector
px = lambda p: plan.ground(p) * SC
class Road:
    def __init__(s, q, closed): s.q = np.asarray(q); s.closed = closed; n = np.roll(s.q, -1, 0) if closed else s.q[1:]; d = np.hypot(*(n - (s.q if closed else s.q[:-1])).T); s.d = np.r_[0, np.cumsum(d)]; s.L = s.d[-1]; s.e = np.vstack([s.q, s.q[:1]]) if closed else s.q
    def p(s, a):
        a = np.asarray(a, float)
        if s.closed: a = a % s.L
        else:
            i = np.clip(a, 0, s.L); o = np.stack([np.interp(i, s.d, s.e[:, k]) for k in (0, 1)], -1); ex = a - i
            if np.any(ex != 0): t0 = s.e[1] - s.e[0]; t1 = s.e[-1] - s.e[-2]; o = o + np.where((ex < 0)[..., None], t0 / np.hypot(*t0), t1 / np.hypot(*t1)) * ex[..., None]
            return o
        return np.stack([np.interp(a, s.d, s.e[:, k]) for k in (0, 1)], -1)
    def t(s, a, h=2.5): d = s.p(np.asarray(a, float) + h) - s.p(np.asarray(a, float) - h); return d / np.hypot(d[..., 0], d[..., 1])[..., None]
    def point(s, a, off=0., z=0.): p = s.p(a); t = s.t(a); return V((p[0] + t[1] * off, p[1] - t[0] * off, z))
    def tan(s, a): t = s.t(a); return V((t[0], t[1], 0))
    def right(s, a): t = s.t(a); return V((t[1], -t[0], 0))
    def yaw(s, a): t = s.t(a); return math.atan2(-t[0], t[1])
    def k(s, a, h=5.): t0, t1 = s.t(a - h), s.t(a + h); return -(t0[0] * t1[1] - t0[1] * t1[0]) / (2 * h)       # + = right-hand bend
def spline(pts, step=2., closed=False, sm=0.): q = plan.curve(pts, closed); d = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; n = max(4, int(d[-1] / step)); u = np.linspace(0, d[-1], n, endpoint=not closed); return np.stack([np.interp(u, d, q[:, i]) for i in (0, 1)], 1)
LOOP = Road(plan.loop(1.0)[0] * SC, True)
PIT = Road(spline(px([(1755, 300), (1700, 372), (1655, 440), (1580, 560), (1500, 690), (1430, 800), (1350, 905), (1262, 990), (1130, 1066), (1000, 1112), (880, 1135)]), 1.2, sm=2.), False)
RING = Road(spline(np.array([(60, 186), (80, 224), (101, 264), (124, 310), (146, 356), (156, 402), (152, 450), (141, 500), (130, 560), (128, 630), (126, 700), (112, 765), (80, 812), (38, 830), (0, 814), (-35, 772), (-62, 718), (-88, 640), (-112, 565), (-128, 490), (-128, 432), (-113, 370), (-95, 301), (-83, 245), (-75, 200), (-71, 168), (-60, 145), (-40, 130), (-18, 124), (4, 130), (28, 150)]) * SC, 2., True, 30.), True)
def roadmat():
    """the start straight's asphalt, its grain and rubber streaks following the bends (uv: across, along; metres)"""
    x = bpy.data.materials.new('st_road2'); x.use_nodes = True; t = x.node_tree; p = t.nodes['Principled BSDF']; N = t.nodes.new; K = t.links.new; g = N('ShaderNodeNewGeometry'); uv = N('ShaderNodeUVMap'); uv.uv_map = 'm'
    def nz(src, sc, d, sx=1, sy=1): q = N('ShaderNodeMapping'); q.inputs['Scale'].default_value = (sx, sy, 1); K(src, q.inputs[0]); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = d; K(q.outputs[0], n.inputs['Vector']); return n.outputs[0]
    def mr(v, a, b, c, d): n = N('ShaderNodeMapRange'); K(v, n.inputs[0]); [setattr(n.inputs[i + 1], 'default_value', q) for i, q in enumerate((a, b, c, d))]; return n.outputs[0]
    def mm(op, a, b):
        n = N('ShaderNodeMath'); n.operation = op
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: K(v, n.inputs[i])
        return n.outputs[0]
    P = g.outputs['Position']; big = nz(P, .12, 6); streak = nz(uv.outputs[0], 1.3, 5, 1., .02); grit = nz(P, 90, 3); stone = nz(P, 260, 2); v = mm('MULTIPLY', mr(big, .3, .7, .82, 1.15), mm('MULTIPLY', mr(streak, .35, .65, .55, 1.2), mr(grit, .3, .7, .72, 1.28))); c = N('ShaderNodeMix'); c.data_type = 'RGBA'; c.blend_type = 'MULTIPLY'; c.inputs[0].default_value = 1; c.inputs[6].default_value = (.062, .058, .055, 1); K(v, c.inputs[7]); K(c.outputs[2], p.inputs['Base Color'])
    K(mr(streak, .35, .65, .44, .66), p.inputs['Roughness']); b = N('ShaderNodeBump'); b.inputs['Strength'].default_value = .55; b.inputs['Distance'].default_value = .006; K(mm('ADD', grit, mm('MULTIPLY', stone, .6)), b.inputs['Height']); K(b.outputs[0], p.inputs['Normal']); return x
def ribbon(name, rd, a, b, o0, o1, z, m, step=2., z1=None):
    """a strip along the road between two offsets (numbers or functions of the distance)"""
    f = lambda o, s: o(s) if callable(o) else o; n = max(2, int(abs(b - a) / step) + 1); ss = np.linspace(a, b, n); P = rd.p(ss); T = rd.t(ss); R = np.stack([T[:, 1], -T[:, 0]], 1); v = []; uv = []
    for s, p, r in zip(ss, P, R):
        for o, zz in ((f(o0, s), z), (f(o1, s), z if z1 is None else z1)): v.append((*(p + r * o), zz)); uv.append((o, s))
    F = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n - 1)]; me = bpy.data.meshes.new(name); me.from_pydata(v, [], F); u = me.uv_layers.new(name='m')
    for l in me.loops: u.data[l.index].uv = uv[l.vertex_index]
    me.materials.append(m); me.update(); o = link(bpy.data.objects.new(name, me))
    if me.polygons[0].normal.z < 0: me.flip_normals()
    return o
def patch(name, pts, z, m, metres=False, smooth=True):
    q = np.asarray(pts, float) if metres else px(pts); q = spline(q, 3., True, 1.) if smooth else q; v = [V((*p, z)) for p in q]; F = tessellate_polygon([v]); me = bpy.data.meshes.new(name); me.from_pydata(v, [], F); me.materials.append(m); me.update()
    if sum(p.normal.z * p.area for p in me.polygons) < 0: me.flip_normals()
    return link(bpy.data.objects.new(name, me))
def kerb(name, rd, a, b, side, w=1.15, z0=.012, z1=.055, bl=2.):
    r = mat('kerb_red', (.42, .018, .022), .55, noise=.25, scale=3); wh = mat('kerb_white', (.62, .60, .57), .55, noise=.22, scale=3); m = Mesh(); n = int((b - a) / bl); s0 = HW
    for i in range(n):
        s, e = a + i * bl, a + (i + 1) * bl; c = r if i % 2 else wh; o = [side * (s0 + w * t) for t in (0, .42, .92, 1.)]; zz = (z0, z1 * .75, z1, 0.)
        for j in range(3):
            q = [tuple(rd.point(k, o[l], zz[l])) for k, l in ((s, j), (s, j + 1), (e, j + 1), (e, j))]; m.quad(*(q if side > 0 else q[::-1]), c)
    return link(bpy.data.objects.new(name, m.data(name)))
def bent(me, R):
    """a 10 m bay bent to follow a curve of radius R at the front (local x 17.6), so no gaps open at the back"""
    n = me.copy(); c = np.empty(len(n.vertices) * 3, 'f4'); n.vertices.foreach_get('co', c); c = c.reshape(-1, 3); k = 1 + (c[:, 0] - 17.6) / R; c[:, 1] = 5 + (c[:, 1] - 5) * k * 1.002; n.vertices.foreach_set('co', c.ravel()); n.update(); return n
def low(me):
    """the roofless lower stand at the bottom hairpin: the same bay without its upper tier"""
    import bmesh; n = me.copy(); bm = bmesh.new(); bm.from_mesh(n); bmesh.ops.delete(bm, geom=[f for f in bm.faces if max(v.co.z for v in f.verts) > 9.3 or max(v.co.x for v in f.verts) > 31.2], context='FACES'); bm.to_mesh(n); bm.free(); return n
def armco(name, pts, sm=2.):
    rd = Road(spline(pts, 2., False, sm), False); rail = mat('armco', (.42, .42, .43), .38, .85, noise=.15, scale=.7); post = mat('post', (.16, .16, .16), .5, .7); m = Mesh(); n = int(rd.L / 4)
    for i in range(n):
        s, e = i * 4., (i + 1) * 4.
        for z in (.28, .62, .96):
            for x0, z0, x1, z1 in ((.05, z - .15, -.03, z - .06), (-.03, z - .06, .03, z), (.03, z, -.03, z + .06), (-.03, z + .06, .05, z + .15)): m.quad(tuple(rd.point(s, x0, z0)), tuple(rd.point(e, x0, z0)), tuple(rd.point(e, x1, z1)), tuple(rd.point(s, x1, z1)), rail)
        p = rd.point(s, .14); m.box(p.x - .07, p.x + .07, p.y - .07, p.y + .07, 0, 1.15, post)
    return link(bpy.data.objects.new(name, m.data(name)))
def near(a, b, x): return a <= x <= b
def build():
    grass = mat('grass2', (.070, .130, .026), .9, noise=.45, scale=1.2); sand = mat('sand', (.42, .32, .21), .92, noise=.22, scale=1.6); gravel = mat('gravel', (.36, .26, .165), .95, noise=.42, scale=9.); pave = mat('paving', (.16, .15, .14), .85, noise=.2); line = mat('line', (.68, .67, .64), .5, noise=.18, scale=5); red = mat('runred', (.46, .022, .024), .6, noise=.18, scale=.8); yel = mat('runyel', (.62, .36, .022), .6, noise=.18, scale=.8); grn = mat('rungreen', (.030, .22, .085), .6, noise=.18, scale=.8); R = roadmat()
    m = Mesh(); m.quad((-900, -500, -.09), (900, -500, -.09), (900, 1600, -.09), (-900, 1600, -.09), pave); link(bpy.data.objects.new('ground', m.data('ground')))
    inner = [RING.point(a, -5.2) for a in np.arange(0, RING.L, 6.)]; patch('infield', [(p.x, p.y) for p in inner], -.05, grass, True, False)
    # gravel traps, service roads and painted run-off, drawn over the picture
    z = -.040
    for pts, mm in (([(725, 300), (830, 288), (940, 298), (992, 318), (985, 350), (930, 380), (840, 400), (770, 398), (722, 360)], gravel), ([(655, 372), (720, 335), (735, 380), (800, 402), (880, 402), (800, 412), (700, 405)], sand), ([(760, 205), (870, 140), (905, 120), (850, 170), (820, 210), (900, 270), (985, 296), (860, 292), (765, 285)], sand),
                    ([(752, 612), (790, 560), (870, 520), (900, 560), (885, 595), (905, 635), (870, 655), (790, 635)], sand), ([(460, 720), (520, 672), (620, 662), (560, 700), (548, 740), (600, 775), (700, 802), (860, 812), (980, 818), (1035, 850), (1040, 890), (1000, 905), (950, 875), (860, 850), (650, 840), (530, 800)], sand),
                    ([(350, 830), (390, 900), (460, 965), (570, 992), (700, 996), (800, 992), (600, 1070), (470, 1118), (380, 1128), (345, 1060)], sand), ([(890, 95), (960, 60), (1060, 48), (1000, 75), (930, 118)], sand), ([(30, 1010), (85, 800), (140, 620), (190, 430), (215, 280), (330, 215), (470, 200), (260, 262), (225, 420), (180, 640), (130, 800), (75, 990), (60, 1110)], pave)): patch('sand', pts, z, mm); z += .0012
    PAV = [(1180, 1075), (1290, 1010), (1400, 890), (1500, 740), (1600, 590), (1700, 430), (1780, 330), (1840, 380), (1790, 520), (1700, 700), (1590, 880), (1480, 1000), (1330, 1080), (1210, 1110)]; patch('pitpave', PAV, -.030, pave); patch('pitpave2', [(1200, 640), (1340, 560), (1490, 330), (1560, 290), (1660, 330), (1560, 560), (1480, 680), (1380, 730), (1250, 700)], -.031, pave)
    patch('yellow', [(440, 1250), (560, 1215), (680, 1180), (800, 1115), (885, 1070), (1000, 1072), (930, 1095), (830, 1130), (740, 1180), (650, 1235), (560, 1250)], -.026, yel, smooth=False); patch('red', [(610, 1240), (760, 1175), (930, 1105), (1130, 1045), (1220, 1050), (1090, 1125), (900, 1195), (760, 1228)], -.024, red, smooth=False); patch('green', [(990, 1072), (1090, 1035), (1200, 975), (1270, 900), (1300, 900), (1260, 965), (1180, 1025), (1080, 1062)], -.022, grn, smooth=False)
    patch('red2', [(1310, 60), (1375, 60), (1372, 90), (1340, 130), (1318, 148), (1318, 110)], -.024, red, smooth=False); patch('red3', [(880, 24), (1130, 20), (1300, 34), (1300, 42), (1100, 34), (900, 36)], -.024, red, smooth=False); patch('yellow3', [(1130, 28), (1300, 36), (1400, 52), (1395, 62), (1290, 46), (1140, 36)], -.022, yel, smooth=False)
    # sand shoulders, road, white lines
    L = LOOP.L; ribbon('shoulder', LOOP, 0, L, -HW - 2.6, HW + 2.6, -.018, sand); far = Road(spline(px([(860, 195), (830, 150), (805, 112), (730, 102), (690, 82), (740, 62), (880, 44), (1080, 40), (1240, 46), (1296, 72), (1300, 130), (1330, 175), (1420, 215), (1500, 245), (1545, 280), (1560, 330)]), 2., False, 2.), False)
    ribbon('far', far, 0, far.L, -5, 5, -.012, R); ribbon('pitroad', PIT, 0, PIT.L, -HW, HW, -.008, R)
    for o in (-1, 1): ribbon('pl', PIT, 0, PIT.L - 60, o * 6.72, o * 6.92, -.002, line)
    ribbon('loop', LOOP, 0, L, -HW - .05, HW + .05, 0, R)
    for o in (-1, 1): ribbon('ll', LOOP, 0, L, o * 6.72, o * 6.92, .006, line)
    # kerbs where the picture has them: s from plan metres
    k = SC
    for a, b, s, w in ((1590, 1673 + 6, -1, 2.0), (0, 10, 0, 0), (1648, 1673 + 28, 1, 1.6), (232, 262, -1, 1.2), (326, 372, -1, 1.2), (345, 372, 1, 1.2), (418, 470, -1, 1.2), (404, 512, 1, 1.2), (500, 560, 1, 1.2), (655, 730, -1, 1.2), (740, 810, -1, 1.1), (1190, 1300, 1, 1.2), (1395, 1448, 1, 1.4), (1448, 1474, -1, 1.2), (1494, 1530, 1, 1.2), (1556, 1600, -1, 1.7)):
        if s: kerb('kerb', LOOP, a * k, b * k, s, w)
    # stands, crowd and fences all the way round
    st, fe = S.stand_bay(), S.fence_bay(); M['roof'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.62, .585, .53, 1); cr = [S.crowd_mesh(S.LOW + S.UP, j + 3, S.L) for j in range(4)]; rn = random.Random(2); cache = {}; n = int(RING.L // 10); st_ = RING.L / n; masts = []
    for i in range(n):
        s = i * st_; p, t = RING.point(s + st_ / 2), RING.tan(s + st_ / 2); kk = -RING.k(s + st_ / 2, 12.); rad = 1 / max(kk, 1e-4); rk = min((60, 80, 110, 160, 250, 500, 9999), key=lambda r: abs(1 / r - max(kk, 0)))
        rgt = V((t.y, -t.x, 0)); T = Matrix(((rgt.x, t.x, 0, p.x), (rgt.y, t.y, 0, p.y), (0, 0, 1, 0), (0, 0, 0, 1))) @ Matrix.Translation((-17.6, -5, 0))
        # the pit road leaves the ring open at the top right; the big gap behind the paddock too
        gap = near(500, 545, p.y / SC) and p.x > 0; lo = p.y / SC < 172 and p.x / SC < -4
        for key, me in ((('s', rk, lo), st), (('c', rk, rn.randrange(4), lo), None), (('f', rk), fe)):
            if gap and key[0] != 'f': continue
            if key not in cache: b_ = me or cr[key[2]]; cache[key] = bent(low(b_) if key[0] != 'f' and lo else b_, rk)
            o = link(bpy.data.objects.new(key[0], cache[key])); o.matrix_world = T
        if i % 8 == 3 and not lo: masts.append((p + rgt * 29, math.atan2(-t.x, t.y)))
    m = Mesh(); po = mat('mast', (.28, .28, .27), .5, .7); lm = mat('lamp', (.55, .55, .52), .25, .3); m.beam((0, 0, 0), (0, 0, 36), .55, po)
    for a in range(5):
        m.beam((0, -2, 34.4 + a * .85), (0, 2, 34.4 + a * .85), .12, po)
        for b in range(5): m.box(-.35, .05, -2.1 + b * .95, -1.5 + b * .95, 34.1 + a * .85, 34.7 + a * .85, lm)
    me = m.data('mast')
    for p, a in masts: o = link(bpy.data.objects.new('mast', me)); o.location = p; o.rotation_euler.z = a
    # barriers beside the track
    armco('ar1', px([(228, 505), (178, 690), (138, 820), (78, 980), (52, 1090), (80, 1165), (200, 1232), (380, 1272), (520, 1284), (640, 1268), (740, 1252)])); armco('ar2', px([(830, 1226), (960, 1185), (1100, 1132), (1250, 1080), (1400, 1012), (1482, 950), (1550, 860)])); armco('ar3', px([(250, 246), (320, 220), (460, 206), (600, 208), (705, 222), (760, 190), (850, 142), (875, 118)])); armco('ar4', px([(1210, 604), (1300, 520), (1380, 430)]))
    # pit building on the right-hand side of the pit straight, seen in race direction
    con = mat('concrete', (.40, .375, .34), .8); wht = mat('pitwhite', (.60, .58, .54), .5); gl = mat('glass', (.02, .025, .03), .08); gar = mat('garage', (.03, .03, .035), .5); a = 88.; p = PIT.point(a, 21.); t = PIT.tan(a); r = PIT.right(a); m = Mesh(); H = 62.
    m.box(-9, 9, -H, H, 0, 4.2, con); m.box(-9.6, 10, -H - 1, H + 1, 4.2, 4.9, wht); m.box(-8, 8.6, -H + 1, H - 1, 4.9, 8.4, gl); m.box(-10.6, 11, -H - 2.5, H + 2, 8.4, 9.3, wht)
    for q in range(24): y = -H + 1 + q * 5.1; m.box(-9.05, -9., y, y + 3.6, .2, 3.6, gar); m.box(-8.1, -7.95, y, y + .18, 4.9, 8.4, wht)
    o = link(bpy.data.objects.new('pitb', m.data('pitb'))); o.matrix_world = Matrix(((r.x, t.x, 0, p.x), (r.y, t.y, 0, p.y), (0, 0, 1, 0), (0, 0, 0, 1)))
    # gantry across the pit straight, black and without words
    g = mat('gantry', (.022, .023, .026), .4); tr = mat('truss', (.40, .40, .40), .4, .8); m = Mesh(); GA = 17.
    for s in (-1, 1):
        for a, b in ((9.2, -.6), (10.4, -.6), (9.2, .6), (10.4, .6)): m.beam((s * a, b, 0), (s * a, b, 8.4), .16, tr)
        for q in range(8): m.beam((s * 9.2, -.6, q * 1.05), (s * 10.4, -.6, q * 1.05 + 1.05), .08, tr)
    m.box(-11, 11, -.9, .9, 7., 9., g); m.box(-1.7, 1.7, .9, 1.2, 6.15, 6.75, g); m.box(-1.7, 1.7, -1.3, -1., 6.15, 6.75, g); o = link(bpy.data.objects.new('gantry', m.data('gantry'))); p, t, r = PIT.point(GA), PIT.tan(GA), PIT.right(GA); o.matrix_world = Matrix(((r.x, t.x, 0, p.x), (r.y, t.y, 0, p.y), (0, 0, 1, 0), (0, 0, 0, 1)))
    # bushes by the paddock, woods all round
    import bmesh; rr = np.random.default_rng(5); bm = bmesh.new()
    for _ in range(9):
        q = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.); c = rr.normal(0, 1.5, 3) * (1, 1, .8); s = rr.uniform(1.6, 2.6)
        for v in q['verts']: v.co = v.co * s * (1 + rr.normal(0, .13)) + V((c[0], c[1], 6 + c[2]))
    me = bpy.data.meshes.new('tree'); bm.to_mesh(me); bm.free(); me.materials.append(mat('leaf', (.045, .075, .02), .9, noise=.5, scale=.9))
    for q in px([(1183, 568), (1205, 543), (1224, 525), (1247, 510), (1188, 605), (1172, 636), (1294, 695)]): o = link(bpy.data.objects.new('bush', me)); o.location = (*q, -3.1); o.scale = (.62,) * 3
    c = RING.q.mean(0)
    for _ in range(900): a = rr.uniform(0, math.tau); s = rr.uniform(0, RING.L); p = RING.point(s, rr.uniform(75, 260)); o = link(bpy.data.objects.new('tree', me)); o.location = p; o.rotation_euler.z = a; o.scale = (rr.uniform(1.1, 2.1),) * 3
SUN = (-94, 14.5)
def light(strength=.9, energy=4.6): o = S.sky(*SUN, strength); o.data.energy = energy; return o
def haze(d0=18., far=420., top=.5):
    """morning air: far things fade to warm light, seen by the camera only"""
    for m in bpy.data.materials:
        if not m.name.startswith('st_') or m.name == 'st_net' or not m.use_nodes or m.get('hz'): continue
        m['hz'] = 1
        t = m.node_tree; N = t.nodes.new; K = t.links.new; o = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL'); src = o.inputs['Surface'].links[0].from_socket
        def mm(op, a, b=0.):
            n = N('ShaderNodeMath'); n.operation = op
            for i, v in enumerate((a, b)):
                if isinstance(v, (int, float)): n.inputs[i].default_value = v
                else: K(v, n.inputs[i])
            return n.outputs[0]
        d = N('ShaderNodeCameraData').outputs['View Distance']; f = mm('MINIMUM', mm('SUBTRACT', 1., mm('EXPONENT', mm('MULTIPLY', mm('MAXIMUM', mm('SUBTRACT', d, d0), 0.), -1 / far))), top); f = mm('MULTIPLY', f, N('ShaderNodeLightPath').outputs['Is Camera Ray']); e = N('ShaderNodeEmission'); e.inputs[0].default_value = (.86, .80, .72, 1); e.inputs[1].default_value = 1.0; x = N('ShaderNodeMixShader'); K(f, x.inputs[0]); K(src, x.inputs[1]); K(e.outputs[0], x.inputs[2]); K(x.outputs[0], o.inputs['Surface'])
if __name__ == '__main__':
    import sys
    out, vw, W = sys.argv[sys.argv.index('--') + 1:][:3]; W = int(W); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; build(); light(); haze(60, 1500, .4)
    c = bpy.data.cameras.new('c'); o = link(bpy.data.objects.new('c', c)); sc.camera = o; c.clip_end = 4000; h = 900 // 900
    if vw == 'air': c.lens = 24; o.location = (0, 0, plan.H * SC); o.rotation_euler = (math.pi / 2 - plan.P, 0, 0)
    else:
        a = float(vw[1:]); rd = PIT if vw[0] == 'p' else LOOP; c.lens = 24; o.location = rd.point(a, 0, .9); d = rd.tan(a) + V((0, 0, .06)); o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    r = sc.render; r.engine = 'CYCLES'; sc.cycles.samples = 14; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3; r.resolution_x = W; r.resolution_y = W * 904 // 1600; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .4; r.filepath = out; bpy.ops.render.render(write_still=True)
