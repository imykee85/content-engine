"""Frames 19 to 28: the chase round our circuit, with Escapement's act 3 cameras (shot letters as in the kit).
blender -b -P chase.py -- shot out filmframes width samples device"""
import bpy, sys, os, math, random; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from mathutils import Vector, Matrix, Quaternion
from fr import *
import ecar, rival, circuit as C, stadium
DS = float(__import__('os').environ.get('DSIGN', '-1')); SHOT, OUT, FRS, W, SA, DEV = sys.argv[sys.argv.index('--') + 1:][:6]; FR, W, SA = frames_of(FRS), int(W), int(SA); V = Vector; D = math.radians; FPS = 24.
FIRST, LOCAL = {'3A': (357, 10), '3B': (373, 9), '3F': (387, 10), '3C': (417, 7), '3G': (441, 9), '3D': (461, 9), '3H': (473, 11), '3E': (501, 23),
    'K': (600, 10), 'G': (640, 10), 'S': (680, 10), 'T': (720, 10), 'W': (760, 10), 'P': (800, 10), 'F': (840, 10), 'V': (900, 10), 'R': (950, 10)}[SHOT]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; R = random.Random(7); PIT, LOOP = C.PIT, C.LOOP
def link(o): sc.collection.objects.link(o); return o
def sm(a, b, x): return ease((x - a) / (b - a))
def seq(t, k):
    for (a, x), (b, y) in zip(k, k[1:]):
        if a <= t <= b: return lerp(x, y, (t - a) / (b - a))
    return k[0][1] if t < k[0][0] else k[-1][1]
def speed(s_ref, f_ref, vk):
    """distance along the road for every frame, from the kit's speed curves (metres a second at given frames)"""
    def v(f):
        if f <= vk[0][0]: return vk[0][1]
        for (a, x), (b, y) in zip(vk, vk[1:]):
            if f <= b: return x + (y - x) * sm(a, b, f)
        return vk[-1][1]
    F0, st = -80, .05; T = [0.]
    for i in range(int(230 / st)): T.append(T[-1] + v(F0 + i * st) / FPS * st)
    def s(f): x = min(max((f - F0) / st, 0), len(T) - 2); i = int(x); return T[i] + (T[i + 1] - T[i]) * (x - i)
    o = s(f_ref); return lambda f: s_ref + s(f) - o
def spring(raw, f0, f1, om, ze):
    """the kit's camera operator: the aim follows with a little lag and overshoot"""
    def yp(d): return math.atan2(-d.x, d.y), math.asin(max(-1, min(1, d.z)))
    y, p = yp(raw(f0 - 3)); vy = vp = 0.; T = {}; dt = 1 / 8
    for f in range(f0 - 3, f1 + 3):
        for k in range(8):
            ty, tp = yp(raw(f - 1 + (k + 1) * dt)); e = (ty - y + math.pi) % math.tau - math.pi; vy += (om * om * e - 2 * ze * om * vy) * dt; vp += (om * om * (tp - p) - 2 * ze * om * vp) * dt; y += vy * dt; p += vp * dt; T[round((f - 1) * 8 + k + 1)] = (y, p)
    def aim(f): x = f * 8; i = math.floor(x); a, b = T[max(min(i, max(T)), min(T))], T[max(min(i + 1, max(T)), min(T))]; u = x - i; yy, pp = lerp(a[0], b[0], u), lerp(a[1], b[1], u); return V((-math.sin(yy) * math.cos(pp), math.cos(yy) * math.cos(pp), math.sin(pp)))
    return aim
def nz(t, k): return math.sin(t * 2.9 + k) * .6 + math.sin(t * 4.3 + k * 1.7) * .4 if len(SHOT) == 2 else math.sin(t * .31 + k) * .6 + math.sin(t * .53 + k * 1.7) * .4   # new shots: a slow drift, no jitter
class Car:
    """one car on the road: s(f) metres along it, lane(f) metres right of the middle, slip(f) nose turned out of the direction of travel"""
    def __init__(c, root, P, rd, s, lane=lambda f: 0., slip=lambda f: 0., pitch=lambda f: 0., spin=0.): c.root, c.P, c.rd, c.s, c.lane, c.slip, c.pitch, c.spin = root, P, rd, s, lane, slip, pitch, spin; c.w = [(o, 1 if k.endswith('L') else -1, 'R' == k[-2]) for k, o in P.items() if k.startswith('wheel_')]; root.rotation_mode = 'QUATERNION'
    def mat(c, f): s = c.s(f); p = c.rd.point(s, c.lane(f), .008); y = c.rd.yaw(s) + c.slip(f); roll = c.rd.k(s) * 1.1 + c.slip(f) * .05; return Matrix.Translation(p) @ Matrix.Rotation(y, 4, 'Z') @ Matrix.Rotation(-roll * .5, 4, 'Y') @ Matrix.Rotation(c.pitch(f), 4, 'X')
    def pose(c, f):
        M = c.mat(f); c.root.location = M.translation; q = M.to_quaternion(); c.root.rotation_quaternion = -q if c.root.rotation_quaternion.dot(q) < 0 else q
        for o, sg, rear in c.w: o.rotation_euler.x = sg * (c.s(f) / .345 + (c.spin * f if rear else 0))
        for k, o in c.P.items():
            if k.startswith('corner_F'): o.rotation_euler.z = (math.pi if k.endswith('L') else 0) - c.slip(f) * .75 - c.rd.k(c.s(f)) * 2.7
    def at(c, f, x, y, z): return c.mat(f) @ V((x, y, z))
def puffmat():
    m = bpy.data.materials.new('puff'); m.use_nodes = True; t = m.node_tree; N = t.nodes.new; K = t.links.new; t.nodes.remove(t.nodes['Principled BSDF']); tc = N('ShaderNodeTexCoord'); oi = N('ShaderNodeObjectInfo')
    ln = N('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; K(tc.outputs['Object'], ln.inputs[0]); n = N('ShaderNodeTexNoise'); n.noise_dimensions = '4D'; n.inputs['Scale'].default_value = 1.5; n.inputs['Detail'].default_value = 7; n.inputs['Roughness'].default_value = .58; K(tc.outputs['Object'], n.inputs['Vector']); w = N('ShaderNodeMath'); w.operation = 'MULTIPLY'; w.inputs[1].default_value = 90; K(oi.outputs['Random'], w.inputs[0]); K(w.outputs[0], n.inputs['W'])
    q = N('ShaderNodeMath'); q.operation = 'MULTIPLY_ADD'; q.inputs[1].default_value = 1.5; q.inputs[2].default_value = -.35; K(n.outputs[0], q.inputs[0]); f = N('ShaderNodeMath'); f.operation = 'SUBTRACT'; K(q.outputs[0], f.inputs[0]); l2 = N('ShaderNodeMath'); l2.operation = 'POWER'; l2.inputs[1].default_value = 2.; K(ln.outputs['Value'], l2.inputs[0]); K(l2.outputs[0], f.inputs[1])
    mr = N('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs[1].default_value = -.05; mr.inputs[2].default_value = .75; K(f.outputs[0], mr.inputs[0]); al = N('ShaderNodeMath'); al.operation = 'MULTIPLY'; K(mr.outputs[0], al.inputs[0]); K(oi.outputs['Alpha'], al.inputs[1])
    # lit from above: the lower side of every puff is darker
    sp = N('ShaderNodeSeparateXYZ'); K(tc.outputs['Object'], sp.inputs[0]); sh = N('ShaderNodeMath'); sh.operation = 'MULTIPLY_ADD'; sh.inputs[1].default_value = .22; sh.inputs[2].default_value = .86; K(sp.outputs[1], sh.inputs[0]); s2 = N('ShaderNodeMath'); s2.operation = 'MULTIPLY_ADD'; s2.inputs[1].default_value = .5; K(n.outputs[0], s2.inputs[0]); s3 = N('ShaderNodeMath'); s3.operation = 'SUBTRACT'; s3.inputs[1].default_value = .25; K(sh.outputs[0], s3.inputs[0]); K(s3.outputs[0], s2.inputs[2])
    tr = N('ShaderNodeBsdfTransparent'); em = N('ShaderNodeEmission'); K(oi.outputs['Color'], em.inputs[0]); K(s2.outputs[0], em.inputs[1]); mx = N('ShaderNodeMixShader'); K(al.outputs[0], mx.inputs[0]); K(tr.outputs[0], mx.inputs[1]); K(em.outputs[0], mx.inputs[2]); K(mx.outputs[0], t.nodes['Material Output'].inputs['Surface']); return m
PF = []; PM = None; lin = lambda r, g, b: tuple((v / 255) ** 2.2 for v in (r, g, b)); LIT, SHADE = lin(236, 208, 176), lin(150, 146, 144)
def puff(f0, p, dr, s0, gr, life, al, col):
    global PM; PM = PM or puffmat(); me = bpy.data.meshes.new('puff'); me.from_pydata([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [], [(0, 1, 2, 3)]); me.materials.append(PM); o = link(bpy.data.objects.new('puff', me)); o.visible_shadow = False; o.visible_glossy = False; o.visible_diffuse = False; o.color = (*col, 0); PF.append((o, f0, V(p), V(dr), s0, gr, life, al))
def smoke(car, f0, f1, amt, col=LIT, life=16, size=.20, grow=.12, per=2, front=False):
    """tyre smoke from the back wheels while amt(f) > 0"""
    f = f0
    while f < f1:
        a = amt(f) if callable(amt) else amt
        if a > .01:
            vel = (car.at(f + .5, 0, 0, 0) - car.at(f - .5, 0, 0, 0))
            for s in (-1, 1):
                for y in ((-1.45, 1.2) if front else (-1.45,)): puff(f, car.at(f, s * (.84 + R.uniform(-.1, .1)), y + R.uniform(-.2, .1), .14), vel * R.uniform(.10, .26) + V((R.uniform(-.03, .03), R.uniform(-.03, .03), R.uniform(.010, .034))), size, grow, life * R.uniform(.8, 1.2), a, col)
        f += 1 / per
def handover(*cars):
    """before the first picture the cars have been here for a while: older smoke still hangs behind them"""
cam_d = bpy.data.cameras.new('c'); cam = link(bpy.data.objects.new('c', cam_d)); cam_d.clip_end = 3000; cam_d.clip_start = .02; cam_d.dof.use_dof = True
C.build(); sun = C.light(); C.haze(30, 900, .42); cars = []; EXPO = .45; extra = []; once_ = None; NOBLUR = False
root, P = ecar.build(); GR, GP = rival.build('green'); OR, OP = rival.build('orange'); FL = []
def flames(car, pts, bursts):
    """the kit's overrun crackle: short blue-orange cores at the exhausts"""
    m = bpy.data.materials.new('flame'); m.use_nodes = True; t = m.node_tree; N = t.nodes.new; K = t.links.new; t.nodes.remove(t.nodes['Principled BSDF']); tc = N('ShaderNodeTexCoord'); sp = N('ShaderNodeSeparateXYZ'); K(tc.outputs['Generated'], sp.inputs[0]); r = N('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].color = (.30, .34, .9, 1); e[1].color = (1, .10, .01, 1); e.new(.10).color = (1, .52, .16, 1); e.new(.45).color = (1, .30, .04, 1); K(sp.outputs[2], r.inputs[0]); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 14; K(tc.outputs['Object'], n.inputs[0]); lw = N('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5
    def mm(op, a, b):
        x = N('ShaderNodeMath'); x.operation = op
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)): x.inputs[i].default_value = v
            else: K(v, x.inputs[i])
        return x.outputs[0]
    al = mm('MINIMUM', mm('MULTIPLY', mm('MULTIPLY', mm('POWER', mm('SUBTRACT', 1., sp.outputs[2]), 1.2), mm('MULTIPLY', n.outputs[0], 1.9)), mm('POWER', mm('SUBTRACT', 1., lw.outputs['Facing']), 1.4)), 1.); em = N('ShaderNodeEmission'); em.inputs[1].default_value = 3.2; K(r.outputs[0], em.inputs[0]); tr = N('ShaderNodeBsdfTransparent'); mx = N('ShaderNodeMixShader'); K(al, mx.inputs[0]); K(tr.outputs[0], mx.inputs[1]); K(em.outputs[0], mx.inputs[2]); K(mx.outputs[0], t.nodes['Material Output'].inputs['Surface'])
    for p in pts:
        bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=.036, radius2=.003, depth=.30, location=(0, 0, 0)); o = bpy.context.object; o.data.transform(Matrix.Translation((0, 0, .15))); o.data.materials.append(m); bpy.ops.object.shade_smooth(); o.parent = car; o.location = p; o.rotation_euler = (math.pi / 2, 0, 0); o.visible_shadow = False; L = bpy.data.lights.new('fl', 'POINT'); L.color = (1, .42, .12); L.shadow_soft_size = .05; q = link(bpy.data.objects.new('fl', L)); q.parent = car; q.location = V(p) + V((0, -.2, 0)); FL.append((o, L, bursts))
def rel(car, ds, lane, **k): return Car(*car, k.pop('rd', cars[0].rd), lambda f, s=cars[0].s: s(f) + (ds(f) if callable(ds) else ds), lane if callable(lane) else (lambda f: lane), **k)
YOU, GRN, ORG = (root, P), (GR, GP), (OR, OP)
def local_cam(p, t, roll=0.):
    def pose(f):
        M = cars[0].mat(f); a, b = p(f), t(f); look(cam, M @ a, M @ b, roll)
    return pose
if SHOT == '3A':                                                            # 19: beside the front wheel, sliding back along the flank; green is just beaten
    s = speed(158, 1, [(1, 34.), (30, 46.)]); cars += [Car(*YOU, PIT, s, lambda f: .9, pitch=lambda f: D(.7))]; cars.append(rel(GRN, lambda f: lerp(-5.6, -8.4, sm(8, 27, f)), lambda f: -2.35)); cars.append(rel(ORG, 14, .4)); cam_d.lens = 18; cam_d.dof.aperture_fstop = 5.6; cam_d.dof.focus_distance = 2.2
    def p_(f): u = sm(1, 30, f) ** 1.4; return V((-1.45, 2.55 - 1.15 * u, .45 - .025 * math.exp(-(f - 18) ** 2) + .010 * math.exp(-(f - 19.4) ** 2))) + V((nz(f, 1), nz(f, 2), nz(f, 3))) * .004
    campose = local_cam(p_, lambda f: V((-.55, -3., .80))); smoke(cars[1], -4, 30, .10, per=1)
elif SHOT == '3B':                                                          # 19a: the side mirror
    s = speed(262, 1, [(1, 40.), (30, 43.)]); cars += [Car(*YOU, PIT, s, lambda f: .9)]; cars.append(rel(GRN, lambda f: lerp(-9.5, -7.6, sm(6, 26, f)), lambda f: -1.9 + .35 * math.sin(f * .16))); cars.append(rel(ORG, 30, 1.6))
    c = V((-.945, .43, .875)); cp = V((c.x - .10, c.y - .78, c.z + .005)); lk = V((math.sin(D(-14)), math.cos(D(-14)), -.02)); K_ = 1.62; hw, hh = .098 * K_, .046 * K_
    P['mirror_L'].hide_render = True
    for o in P['mirror_L'].children: o.hide_render = True
    gl = cars[0]; f_ = 15; inn = (c - cp).normalized(); tgt = gl.mat(f_).inverted() @ cars[1].at(f_, .1, 1.2, .72); out = (tgt - c).normalized(); n = (out - inn).normalized(); xa = V((0, 0, 1)).cross(n).normalized(); ya = n.cross(xa)
    def rr(a, b, r, k=10): return [((a - r) * sx + r * math.cos(t), (b - r) * sy + r * math.sin(t)) for sx, sy, q in ((1, 1, 0), (-1, 1, 1), (-1, -1, 2), (1, -1, 3)) for t in (math.pi / 2 * (q + i / k) for i in range(k + 1))]
    import bmesh
    def plate(nm, prof, m):
        bm = bmesh.new(); Rg = [[bm.verts.new(c + xa * x + ya * y + n * d) for x, y in rr(hw + e, hh + e, min(.045 * K_ + e, hh + e - .001))] for e, d in prof]
        for A, B in zip(Rg, Rg[1:]):
            for j in range(len(A)): q = (j + 1) % len(A); bm.faces.new((A[j], A[q], B[q], B[j]))
        bm.faces.new(Rg[-1]); return ecar.bm_obj(nm, bm, m, root, ang=40)
    plate('mirglass', [(0, 0), (0, .0002)], ecar.mat('mirror', (.92, .93, .94), 0., 1)); plate('mirshell', [(.001, .004), (.007, .007), (.013, .002), (.014, -.02), (.004, -.06), (-.03, -.085)], ecar.carbon('mircarbon'))
    a = c - n * .03 - ya * hh; ecar.slab('mirstalk', [V((-.76, .56, .745)), V((-.76, .47, .745)), a + V((.03, -.02, 0)), a + V((.03, .03, 0))], .018, ecar.carbon('mircarbon'), root); cam_d.lens = 24; cam_d.dof.aperture_fstop = 5.6; cam_d.dof.focus_distance = 2.4; campose = local_cam(lambda f: cp + V((nz(f, 1), nz(f, 2), nz(f, 3))) * .0025, lambda f: cp + lk + V((nz(f, 4), 0, nz(f, 5))) * .003)
elif SHOT == '3F':                                                          # 20, 21: the hairpin; orange slides through first, then you, tighter
    AP = 2082.; sl = lambda a, b, c_, d_, m: (lambda s: -D(m) * sm(a, b, s) * (1 - sm(c_, d_, s))); g = sl(AP - 34, AP - 20, AP + 16, AP + 38, 30); s = speed(AP, 38, [(1, 38.), (24, 23.), (38, 23.), (50, 30.)]); g2 = sl(AP - 36, AP - 20, AP + 20, AP + 42, 37); cars += [Car(*YOU, LOOP, s, lambda f: 1.4 - 1.6 * sm(AP - 32, AP - 8, s(f)), lambda f: g(s(f)), spin=.35)]; so = speed(AP, 25, [(1, 38.), (14, 23.), (28, 23.), (48, 30.)]); cars.append(Car(*ORG, LOOP, so, lambda f: .2 - 3.4 * sm(AP - 30, AP - 4, so(f)), lambda f: g2(so(f)), spin=.5)); cars.append(Car(*GRN, LOOP, lambda f: so(f) + 27, lambda f: 2.2, lambda f: g(so(f) + 27) * .5))
    cp = LOOP.point(AP - 9, -9.4, .62); cam_d.dof.aperture_fstop = 4; raw = lambda f: (cars[1].at(f - 1, 0, 0, .9).lerp(cars[0].at(f - 1, 0, 0, .9), sm(20, 31, f)) - cp).normalized(); aim = spring(raw, 1, 50, 1.0, .8)
    def campose(f): p = cp + V((nz(f, 1), nz(f, 2), nz(f, 3))) * .006; look(cam, p, p + aim(f)); cam_d.lens = seq(f, ((22, 24.), (34, 42.))); cam_d.dof.focus_distance = max(3., (cars[1].at(f, 0, 0, .6).lerp(cars[0].at(f, 0, 0, .6), sm(20, 31, f)) - cp).length)
    for c_ in cars[:2]: smoke(c_, 0, 50, lambda f, c_=c_: (.30 if c_ is cars[0] else .20) * abs(c_.slip(f)) / D(33), lin(214, 200, 184), 22 if c_ is cars[0] else 10, .20, .085, 3)
    EXPO = .55
elif SHOT == '3C':                                                          # 22: straight down on the S-bends, all three
    EXPO = .6; s = speed(596, 1, [(1, 40.), (14, 30.), (30, 30.), (46, 40.)]); cars += [Car(*YOU, LOOP, s, lambda f: 1.2, lambda f: -LOOP.k(s(f)) * 1.6)]; cars.append(rel(GRN, 8.5, -1.7)); cars.append(rel(ORG, 18.5, 1.0)); cam_d.lens = 30; cam_d.dof.use_dof = False; h0 = -LOOP.yaw(s(23)); s0 = s(23)
    def campose(f): q = s(f); tg = LOOP.point(q + 5).lerp(LOOP.point(q + 15), .35); hh = h0 + D(-5 + 10 * f / 46); up = V((math.sin(hh), math.cos(hh), 0)); pos = tg - up * 21 + V((0, 0, 41 - 4 * f / 46)); fw = (tg - pos).normalized(); r = fw.cross(up).normalized(); u = r.cross(fw); m = Matrix((r, u, -fw)).transposed(); cam.rotation_mode = 'QUATERNION'; cam.location = pos; qn = m.to_quaternion(); cam.rotation_quaternion = -qn if cam.rotation_quaternion.dot(qn) < 0 else qn
    for c_ in cars: smoke(c_, 0, 40, .055, lin(214, 206, 196), life=20, size=.45, grow=.13, per=4)
elif SHOT == '3G':                                                          # 23: green drives over the lens, the whip round finds you behind it
    s0 = 215.; s = speed(s0, 14, [(1, 46.), (36, 50.)]); cars += [Car(*YOU, LOOP, lambda f: s(f) - 9., lambda f: lerp(-3.6, -2.6, sm(12, 32, f)))]; cars.append(Car(*GRN, LOOP, s, lambda f: 0.)); cars.append(Car(*ORG, LOOP, lambda f: s(f) + 26, lambda f: 2.6)); cp = LOOP.point(s0, 0, .085); t0 = LOOP.tan(s0); back = (-t0 + V((0, 0, math.tan(D(6))))).normalized(); tw = lambda f: (cars[1].at(f, 0, 0, .7).lerp(cars[0].at(f, 0, 0, .7), .5) - cp).normalized() + V((0, 0, .075))
    raw = lambda f: back if f <= 15 else tw(f).normalized(); aim = spring(raw, 1, 32, .75, .6); cam_d.clip_start = .012; cam_d.dof.aperture_fstop = 4
    def campose(f): p = cp + V((nz(f, 1), nz(f, 2), 0)) * .002; look(cam, p, p + aim(f)); cam_d.lens = seq(f, ((16, 16.), (21, 44.))); cam_d.dof.focus_distance = max(.4, min(30, (cars[1].at(f, 0, 0, .5) - cp).length - 1.5))
    P_ = bpy.data.lights.new('ug', 'POINT'); P_.color = (1, .35, .10); P_.energy = 5; q = link(bpy.data.objects.new('ug', P_)); q.parent = GR; q.location = (0, -1.5, .16)
    for c_ in cars[:2]: smoke(c_, 0, 34, .12, SHADE, per=1)
elif SHOT == '3D':                                                          # 24: close on your tail lights and exhaust, a burst of flame
    s = speed(1545, 1, [(1, 38.), (28, 44.)]); cars += [Car(*YOU, LOOP, s, lambda f: .8)]; cars.append(rel(GRN, 12.5, -1.6)); cars.append(rel(ORG, 24, 1.2)); cam_d.lens = 50; cam_d.dof.aperture_fstop = 2.8; cam_d.dof.focus_distance = 2.62; campose = local_cam(lambda f: V((.85, -4.75, .58)) + V((nz(f, 1), nz(f, 2), nz(f, 3))) * .004, lambda f: V((-.10, -2.20, .66)) + V((nz(f, 4), 0, nz(f, 5))) * .008); flames(root, [(-.062, -2.09, .505), (.062, -2.09, .505)], ((10, 12), (17, 18)))
elif SHOT == '3H':                                                          # 25: the drone chases you through the bends, closing in on the two ahead
    s = speed(1790, 11, [(1, 30.), (48, 33.)]); cars += [Car(*YOU, LOOP, s, lambda f: 1.5 * math.sin((s(f) - 1790) / 24), lambda f: -LOOP.k(s(f)) * 3.0)]; cars.append(rel(GRN, lambda f: lerp(11.5, 9., sm(8, 40, f)), lambda f: -1.6)); cars.append(rel(ORG, lambda f: lerp(21., 18.5, sm(8, 40, f)), lambda f: 1.3)); cam_d.lens = 14; cam_d.dof.use_dof = False; cs = lambda f: s(f) - 7.
    def pos(f): k = LOOP.k(cs(f) + 4, 8.); return LOOP.point(cs(f), max(-1.2, min(1.2, -k * 32)), 1.6 + .25 * math.sin(f * .21)) + V((nz(f, 1), nz(f, 2), nz(f, 3))) * .010
    aim = spring(lambda f: (cars[0].at(f, 0, 0, 1.7) - pos(f)).normalized(), -2, 52, 1.1, .8); rl = lambda f: sum(max(-D(18), min(D(18), LOOP.k(cs(f + d) + 6, 9.) / .04 * D(18))) for d in (-2, -1, 0, 1, 2)) / 5
    def campose(f): p = pos(f); look(cam, p, p + aim(f), rl(f))
    for c_ in cars: smoke(c_, -6, 48, lambda f, c_=c_: .03 + 1.0 * abs(LOOP.k(c_.s(f))), lin(214, 206, 196), size=.3, per=4)
elif SHOT == '3E':                                                          # 26 to 28: low beside the track; all three pass, their smoke turns the picture white
    s0 = 52.; s = speed(s0, 28, [(-10, 50.), (40, 56.)]); cars += [Car(*YOU, PIT, lambda f: s(f) - 8.8, lambda f: 4.0)]; cars.append(Car(*GRN, PIT, lambda f: s(f) - 4.3, lambda f: 1.1)); cars.append(Car(*ORG, PIT, s, lambda f: -1.8)); cp = PIT.point(s0, 7.35, .24); td = PIT.point(s0 + 70, 0, 4.5); tdir = (td - cp).normalized()
    raw = lambda f: ((cars[2].at(f, 0, 0, .65).lerp(cars[0].at(f, 0, 0, .65), .62) - cp).normalized() + V((0, 0, .07))).normalized().lerp(tdir, sm(33, 42, f)).normalized(); aim = spring(raw, 1, 80, .95, .62); cam_d.lens = 20; cam_d.dof.aperture_fstop = 5.6; cam_d.dof.focus_distance = 14
    def campose(f): p = cp + V((nz(f, 1), nz(f, 2), nz(f, 3))) * .002; look(cam, p, p + aim(f))
    for i, c_ in enumerate(cars): smoke(c_, 8, 56, .30, life=54, size=.40, grow=.12, per=2)
    rr_ = random.Random(3)
    for i in range(46):                                                     # the wake billows, grows and rolls back into the lens
        ds = rr_.uniform(12, 60); a = PIT.point(s0 + ds, rr_.uniform(-2, 8), .6 + rr_.uniform(0, .9)); fb = 33 + ds / 2.3 * .5; fc = 62 + rr_.uniform(-6, 12); b = cp + (a - cp) * .10 + V((0, 0, rr_.uniform(-.2, 1.2))); puff(fb, a, (b - a) / (fc - fb), .9, .105, (fc - fb) + 26, .78, lin(244, 220, 192))
elif SHOT == 'K':                                                           # low on the inside kerb: green fills the right of the picture, you right behind
    s = speed(2095., 20, [(1, 24.), (40, 24.)]); cars += [Car(*YOU, LOOP, s, lambda f: 2.3, lambda f: -LOOP.k(s(f)) * 1.2)]; cars.append(rel(GRN, 7.8, 2.9)); cars.append(rel(ORG, 40, 0)); cam_d.lens = 26; cam_d.dof.aperture_fstop = 4; cp = LOOP.point(2110., 7.1, .36); EXPO = .8
    def campose(f): look(cam, cp, cars[1].at(f, .4, 0, .72).lerp(cars[0].at(f, 0, 0, .7), .42) + V((0, 0, .15)), D(-3)); cam_d.dof.focus_distance = (cars[1].at(f, 0, 2, .6) - cp).length
elif SHOT == 'G':                                                           # green brakes too late: slides wide, discs glowing; you take the inside
    s = speed(1850.5, 20, [(1, 24.), (40, 25.)]); cars += [Car(*YOU, LOOP, s, lambda f: 3.2, lambda f: -LOOP.k(s(f)) * 2)]; cars.append(rel(GRN, 9.5, -2.6)); cars[1].slip = lambda f: -D(34); cars.append(rel(ORG, 60, 0)); cam_d.lens = 32; cam_d.dof.aperture_fstop = 4; cp = LOOP.point(1868., -5.6, .55); EXPO = .5
    def campose(f): look(cam, cp, cars[1].at(f, 0, 0, .75).lerp(cars[0].at(f, 0, 0, .7), .22) + V((0, 0, .12)), D(4)); cam_d.dof.focus_distance = (cars[1].at(f, 0, 1, .6) - cp).length
    smoke(cars[1], 0, 24, .42, lin(222, 208, 192), 24, .22, .10, 4); GLOW = 1
elif SHOT == 'S':                                                           # wheel height, side on, a fast pan: you are past, the crowd is streaks
    s = speed(118, 20, [(1, 58.), (40, 60.)]); cars += [Car(*YOU, PIT, s, lambda f: .6)]; cars.append(rel(GRN, -7.6, -1.6)); cars.append(rel(ORG, 30, 0)); cam_d.lens = 27; cam_d.dof.aperture_fstop = 5.6; EXPO = .75
    def campose(f): u = sm(5, 34, f); d = s(f) - 118; cp = PIT.point(s(f) + lerp(-2.6 - .10 * min(d, 24), -.25, u), lerp(7.2, 3.62, u), lerp(.60, .66, u)) + V((nz(f, 1), nz(f, 2), nz(f, 3))) * .006; look(cam, cp, cars[0].at(f, 0, lerp(-.55, -.12, u), lerp(.82, .62, u)), D(lerp(-2, -1, u))); cam_d.dof.focus_distance = (cars[0].at(f, .9, 0, .6) - cp).length
    flames(root, [(-.062, -2.09, .505), (.062, -2.09, .505)], ((18, 24),)); smoke(cars[0], 0, 24, .10, per=2)
elif SHOT == 'T':                                                           # tilted, right behind your back wheel: orange is next
    s = speed(300, 20, [(1, 52.), (40, 54.)]); cars += [Car(*YOU, PIT, s, lambda f: -1.2)]; cars.append(rel(ORG, lambda f: lerp(7.9, 6.2, sm(4, 34, f)), 1.7)); cars.append(rel(GRN, -16, 0)); cam_d.lens = 20; cam_d.dof.aperture_fstop = 5.6; cam_d.dof.focus_distance = 1.9; campose = local_cam(lambda f: V((1.62, -3.05, .74)) + V((nz(f, 1), nz(f, 2), nz(f, 3))) * .004, lambda f: V((.95, 4.2, .62)), D(-15))
elif SHOT == 'W':                                                           # between the two of you, wheels almost touching
    s = speed(1330, 20, [(1, 56.), (40, 57.)]); cars += [Car(*YOU, LOOP, s, lambda f: 1.9)]; cars.append(rel(ORG, lambda f: lerp(.55, -1.75, sm(-4, 36, f)), -1.35)); cars.append(rel(GRN, -17, .4)); cam_d.lens = 15; cam_d.dof.aperture_fstop = 8; cam_d.dof.focus_distance = 2.; campose = local_cam(lambda f: V((-1.42, 2.75, .40)) + V((nz(f, 1), nz(f, 2), nz(f, 3))) * .005, lambda f: V((-1.72, -3., .72)), D(5))
elif SHOT == 'P':                                                           # side by side down the shaded straight, your floor throws sparks
    s = speed(170, 20, [(1, 62.), (40, 63.)]); cars += [Car(*YOU, LOOP, s, lambda f: 1.2)]; cars.append(rel(ORG, 1.5, -2.2)); cars.append(rel(GRN, -26, 0)); cam_d.lens = 42; cam_d.dof.aperture_fstop = 5.6; EXPO = .85
    def campose(f): cp = LOOP.point(177.5 + .7 * (s(f) - 170), 11.5, 2.5); look(cam, cp, cars[0].at(f, -.8, -.5, .55), D(3)); cam_d.dof.focus_distance = (cars[0].at(f, .9, 0, .6) - cp).length
    SPK = 1
elif SHOT == 'F':                                                           # the line at full speed, then all three throw it sideways in their own smoke; you last on the lens, big
    s = speed(30., 20, [(-10, 34.), (22, 34.), (38, 25.), (56, 11.), (72, 2.2)]); FIN = 32.4; SL = lambda a, b, c_, d_, m, m2: (lambda f: D(m) * sm(a, b, f) - D(m - m2) * sm(c_, d_, f))
    cars += [Car(*YOU, PIT, s, lambda f: 2.0 + .9 * sm(26, 50, f) - .5 * sm(52, 72, f), SL(25, 41, 55, 72, DS * 41, DS * 33), spin=.55)]
    cars.append(rel(ORG, lambda f: -5.2 - 3.6 * sm(22, 60, f), lambda f: -1.6 - .9 * sm(26, 56, f), slip=SL(29, 46, 58, 72, DS * 30, DS * 24), spin=.4)); cars.append(rel(GRN, lambda f: -14. - 2.5 * sm(26, 66, f), lambda f: .6 + 1.2 * sm(30, 60, f), slip=SL(33, 50, 62, 72, -DS * 26, -DS * 20), spin=.4))
    cam_d.dof.use_dof = False; EXPO = .62; cp = PIT.point(69.5, 7.5, 1.35)
    def campose(f): u = sm(14, 44, f); look(cam, cp + V((0, 0, 3.6 * (1 - sm(12, 50, f)) + nz(f, 1) * .006)), PIT.point(31, .4, 1.25).lerp(cars[0].at(f, 0, -.15, .70), u), D(2.5 * (1 - u))); cam_d.lens = seq(f, ((1, 60.), (24, 60.), (62, 29.), (72, 27.)))
    CAMH = os.environ.get('CAMH')
    if CAMH:                                                                # the celebration: the same place, the car standing where the drift ended
        hs = s(72); STAND = cars[0].at(72, 0, 1.45, .0); _c = {'1': ((hs + 3.6, 7.4, .42), 1.55, 26), '2': ((hs + 2.6, 9.2, 1.55), 2.0, 66), '3': ((hs + 1.9, 5.0, 1.15), 2.30, 40)}[CAMH]
        def campose(f): look(cam, PIT.point(*_c[0]), STAND + V((0, 0, _c[1])), 0.); cam_d.lens = _c[2]; cam_d.dof.use_dof = True; cam_d.dof.focus_distance = (STAND + V((0, 0, _c[1])) - PIT.point(*_c[0])).length; cam_d.dof.aperture_fstop = {'1': 2.2, '2': 1.6, '3': 1.8}[CAMH]
        if os.environ.get('DUMMY'):
            m = ecar.mat('dummy', (.10, .10, .11), .8); hz = .66
            for p, q, rr_ in (((-.14, 0, hz), (-.10, 0, hz + .92), .085), ((.14, 0, hz), (.10, 0, hz + .92), .085), ((0, 0, hz + .92), (0, 0, hz + 1.45), .17), ((-.22, 0, hz + 1.42), (-.36, .1, hz + 1.12), .055), ((.22, 0, hz + 1.42), (.36, .1, hz + 1.12), .055), ((0, 0, hz + 1.64), (0, 0, hz + 1.70), .135)):
                p, q = V(p), V(q); bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=STAND + (p + q) / 2); o = bpy.context.object; o.scale = (rr_, rr_, (q - p).length / 2 + rr_); o.rotation_euler = (q - p).to_track_quat('Z', 'Y').to_euler(); o.data.materials.append(m)
    for c_, q, n_ in ([] if os.environ.get('NOSMOKE') else zip(cars, (.105, .085, .085), (3, 2, 2))): smoke(c_, 22, 74, lambda f, c_=c_, q=q: .03 + q * min(1, abs(c_.slip(f)) / D(26)) * (.35 + .65 * min(1, (c_.s(f + .5) - c_.s(f - .5)) / .55)), lin(224, 214, 200), 34, .20, .088, n_)
    SKID = [(cars[0], .80, .030), (cars[0], -.80, .030), (cars[1], .80, .026), (cars[1], -.80, .026)]
    import bmesh
    bm = bmesh.new()
    for i in range(3):
        for j in range(24):
            if (i + j) % 2 == 0: a, b = FIN + i * .5, FIN + i * .5 + .5; x, y = -6 + j * .5, -5.5 + j * .5; bm.faces.new([bm.verts.new(PIT.point(*q)) for q in ((a, x, .012), (a, y, .012), (b, y, .012), (b, x, .012))])
    me = bpy.data.meshes.new('line'); bm.to_mesh(me); me.materials.append(ecar.mat('fin_white', (.78, .78, .76), .6)); link(bpy.data.objects.new('line', me)); me2 = bpy.data.meshes.new('lineb'); me2.from_pydata([tuple(PIT.point(*q)) for q in ((FIN, -6, .010), (FIN, 6, .010), (FIN + 1.5, 6, .010), (FIN + 1.5, -6, .010))], [], [(0, 1, 2, 3)]); me2.materials.append(ecar.mat('fin_black', (.012, .012, .013), .6)); link(bpy.data.objects.new('lineb', me2))
def leafy():
    """the bushes by the track get real leaves: thousands of small ones over the old shape"""
    B = [o for o in bpy.data.objects if o.name.startswith('bush')]
    if not B: return
    src = B[0].data; r = random.Random(12); P = list(src.polygons); A = [p.area for p in P]; vs, fs = [], []
    for p in r.choices(P, A, k=26000):
        q = [src.vertices[i].co for i in p.vertices]; w = [r.random() ** .7 for _ in q]; t = sum(w); c = sum((a * b for a, b in zip(q, w)), V()) / t; k = .30 * (r.random() ** .6) * (1 if r.random() < .8 else 1.8); c = c + p.normal * (k - .10) + V((r.gauss(0, .10), r.gauss(0, .10), r.gauss(0, .10)))
        u = V((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, .6))).normalized(); n = (p.normal + V((r.gauss(0, .6), r.gauss(0, .6), r.gauss(.3, .5)))).normalized(); x = u.cross(n).normalized(); y = n.cross(x); L = r.uniform(.07, .15); i = len(vs); vs += [c - y * L, c + x * L * .42, c + y * L, c - x * L * .42]; fs.append((i, i + 1, i + 2, i + 3))
    me = bpy.data.meshes.new('leaves'); me.from_pydata(vs, [], fs)
    for j, c in enumerate(((.050, .078, .020), (.075, .105, .030), (.034, .056, .016))): me.materials.append(ecar.mat('st_lf%d' % j, c, .55))
    for p in me.polygons: p.material_index = r.choice((0, 0, 1, 2))
    for o in B: q = link(bpy.data.objects.new('lv', me)); q.location = o.location; q.scale = o.scale; q.rotation_euler = o.rotation_euler
    src.materials[0] = ecar.mat('st_lfin', (.016, .026, .008), .9)
    C.haze()
if SHOT in 'GKVR': leafy()
if SHOT in 'VR':
    VRD, VS = (os.environ.get('VR') or 'PIT:20').split(':'); VRD = PIT if VRD == 'PIT' else LOOP; s = speed(float(VS), 1, [(1, 56.), (40, 58.)]); cars += [Car(*YOU, VRD, s, lambda f: -.6)]; cars.append(rel(GRN, lambda f: lerp(17.2, 13.8, sm(1, 38, f)), lambda f: 1.15 + .12 * math.sin(f * .11))); cars.append(rel(ORG, 46, .4)); cam_d.dof.use_dof = False; EXPO = .62
    for o in [root] + list(root.children_recursive): o.hide_render = True
    if SHOT == 'V':
        cam_d.lens = 20; cam_d.shift_x = .019; cam_d.shift_y = -.105
        def campose(f): p = cars[0].at(f, -.36, .15, 1.14) + V((0, 0, nz(f, 1) * .006)); look(cam, p, p + VRD.tan(s(f) + 30))
        smoke(cars[1], -30, 44, .13, lin(236, 216, 190), 22, .24, .09, 3)
    else:
        cam_d.lens = 42
        def campose(f): p = cars[0].at(f, 0, -2.6, 1.25); look(cam, p, p - VRD.tan(s(f) - 30) + V((0, 0, -.035)))
if SHOT == 'G':                                                             # red-hot front discs behind the spokes
    m = bpy.data.materials.new('hot'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = (1, .13, .01, 1); b.inputs['Emission Strength'].default_value = 14; b.inputs['Base Color'].default_value = (.05, .01, 0, 1)
    for o in bpy.data.objects:
        if '_disc' in o.name and o.name.startswith('brkF') : o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(m)
SPO = None; SKO = None; DS = float(os.environ.get('DSIGN', '-1'))
if SHOT == 'F':                                                             # rubber left on the road, only where the tyres have been
    SKF = [f / 4 for f in range(24 * 4, 73 * 4)]; m = ecar.mat('skid', (.006, .006, .0065), .75); m.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = .62; co, fc = [], []
    for c_, x, z in SKID:
        b0 = len(co)
        for f in SKF: w = .11 * min(1, abs(c_.slip(f)) / D(14)); co += [tuple(c_.at(f, x - w, -1.32, .006)), tuple(c_.at(f, x + w, -1.32, .006))]
        fc += [(b0 + 2 * i, b0 + 2 * i + 1, b0 + 2 * i + 3, b0 + 2 * i + 2) for i in range(len(SKF) - 1)]
    me = bpy.data.meshes.new('skid'); me.from_pydata(co, [], fc); me.materials.append(m); SKO = link(bpy.data.objects.new('skid', me)); SKO.visible_shadow = False; SKC = co
def skid(f):
    n = len(SKF); out = []
    for k in range(len(SKID)):
        L_ = SKC[k * 2 * n:(k + 1) * 2 * n]; h = max(0, min(n - 1, int((f - SKF[0]) * 4)))
        for i in range(n): a, b = L_[2 * min(i, h)], L_[2 * min(i, h) + 1]; out += [a, b]
    SKO.data.vertices.foreach_set('co', [x for v_ in out for x in v_]); SKO.data.update()
if SHOT == 'P':                                                             # sparks: born under the floor, thrown back and up, falling and dying
    m = bpy.data.materials.new('spk'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = (1, .50, .14, 1); b.inputs['Emission Strength'].default_value = 26; rs = random.Random(8); SPS = []
    for i in range(1500):
        t0 = rs.uniform(-16, 40); life = rs.uniform(5, 13); burst = .55 + .45 * math.sin(t0 * .9) * math.sin(t0 * .37 + 1)
        if rs.random() > burst: continue
        SPS.append((t0, life, V((rs.gauss(0, .26), rs.uniform(-1.9, -2.3), .035)), V((rs.gauss(0, .022), -rs.uniform(.30, .72), abs(rs.gauss(.020, .040)))), rs.uniform(.0022, .0052)))
    me = bpy.data.meshes.new('spk'); me.from_pydata([(0, 0, -9)] * (5 * len(SPS)), [], [q for k in range(0, 5 * len(SPS), 5) for q in ((k, k + 1, k + 2), (k + 3, k + 4, k + 2))]); me.materials.append(m); SPO = link(bpy.data.objects.new('spk', me)); SPO.parent = root; SPO.visible_shadow = False
def sparks(f):
    co = []
    for t0, life, p0, v0, w in SPS:
        a = f - t0
        if not 0 <= a < life: co += [(0, 0, -9)] * 5; continue
        P_ = lambda a: V((p0.x + v0.x * a, p0.y + v0.y * a, abs(p0.z + v0.z * a - .0022 * a * a) + .01)); p = P_(a); q = P_(max(0, a - .55 - .3 * w * 200)); d = q - p
        if d.length < 1e-4: co += [(0, 0, -9)] * 5; continue
        d.normalize(); w_ = w * (1 - .6 * a / life); u = d.cross(V((0, 0, 1))).normalized() * w_; z = V((0, 0, w_)); co += [tuple(p - u), tuple(p + u), tuple(q), tuple(p - z), tuple(p + z)]
    SPO.data.vertices.foreach_set('co', [x for v_ in co for x in v_]); SPO.data.update()
cy = sc.cycles; cy.max_bounces = 5; cy.glossy_bounces = 4; cy.transparent_max_bounces = 256; cy.sample_clamp_indirect = 5; v = sc.view_settings; v.view_transform = 'AgX'; v.look = 'AgX - Medium High Contrast'; v.exposure = EXPO
wh = None
if SHOT == '3E':                                                            # the last pictures: warm white right at the glass
    me = bpy.data.meshes.new('veil'); me.from_pydata([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [], [(0, 1, 2, 3)]); wh = link(bpy.data.objects.new('veil', me)); wh.parent = cam; wh.location = (0, 0, -.35); m = bpy.data.materials.new('veil'); m.use_nodes = True; t = m.node_tree; t.nodes.remove(t.nodes['Principled BSDF']); e = t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (*lin(255, 236, 214), 1); e.inputs[1].default_value = 1.6; tr = t.nodes.new('ShaderNodeBsdfTransparent'); mx = t.nodes.new('ShaderNodeMixShader'); t.links.new(tr.outputs[0], mx.inputs[1]); t.links.new(e.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], t.nodes['Material Output'].inputs['Surface']); me.materials.append(m); VEIL = mx.inputs[0]; wh.visible_shadow = wh.visible_glossy = wh.visible_diffuse = False
rf = random.Random(4); FK = {f: rf.uniform(.75, 1.15) for f in range(-10, 90)}
def once(f):
    if SPO: sparks(f)
    if SKO: skid(f)
    pose(f); p = cam.location.copy()
    for o, f0, pl, dr, s0, gr, life, al in PF:
        a = f - f0; on = 0 <= a < life; o.hide_render = not on
        if on: q = pl + dr * a; near = min(1, max(0, ((p - q).length - .5) / 1.5)); o.color[3] = al * min(1, (a + .4) / 1.6) * (1 - a / life) ** .8 * (near if SHOT != '3E' else 1); o['face'] = tuple((p - q).to_track_quat('Z', 'Y').to_euler())
    for o, L, b in FL: k = max([(1 - .3 * (f - a)) * FK[f] for a, e in b if a <= f <= e + 2] + [0]); o.hide_render = k <= 0; o.scale = (.8 + .4 * k, .8 + .4 * k, max(k, .01)); L.energy = 14 * max(k, 0)
    if wh: VEIL.default_value = sm(55, 69, f)
def pose(f):
    for c_ in cars: c_.pose(f)
    campose(f)
    for o, f0, pl, dr, s0, gr, life, al in PF:
        if not o.hide_render and 'face' in o: a = f - f0; o.location = pl + dr * a; s_ = s0 + gr * max(a, 0) ** .92; o.scale = (s_, s_ * .8, 1); o.rotation_euler = o['face']
mv = [o for c_ in cars for o in ([c_.root] + [w[0] for w in c_.w] + [o for k, o in c_.P.items() if k.startswith('corner_F')])]
if os.environ.get('LEAFMASK'):                                              # only a mask: how far away every bit of foliage is
    def em(n, far):
        m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); e = t.nodes.new('ShaderNodeEmission'); u = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(e.outputs[0], u.inputs[0]); e.inputs[0].default_value = (0, 0, 0, 1)
        if far: c = t.nodes.new('ShaderNodeCameraData'); q = t.nodes.new('ShaderNodeMapRange'); q.inputs['From Min'].default_value = 60; q.inputs['From Max'].default_value = 420; t.links.new(c.outputs['View Distance'], q.inputs[0]); t.links.new(q.outputs[0], e.inputs[0])
        return m
    LM, BM = em('lm', 1), em('bm', 0)
    for o, *_ in PF: o.scale = (0, 0, 0); o.hide_render = True
    PF.clear(); SPO = None
    for o in list(bpy.data.objects):
        if o.type == 'LIGHT': o.hide_render = True
        if o.type != 'MESH': continue
        k = LM if o.name.startswith(('bush', 'tree', 'lv')) else BM
        for i in range(max(1, len(o.data.materials))):
            if len(o.data.materials): o.data.materials[i] = k
            else: o.data.materials.append(k)
    sc.world.node_tree.nodes.clear(); cy.max_bounces = 0; v.view_transform = 'Standard'; v.look = 'None'; v.exposure = 0; FL.clear()
if os.environ.get('BORDER'): b_ = [float(q) for q in os.environ['BORDER'].split(',')]; sc.render.use_border = True; sc.render.use_crop_to_border = False; sc.render.border_min_x, sc.render.border_max_x, sc.render.border_min_y, sc.render.border_max_y = b_
if os.environ.get('CAMH'): pose_ = pose; pose = lambda f: pose_(72)                        # parked: nothing moves

def _clay(name, col, emit=0.):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = .9; b.inputs['Specular IOR Level'].default_value = .1
    if emit: b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = emit
    return m
_V = {'st_kerb_white': .75, 'st_kerb_red': .12, 'st_line': .75, 'st_road2': .07, 'st_grass2': .30, 'st_rungreen': .24, 'st_runred': .16, 'st_runyel': .55, 'st_gravel': .42, 'st_sand': .42, 'st_paving': .33, 'st_concrete': .40, 'st_crowd': .22, 'st_seat': .20, 'st_roof': .50, 'st_under': .10, 'st_steel': .18, 'st_rail': .45, 'st_armco': .55, 'st_post': .25, 'st_leaf': .14, 'st_glass': .12, 'st_garage': .15, 'st_pitwhite': .6, 'st_net': .2}
_cache = {}
def _g(k, v, e=0.):
    if k not in _cache: _cache[k] = _clay(k, v if isinstance(v, tuple) else (v, v, v), e)
    return _cache[k]
_puffs = {o for o, *_ in PF}
_cars = {}
for _r, _c, _n in ((root, (.012, .012, .012), 'us'), (GR, (.14, .55, .015), 'gr'), (OR, (.85, .15, .003), 'or')):
    for _o in [_r] + list(_r.children_recursive): _cars[_o.name] = (_n, _c)
for _o in bpy.data.objects:
    if _o.type != 'MESH' or _o in _puffs or any(m and m.name.startswith(('flame', 'veil')) for m in _o.data.materials): continue
    if _o.data.users > 1: _o.data = _o.data.copy()
    if not len(_o.data.materials): _o.data.materials.append(_g('none', .3))
    for _i in range(len(_o.data.materials)):
        m = _o.data.materials[_i]; k = (m.name.split('.')[0] if m else 'none')
        if _o.name in _cars:
            n, c = _cars[_o.name]
            if k.startswith('tail'): nm = _g('tail', (.9, .02, .01), 2.)
            elif k == 'drl' or k == 'clear': nm = _g('lamp', .8)
            elif k in ('tyre', 'tyrered', 'rv_wall'): nm = _g('tyre', .012)
            elif k in ('alu', 'barrel'): nm = _g('rim', .45)
            elif k in ('glass', 'sideglass', 'glossblack', 'wiper') or 'wheel_' in _o.name: nm = _g('dark', .025)
            elif k.startswith('carbon') or k in ('rv_carbon', 'rv_dark', 'rv_black', 'edge', 'dark', 'capblk', 'hubblack'): nm = _g('trim', .03)
            else: nm = _g('body_' + n, c)
        else:
            nm = _g(k, _V.get(k, .3))
        _o.data.materials[_i] = nm
_w = sc.world.node_tree; _w.nodes.clear(); _bg = _w.nodes.new('ShaderNodeBackground'); _out = _w.nodes.new('ShaderNodeOutputWorld'); _bg.inputs[0].default_value = (.62, .62, .62, 1); _w.links.new(_bg.outputs[0], _out.inputs[0])
for _o in bpy.data.objects:
    if 'haze' in _o.name.lower(): _o.hide_render = True
v.look = 'None'; v.view_transform = 'Standard'; v.exposure = 0.
os.makedirs(OUT, exist_ok=True); shoot(pose, mv, cam, FR, FIRST, OUT, W, SA, DEV, LOCAL, [w[0] for c_ in cars for w in c_.w], None, once)
