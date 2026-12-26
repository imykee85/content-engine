"""Eclipse Race Ad, previs for frames 01-07 (grey blockout). Camera moves and timing follow Escapement shots 1A-1E.
Run: blender -b --python previs_01_07.py -- <out_dir> [stills f1,f2,...]"""
import bpy, bmesh, math, sys, random
from mathutils import Vector, Matrix
TAU = math.tau; D = math.radians
args = sys.argv[sys.argv.index('--') + 1:]
OUT = args[0]
FINAL = '--final' in args

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def mat(name, v, met=0.0, tint=(1, 1, 1)):
    m = bpy.data.materials.new(name); m.diffuse_color = (v * tint[0], v * tint[1], v * tint[2], 1)
    m.metallic = met; m.roughness = 0.4
    m.use_nodes = True; nt = m.node_tree; bs = nt.nodes['Principled BSDF']
    if name == 'hot':
        bs.inputs['Base Color'].default_value = (0.02, 0.008, 0.002, 1)
        bs.inputs['Emission Color'].default_value = (1.0, 0.32, 0.05, 1); bs.inputs['Emission Strength'].default_value = 2.2
        return m
    base = {'steel': (0.30, 0.27, 0.24), 'dark': (0.045, 0.043, 0.042), 'light': (0.62, 0.60, 0.57)}[name]
    rough = {'steel': 0.27, 'dark': 0.36, 'light': 0.17}[name]
    bs.inputs['Base Color'].default_value = (*base, 1); bs.inputs['Metallic'].default_value = 1.0
    bs.inputs['Coat Weight'].default_value = 0.35; bs.inputs['Coat Roughness'].default_value = 0.08
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.2; nz.inputs['Detail'].default_value = 6
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.3; mr.inputs['From Max'].default_value = 0.7
    mr.inputs['To Min'].default_value = rough * 0.55; mr.inputs['To Max'].default_value = rough * 1.7
    fine = nt.nodes.new('ShaderNodeTexNoise'); fine.inputs['Scale'].default_value = 38
    bu = nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = 0.09
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector']); nt.links.new(tc.outputs['Object'], fine.inputs['Vector'])
    nt.links.new(nz.outputs['Fac'], mr.inputs['Value']); nt.links.new(mr.outputs['Result'], bs.inputs['Roughness'])
    nt.links.new(fine.outputs['Fac'], bu.inputs['Height']); nt.links.new(bu.outputs['Normal'], bs.inputs['Normal'])
    return m
STEEL, DARK, LIGHT, HOT = mat('steel', 0.28, 0.6), mat('dark', 0.07, 0.4), mat('light', 0.55, 0.6), mat('hot', 0.8, 0.0, (1, 0.45, 0.1))

def obj(name, bm, m, par=None, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0.0):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); me.materials.append(m)
    o.parent = par; o.location = loc; o.rotation_euler = rot
    if bevel:
        mod = o.modifiers.new('b', 'BEVEL'); mod.width = bevel; mod.segments = 2; mod.limit_method = 'ANGLE'
    return o

def empty(loc=(0, 0, 0), rot=(0, 0, 0), par=None):
    e = bpy.data.objects.new('e', None); sc.collection.objects.link(e); e.location = loc; e.rotation_euler = rot; e.parent = par; return e

def cyl(r, h, m, par=None, loc=(0, 0, 0), rot=(0, 0, 0), r2=None, seg=48, bevel=0.02, caps=True):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=caps, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)
    return obj('c', bm, m, par, loc, rot, bevel)

def box(sx, sy, sz, m, par=None, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0.04):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    return obj('x', bm, m, par, loc, rot, bevel)

def prism(pts, z0, z1, m, par=None, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0.02, twist=0.0):
    bm = bmesh.new(); n = len(pts)
    a = [bm.verts.new((x, y, z0)) for x, y in pts]
    c, s = math.cos(twist), math.sin(twist)
    b = [bm.verts.new((x * c - y * s, x * s + y * c, z1)) for x, y in pts]
    bm.faces.new(a[::-1]); bm.faces.new(b)
    for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    return obj('p', bm, m, par, loc, rot, bevel)

def gear(R, teeth, th, par=None, loc=(0, 0, 0), rot=(0, 0, 0), m=STEEL, twist=0.08, holes=6):
    pts = []; r0 = R * (1 - 2.2 / teeth)
    for i in range(teeth):
        a = TAU * i / teeth; st = TAU / teeth
        for f, r in ((0.0, r0), (0.18, R), (0.45, R), (0.63, r0)):
            pts.append((r * math.cos(a + f * st), r * math.sin(a + f * st)))
    root = empty(loc, rot, par); spin = empty(par=root)
    prism(pts, -th / 2, th / 2, m, spin, twist=twist)
    cyl(R * 0.72, th * 0.3, DARK, spin, (0, 0, th * 0.42))
    cyl(R * 0.26, th * 1.5, m, spin); cyl(R * 0.12, th * 1.9, LIGHT, spin)
    for k in range(holes):
        a = TAU * k / holes
        cyl(R * 0.11, th * 1.18, DARK, spin, (R * 0.5 * math.cos(a), R * 0.5 * math.sin(a), 0), bevel=0)
    return spin

def key(o, path, fv, idx=None):
    for f, v in fv:
        if idx is None: setattr(o, path, v); o.keyframe_insert(path, frame=f)
        else: getattr(o, path)[idx] = v; o.keyframe_insert(path, index=idx, frame=f)

def spin(o, f0, f1, w, ramp=0):
    a = 0.0
    for f in range(f0, f1 + 1):
        k = 1.0 if not ramp else min(1.0, max(0.0, (f - f0 - ramp) / ramp))
        a += w * k; o.rotation_euler.z = a; o.keyframe_insert('rotation_euler', index=2, frame=f)

def camera(f0, lens, fstop, fn, n):
    """fn(t in 0..1) -> (position, target, focus distance or None)"""
    cam = bpy.data.cameras.new('cam'); cam.lens = lens; cam.sensor_width = 36
    cam.dof.use_dof = True; cam.dof.aperture_fstop = fstop * (0.11 if FINAL else 1.0)
    o = bpy.data.objects.new('cam', cam); sc.collection.objects.link(o); o.rotation_mode = 'QUATERNION'
    for i in range(n):
        p, t, fd = fn(i / max(n - 1, 1), i)
        o.location = p; o.rotation_quaternion = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y')
        cam.dof.focus_distance = fd if fd else (Vector(t) - Vector(p)).length
        o.keyframe_insert('location', frame=f0 + i); o.keyframe_insert('rotation_quaternion', frame=f0 + i)
        cam.dof.keyframe_insert('focus_distance', frame=f0 + i)
    mk = sc.timeline_markers.new(f's{f0}', frame=f0); mk.camera = o

def ease(x): x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)
def lerp(a, b, t): return Vector(a).lerp(Vector(b), t)
def orbit(t, az, el, d):
    return Vector(t) + d * Vector((math.sin(D(az)) * math.cos(D(el)), -math.cos(D(az)) * math.cos(D(el)), math.sin(D(el))))

def vis(objs_root, f0, f1):
    """shots live far apart, so nothing needs hiding."""

# ---------- 1A, frames 1-48: two cam gears in mesh, extreme close, slow push ----------
O = Vector((0, 0, 0)); R90 = D(90)
g1 = gear(1.55, 36, 0.55, loc=O + Vector((-0.7, 0.05, 1.27)), rot=(R90, 0, 0))
g2 = gear(1.55, 36, 0.55, loc=O + Vector((0.98, 0.05, -1.17)), rot=(R90, 0, 0))
spin(g1, 1, 48, 0.012, ramp=14); spin(g2, 1, 48, -0.012, ramp=14)
for i, (x, z) in enumerate(((-3.6, -1.8), (3.8, 1.4), (-2.6, -2.6))):
    gear(1.1, 24, 0.4, loc=(x, 3.2, z), rot=(R90, 0, 0), m=DARK)
camera(1, 85, 1.6, lambda t, i: (lerp((0.25, -8.6, 0.3), (0.2, -7.2, 0.15), ease(t)), Vector((0.1, 0, 0.1)), None), 48)

# ---------- 1B, frames 49-62: intake valves and injector, three-quarter from above ----------
O = Vector((100, 0, 0))
head = box(5.4, 3.0, 0.5, DARK, loc=O + Vector((0, 0, -0.75)), bevel=0.15)
for k, x in enumerate((-1.05, 0.95)):
    cyl(1.0, 0.16, STEEL, loc=O + Vector((x, 0.1, -0.45)), bevel=0.04)
    v = empty(O + Vector((x, 0.1, 0.0)), (0, D(-8 + 16 * k), 0))
    cyl(0.82, 0.14, LIGHT, v, (0, 0, -0.32), r2=0.6)
    cyl(0.12, 2.3, LIGHT, v, (0, 0, 0.9))
    for j in range(9):
        bm = bmesh.new(); bmesh.ops.create_circle(bm, segments=24, radius=0.3)
        cyl(0.3, 0.07, STEEL, v, (0, 0, 1.0 + j * 0.13), bevel=0.01); bm.free()
    key(v, 'location', [(49, v.location.z), (53, v.location.z), (56, v.location.z - 0.22), (62, v.location.z - 0.22)], idx=2)
inj = empty(O + Vector((2.55, -0.3, 1.05)), (0, D(-58), 0))
cyl(0.3, 1.2, DARK, inj, (0, 0, 0.55)); cyl(0.4, 0.4, STEEL, inj, (0, 0, 1.1)); cyl(0.13, 0.35, LIGHT, inj, (0, 0, -0.2))
random.seed(3)
for n in range(150):
    s = random.random(); spread = 0.06 + 0.5 * s
    p = O + Vector((2.2, -0.3, 0.82)).lerp(Vector((0.55, 0.0, -0.2)), s) + Vector((0, random.uniform(-spread, spread) * 0.6, random.uniform(-spread, spread) * 0.6))
    d = cyl(0.018 + 0.012 * s, 0.03, LIGHT, loc=p, seg=8, bevel=0)
    a = 54 + int(s * 6)
    d.scale = (0, 0, 0)
    for f, v in ((49, 0), (a - 1, 0), (a, 1), (62, 1)): d.scale = (v, v, v); d.keyframe_insert('scale', frame=f)
camera(49, 85, 1.8, lambda t, i: (orbit(O + Vector((0.3, 0, 0.1)), 24 - 3 * t, 32 - t, 11.6 - 0.5 * t), O + Vector((0.3, 0, 0.15)), None), 14)

# ---------- 1C, frames 63-76: cylinder, piston crown, spark plug, ignition ----------
O = Vector((200, 0, 0))
bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=False, segments=72, radius1=2.1, radius2=2.1, depth=2.4)
wall = obj('bore', bm, STEEL, loc=O); wall.modifiers.new('s', 'SOLIDIFY').thickness = 0.28
pist = empty(O + Vector((0, 0, -0.35)))
cyl(2.0, 1.1, DARK, pist, (0, 0, -0.55)); cyl(1.5, 0.1, STEEL, pist, (0, 0, 0.02))
for z in (-0.2, -0.36, -0.52): cyl(2.03, 0.05, LIGHT, pist, (0, 0, z))
key(pist, 'location', [(63, -0.35), (70, -0.35), (76, -0.95)], idx=2)
plug = empty(O + Vector((0.55, 0.35, 0.95)), (D(-14), D(22), 0))
cyl(0.3, 0.45, LIGHT, plug, (0, 0, 0.45), seg=6); cyl(0.2, 0.4, STEEL, plug, (0, 0, 0.05)); cyl(0.07, 0.22, DARK, plug, (0, 0, -0.22)); cyl(0.36, 1.0, DARK, plug, (0, 0, 1.1))
flame = empty(O + Vector((0.45, 0.3, 0.18)))
random.seed(5)
for n in range(26):
    a = TAU * n / 26 + random.uniform(-0.1, 0.1); L = random.uniform(0.5, 1.0)
    cyl(0.14, L, HOT, flame, (math.cos(a) * L * 0.5, math.sin(a) * L * 0.5, 0), (0, D(90), a), r2=0.0, seg=8, bevel=0)
for f, v in ((63, 0), (68, 0), (69, 0.25), (73, 1.1), (76, 1.45)):
    flame.scale = (v, v, v * 0.6 if v else 0); flame.keyframe_insert('scale', frame=f)
camera(63, 85, 2.0, lambda t, i: (orbit(O + Vector((0.1, 0.1, 0.1)), 30 - 3 * t, 42 - t, 13.5 - 0.45 * t), O + Vector((0.1, 0.1, 0.15)), None), 14)

# ---------- 1D, frames 77-100: flat-plane V8, lateral dolly left to right, rack focus ----------
O = Vector((300, 0, 0))
crank = empty(O)
L, r, gap = 1.7, 0.42, 1.2
cyl(0.2, gap * 4 + 1.4, LIGHT, crank, rot=(0, D(90), 0))
throws = (0.0, math.pi, math.pi, 0.0)
cyls = []
for i in range(4):
    x = (i - 1.5) * gap
    for dx in (-0.3, 0.3):
        w = empty((x + dx, 0, 0), (-throws[i], 0, 0), crank)
        cyl(0.55, 0.14, STEEL, w, (0, 0, -0.12), (0, D(90), 0)); box(0.15, 0.4, r + 0.2, STEEL, w, (0, 0, r / 2))
    cyl(0.14, 0.55, LIGHT, crank, (x, r * math.sin(throws[i]), r * math.cos(throws[i])), (0, D(90), 0))
    for side, off in ((1, -0.14), (-1, 0.14)):
        bank = empty((x + off, 0, 0), (D(42) * side, 0, 0), empty(O))
        bank.parent.location = O; bank.location = (x + off, 0, 0)
        rod = empty(par=bank)
        box(0.12, 0.2, L, STEEL, rod, (0, 0, L / 2)); cyl(0.24, 0.16, STEEL, rod, rot=(0, D(90), 0)); cyl(0.16, 0.18, LIGHT, rod, (0, 0, L), (0, D(90), 0))
        pi = empty(par=bank)
        cyl(0.55, 0.62, LIGHT, pi, (0, 0, 0.1))
        for z in (0.26, 0.34): cyl(0.565, 0.03, DARK, pi, (0, 0, z))
        cyl(0.17, 1.14, DARK, pi, (0, 0, 0.02), (0, D(90), 0))
        cyls.append((throws[i], D(42) * side, rod, pi))
for f in range(77, 101):
    a = 0.22 * (f - 77)
    crank.rotation_euler.x = -a; crank.keyframe_insert('rotation_euler', index=0, frame=f)
    for th, beta, rod, pi in cyls:
        t = a + th + beta                  # crank pin angle seen from the tilted bank
        y, z = r * math.sin(t), r * math.cos(t)
        zp = z + math.sqrt(L * L - y * y)
        rod.location = (0, y, z); rod.rotation_euler = (math.asin(y / L), 0, 0); pi.location = (0, 0, zp)
        rod.keyframe_insert('location', frame=f); rod.keyframe_insert('rotation_euler', frame=f); pi.keyframe_insert('location', frame=f)
gs = gear(0.85, 30, 0.34, loc=O + Vector((-3.25, 0, 0)), rot=(0, D(-90), 0))
spin(gs, 77, 100, 0.22)
box(5.8, 2.6, 0.22, DARK, loc=O + Vector((0, 0, -0.95)))
for x in (-2.4, 1.1): box(0.28, 0.28, 6.0, DARK, loc=O + Vector((x, -6.4, -1.6)))   # foreground parts swiping past
def cam1d(t, i):
    u = ease(t)
    tgt = O + lerp((-1.2, 0, 0.55), (0.1, 0, 0.55), u)
    p = orbit(tgt, -38 + 16 * u, 9 - u, 15.0)
    near = (O + Vector((-3.25, 0, 0)) - p).length
    return p, tgt, near + ((tgt - p).length - near) * ease(i / 6)
camera(77, 100, 1.8, cam1d, 24)

# ---------- 1E, frames 101-156: fly through the exhaust, brake head-on on the turbo wheel ----------
O = Vector((400, 0, 0))
Y_END, LENS, END_FLY = 30.0, 28.0, 47
HR = 2.0                                                    # outer radius of the turbo ring
d_final = HR * LENS / (0.95 * 10.125)                       # ring fills 95 % of the frame height
y_cam_end = Y_END - d_final
def path_xz(y):
    k = 1.0 - ease((y - 12.0) / (y_cam_end - 14.0))
    return 0.75 * math.sin(y * 0.27) * k, 0.45 * math.sin(y * 0.19 + 0.6) * k
vel = [0.4 + 1.0 * ease((f - 12) / 32.0) if f <= 44 else 1.4 * (1.0 - ease((f - 44) / 10.0)) for f in range(1, END_FLY + 1)]
s = [0.0]
for v in vel[1:]: s.append(s[-1] + max(v, 0.0))
ys = [x * y_cam_end / s[-1] for x in s]
def campos(i):
    y = ys[min(i, END_FLY - 1)]
    x, z = path_xz(y)
    return O + Vector((x, y, z))
def cam1e(t, i):
    p = campos(i)
    fwd = (campos(min(i + 1, END_FLY - 1)) - campos(max(i - 1, 0)))
    fwd = fwd.normalized() if fwd.length > 1e-4 else Vector((0, 1, 0))
    b = ease((i - (END_FLY - 12)) / 10.0)
    fwd = (fwd * (1 - b) + Vector((0, 1, 0)) * b).normalized()
    return p, p + fwd * 6, (2.5 + 1.0 * b) if i < END_FLY - 4 else (O + Vector((0, Y_END, 0)) - p).length
camera(101, LENS, 2.8, cam1e, 56)
def tube(pts, rad, m):
    cu = bpy.data.curves.new('t', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = rad; cu.bevel_resolution = 8; cu.use_fill_caps = True
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts): bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'
    o = bpy.data.objects.new('t', cu); sc.collection.objects.link(o); cu.materials.append(m); return o
random.seed(11)
for k in range(11):                                          # exhaust runners and pipes around the flight path
    a = TAU * k / 11 + 0.25; rad = random.uniform(2.2, 3.4); pts = []
    for j in range(7):
        y = -3 + j * 5.0
        x, z = path_xz(max(y, 0))
        aa = a + 0.12 * j
        pts.append(O + Vector((x + rad * math.cos(aa) + random.uniform(-0.2, 0.2), y, z + rad * math.sin(aa) + random.uniform(-0.2, 0.2))))
    tube(pts, random.uniform(0.18, 0.4), STEEL if k % 3 else DARK)
for k in range(48):                                          # flanges and valve stems
    y = 1.5 + k * 0.48; a = random.uniform(0, TAU); rad = random.uniform(2.0, 2.9)
    x, z = path_xz(y)
    p = O + Vector((x + rad * math.cos(a), y, z + rad * math.sin(a)))
    if k % 2:
        cyl(0.07, 1.6, LIGHT, loc=p, rot=(0, D(90) - a, 0)); cyl(0.34, 0.12, STEEL, loc=p, rot=(0, D(90) - a, 0))
    else:
        cyl(0.45, 0.2, DARK, loc=p, rot=(D(90), 0, 0)); cyl(0.3, 0.3, STEEL, loc=p, rot=(D(90), 0, 0))
for k in range(150):                                         # exhaust gas streaking toward the turbine
    y0 = random.uniform(2, 24); a = random.uniform(0, TAU); rad = random.uniform(0.35, 1.5); x, z = path_xz(y0)
    d = cyl(0.012, random.uniform(0.3, 0.9), HOT, loc=O + Vector((x + rad * math.cos(a), y0, z + rad * math.sin(a))), rot=(D(90), 0, 0), seg=6, bevel=0)
    key(d, 'location', [(101, y0), (141, y0 + 9.0)], idx=1)
    for f, v in ((101, 1), (138, 1), (144, 0)): d.scale = (v, v, v); d.keyframe_insert('scale', frame=f)
tw = empty(O + Vector((0, Y_END, 0)), (D(90), 0, 0))        # turbo compressor wheel, facing the camera
bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=False, segments=96, radius1=HR - 0.22, radius2=HR - 0.22, depth=0.5)
ring = obj('ring', bm, STEEL, tw); mod = ring.modifiers.new('s', 'SOLIDIFY'); mod.thickness = 0.22; mod.offset = 1
for k in range(16):
    a = TAU * k / 16
    cyl(0.085, 0.56, DARK, tw, ((HR - 0.11) * math.cos(a), (HR - 0.11) * math.sin(a), 0), seg=16, bevel=0)
wheel = empty(par=tw)
for k in range(9):
    a = TAU * k / 9
    pts, back = [], []
    for j in range(9):
        u = j / 8; rr = 0.35 + (HR - 0.62) * u; aa = a + 1.15 * u * u
        pts.append((rr * math.cos(aa), rr * math.sin(aa))); back.append((rr * math.cos(aa + 0.3), rr * math.sin(aa + 0.3)))
    prism(pts + back[::-1], -0.07, 0.07, LIGHT, wheel, bevel=0.02)
cyl(0.45, 0.5, STEEL, wheel); cyl(0.3, 0.35, LIGHT, wheel, (0, 0, 0.35), r2=0.1); cyl(0.1, 0.3, DARK, wheel, (0, 0, 0.55))
cyl(HR - 0.25, 0.1, DARK, tw, (0, 0, -0.35))
a = 0.0
for f in range(101, 157):
    a += -(0.02 + 0.5 * ease((f - 140) / 12))
    wheel.rotation_euler.z = a; wheel.keyframe_insert('rotation_euler', index=2, frame=f)

# ---------- render ----------
def area(loc, tgt, power, color, size):
    l = bpy.data.lights.new('a', 'AREA'); l.energy = power; l.color = color; l.size = size
    o = bpy.data.objects.new('a', l); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
AMBER, COOL, WHITE = (1.0, 0.58, 0.24), (0.35, 0.55, 1.0), (1.0, 0.92, 0.84)
for x in (0, 100, 200, 300):                                  # warm key upper right, cool fill behind left, soft strip
    O = Vector((x, 0, 0))
    area(O + Vector((6, -3.5, 6)), O, 900, AMBER, 2.0)
    area(O + Vector((-7, 4.5, 1.5)), O, 420, COOL, 3.0)
    area(O + Vector((-2, -8, 4)), O, 90, WHITE, 6.0)
    area(O + Vector((2, 5, 5)), O, 500, AMBER, 1.0)
for y in (3, 11, 19):
    x, z = path_xz(y)
    area(Vector((400 + x + 0.6, y, z + 1.4)), Vector((400 + x - 0.5, y + 2.5, z - 1)), 160, AMBER, 0.8)
    area(Vector((400 + x - 1.6, y + 3, z - 1.0)), Vector((400 + x, y + 4, z)), 70, COOL, 1.0)
area(Vector((406, Y_END - 5, 4.5)), Vector((400, Y_END, 0)), 800, AMBER, 2.0)
area(Vector((394, Y_END - 4, -1)), Vector((400, Y_END, 0)), 350, COOL, 2.5)
area(Vector((400, Y_END - 8, 2)), Vector((400, Y_END, 0)), 220, WHITE, 4.0)
area(Vector((299, -7, 2.5)), Vector((300, 0, 0.3)), 520, AMBER, 3.0)
area(Vector((303, 1, 6)), Vector((300, 0, 0)), 700, WHITE, 2.5)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes['Background']; bg.inputs['Color'].default_value = (0.010, 0.012, 0.018, 1); w.color = (0.006, 0.007, 0.009)
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
sc.render.fps = 24; sc.frame_start, sc.frame_end = 1, 156
sc.render.image_settings.file_format = 'PNG'
if FINAL:
    sc.render.engine = 'CYCLES'; c = sc.cycles
    c.samples = 48; c.use_denoising = True; c.use_adaptive_sampling = True; c.device = 'CPU'
    sc.render.use_motion_blur = True
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    for f in range(1, 157):                                   # 1A wakes out of the dark
        sc.view_settings.exposure = -4.5 * (1 - ease((f - 6) / 30.0)) if f <= 48 else 0.0
        sc.view_settings.keyframe_insert('exposure', frame=f)
else:
    sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading
    sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True; sh.cavity_type = 'BOTH'
    sh.show_shadows = True; sh.shadow_intensity = 0.4; sh.use_dof = True
    sc.view_settings.view_transform = 'Standard'
marks = sorted(sc.timeline_markers, key=lambda m: m.frame)
sc.camera = marks[0].camera
if '--save' in args:
    bpy.ops.wm.save_as_mainfile(filepath=args[args.index('--save') + 1])
if '--frames' in args:
    for f in [int(x) for x in args[args.index('--frames') + 1].split(',')]:
        sc.frame_set(f); sc.camera = [m for m in marks if m.frame <= f][-1].camera
        sc.render.filepath = f'{OUT}/{f:04d}.png'
        bpy.ops.render.render(write_still=True)
