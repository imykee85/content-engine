"""The engine shots, with every moving part in H so the film can turn it."""
from eng import *
import eng
H = {}; M = {}; R90 = D(90)
def keep(k, o): H.setdefault(k, []).append(o); return o
def drops(cam, n, mat, size=(0.004, 0.014), box=(0, 0, 1, 1), seed=2, flat=0.45, skip=('dust', 'bg', 'spray', 'fire', 'blue'), maxd=1e9):
    """oil drops that ride on the part they landed on"""
    rnd = random.Random(seed); sc = bpy.context.scene; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); o0 = cam.matrix_world.translation; by = {}; placed = 0
    clumps = [(rnd.uniform(box[0], box[2]), rnd.uniform(box[1], box[3])) for _ in range(max(4, n // 14))]
    for _ in range(n * 4):
        if placed >= n: break
        cu, cv = rnd.choice(clumps); u, v = rnd.gauss(cu, 0.035), rnd.gauss(cv, 0.05); d = (ray(cam, u, v, 1.0) - o0).normalized(); hit, p, nrm, _, ob, _ = sc.ray_cast(dg, o0, d)
        if not hit or ob.name.split('.')[0] in skip or (p - o0).length > maxd: continue
        ob = ob.original; s = rnd.uniform(*size) * rnd.choice((0.5, 0.7, 1, 1)); bm = by.setdefault(ob.name, (ob, bmesh.new()))[1]
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0, matrix=Matrix.Translation(p) @ nrm.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Diagonal((s, s * rnd.uniform(0.8, 1.5), s * flat, 1))); placed += 1
    for ob, bm in by.values():
        o = link(finish(from_bm(bm, 'drops'), mat)); o.parent = ob; o.matrix_parent_inverse = ob.matrix_world.inverted()

def slide(g, v, name):
    a = g.n('VectorMath', operation='ADD'); g.l(v, a.inputs[0]); a.inputs[1].default_value = (0, 0, 0); H[name] = a.inputs[1]; return a.outputs[0]
def valnode(g, name, x):
    n = g.n('Value'); n.outputs[0].default_value = x; H[name] = n.outputs[0]; return n.outputs[0]

def gears(dark):
    # two helical cam gears in mesh; axis along Y, camera from upper left
    up = Vector((-0.60, 0.0, 1.13)); lo = Vector((0.80, 0.0, -1.03)); dv = lo - up; ang = math.atan2(dv.z, dv.x)
    R1, R2, t1, t2 = 1.17, 1.33, 32, 36; k = dv.length / (R1 + R2); R1 *= k; R2 *= k
    # rot (90,0,0): local x->x, local y->z, local z->-y
    p1 = ang; p2 = ang + math.pi + math.pi / t2
    keep('g1', gear(R1, t1, 0.62, M['steel'], None, up + Vector((0, 0.02, 0)), (R90, 0, 0), 0.10, M['cast'], 6, 0.30, 0.70, 0.12, phase=p1)[1])
    keep('g2', gear(R2, t2, 0.62, M['steel'], None, lo, (R90, 0, 0), -0.10 * R1 / R2, M['cast'], 6, 0.26, 0.76, 0.115, phase=p2)[1])
    for c, r in ((up, 0.16), (lo, 0.20)):
        rod(r, 2.2, M['turned'], None, c + Vector((0, 0.35, 0)), (R90, 0, 0)); lathe([(0, 0), (r * 1.5, 0), (r * 1.5, .06), (r * .9, .14), (r * .4, .14), (r * .4, .05), (0, .05)], M['turned'], None, c + Vector((0, -0.40, 0)), (R90, 0, 0))
    cam = H['cam'] = camera((-3.4, -7.7, 2.55), (0.06, 0.0, 0.06), 85, (0.42, -0.30, 0.22), 0.10)
    # housing arm, lower left, and a rail behind
    extrude(rrect(0.34, 3.4, 0.10), -0.16, 0.16, M['alu'], None, (-1.55, 0.9, -1.0), (R90, D(-28), 0), 0.04)
    extrude(rrect(5.0, 0.4, 0.08), -0.2, 0.2, M['cast'], None, (0.5, 2.2, 1.55), (R90, D(12), 0), 0.04)
    for x in (-1.2, 0.2, 1.5): hexbolt(0.11, M['turned'], None, (x + 0.5, 1.98, 1.55 - x * 0.21), (R90, 0, 0))
    clutter(cam, M, 26, 11.5, 17, 5, (-0.05, -0.05, 1.05, 1.05), 1.3)
    H['bg'] = backdrop(cam, 26, [(0.80, 0.02, 0.42, AMBER, 0.62 if not dark else 0.10), (0.30, 0.72, 0.42, TEAL, 0.50 if not dark else 0.16), (0.98, 0.45, 0.35, TEAL, 0.30 if not dark else 0.08), (0.06, 0.25, 0.3, TEAL, 0.2 if not dark else .05)])
    f = 0.16 if dark else 1.0
    H['ph'] = (p1, p2, t1 / t2); keep('L', area((3.6, 1.6, 4.2), (0.5, 0, 0.1), 1050, AMBER, 1.0))                         # key across the lands
    keep('L', area((-4.2, -2.0, 4.4), (-0.3, 0, 0.4), 980, WARM, 0.8))                                             # sheen on the faces
    keep('L', area((-3.6, 3.4, -1.6), (0, 0, 0), 420, COOL, 1.4))                                            # cool rim
    keep('L', area((1.2, -5.0, -3.2), (0.8, 0, -0.9), 95, COOL, 2.5))
    for u, v, d, s, c, p in ((0.29, 0.71, 15, .10, WARM, 3.2), (0.26, 0.79, 17, .06, AMBER, 2.5), (0.745, 0.13, 16, .07, AMBER, 3), (0.90, 0.24, 18, .05, WARM, 2), (0.12, 0.58, 17, .05, COOL, 1.6)):
        rod(s, 0.02, emit('bk', c, p * (0.25 if dark else 1)), None, ray(cam, u, v, d), cam.rotation_quaternion.to_euler())
    drops(cam, 0 if dark else 110, M['oil'], (0.006, 0.018), (0.3, 0.2, 1, 0.75)); dust(cam, 40 if dark else 110, 7.0, 15, (0.0015, 0.005), 1, 0.6, (0.5, 3) if dark else (1.2, 7))
    world((0.006, 0.010, 0.016) if dark else (0.012, 0.020, 0.030))

def valve(par, s=1.0, L=2.2, R=0.52):
    prof = [(0, -0.10), (R - 0.03, -0.10), (R, -0.07), (R, -0.015), (R - 0.05, 0.03)]
    for i in range(1, 15):
        t = i / 14; prof.append((0.085 + (R - 0.14) * (1 - t) ** 3.2, 0.03 + 0.85 * t ** 0.85))
    prof += [(0.085, L - 0.16), (0.07, L - 0.14), (0.07, L - 0.10), (0.085, L - 0.08), (0.085, L), (0, L)]
    lathe([(r * s, z * s) for r, z in prof], M['polish'], par, seg=128)

def port():
    cam = H['cam'] = camera((0.55, -9.1, 2.3), (0.02, 0, 0.0), 85, (0.30, -0.25, 0.10), 0.15)
    root = empty((-0.62, 0, 0.0), (0, D(7), 0))
    out = rrect(3.25, 2.5, 0.75, 16); inn = rrect(2.62, 1.86, 0.62, 16)
    body = extrude(out, -1.7, 0.22, M['alu'], root, (0, 0, 0), (R90, 0, 0), 0.035)
    lug = []
    for x, z in ((-1.55, 1.12), (1.62, 0.55), (1.45, -1.12), (-1.45, -1.2)):
        l = rod(0.27, 0.42, M['alu'], root, (x, -0.02, z), (R90, 0, 0), ch=0.035); cut(l, [rod(0.12, 1, None, root, (x, 0, z), (R90, 0, 0), ch=0)]); lug.append(l)
        tube(0.17, 0.12, 0.03, M['turned'], root, (x, -0.235, z), (R90, 0, 0), ch=0.004)
    cut(body, [extrude(inn, -1.45, 0.6, None, root, (0, 0, 0), (R90, 0, 0), 0)])
    # sloping port floor, seats and the dividing wall
    extrude([(-1.4, -1.0), (1.4, -1.0), (1.4, -0.62), (0.4, -0.50), (-0.4, -0.66), (-1.4, -0.80)], -1.5, -0.12, M['alu'], root, rot=(R90, 0, 0), bevel=0.06)
    pts = []
    for i in range(13):
        t = i / 12; pts.append((-0.02 + 0.16 * sin(t * 3.1) + 0.10 * (abs(t - .5) * 2) ** 3, -0.95 + 1.9 * t))
    wall = [(x - 0.075 - 0.22 * abs(2 * (i / 12) - 1) ** 3, z) for i, (x, z) in enumerate(pts)] + [(x + 0.075 + 0.22 * abs(2 * (i / 12) - 1) ** 3, z) for i, (x, z) in reversed(list(enumerate(pts)))]
    extrude(wall, -1.45, 0.05, M['alu'], root, rot=(R90, 0, 0), bevel=0.05)
    for x, y, z, a in ((-0.80, 0.52, -0.56, -13), (0.62, 0.62, -0.44, -5)):
        e = empty((x, y, z), (D(20), D(a), 0), root)
        valve(keep('valve', empty(par=e))); tube(0.62, 0.50, 0.12, M['turned'], e, (0, 0, -0.10), ch=0.02)
        lathe([(0.09, 1.02), (0.20, 1.02), (0.24, 1.10), (0.24, 1.5), (0.09, 1.5)], M['turned_dark'], e)
    # injector
    tip = Vector((0.86, -0.42, 0.36)); d = Vector((0.80, -0.30, 0.46)).normalized(); inj = empty(tip); inj.rotation_mode = 'QUATERNION'; inj.rotation_quaternion = d.to_track_quat('Z', 'Y')
    lathe([(0, 0.02), (0.05, 0.0), (0.085, 0.0), (0.10, 0.02), (0.10, 0.16), (0.155, 0.18), (0.155, 0.34)], M['polish'], inj)
    lathe([(0.12, 0.34), (0.19, 0.34), (0.215, 0.38), (0.215, 0.44), (0.19, 0.48), (0.215, 0.52), (0.215, 0.58), (0.18, 0.62), (0.12, 0.62)], M['black'], inj)
    lathe([(0.1, 0.62), (0.27, 0.62), (0.30, 0.65), (0.30, 1.18), (0.27, 1.21), (0.24, 1.24), (0.24, 1.36), (0.38, 1.40), (0.38, 1.9), (0.33, 1.95), (0.33, 3.2), (0, 3.2)], M['turned'], inj)
    extrude(rrect(0.62, 0.5, 0.08), 1.95, 2.7, M['black'], inj, bevel=0.03)
    nz = emit('noz', (1.0, 0.75, 0.45), 4); rod(0.03, 0.01, nz, inj, (0, 0, -0.004))
    # spray: mist cone and droplets
    aim = -d; rnd = random.Random(4); u = aim.orthogonal().normalized(); w = aim.cross(u); mist = emit('mist', (1.0, 0.80, 0.56), 1.5)
    for q_ in range(9):                                            # puffs leaving one after another: each grows out of the tip, as droplets on straight paths do
        bm = bmesh.new()
        for _ in range(1500):
            t = rnd.uniform(0.0, 0.34); r = abs(rnd.gauss(0, 0.13)); a = rnd.uniform(0, TAU); t = 1.55 * (1 - t)
            bmesh.ops.create_icosphere(bm, subdivisions=1, radius=rnd.uniform(0.0009, 0.0030), matrix=Matrix.Translation(aim * t + (u * cos(a) + w * sin(a)) * r * t + Vector((0, 0, -0.05 * t * t))))
        o = keep('spray', link(finish(from_bm(bm, 'spray'), mist), None, tip)); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
    g = N('cone'); tc = g.n('TexCoord'); sp = g.n('SeparateXYZ'); g.l(tc.outputs['Object'], sp.inputs[0]); z = sp.outputs[2]
    rr = g.math('SQRT', g.math('ADD', g.math('MULTIPLY', sp.outputs[0], sp.outputs[0]), g.math('MULTIPLY', sp.outputs[1], sp.outputs[1])))
    q = g.math('DIVIDE', rr, g.math('ADD', g.math('MULTIPLY', z, 0.26), 0.012)); f = g.math('POWER', g.rng(q, 1.0, 0.0, 0, 1), 1.6)
    f = g.math('MULTIPLY', f, g.rng(z, 1.6, 0.05, 0.0, 1.0)); f = g.math('MULTIPLY', f, g.rng(g.noise(slide(g, tc.outputs['Object'], 'sprayflow'), 5, 6, 0.65, 0.6), 0.3, 0.7, 0.25, 1.5))
    f = g.math('DIVIDE', f, g.math('ADD', g.math('MULTIPLY', z, 1.0), 0.18))
    em = g.n('Emission'); em.inputs[0].default_value = (1.0, 0.72, 0.42, 1); g.l(g.math('MULTIPLY', f, 4.0), em.inputs[1]); g.l(em.outputs[0], g.out.inputs['Volume']); g.t.nodes.remove(g.b)
    c = keep('cone', lathe([(0, 0), (0.02, 0), (0.50, 1.7), (0, 1.7)], g.m)); c.name = 'dust'; c.location = tip; c.rotation_mode = 'QUATERNION'; c.rotation_quaternion = aim.to_track_quat('Z', 'Y'); c.visible_shadow = False
    clutter(cam, M, 16, 12, 17, 9, (0.55, -0.1, 1.1, 1.1), 1.2); clutter(cam, M, 5, 12, 16, 10, (-0.1, -0.1, 0.1, 1.0), 1.2)
    H['bg'] = backdrop(cam, 26, [(0.72, 0.0, 0.40, AMBER, 0.55), (0.95, 0.75, 0.45, TEAL, 0.42), (0.02, 0.9, 0.35, TEAL, 0.32)])
    area((2.4, -2.4, 4.6), (-0.4, 0.3, 0), 520, AMBER, 0.9); spot((3.4, -3.4, 2.6), (-0.6, 0.6, -0.3), 1500, WARM, 26, 0.7, 0.25)
    area((-4.6, -4.0, 1.0), (-0.8, 0, 0), 90, COOL, 2.4); area((-2.5, 2.8, 3.4), (-0.6, 0, 0.8), 420, COOL, 1.2); point((-0.05, 0.35, 0.45), 16, AMBER, 0.12); point((-1.25, 0.2, 0.55), 13, WARM, 0.12); area((-0.9, -3.4, 1.9), (-0.7, 0.6, -0.4), 60, WARM, 0.8)
    drops(cam, 90, M['oil'], (0.006, 0.02), (0.05, 0.45, 0.62, 0.95), 4); dust(cam, 110, 7.5, 15, (0.0015, 0.005), 3, 0.7, (1.2, 7)); world()

def boremat():
    m = metal('bore', (0.42, 0.41, 0.40), (0.16, 0.32), 'ground', oil=0.7); t = m.node_tree; b = t.nodes['Principled BSDF']
    g = N.__new__(N); g.m, g.t, g.b = m, t, b
    tc = g.n('TexCoord'); sp = g.n('SeparateXYZ'); g.l(tc.outputs['Object'], sp.inputs[0]); an = g.math('MULTIPLY', g.math('ARCTAN2', sp.outputs[1], sp.outputs[0]), 2.0); hs = []
    for k in (0.55, -0.55):
        cb = g.n('CombineXYZ'); g.l(g.math('ADD', sp.outputs[2], g.math('MULTIPLY', an, k)), cb.inputs[0]); g.l(g.math('MULTIPLY', an, 0.03), cb.inputs[1]); hs.append(g.noise(cb.outputs[0], 55, 3, 0.8))
    bp = g.n('Bump'); bp.inputs['Strength'].default_value = 0.30; bp.inputs['Distance'].default_value = 0.01; g.l(g.math('ADD', hs[0], hs[1]), bp.inputs['Height']); g.l(bp.outputs[0], b.inputs['Normal'])
    return m

def piston(par, R=1.93, big=True, loc=(0, 0, 0)):
    """crown at z=0, skirt below; pin along X"""
    e = empty(loc, par=par); h = R * 1.45; k = R
    pr = [(0, -0.05 * k), (0.60 * k, -0.05 * k), (0.66 * k, -0.02 * k), (0.70 * k, 0.0), (0.965 * k, 0.0), (0.985 * k, -0.02 * k)]
    z = -0.13 * k
    for gh in (0.050, 0.050, 0.085):
        pr += [(0.985 * k, z), (0.90 * k, z), (0.90 * k, z - gh * k), (0.985 * k, z - gh * k)]; z -= (gh + 0.055) * k
    pr += [(0.99 * k, z - 0.02 * k), (0.985 * k, -h + 0.05 * k), (0.96 * k, -h), (0.80 * k, -h), (0.80 * k, z - 0.12 * k), (0, z - 0.12 * k)]
    b = lathe(pr, M['alu'] if not big else M['turned'], e, seg=128)
    cs = []
    if big:
        cs.append(tube(0.80 * k, 0.775 * k, 0.03 * k, None, e, (0, 0, 0), ch=0)); cs += [rod(0.05 * k, 0.03 * k, None, e, (0.86 * k * cos(a), 0.86 * k * sin(a), 0), ch=0) for a in (0.6, 2.54, -1.57)]
    else:
        cs.append(rod(0.235 * k, 3 * k, None, e, (0, 0, -0.86 * k), (0, R90, 0), ch=0))
        for s in (1, -1): cs.append(extrude(rrect(1.12 * k, 0.86 * k, 0.16 * k, cy=-1.02 * k), -0.30 * k, 0.30 * k, None, e, (s * 1.165 * k, 0, 0), (R90, 0, R90), 0))
    cut(b, cs); bv = b.modifiers.new('b', 'BEVEL'); bv.width = 0.012 * k; bv.segments = 2; bv.limit_method = 'ANGLE'; bv.angle_limit = D(40)
    z = -0.13 * k
    for gh in (0.050, 0.050, 0.085):
        tube(1.0 * k, 0.91 * k, gh * 0.72 * k, M['polish'] if gh < .06 else M['turned_dark'], e, (0, 0, z - gh * k / 2), ch=0.006 * k, seg=128); z -= (gh + 0.055) * k
    if not big:
        tube(0.225 * k, 0.13 * k, 1.5 * k, M['polish'], e, (0, 0, -0.86 * k), (0, R90, 0), ch=0.012 * k)
    return e

def bore():
    cam = H['cam'] = camera((0.0, -9.0, 4.4), (0.05, 0.1, 0.42), 55, (0.35, -0.35, 0.10), 0.16)
    liner = tube(2.42, 2.0, 5.0, boremat(), None, (0, 0, 0.6), seg=192, ch=0.05)
    cut(liner, [extrude(rrect(8, 6, 0.1), -4, 4, None, None, (0, -3.55, 0.6), bevel=0)]); extrude(rrect(12, 3.2, 0.3), -3.0, 3.2, M['alu'], None, (0, 4.0, 0), bevel=0.05)
    for sx in (1, -1): extrude(rrect(2.0, 5.0, 0.2), -2.4, 1.55, M['alu'], None, (sx * 3.45, 0.9, 0), bevel=0.06)
    for sx in (1, -1): hexbolt(0.2, M['turned'], None, (sx * 3.0, 0.2, 1.55))
    keep('piston', piston(None, 1.95, True))
    tip = Vector((0.62, 0.05, 1.02)); pl = empty(tip, (D(10), D(20), 0))
    lathe([(0, 0.0), (0.05, 0.0), (0.06, 0.03), (0.06, 0.12), (0.15, 0.20), (0.17, 0.30)], M['polish'], pl)
    th = [(0.20, 0.10), (0.30, 0.10)]
    for i in range(9): th += [(0.345, 0.14 + i * 0.075), (0.30, 0.18 + i * 0.075)]
    lathe(th + [(0.30, 0.84), (0.42, 0.86), (0.44, 0.90), (0.44, 0.98), (0.20, 0.98)], M['turned'], pl)
    extrude([(0.52 * cos(TAU * k / 6), 0.52 * sin(TAU * k / 6)) for k in range(6)], 0.98, 1.42, M['turned'], pl, bevel=0.035)
    lathe([(0.2, 1.42), (0.40, 1.42), (0.42, 1.46), (0.42, 1.60), (0.36, 1.64), (0.36, 3.4), (0, 3.4)], M['black'], pl)
    pipe([(0.27, 0, 0.12), (0.27, 0, -0.06), (0.17, 0, -0.16), (0.0, 0, -0.17)], 0.045, M['turned'], pl)
    hit = Vector((0.46, -0.05, 0.02)); rnd = random.Random(7)
    for k, (wd, st) in enumerate(((0.0075, 70), (0.0035, 38), (0.003, 30))):
        pts = [tip.lerp(hit + Vector((rnd.uniform(-.12, .12) * (k > 0), rnd.uniform(-.1, .1) * (k > 0), 0)), i / 27) + (Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-.4, .4))) * 0.026 if 0 < i < 27 else Vector()) for i in range(28)]
        cu = bpy.data.curves.new('arc', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = wd; s = cu.splines.new('POLY'); s.points.add(27)
        for a, p in zip(s.points, pts): a.co = (*p, 1)
        cu.materials.append(emit(f'arc{k}', (0.45, 0.66, 1.0), st)); keep('arc', link(bpy.data.objects.new('arc', cu)))
    # flame front rolling over the crown
    def flame(name, size, loc, build):
        g = N(name); g.t.nodes.remove(g.b); tc = g.n('TexCoord'); col, st = build(g, tc.outputs['Object']); em = g.n('Emission')
        g.l(col, em.inputs[0]) if not isinstance(col, tuple) else setattr(em.inputs[0], 'default_value', (*col, 1)); g.l(g.math('MULTIPLY', st, valnode(g, name + '_k', 1.0)), em.inputs[1]); g.l(em.outputs[0], g.out.inputs['Volume'])
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bmesh.ops.scale(bm, vec=size, verts=bm.verts); o = keep(name, link(finish(from_bm(bm, name), g.m), None, loc)); o.visible_shadow = False
    def fire(g, v):
        sp = g.n('SeparateXYZ'); g.l(v, sp.inputs[0]); x, y, z = sp.outputs
        z = g.math('ADD', z, 0.5); r = g.math('SQRT', g.math('ADD', g.math('MULTIPLY', x, x), g.math('MULTIPLY', y, y))); a = g.math('ARCTAN2', y, x)
        cb = g.n('CombineXYZ'); g.l(g.math('MULTIPLY', r, 1.1), cb.inputs[0]); g.l(g.math('MULTIPLY', g.math('SINE', a), 1.5), cb.inputs[1]); g.l(g.math('ADD', g.math('MULTIPLY', g.math('COSINE', a), 1.5), g.math('MULTIPLY', z, 1.6)), cb.inputs[2])
        n = g.noise(slide(g, cb.outputs[0], 'fireroll'), 2.6, 7, 0.62, 1.1); n2 = g.noise(slide(g, v, 'firelick'), 5.5, 6, 0.65, 1.4)
        q = g.math('SUBTRACT', g.math('ADD', g.math('MULTIPLY', n, 1.25), g.math('MULTIPLY', n2, 0.45)), g.math('ADD', g.math('MULTIPLY', r, valnode(g, 'fire_r', 0.36)), g.math('MULTIPLY', z, 0.62)))
        f = g.math('POWER', g.rng(q, 0.42, 0.78, 0, 1), 1.9); f = g.math('MULTIPLY', f, g.rng(z, 0.0, 0.05, 0, 1))
        c = g.mixc(g.rng(f, 0.15, 0.9, 0, 1), (1.0, 0.20, 0.02), (1.0, 0.58, 0.16)); c = g.mixc(g.rng(r, 0.55, 0.15, 0, 0.8), c, (0.55, 0.62, 1.0))
        return c, g.math('MULTIPLY', f, 5.2)
    def blue(g, v):
        sp = g.n('SeparateXYZ'); g.l(v, sp.inputs[0]); x, y, z = sp.outputs; r = g.math('SQRT', g.math('ADD', g.math('MULTIPLY', x, x), g.math('MULTIPLY', y, y)))
        q = g.math('DIVIDE', r, g.rng(z, -0.5, 0.5, 0.85, 0.12)); f = g.math('POWER', g.rng(q, 1, 0, 0, 1), 2.0); n = g.noise(v, 3.2, 6, 0.6, 1.0)
        return (0.16, 0.34, 1.0), g.math('MULTIPLY', g.math('MULTIPLY', f, g.rng(n, 0.35, 0.65, 0.1, 1.4)), 0.7)
    flame('fire', (3.3, 2.9, 1.0), (0.10, -0.12, 0.47), fire); flame('blue', (2.0, 1.8, 1.05), (0.48, 0.0, 0.52), blue)
    keep('P', point((0.5, -0.05, 0.30), 15, (0.36, 0.56, 1.0), 0.06)); keep('P', point((-0.35, -0.35, 0.30), 34, (1.0, 0.34, 0.06), 0.25)); keep('P', point((0.95, -0.4, 0.28), 16, (1.0, 0.36, 0.07), 0.2))
    area((-6.0, -2.4, 3.2), (-0.8, -0.6, 0), 330, COOL, 1.6); area((5.0, -3.5, 4.0), (0.6, 0, 0.6), 210, AMBER, 1.0); area((0, -7, -1.5), (0, -1.5, -1), 75, WARM, 2.5)
    drops(cam, 130, M['oil'], (0.008, 0.028), (0.18, 0.42, 0.85, 0.75), 5); dust(cam, 60, 6.5, 11, (0.002, 0.006), 4, 0.8, (1.5, 9)); world()

def crank():
    cam = H['cam'] = camera((-9.6, -10.6, 2.1), (-0.35, 0.0, 0.60), 72, (-1.9, -0.9, 1.0), 0.20)
    L, r, gap = 1.85, 0.46, 1.42; th = (0.5, 0.5 + math.pi, 0.5 + math.pi, 0.5); a0 = 0.35
    rod(0.24, gap * 4 + 2.6, M['turned'], None, (-0.35, 0, 0), (0, R90, 0))
    for i in range(4):
        x = (i - 1.5) * gap; t = th[i] + a0; c = Vector((x, r * sin(t), r * cos(t)))
        for dx in (-0.36, 0.36):
            pts = []
            for k in range(40):                                    # counterweight: fan below, throat, nose round the pin
                a = TAU * k / 40; ca = cos(a); rad = 0.80 if ca < -0.15 else 0.40 + 0.35 * max(0, ca) ** 0.7
                if -0.15 <= ca < 0.25: rad = 0.44
                pts.append((rad * sin(a), rad * ca + (r * 0.0)))
            extrude(pts, -0.10, 0.10, M['cast'], keep('web', empty((x + dx, 0, 0), (-t, 0, 0))), rot=(R90, 0, R90), bevel=0.035, seg=4); H.setdefault('webt', []).append(th[i])
        keep('pin', rod(0.21, 0.70, M['polish'], None, c, (0, R90, 0))); H.setdefault('pint', []).append((x, th[i]))
        for side in (1, -1):
            b = D(40) * side; ax = Vector((0, -sin(b), cos(b))); xo = x - 0.13 * side
            pin = Vector((0, c.y, c.z)); al = pin.dot(ax); perp = pin - ax * al; Hh = al + math.sqrt(max(L * L - perp.length_squared, 0.01)); top = ax * Hh
            v = (top - pin).normalized(); R = Matrix((Vector((1, 0, 0)), v.cross(Vector((1, 0, 0))), v)).transposed()
            e = keep('con', empty((xo, pin.y, pin.z))); e.rotation_euler = R.to_euler(); H.setdefault('cont', []).append((xo, th[i], b))
            out = [(-0.30, -0.02), (-0.27, 0.16), (-0.15, 0.34), (-0.115, 0.7), (-0.10, L - 0.34), (-0.16, L - 0.16), (-0.19, L)]
            arc = [(0.19 * cos(math.pi - math.pi * k / 10), L + 0.19 * sin(math.pi * k / 10)) for k in range(1, 10)]
            ol = out + arc + [(-px, py) for px, py in reversed(out)]
            bdy = extrude(ol, -0.085, 0.085, M['steel'], e, rot=(R90, 0, R90), bevel=0.018)
            rec = [(-0.055, 0.62), (0.055, 0.62), (0.042, L - 0.40), (-0.042, L - 0.40)]
            cut(bdy, [extrude(rec, 0.045, 0.2, None, e, rot=(R90, 0, R90), bevel=0), extrude(rec, -0.2, -0.045, None, e, rot=(R90, 0, R90), bevel=0), rod(0.215, 1, None, e, rot=(0, R90, 0), ch=0)])
            cap = extrude([(0.30 * cos(-math.pi * k / 16), 0.30 * sin(-math.pi * k / 16)) for k in range(17)], -0.085, 0.085, M['steel'], e, (0, 0, -0.03), (R90, 0, R90), 0.018); cut(cap, [rod(0.215, 1, None, e, rot=(0, R90, 0), ch=0)])
            for sy in (-1, 1): hexbolt(0.05, M['turned'], e, (0, sy * 0.27, -0.13), (math.pi, 0, 0)); rod(0.055, 0.30, M['steel'], e, (0, sy * 0.265, -0.0))
            p = piston(None, 0.62, False, (0, 0, 0)); p.location = Vector((xo, 0, 0)) + top + ax * 0.86 * 0.62; p.rotation_euler = (b, 0, 0); keep('pist', p)
    for i in range(5):                                              # main caps and bulkheads
        x = (i - 2) * gap; tube(0.40, 0.25, 0.24, M['alu'], None, (x, 0, 0), (0, R90, 0)); extrude(rrect(1.25, 0.9, 0.12, cy=-0.52), -0.13, 0.13, M['alu'], None, (x, 0, 0), (R90, 0, R90), 0.04)
        for sy in (-1, 1): hexbolt(0.075, M['turned'], None, (x, sy * 0.45, -0.08))
    for y, s in ((-1.30, 1), (1.30, -1)):                          # block rails
        rl = extrude(rrect(7.6, 0.44, 0.12), -1.9, -0.80, M['alu'], None, (0.35, y, 0), bevel=0.035); xs = [-3.2 + k * 0.92 for k in range(8)]
        cut(rl, [rod(0.085, 0.6, None, None, (0.35 + x, y, -0.80), ch=0) for x in xs])
        for x in xs: tube(0.13, 0.086, 0.02, M['turned'], None, (0.35 + x, y, -0.79), ch=0.004)
    for x in (-2.3, -0.4, 1.6, 3.2): extrude(rrect(0.16, 0.9, 0.05), -0.12, 0.0, M['alu'], None, (x, -1.52, -1.15), (R90, 0, 0), 0.03)
    keep('gA', gear(0.92, 34, 0.46, M['steel'], None, (-3.75, 0, 0), (0, R90, 0), 0.32, M['cast'], 6, 0.30, 0.74)[1]); keep('gB', gear(0.55, 20, 0.40, M['steel'], None, (-3.75, 0.55, -1.38), (0, R90, 0), -0.5, M['cast'], 0)[1])
    clutter(cam, M, 22, 18.5, 26, 12, (-0.05, -0.1, 1.05, 0.7), 1.7)
    H['bg'] = backdrop(cam, 40, [(0.62, 0.05, 0.42, AMBER, 0.50), (0.10, 0.35, 0.40, TEAL, 0.45), (0.98, 0.55, 0.35, TEAL, 0.40)])
    area((3.4, 2.6, 6.2), (0.2, 0, 0.6), 1000, AMBER, 1.0); area((-4.6, -5.5, 5.2), (-0.6, -0.4, 0.8), 430, WARM, 1.0); area((-6.0, 3.4, 2.2), (-0.8, 0, 0.8), 950, COOL, 1.4); area((4.5, -6.5, 0.2), (0.8, -0.5, 0.4), 110, COOL, 2.5)
    rnd = random.Random(3)
    for _ in range(70):                                             # oil thrown off the crank
        s_ = rnd.uniform(0.008, 0.026); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=s_); keep('fly', link(finish(from_bm(bm, 'fly'), M['oil'])))
        H.setdefault('flyv', []).append((Vector((rnd.uniform(-2.4, 2.2), rnd.gauss(0, .25), rnd.uniform(.1, .5))), Vector((rnd.gauss(0, .02), rnd.gauss(0, .10), rnd.uniform(.06, .20))), rnd.uniform(0, 26)))
    drops(cam, 120, M['oil'], (0.008, 0.024), (0.05, 0.35, 0.9, 0.95), 6); dust(cam, 130, 11, 22, (0.002, 0.007), 5, 0.7, (1.2, 8)); world()

def turbo(loc=(0, 0, 0), sc_=1.0, spin=0.0, blades=9, detail=True):
    """compressor wheel facing -Y"""
    root = empty(loc, (R90, 0, 0)); root.scale = (sc_,) * 3; RO, RI = 2.08, 1.50
    ring = extrude([(RO * cos(TAU * k / 160), RO * sin(TAU * k / 160)) for k in range(160)], -0.22, 0.12, M['alu'], root, bevel=0.035)
    hol = [rod(0.125 if detail else 0.12, 2, None, root, (1.80 * cos(TAU * (k + .5) / 18), 1.80 * sin(TAU * (k + .5) / 18), 0), ch=0) for k in range(18)]
    cut(ring, [rod(RI, 2, None, root, seg=160, ch=0)] + hol)
    lathe([(RI + 0.002, 0.10), (RI + 0.002, -0.02), (RI - 0.05, -0.05), (RI - 0.05, -1.0), (0, -1.0)], M['turned'], root, seg=160, cap=False)
    tube(RI + 0.055, RI - 0.01, 0.05, M['polish'], root, (0, 0, 0.115), seg=160, ch=0.012)
    w = empty((0, 0, 0), (0, 0, spin), root)
    lathe([(1.40, -0.78), (0.95, -0.72), (0.62, -0.56), (0.44, -0.33), (0.37, -0.08), (0.355, 0.10), (0.33, 0.13), (0, 0.13)], M['turned'], w, seg=128)
    for k in range(blades):
        a0 = TAU * k / blades; bm = bmesh.new(); nu, nw = 26, 18; gr = []
        for j in range(nw + 1):
            q = j / nw; row = []
            for i in range(nu + 1):
                u = i / nu; rr = 0.34 + (1.435 - 0.34) * u; a = a0 - 0.95 * u ** 1.25 - 1.25 * q ** 0.9 * (1 - 0.25 * u)
                z = 0.08 - 0.02 * u - 0.10 * sin(u * 3.0) - q * (0.62 - 0.08 * (1 - u))
                row.append(bm.verts.new((rr * cos(a), rr * sin(a), z)))
            gr.append(row)
        for j in range(nw):
            for i in range(nu): bm.faces.new((gr[j][i], gr[j][i + 1], gr[j + 1][i + 1], gr[j + 1][i]))
        o = link(finish(from_bm(bm, 'blade'), M['blade'], angle=60), w); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = 0.034; s.offset = 0; b = o.modifiers.new('b', 'BEVEL'); b.width = 0.009; b.segments = 2; b.angle_limit = D(50)
    lathe([(0.36, 0.13), (0.345, 0.165), (0.30, 0.175), (0.285, 0.15), (0.25, 0.15), (0.235, 0.20), (0.17, 0.215), (0.16, 0.20), (0.15, 0.05), (0, 0.05)], M['turned'], w, seg=96)
    tube(0.275, 0.262, 0.012, M['black'], w, (0, 0, 0.158), ch=0.002)
    return root, keep('turbo', w)

def wheel():
    M['blade'] = metal('blade', (0.50, 0.485, 0.47), (0.16, 0.30), 'ground', oil=0.15, bump=0.5, grime=0.3)
    cam = H['cam'] = camera((0, -12.0, 0), (0, 0, 0), 69, (0, -0.10, 0), 0.20, shift=(0, 0)); H['ring'] = turbo((0, 0, 0), 0.80, 0.25)[0]
    H['bg'] = backdrop(cam, 20, [(0.90, 0.02, 0.38, AMBER, 0.42), (0.05, 0.75, 0.42, TEAL, 0.38), (0.98, 0.85, 0.3, TEAL, 0.25)])
    area((4.4, -3.0, 3.6), (0, 0, 0), 900, AMBER, 1.4); area((-4.8, -3.0, -2.2), (-0.3, 0, 0), 620, COOL, 1.8); area((-3.6, -2.6, 4.4), (0, 0, 0), 420, WARM, 1.2); area((-2.6, -6.5, 3.4), (0, 0, 0), 230, WARM, 1.3); area((0.4, -2.2, 0.2), (0.1, 0, 0), 9, WARM, 0.3)
    drops(cam, 30, M['oil'], (0.004, 0.010), (0.25, 0.1, 0.75, 0.9), 8); dust(cam, 90, 9, 17, (0.0015, 0.005), 7, 0.6, (1.0, 6)); world()

def tunnel():
    M['blade'] = metal('blade', (0.40, 0.36, 0.33), (0.18, 0.34), 'ground', oil=0.1, bump=0.5)
    cam = H['cam'] = camera((0.15, 0, 0.35), (0.35, 10, 0.55), 21, 7.0, 0.30, roll=D(-4)); Y = 15.0
    turbo((0.9, Y, 1.15), 1.05, 0.4, detail=False); tube(2.75, 2.15, 1.3, M['hot'], None, (0.9, Y + 0.5, 1.15), (R90, 0, 0), ch=0.12)
    pipe([(3.2, Y + 0.4, 0.6), (4.0, Y - 0.4, 2.2), (3.0, Y - 1, 4.2), (0.4, Y, 4.6)], 0.62, M['hot'])
    def flanged(pts, r, m, n=5):
        pipe(pts, r, m); P = [Vector(p) for p in pts]
        for k in range(len(P) - 1):
            for t in ((0.0, 0.5) if n > 3 else (0.5,)):
                a = P[k].lerp(P[k + 1], t); d = (P[min(k + 1, len(P) - 1)] - P[max(k - (t == 0), 0)]).normalized()
                e = empty(a); e.rotation_mode = 'QUATERNION'; e.rotation_quaternion = d.to_track_quat('Z', 'Y')
                for o in (-0.09, 0.09): tube(r * 1.17, r * 0.99, 0.10, M['turned_dark'], e, (0, 0, o), ch=0.02)
                for j in range(8): hexbolt(r * 0.075, M['turned'], e, (r * 1.10 * cos(TAU * j / 8), r * 1.10 * sin(TAU * j / 8), 0.14))
    flanged([(-0.75, 1.0, -1.45), (-0.55, 4.0, -1.35), (0.0, 8.0, -1.1), (0.6, 12.5, -0.6)], 0.50, M['hot']); flanged([(1.35, 1.0, -1.65), (1.45, 4.0, -1.5), (1.5, 8.0, -1.15), (1.4, 12.5, -0.6)], 0.42, M['hot'])
    flanged([(-3.4, 1.5, 3.1), (-2.0, 5.0, 2.95), (-1.0, 9.0, 2.6), (-0.6, 13.0, 2.2)], 0.48, M['cast']); flanged([(-1.2, 2.2, 3.4), (0.9, 5.2, 3.5), (3.2, 8.5, 3.1), (3.3, 13.0, 1.8)], 0.52, M['hot'])
    flanged([(1.2, 1.2, 3.0), (3.2, 4.0, 3.3), (4.1, 8.0, 2.3), (3.6, 13.0, 0.5)], 0.40, M['cast']); flanged([(4.4, 2.0, 3.4), (4.8, 6.0, 2.6), (4.2, 12.0, 1.2)], 0.34, M['turned_dark'], 3)
    for sd in (-1, 1):                                              # two banks of valve stems
        for k in range(8):
            y = 2.6 + k * 1.35; bx = Vector((0.45 + sd * 1.45, y, -1.55 + k * 0.09)); tp = Vector((0.45 + sd * 3.0, y + 0.1, 1.25 + k * 0.03)); d = (tp - bx).normalized(); e = empty(bx); e.rotation_mode = 'QUATERNION'; e.rotation_quaternion = d.to_track_quat('Z', 'Y'); Ln = (tp - bx).length
            rod(0.062, Ln, M['polish'], e, (0, 0, Ln / 2)); lathe([(0, 0), (0.34, 0), (0.36, 0.03), (0.36, 0.09), (0.22, 0.13), (0.20, 0.26), (0.13, 0.30), (0.10, 0.42), (0, 0.42)], M['turned_dark'], e)
            spring(0.17, 0.85, 6, 0.030, M['steel'], e, (0, 0, Ln - 1.05)); lathe([(0, 0), (0.24, 0), (0.26, 0.03), (0.26, 0.10), (0.16, 0.14), (0.16, 0.30), (0, 0.30)], M['turned'], e, (0, 0, Ln - 0.18)); tube(0.24, 0.07, 0.07, M['turned'], e, (0, 0, Ln - 1.08))
        for z, x in ((-1.75, 1.55), (1.45, 3.15)):
            rl = extrude(rrect(0.55, 0.26, 0.06), -13.5, -1.2, M['cast'], None, (0.45 + sd * x, 0, z), (R90, 0, 0), 0.03)
            for k in range(14): hexbolt(0.07, M['turned'], None, (0.45 + sd * x, 1.8 + k * 0.9, z + 0.13))
        extrude(rrect(0.2, 3.4, 0.05), -14, -0.6, M['cast'], None, (0.45 + sd * 4.3, 0, 0.2), (R90, 0, 0), 0.03)
        for k in range(9): extrude(rrect(0.35, 3.6, 0.1), -0.12, 0.12, M['alu'], None, (0.45 + sd * 4.1, 1.6 + k * 1.5, 0.2), (R90, 0, 0), 0.04)
    for k in range(9): extrude(rrect(3.4, 0.24, 0.06), -0.10, 0.10, M['cast'], None, (0.45, 2.0 + k * 1.35, -1.95 + k * 0.06), (R90, 0, 0), 0.03)
    for k in range(10): extrude(rrect(9.5, 0.5, 0.1), -0.25, 0.25, M['cast'], None, (0.45, 1.0 + k * 1.5, 5.0), (R90, 0, 0), 0.04)
    for x in (-2.6, 0.2, 2.9): extrude(rrect(0.4, 0.5, 0.08), -15, 0.5, M['alu'], None, (0.45 + x, 0, 4.7), (R90, 0, 0), 0.04)
    # exhaust: glowing gas low in the tunnel, streaming to the turbine
    g = N('gas'); g.t.nodes.remove(g.b); tc = g.n('TexCoord'); v = tc.outputs['Object']; sp = g.n('SeparateXYZ'); g.l(v, sp.inputs[0]); x, y, z = sp.outputs
    mp = g.n('Mapping'); g.l(v, mp.inputs[0]); mp.inputs['Scale'].default_value = (1.0, 0.28, 1.0); H['gasflow'] = mp.inputs['Location']; n = g.noise(mp.outputs[0], 0.9, 7, 0.62, 1.2)
    low = g.rng(z, 0.3, -2.0, 0, 1); far = g.rng(y, 0.0, 6.0, 0.25, 1.0); f = g.math('MULTIPLY', g.math('POWER', g.rng(n, 0.40, 0.72, 0, 1), 1.5), g.math('MULTIPLY', low, far))
    veil = g.math('MULTIPLY', g.rng(y, -6.0, 6.5, 0.0, 1.0), 0.010)
    em = g.n('Emission'); g.l(g.mixc(g.rng(f, 0.0, 0.5, 0, 1), (1.0, 0.40, 0.14), (1.0, 0.24, 0.03)), em.inputs[0]); g.l(g.math('ADD', g.math('MULTIPLY', f, 0.42), veil), em.inputs[1]); g.l(em.outputs[0], g.out.inputs['Volume'])
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bmesh.ops.scale(bm, vec=(10, 13.6, 7), verts=bm.verts); link(finish(from_bm(bm, 'gas'), g.m), None, (0.45, 8.2, 0.6)).visible_shadow = False
    H['bg'] = backdrop(cam, 24, [(0.60, 0.36, 0.36, (1.0, 0.72, 0.46), 1.9), (0.5, 0.05, 0.6, TEAL, 0.35)])
    area((-1.6, Y - 3.0, 0.2), (0.9, Y, 1.0), 420, AMBER, 1.0); area((3.8, Y - 3.0, 2.4), (0.9, Y, 1.0), 360, WARM, 1.0); area((3.5, Y + 2, 4.5), (0.5, 8, 0), 1300, WARM, 1.5); area((-3.0, Y + 1, 4.0), (0, 7, 0), 900, WARM, 1.5)
    for y in (3.5, 7.0, 10.5): point((-1.9, y, -1.2), 95, (1.0, 0.33, 0.07), 0.4); point((2.9, y, -1.2), 95, (1.0, 0.33, 0.07), 0.4); point((0.4, y, -0.2), 26, AMBER, 0.4)
    area((-1.5, -2.0, 3.0), (0, 5, 0), 420, COOL, 2.0); area((3.0, -1.5, 1.0), (1, 5, 0), 90, WARM, 1.5)
    dust(cam, 150, 3.0, 13, (0.002, 0.007), 6, 1.0, (1.5, 8)); world((0.010, 0.010, 0.012))

