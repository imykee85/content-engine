"""Engine modelling kit for the Eclipse Race Ad: machined metal, lathe and boolean parts, haze, dust, lights (Cycles)."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, Euler, Quaternion
TAU = math.tau; D = math.radians; cos, sin = math.cos, math.sin
AMBER, WARM, COOL, TEAL = (1.0, 0.60, 0.30), (1.0, 0.84, 0.66), (0.42, 0.68, 1.0), (0.075, 0.20, 0.29)

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.context.scene

def link(o, par=None, loc=None, rot=None, scale=None):
    bpy.context.scene.collection.objects.link(o)
    if par: o.parent = par
    if loc is not None: o.location = loc
    if rot is not None: o.rotation_euler = rot
    if scale is not None: o.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale
    return o

def empty(loc=(0, 0, 0), rot=(0, 0, 0), par=None):
    return link(bpy.data.objects.new('e', None), par, loc, rot)

# ------------------------------------------------------------------ materials
class N:
    def __init__(s, name):
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree
        s.out = s.t.nodes['Material Output']; s.b = s.t.nodes.get('Principled BSDF')
    def n(s, kind, **kw):
        x = s.t.nodes.new('ShaderNode' + kind)
        for k, v in kw.items():
            if k.startswith('i_'): x.inputs[k[2:].replace('_', ' ')].default_value = v
            else: setattr(x, k, v)
        return x
    def l(s, a, b): s.t.links.new(a, b)
    def math(s, op, a, b=0.0, clamp=False):
        x = s.n('Math', operation=op, use_clamp=clamp)
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)): x.inputs[i].default_value = v
            else: s.l(v, x.inputs[i])
        return x.outputs[0]
    def rng(s, v, a, b, c, d):
        x = s.n('MapRange'); s.l(v, x.inputs[0])
        for i, k in enumerate((a, b, c, d)): x.inputs[i + 1].default_value = k
        return x.outputs[0]
    def noise(s, vec, scale, detail=4.0, rough=0.55, dist=0.0):
        x = s.n('TexNoise'); s.l(vec, x.inputs['Vector'])
        x.inputs['Scale'].default_value = scale; x.inputs['Detail'].default_value = detail
        x.inputs['Roughness'].default_value = rough; x.inputs['Distortion'].default_value = dist
        return x.outputs[0]
    def mixc(s, f, a, b):
        x = s.n('Mix', data_type='RGBA')
        s.l(f, x.inputs[0]) if not isinstance(f, (int, float)) else setattr(x.inputs[0], 'default_value', f)
        for i, v in ((6, a), (7, b)):
            if isinstance(v, tuple): x.inputs[i].default_value = (*v[:3], 1)
            else: s.l(v, x.inputs[i])
        return x.outputs[2]

def metal(name, base, rough=(0.18, 0.42), kind='cast', scale=1.0, oil=0.5, edge=0.6, bump=1.0, grime=0.6, tint=(1, 1, 1)):
    """Machined or cast metal: stains, scratches, worn bright edges, oil film. kind: cast | turned | brushed | ground."""
    g = N(name); tc = g.n('TexCoord'); v = tc.outputs['Object']
    big = g.noise(v, 1.3 * scale, 6, 0.6, 0.6); mid = g.noise(v, 9 * scale, 5, 0.6); fine = g.noise(v, 70 * scale, 3, 0.6)
    mp = g.n('Mapping'); g.l(v, mp.inputs[0]); mp.inputs['Scale'].default_value = (2.5, 95, 2.5) if kind != 'turned' else (30, 30, 30)
    scr = g.noise(mp.outputs[0], 2.0 * scale, 6, 0.75)
    if kind == 'turned':                                       # lathe rings around local Z
        sp = g.n('SeparateXYZ'); g.l(v, sp.inputs[0])
        r = g.math('SQRT', g.math('ADD', g.math('MULTIPLY', sp.outputs[0], sp.outputs[0]), g.math('MULTIPLY', sp.outputs[1], sp.outputs[1])))
        cb = g.n('CombineXYZ'); g.l(r, cb.inputs[0]); g.l(sp.outputs[2], cb.inputs[1])
        scr = g.noise(cb.outputs[0], 60 * scale, 4, 0.8)
    # worn edges: shading normal against a rounded one
    bv = g.n('Bevel', samples=6); bv.inputs['Radius'].default_value = 0.018 / max(scale, 0.2)
    geo = g.n('NewGeometry'); vm = g.n('VectorMath', operation='DOT_PRODUCT'); g.l(bv.outputs[0], vm.inputs[0]); g.l(geo.outputs['Normal'], vm.inputs[1])
    e = g.rng(vm.outputs['Value'], 0.995, 0.86, 0.0, 1.0)
    e = g.math('MULTIPLY', e, g.rng(mid, 0.35, 0.62, 0.25, 1.0), True)
    dark = tuple(c * (1 - grime) * t for c, t in zip(base, (1.0, 0.93, 0.85)))
    col = g.mixc(g.rng(big, 0.36, 0.62, 0, 1), dark, tuple(c * t for c, t in zip(base, tint)))
    col = g.mixc(g.math('MULTIPLY', g.rng(scr, 0.45, 0.75, 0, 1), 0.35), col, tuple(min(1, c * 1.5) for c in base))
    col = g.mixc(g.math('MULTIPLY', e, edge), col, tuple(min(1, 0.25 + c * 1.3) for c in base))
    g.l(col, g.b.inputs['Base Color'])
    g.b.inputs['Metallic'].default_value = 1.0
    rr = g.math('ADD', g.rng(big, 0.3, 0.7, rough[0], rough[1]), g.math('MULTIPLY', g.math('SUBTRACT', scr, 0.5), 0.28), True)
    rr = g.math('SUBTRACT', rr, g.math('MULTIPLY', e, 0.10), True)
    g.l(rr, g.b.inputs['Roughness'])
    if kind in ('turned', 'brushed'):
        g.b.inputs['Anisotropic'].default_value = 0.55
        tg = g.n('Tangent', direction_type='RADIAL', axis='Z'); g.l(tg.outputs[0], g.b.inputs['Tangent'])
    h = {'cast': g.math('ADD', g.math('MULTIPLY', fine, 0.7), g.math('MULTIPLY', mid, 0.9)),
         'turned': g.math('MULTIPLY', scr, 0.35), 'brushed': g.math('MULTIPLY', scr, 0.35),
         'ground': g.math('ADD', g.math('MULTIPLY', scr, 0.25), g.math('MULTIPLY', fine, 0.12))}[kind]
    bp = g.n('Bump'); bp.inputs['Strength'].default_value = 0.30 * bump; bp.inputs['Distance'].default_value = 0.012 / max(scale, 0.2)
    g.l(h, bp.inputs['Height']); g.l(bv.outputs[0], bp.inputs['Normal']); g.l(bp.outputs[0], g.b.inputs['Normal'])
    if oil:
        g.l(g.math('MULTIPLY', g.rng(big, 0.46, 0.60, 0, 1), oil), g.b.inputs['Coat Weight'])
        g.b.inputs['Coat Roughness'].default_value = 0.05; g.b.inputs['Coat Tint'].default_value = (1.0, 0.86, 0.62, 1)
    return g.m

def emit(name, color, strength):
    g = N(name); g.b.inputs['Base Color'].default_value = (0, 0, 0, 1)
    g.b.inputs['Emission Color'].default_value = (*color, 1); g.b.inputs['Emission Strength'].default_value = strength; return g.m

def oilmat():
    g = N('oil'); b = g.b; b.inputs['Base Color'].default_value = (0.55, 0.26, 0.05, 1); b.inputs['Roughness'].default_value = 0.03
    b.inputs['Transmission Weight'].default_value = 0.85; b.inputs['IOR'].default_value = 1.47; return g.m

def library():
    M = {}
    M['steel'] = metal('steel', (0.36, 0.345, 0.33), (0.20, 0.42), 'ground')
    M['cast'] = metal('cast', (0.13, 0.125, 0.12), (0.34, 0.55), 'cast', oil=0.9, grime=0.65)
    M['alu'] = metal('alu', (0.56, 0.545, 0.52), (0.26, 0.46), 'cast', oil=0.5, bump=0.8, grime=0.45)
    M['turned'] = metal('turned', (0.56, 0.545, 0.53), (0.14, 0.30), 'turned', oil=0.25, grime=0.35)
    M['turned_dark'] = metal('turned_dark', (0.16, 0.155, 0.15), (0.22, 0.42), 'turned', oil=0.6)
    M['polish'] = metal('polish', (0.66, 0.645, 0.62), (0.05, 0.16), 'ground', oil=0.2, grime=0.25, bump=0.4)
    M['black'] = metal('black', (0.035, 0.034, 0.034), (0.30, 0.50), 'ground', oil=0.7, edge=0.9)
    M['hot'] = metal('hot', (0.24, 0.18, 0.145), (0.30, 0.50), 'cast', oil=0.1, grime=0.5, tint=(1.0, 0.86, 0.74))
    M['oil'] = oilmat()
    return M

# ------------------------------------------------------------------ geometry
def finish(o, mat, bevel=0.0, seg=3, angle=32):
    if mat: o.data.materials.append(mat)
    if bevel:
        b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = seg; b.limit_method = 'ANGLE'; b.angle_limit = D(angle)
        b.miter_outer = 'MITER_ARC'; b.use_clamp_overlap = True
    for p in o.data.polygons: p.use_smooth = True
    try: o.data.set_sharp_from_angle(angle=D(angle))
    except Exception: pass
    return o

def bake(o, angle=32):
    """apply modifiers"""
    dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me
    for p in me.polygons: p.use_smooth = True
    me.set_sharp_from_angle(angle=D(angle)); return o

def from_bm(bm, name='m'):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return bpy.data.objects.new(name, me)

def lathe(prof, mat, par=None, loc=(0, 0, 0), rot=(0, 0, 0), seg=96, bevel=0.0, smooth=32, cap=True):
    """profile [(radius, z), ...] turned about Z"""
    bm = bmesh.new(); rings = []
    for r, z in prof:
        if r < 1e-6: rings.append([bm.verts.new((0, 0, z))])
        else: rings.append([bm.verts.new((r * cos(TAU * k / seg), r * sin(TAU * k / seg), z)) for k in range(seg)])
    for a, b in zip(rings, rings[1:]):
        for k in range(seg):
            j = (k + 1) % seg
            if len(a) == 1 and len(b) == 1: continue
            if len(a) == 1: bm.faces.new((a[0], b[j], b[k]))
            elif len(b) == 1: bm.faces.new((a[k], a[j], b[0]))
            else: bm.faces.new((a[k], a[j], b[j], b[k]))
    if cap and len(rings[0]) > 1 and prof[0] != prof[-1]: bm.faces.new(rings[0][::-1])
    if cap and len(rings[-1]) > 1 and prof[0] != prof[-1]: bm.faces.new(rings[-1])
    if prof[0] == prof[-1]: bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    return link(finish(from_bm(bm, 'lathe'), mat, bevel, angle=smooth), par, loc, rot)

def rod(r, h, mat, par=None, loc=(0, 0, 0), rot=(0, 0, 0), seg=64, ch=None):
    c = ch if ch is not None else min(r, h) * 0.12
    return lathe([(0, -h / 2), (r - c, -h / 2), (r, -h / 2 + c), (r, h / 2 - c), (r - c, h / 2), (0, h / 2)], mat, par, loc, rot, seg)

def tube(ro, ri, h, mat, par=None, loc=(0, 0, 0), rot=(0, 0, 0), seg=96, ch=0.02):
    return lathe([(ri + ch, -h / 2), (ro - ch, -h / 2), (ro, -h / 2 + ch), (ro, h / 2 - ch), (ro - ch, h / 2), (ri + ch, h / 2), (ri, h / 2 - ch),
                  (ri, -h / 2 + ch), (ri + ch, -h / 2)], mat, par, loc, rot, seg)

def extrude(pts, z0, z1, mat, par=None, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0.02, steps=1, twist=0.0, seg=3):
    bm = bmesh.new(); L = []
    for s in range(steps + 1):
        t = s / steps; a = twist * (t - 0.5); c, d = cos(a), sin(a)
        L.append([bm.verts.new((x * c - y * d, x * d + y * c, z0 + (z1 - z0) * t)) for x, y in pts])
    n = len(pts)
    for a, b in zip(L, L[1:]):
        for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(L[0][::-1]); bm.faces.new(L[-1])
    return link(finish(from_bm(bm, 'ext'), mat, bevel, seg), par, loc, rot)

def rrect(w, h, r, n=10, cx=0, cy=0):
    out = []
    for k, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        for i in range(n + 1):
            a = TAU / 4 * (k + i / n); out.append((cx + sx * (w / 2 - r) + r * cos(a), cy + sy * (h / 2 - r) + r * sin(a)))
    return out

def cut(o, cutters, keep=False):
    """boolean difference, applied before the bevel"""
    mods = [(m.width, m.segments) for m in o.modifiers if m.type == 'BEVEL']; o.modifiers.clear()
    for c in cutters:
        m = o.modifiers.new('x', 'BOOLEAN'); m.object = c; m.operation = 'DIFFERENCE'; m.solver = 'EXACT'
    bpy.context.view_layer.update(); bake(o)
    for c in cutters:
        if not keep: bpy.data.objects.remove(c)
    if mods:
        b = o.modifiers.new('b', 'BEVEL'); b.width, b.segments = mods[0]; b.limit_method = 'ANGLE'; b.angle_limit = D(35); b.miter_outer = 'MITER_ARC'
    return o

def pipe(pts, r, mat, par=None, res=16, cyclic=False):
    cu = bpy.data.curves.new('pipe', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 10; cu.resolution_u = res; cu.use_fill_caps = True
    s = cu.splines.new('BEZIER'); s.bezier_points.add(len(pts) - 1)
    for b, p in zip(s.bezier_points, pts): b.co = p; b.handle_left_type = b.handle_right_type = 'AUTO'
    s.use_cyclic_u = cyclic
    cu.materials.append(mat); return link(bpy.data.objects.new('pipe', cu), par)

def spring(r, h, turns, wire, mat, par=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    cu = bpy.data.curves.new('spr', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = wire; cu.bevel_resolution = 6
    n = int(turns * 40); s = cu.splines.new('POLY'); s.points.add(n)
    for i in range(n + 1):
        a = TAU * turns * i / n; s.points[i].co = (r * cos(a), r * sin(a), h * i / n, 1)
    cu.materials.append(mat); return link(bpy.data.objects.new('spr', cu), par, loc, rot)

def hexbolt(s, mat, par=None, loc=(0, 0, 0), rot=(0, 0, 0), washer=True):
    e = empty(loc, rot, par)
    if washer: rod(s * 1.35, s * 0.18, mat, e, (0, 0, s * 0.09))
    b = extrude([(s * cos(TAU * k / 6), s * sin(TAU * k / 6)) for k in range(6)], s * 0.18, s * 0.95, mat, e, bevel=s * 0.07)
    rod(s * 0.42, s * 0.3, mat, e, (0, 0, s * 1.0)); return e

def capbolt(s, mat, dark, par=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    e = empty(loc, rot, par)
    lathe([(0, 0), (s, 0), (s, s * 0.85), (s * 0.9, s * 0.98), (s * 0.55, s * 0.98), (s * 0.5, s * 0.35), (0, s * 0.35)], mat, e, seg=40)
    return e

def gear(R, teeth, th, mat, par=None, loc=(0, 0, 0), rot=(0, 0, 0), helix=0.0, web=None, holes=6, hub=0.28, rim=0.74, hole_r=0.11, bore=0.12, bevel=0.012, phase=0.0):
    """automotive gear: toothed rim, recessed web with drilled holes, hub"""
    e = empty(loc, rot, par); s = empty(par=e); s.rotation_euler.z = phase
    m = 2 * R / teeth; ro, ri = R + 0.95 * m, R - 1.2 * m; pts = []
    for i in range(teeth):
        a = TAU * i / teeth; st = TAU / teeth
        for f, r in ((-0.285, ri), (-0.265, ri + 0.12 * m), (-0.215, R - 0.35 * m), (-0.155, R + 0.35 * m), (-0.095, ro), (0.095, ro), (0.155, R + 0.35 * m), (0.215, R - 0.35 * m), (0.265, ri + 0.12 * m), (0.285, ri)):
            pts.append((r * cos(a + f * st), r * sin(a + f * st)))
    g = extrude(pts, -th / 2, th / 2, mat, s, bevel=bevel, steps=10 if helix else 1, twist=helix)
    g = cut(g, [rod(R * rim, th * 1.4, None, s, ch=0)])
    w = web or mat; wt = th * 0.32; rr = R * rim + 0.01; hb = R * hub
    body = lathe([(R * bore, -th * 0.62), (hb * 0.94, -th * 0.62), (hb, -th * 0.58), (hb * 1.03, -wt * 0.9), (hb * 1.22, -wt / 2), (rr - R * 0.09, -wt / 2), (rr, -wt * 1.3),
                  (rr, wt * 1.3), (rr - R * 0.09, wt / 2), (hb * 1.22, wt / 2), (hb * 1.03, wt * 0.9), (hb, th * 0.58), (hb * 0.94, th * 0.62), (R * bore, th * 0.62), (R * bore, -th * 0.62)], w, s)
    if holes:
        rc = R * (hub * 1.1 + rim) / 2
        cut(body, [rod(R * hole_r, th * 2, None, s, (rc * cos(TAU * k / holes), rc * sin(TAU * k / holes), 0), ch=0) for k in range(holes)])
        b = body.modifiers.new('b', 'BEVEL'); b.width = R * 0.012; b.segments = 2; b.limit_method = 'ANGLE'; b.angle_limit = D(50)
    return e, s

# ------------------------------------------------------------------ light, air, camera
def area(loc, tgt, power, color, size, size_y=None, spread=None):
    l = bpy.data.lights.new('a', 'AREA'); l.energy = power; l.color = color; l.size = size
    if size_y: l.shape = 'RECTANGLE'; l.size_y = size_y
    if spread: l.spread = D(spread)
    o = link(bpy.data.objects.new('a', l), None, loc); o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o

def spot(loc, tgt, power, color, angle, blend=0.6, soft=0.1):
    l = bpy.data.lights.new('s', 'SPOT'); l.energy = power; l.color = color; l.spot_size = D(angle); l.spot_blend = blend; l.shadow_soft_size = soft
    o = link(bpy.data.objects.new('s', l), None, loc); o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o

def point(loc, power, color, soft=0.1):
    l = bpy.data.lights.new('p', 'POINT'); l.energy = power; l.color = color; l.shadow_soft_size = soft
    return link(bpy.data.objects.new('p', l), None, loc)

def camera(loc, tgt, lens, focus, fstop, roll=0.0, shift=(0, 0)):
    c = bpy.data.cameras.new('cam'); c.lens = lens; c.sensor_width = 36; c.clip_start = 0.02
    c.dof.use_dof = True; c.dof.aperture_fstop = fstop; c.dof.focus_distance = (Vector(focus) - Vector(loc)).length if not isinstance(focus, (int, float)) else focus
    c.shift_x, c.shift_y = shift
    o = link(bpy.data.objects.new('cam', c), None, loc); q = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y')
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Quaternion((Vector(tgt) - Vector(loc)).normalized(), roll) @ q
    bpy.context.scene.camera = o; bpy.context.view_layer.update(); return o

def ray(cam, u, v, dist):
    """world point at screen (u, v in 0..1 from top left) and depth dist along the view axis"""
    c = cam.data; hx = c.sensor_width / 2 / c.lens; hy = hx * 9 / 16
    p = Vector(((u - 0.5) * 2 * hx, (0.5 - v) * 2 * hy, -1.0)) * dist
    return cam.matrix_world @ p

def backdrop(cam, dist, spots, base=(0.004, 0.010, 0.016), strength=1.0):
    """luminous haze far behind: spots = [(u, v, radius, color, power)] in screen space, broken up by noise"""
    g = N('haze'); tc = g.n('TexCoord'); w = tc.outputs['Window']; acc = None
    nz = g.noise(w, 3.0, 5, 0.6, 0.8)
    for u, v, r, col, p in spots:
        mp = g.n('Mapping'); g.l(w, mp.inputs[0]); mp.inputs['Location'].default_value = (-u, -(1 - v) * 0.5625, 0); mp.inputs['Scale'].default_value = (1, 0.5625, 0)
        ln = g.n('VectorMath', operation='LENGTH'); g.l(mp.outputs[0], ln.inputs[0])
        f = g.rng(ln.outputs['Value'], r, 0.0, 0.0, 1.0); f = g.math('MULTIPLY', g.math('POWER', f, 2.0), g.rng(nz, 0.25, 0.75, 0.35, 1.3))
        x = g.n('VectorMath', operation='SCALE'); x.inputs[0].default_value = tuple(c * p for c in col); g.l(f, x.inputs['Scale'])
        if acc is None: acc = x.outputs[0]
        else:
            ad = g.n('VectorMath', operation='ADD'); g.l(acc, ad.inputs[0]); g.l(x.outputs[0], ad.inputs[1]); acc = ad.outputs[0]
    ad = g.n('VectorMath', operation='ADD'); g.l(acc, ad.inputs[0]); ad.inputs[1].default_value = base
    em = g.n('Emission'); g.l(ad.outputs[0], em.inputs[0]); em.inputs[1].default_value = strength; g.l(em.outputs[0], g.out.inputs[0])
    c = cam.data; hx = c.sensor_width / 2 / c.lens * dist * 1.3
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=1.0)
    o = link(finish(from_bm(bm, 'bg'), g.m)); o.matrix_world = cam.matrix_world @ Matrix.Translation((0, 0, -dist)) @ Matrix.Diagonal((hx, hx * 0.6, 1, 1))
    o.visible_diffuse = o.visible_glossy = o.visible_shadow = False
    return o

def fog(cam, near, far, color, amount, spots=()):
    """thin veils between the layers so depth fades into haze, like real air"""
    pass

def dust(cam, n, dmin, dmax, size=(0.002, 0.006), seed=1, warm=0.5, strength=(1.5, 14), box=(0, 0, 1, 1)):
    rnd = random.Random(seed); mats = [emit(f'd{i}{seed}', c, s) for i, (c, s) in enumerate([(WARM, strength[0]), (AMBER, strength[1]), (COOL, strength[0]), (COOL, strength[1])])]
    bms = [bmesh.new() for _ in mats]
    for _ in range(n):
        d = rnd.uniform(dmin, dmax); p = ray(cam, rnd.uniform(box[0], box[2]), rnd.uniform(box[1], box[3]), d)
        k = (0 if rnd.random() < warm else 2) + (1 if rnd.random() < 0.18 else 0)
        bmesh.ops.create_icosphere(bms[k], subdivisions=1, radius=rnd.uniform(*size) * (0.6 + d / dmax), matrix=Matrix.Translation(p))
    for b, m in zip(bms, mats):
        o = link(finish(from_bm(b, 'dust'), m)); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False

def drops(cam, n, mat, size=(0.004, 0.014), box=(0, 0, 1, 1), seed=2, flat=0.45, skip=('dust', 'bg'), maxd=1e9):
    """oil drops on whatever the camera sees"""
    rnd = random.Random(seed); sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get(); o0 = cam.matrix_world.translation
    bm = bmesh.new(); placed = 0; clumps = [(rnd.uniform(box[0], box[2]), rnd.uniform(box[1], box[3])) for _ in range(max(4, n // 14))]
    for _ in range(n * 4):
        if placed >= n: break
        cu, cv = rnd.choice(clumps); u, v = rnd.gauss(cu, 0.035), rnd.gauss(cv, 0.05)
        d = (ray(cam, u, v, 1.0) - o0).normalized(); hit, p, nrm, _, ob, _ = sc.ray_cast(dg, o0, d)
        if not hit or ob.name.split('.')[0] in skip or (p - o0).length > maxd: continue
        s = rnd.uniform(*size) * rnd.choice((0.5, 0.7, 1, 1))
        q = nrm.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0, matrix=Matrix.Translation(p) @ q @ Matrix.Diagonal((s, s * rnd.uniform(0.8, 1.5), s * flat, 1))); placed += 1
    return link(finish(from_bm(bm, 'drops'), mat))

def clutter(cam, M, n, dmin, dmax, seed=3, box=(0, 0, 1, 1), scale=1.0, light=False):
    """out-of-focus machinery behind the subject: shafts, flanges, bolts, ribs, pipes"""
    rnd = random.Random(seed)
    for i in range(n):
        d = rnd.uniform(dmin, dmax); p = ray(cam, rnd.uniform(box[0], box[2]), rnd.uniform(box[1], box[3]), d); s = scale * rnd.uniform(0.5, 1.5)
        rt = (rnd.uniform(-0.5, 0.5) + rnd.choice((0, D(90))), rnd.uniform(-0.6, 0.6), rnd.uniform(0, TAU)); m = M[rnd.choice(('steel', 'cast', 'alu', 'turned', 'black', 'turned_dark'))]
        k = rnd.randrange(6)
        if k == 0: rod(0.10 * s, 2.6 * s, m, loc=p, rot=rt)
        elif k == 1:
            e = empty(p, rt); tube(0.5 * s, 0.22 * s, 0.16 * s, m, e)
            for j in range(8): hexbolt(0.05 * s, M['turned'], e, (0.37 * s * cos(TAU * j / 8), 0.37 * s * sin(TAU * j / 8), 0.08 * s))
        elif k == 2: lathe([(0, -.6 * s), (.2 * s, -.6 * s), (.2 * s, -.2 * s), (.36 * s, -.2 * s), (.36 * s, 0), (.16 * s, .05 * s), (.16 * s, .6 * s), (0, .6 * s)], m, None, p, rt)
        elif k == 3: extrude(rrect(1.6 * s, 0.35 * s, 0.1 * s), -0.06 * s, 0.06 * s, m, None, p, rt, 0.02)
        elif k == 4: spring(0.2 * s, 0.9 * s, 7, 0.03 * s, m, None, p, rt)
        else: q = Vector(p); pipe([q + Vector((rnd.uniform(-1, 1), rnd.uniform(-.5, .5), rnd.uniform(-1, 1))) * s * 1.2 for _ in range(3)], 0.11 * s, m)

def world(color=(0.010, 0.016, 0.024), strength=1.0):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True
    b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (*color, 1); b.inputs[1].default_value = strength

def render(path, w=1920, pct=100, samples=128, exposure=0.0, volume=False):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'
    c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.02; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
    c.max_bounces = 8; c.glossy_bounces = 5; c.diffuse_bounces = 2; c.transmission_bounces = 6; c.volume_bounces = 0; c.caustics_reflective = c.caustics_refractive = False
    c.sample_clamp_indirect = 6.0
    if volume and hasattr(c, 'volume_biased'): c.volume_biased = True; c.volume_step_rate = 1.0; c.volume_max_steps = 160
    sc.render.resolution_x, sc.render.resolution_y = w, w * 9 // 16; sc.render.resolution_percentage = pct
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = exposure
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_depth = '16'; sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
