"""Film frames 317 to 356, Escapement 2G: the showroom comes apart, the car launches past the lens, the camera whips after it and the rivals are already racing.
blender -b -P act2g.py -- out frames width samples device"""
import bpy, bmesh, sys, os, math, random; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from mathutils import Vector, Matrix
from fr import *
import ecar, room, stadium, act2lib as A
Q = sys.argv[sys.argv.index('--') + 1:]; OUT, FR, W, SA, DEV = Q[0], frames_of(Q[1]), int(Q[2]), int(Q[3]), Q[4]; V = Vector; D = math.radians
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; R = random.Random(7); EMI = []; DAY = []; CUBE = .17; ORIGIN = (1.9, -10.5, 1.5); LAUNCH, NF = 22, 58
def link(o): sc.collection.objects.link(o); return o
def seq(t, k):
    for (a, x), (b, y) in zip(k, k[1:]):
        if a <= t <= b: return lerp(x, y, (t - a) / (b - a))
    return k[0][1] if t < k[0][0] else k[-1][1]
def shardmat(m):
    m=m.copy();t=m.node_tree
    for tc in [n for n in t.nodes if n.type=='TEX_COORD']:
        at=t.nodes.new('ShaderNodeAttribute');at.attribute_type='INSTANCER';at.attribute_name='rest'
        for l in list(tc.outputs['Object'].links):t.links.new(at.outputs['Vector'],l.to_socket)
    p=t.nodes.get('Principled BSDF')
    if p:
        s=p.inputs['Emission Strength'];EMI.append((s,s.default_value))
        c=p.inputs['Base Color']
        if not c.is_linked:DAY.append((c,tuple(c.default_value[:3])))     # daylight on the broken panels
        if not p.inputs['Roughness'].is_linked:p.inputs['Roughness'].default_value=.7
    for n in t.nodes:
        if n.type=='EMISSION' and not n.inputs['Strength'].is_linked:EMI.append((n.inputs['Strength'],n.inputs['Strength'].default_value))
    return m
def turnred(m):
    """a tile that belongs to the wall until it breaks loose, then shows its red side"""
    t = m.node_tree; p = t.nodes['Principled BSDF']; a = t.nodes.new('ShaderNodeAttribute'); a.attribute_type = 'INSTANCER'; a.attribute_name = 'relf'; x = t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; b = p.inputs['Base Color']; x.inputs[6].default_value = b.default_value; x.inputs[7].default_value = (.20, .002, .003, 1); t.links.new(a.outputs['Fac'], x.inputs[0]); t.links.new(x.outputs[2], b)
    for i, (c, v) in enumerate(DAY):
        if c == b: DAY[i] = (x.inputs[6], v)
    return m
def breakup(name, P, m, seed, red=False, **k):
    seen = {}
    for p in P: seen.setdefault(tuple(round(c / (CUBE * .97)) for c in p), p)
    me = bpy.data.meshes.new(name); me.from_pydata(list(seen.values()), [], []); o = link(bpy.data.objects.new(name, me)); o.modifiers.new('voxels', 'NODES').node_group = A._gn_debris_group(name + '_gn', CUBE, ORIGIN, seed, turnred(shardmat(m)) if red else shardmat(m), avoid=((1.85, 7.6, .62), 1.05), **k)
def grid(p, q, r, s):
    nu = max(1, round((q - p).length / CUBE)); nv = max(1, round((s - p).length / CUBE)); return [tuple(round(c, 3) for c in p.lerp(q, u / nu).lerp(s.lerp(r, u / nu), v / nv)) for u in range(nu + 1) for v in range(nv + 1)]
FLOOR = dict(t0=15.2, v=1.3, acc=.42, A=8., sink=(1.9, -22., 1.6)); WAVE = dict(t0=11., v=.46, acc=.034, A=8., sink=(1.9, -22., 1.6)); LANE = dict(keep=(.9, 2.5, 4., 6.9), keep_t=18.)
BARS = []; ROOML = []; KEEP = []
def showroom():
    room.build(); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); seed = 1
    for o in list(sc.collection.all_objects):
        if o.type == 'LIGHT': ROOML.append((o, o.data.energy)); continue
        if o.type != 'MESH': continue
        n = o.name; mw = o.matrix_world.copy(); m = o.data.materials[0]; sz = o.dimensions; A.VOX.update(WAVE); k = dict(up=.8, burst=1.6, big=.26, thin=.42, cull_y=-26.)
        if n.startswith('bar'):
            m2 = m.copy(); o.data.materials[0] = m2; c = sum((V(q) for q in o.bound_box), V()) / 8; o.data.transform(Matrix.Translation(-c)); o.location = c; BARS.append((o, c, m2 if not n.startswith('barfoot') else None)); continue
        if max(sz) > 40 and sz.z < .01: A.VOX.update(FLOOR); P = grid(V((-6.4, -10, .02 - CUBE / 2)), V((6.4, -10, .02 - CUBE / 2)), V((6.4, 11, .02 - CUBE / 2)), V((-6.4, 11, .02 - CUBE / 2))); k.update(up=1.2, burst=.8, big=.10, thin=.55, **LANE)
        elif max(sz) > 40: P = grid(V((-6.6, -11, 3.7)), V((6.6, -11, 3.7)), V((6.6, 11, 3.7)), V((-6.6, 11, 3.7))); k.update(up=-.5, burst=1.2, big=.2, thin=.5)
        elif n.startswith('redline'): A.VOX.update(FLOOR); P = grid(V((-.03, 3.1, .024 - CUBE / 2)), V((.03, 3.1, .024 - CUBE / 2)), V((.03, 11, .024 - CUBE / 2)), V((-.03, 11, .024 - CUBE / 2))); k.update(up=1., burst=.6, big=0., thin=.8, **LANE)
        else:
            me = o.evaluated_get(dg).to_mesh(); f_ = sorted(me.polygons, key=lambda f: -f.area); S = set()
            for f in f_:
                if len(f.vertices) != 4 or (n.startswith(('pan', 'strip')) and f.area < f_[0].area * .5): continue
                v = [mw @ me.vertices[i].co for i in f.vertices]
                if n.startswith(('pan', 'strip')) and abs(v[0].x) > 6.46: continue
                S.update(grid(*v))
            P = sorted(S)
            if n.startswith('ring'): A.VOX.update(FLOOR); P = [(x, y, z - CUBE / 2 + .02) for x, y, z in P]; k.update(big=0., thin=.45, up=1., burst=.7, **LANE)
        if n.startswith('wall'): k.update(big=.22, thin=.15, burst=2.4)
        if (n.startswith(('pan1', 'pan-1')) or max(sz) > 40 and sz.z > .01):
            rr = random.Random(seed); red = set(p for p in P if rr.random() < (.03 if max(sz) > 40 else .07)); P = [p for p in P if p not in red]
            if red: breakup('v_r' + n, sorted(red), m, seed + 17, red=True, **k)
        if P: breakup('v_' + n, P, m, seed, **k)
        seed += 61
        if n.startswith(('ring', 'redline')): o.location.z += .020; KEEP.append((o, bpy.data.objects['v_' + n]))
        else: bpy.data.objects.remove(o)
def puffmat():
    class puff: pass
    m=bpy.data.materials.new('puff');m.use_nodes=True;t=m.node_tree;N=t.nodes.new;K=t.links.new;t.nodes.remove(t.nodes['Principled BSDF']);tc=N('ShaderNodeTexCoord');oi=N('ShaderNodeObjectInfo')
    ln=N('ShaderNodeVectorMath');ln.operation='LENGTH';K(tc.outputs['Object'],ln.inputs[0]);nz=N('ShaderNodeTexNoise');nz.noise_dimensions='4D';nz.inputs['Scale'].default_value=1.5;nz.inputs['Detail'].default_value=7;nz.inputs['Roughness'].default_value=.58;K(tc.outputs['Object'],nz.inputs['Vector']);w=N('ShaderNodeMath');w.operation='MULTIPLY';w.inputs[1].default_value=90;K(oi.outputs['Random'],w.inputs[0]);K(w.outputs[0],nz.inputs['W'])
    q=N('ShaderNodeMath');q.operation='MULTIPLY_ADD';q.inputs[1].default_value=1.5;q.inputs[2].default_value=-.35;K(nz.outputs[0],q.inputs[0]);f=N('ShaderNodeMath');f.operation='SUBTRACT';K(q.outputs[0],f.inputs[0]);l2=N('ShaderNodeMath');l2.operation='POWER';l2.inputs[1].default_value=2.;K(ln.outputs['Value'],l2.inputs[0]);K(l2.outputs[0],f.inputs[1])
    mr=N('ShaderNodeMapRange');mr.interpolation_type='SMOOTHSTEP';mr.inputs[1].default_value=-.05;mr.inputs[2].default_value=.75;K(f.outputs[0],mr.inputs[0]);al_=N('ShaderNodeMath');al_.operation='MULTIPLY';K(mr.outputs[0],al_.inputs[0]);K(oi.outputs['Alpha'],al_.inputs[1])
    tr=N('ShaderNodeBsdfTransparent');em=N('ShaderNodeEmission');K(oi.outputs['Color'],em.inputs[0]);mx=N('ShaderNodeMixShader');K(al_.outputs[0],mx.inputs[0]);K(tr.outputs[0],mx.inputs[1]);K(em.outputs[0],mx.inputs[2]);K(mx.outputs[0],t.nodes['Material Output'].inputs['Surface']);puff.m=m
    return puff.m
def rival(name,x,y,w):
    im=bpy.data.images.load(HERE+'/'+name+'.png');h=w*im.size[1]/im.size[0];me=bpy.data.meshes.new(name);me.from_pydata([(-w/2,0,0),(w/2,0,0),(w/2,0,h),(-w/2,0,h)],[],[(0,1,2,3)]);u=me.uv_layers.new()
    for l,c in zip(u.data,((0,0),(1,0),(1,1),(0,1))):l.uv=c
    o=link(bpy.data.objects.new(name,me));o.location=(x,y,.0);o.visible_shadow=False;m=bpy.data.materials.new(name);m.use_nodes=True;t=m.node_tree;t.nodes.remove(t.nodes['Principled BSDF']);tx=t.nodes.new('ShaderNodeTexImage');tx.image=im;e=t.nodes.new('ShaderNodeEmission');e.inputs[1].default_value=1.05;t.links.new(tx.outputs[0],e.inputs[0]);tr=t.nodes.new('ShaderNodeBsdfTransparent');mx=t.nodes.new('ShaderNodeMixShader');t.links.new(tx.outputs[1],mx.inputs[0]);t.links.new(tr.outputs[0],mx.inputs[1]);t.links.new(e.outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],t.nodes['Material Output'].inputs['Surface']);me.materials.append(m)
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y+2.2,.62));b=bpy.context.object;b.scale=(1.85,4.3,1.0);b.visible_camera=False;b.visible_glossy=False;b.parent=o;b.matrix_parent_inverse=Matrix.Translation((-x,-y,0))
    return o

class P1: pass
def puffs():
    """tyre smoke and dust: (object, birth, place, drift, size at birth, growth, life, strength)"""
    m = puffmat(); L = []
    def one(f0, p, dr, s0, gr, life, al, col):
        me = bpy.data.meshes.new('puff'); me.from_pydata([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [], [(0, 1, 2, 3)]); me.materials.append(m); o = link(bpy.data.objects.new('puff', me)); o.visible_shadow = False; o.visible_glossy = False; o.color = (*col, 0); L.append((o, f0, V(p), V(dr), s0, gr, life, al))
    warm = tuple((v / 255) ** 2.2 for v in (232, 200, 166)); grey = tuple((v / 255) ** 2.2 for v in (222, 212, 200)); hot = tuple((v / 255) ** 2.2 for v in (255, 214, 168))
    for f in range(LAUNCH - 1, NF):
        for s in (-1, 1):
            for j in range(3): one(f + j / 3, (s * (.84 + R.uniform(-.09, .09)), ypos(f + j / 3) - 1.55, .13), (s * R.uniform(.01, .07), -R.uniform(.02, .07), R.uniform(.010, .035)), .20, .135 if f < 34 else .10, 14, seq(f, ((LAUNCH, .34), (32, .30), (38, .11), (46, .06))), warm if f < 38 else grey)
    for nm, x in (('green', GX), ('orange', OX)):
        for f in range(36, NF):
            for s in (-1, 1):
                for j in range(2): one(f + j / 2, (x + s * (.80 + R.uniform(-.08, .08)), RY[nm](f + j / 4) - .1, .12), (s * R.uniform(.01, .05), R.uniform(-.03, .02), R.uniform(.008, .028)), .18, .10, 11, .20, grey)
    for i in range(18): one(17 + i * .7, (1.9 + R.uniform(-2.8, 2.8), -10.5 - R.uniform(0, 9), 1.1 + R.uniform(-.6, 1.8)), (R.uniform(-.03, .03), .05, .01), 1.7, .11, 60, .34, hot)
    return L
# ---------------------------------------------------------------- how the cars move (metres, film frames)
Y = [0.] * (LAUNCH * 8 + 1); _v = _t = 0.
for _ in range(60 * 8): _v += (16 + 12 * min(_t / .8, 1)) / 192; Y.append(Y[-1] + _v / 192); _t += 1 / 192
def ypos(f): i = max(0, f * 8); a = int(i); return Y[a] + (Y[a + 1] - Y[a]) * (i - a)
GX, OX = 3.55, 1.30; RY = dict(green=lambda f: 22.4 + (f - 51) * 1.22, orange=lambda f: 28.0 + (f - 51) * 1.26)
showroom(); stadium.build(-330, 330); root, P = ecar.build(); LT = room.paint_light(root); LE = [o.data.energy for o in LT]
for o in LT: o.parent = root
c = bpy.data.cameras.new('c'); cam = link(bpy.data.objects.new('c', c)); c.lens = 24; c.clip_end = 2500; c.dof.use_dof = True; c.dof.aperture_fstop = 4
sun = stadium.sky(171, 10, .85); wt = sc.world.node_tree; bg = wt.nodes['Background']; dot = [n for n in wt.nodes if n.type == 'VECT_MATH' and n.operation == 'DOT_PRODUCT'][0].inputs[1]
def aim(az, el): a, h = D(az), D(el); d = V((math.sin(a) * math.cos(h), math.cos(a) * math.cos(h), math.sin(h))); dot.default_value = d; sun.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
def area(l, t, p, col, sx, sy, only=None):
    L = bpy.data.lights.new('a', 'AREA'); L.shape = 'RECTANGLE'; L.size = sx; L.size_y = sy; L.energy = p; L.color = col; o = link(bpy.data.objects.new('a', L)); o.location = l; o.rotation_euler = (V(t) - V(l)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; o.visible_glossy = False
    if only: o.light_linking.receiver_collection = only
    return o, p
sh = bpy.data.collections.new('shards')
for o in sc.collection.all_objects:
    if o.name.startswith('v_'): sh.objects.link(o)
XL = [area((-2.5, 8.5, 1.2), (-5.5, -3, 2.6), 1500, (.50, .80, .90), 4, 2, sh), area((4.5, 8.5, 1.), (4.5, -4, 2.8), 900, (1, .70, .48), 4, 2, sh), area((0, 6, .6), (0, -3, 3.6), 420, (.62, .82, .90), 5, 3, sh), area((1.9, -12.6, 3.1), (1.8, 3.5, 0), 2600, (1, .80, .58), 1.1, .7)]
L = bpy.data.lights.new('core', 'POINT'); L.color = (1, .78, .55); L.shadow_soft_size = .5; q = link(bpy.data.objects.new('core', L)); q.location = (1.9, -8.2, 1.5); XL.append((q, 520))
riv = {'green': rival('green', GX, 0, 2.12), 'orange': rival('orange', OX, 0, 2.12)}; PF = puffs(); ws = [o for k, o in P.items() if k.startswith('wheel_')]
def haze():
    """morning air: far things fade to warm light, seen by the camera only"""
    for m in bpy.data.materials:
        if not m.name.startswith('st_') or m.name == 'st_net': continue
        t = m.node_tree; N = t.nodes.new; K = t.links.new; o = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL'); src = o.inputs['Surface'].links[0].from_socket
        def mm(op, a, b=0.):
            n = N('ShaderNodeMath'); n.operation = op
            for i, v in enumerate((a, b)):
                if isinstance(v, (int, float)): n.inputs[i].default_value = v
                else: K(v, n.inputs[i])
            return n.outputs[0]
        d = N('ShaderNodeCameraData').outputs['View Distance']; f = mm('MINIMUM', mm('SUBTRACT', 1., mm('EXPONENT', mm('MULTIPLY', mm('MAXIMUM', mm('SUBTRACT', d, 18.), 0.), -1 / 420.))), .50); f = mm('MULTIPLY', f, N('ShaderNodeLightPath').outputs['Is Camera Ray']); e = N('ShaderNodeEmission'); e.inputs[0].default_value = (.86, .80, .72, 1); e.inputs[1].default_value = 1.0; x = N('ShaderNodeMixShader'); K(f, x.inputs[0]); K(src, x.inputs[1]); K(e.outputs[0], x.inputs[2]); K(x.outputs[0], o.inputs['Surface'])
haze()
cy = sc.cycles; cy.max_bounces = 5; cy.transparent_max_bounces = 256; cy.sample_clamp_indirect = 5; v = sc.view_settings; v.view_transform = 'AgX'; v.look = 'AgX - Medium High Contrast'
C0, C1 = V((2.5, 8.6, .95)), V((1.85, 7.6, .62)); passf = next(f for f in range(LAUNCH, NF) if ypos(f) > C1.y); FLIP = passf + 1; print('PASS', passf, 'Y50', round(ypos(50), 1), 'Y54', round(ypos(54), 1))
def tpos(f):
    if f < LAUNCH: return V((-.2, -.5, .85)).lerp(V((0, .2, .62)), eio((f - 1) / 21, 1.6))
    return V((0, .2 + ypos(f) * .96, .62 + .08 * min(1, (f - LAUNCH) / 10)))
def nz(t, k): return math.sin(t * 2.9 + k) * .6 + math.sin(t * 4.3 + k * 1.7) * .4
def once(f):
    k = ease((f - 15) / 9); day = f >= FLIP; aim(*((24, 14) if day else (171, 10)))
    bg.inputs[1].default_value = .9 if day else lerp(.22, .85, ease((f - 14) / 13)); sun.data.energy = 4.2 if day else 5.5 * ease((f - 16) / 11); v.exposure = seq(f, ((15, -.15), (24, .25), (FLIP, .30), (FLIP + 4, .48)))
    for s, e in EMI: s.default_value = e * seq(f, ((15, 1.), (16, .35), (17, .9), (18, .2), (19, .5), (21, .10), (28, .03)))
    for q_, v_ in DAY: d_ = ease((f - 16) / 7); q_.default_value = tuple(x * lerp(1, 3.2, d_) + .030 * d_ for x in v_) + (1,)
    for o, e in ROOML: o.data.energy = e * seq(f, ((15, 1.), (16, .35), (17, .9), (18, .2), (19, .4), (21, 0.)))
    for o, e in XL: o.data.energy = e * ease((f - 15) / 10) * (1 - ease((f - 35) / 5))
    for o, e in zip(LT, LE): o.data.energy = e * seq(f, ((15, 1.), (24, .85), (passf, .85), (passf + 4, .55)))
    for o, w_ in KEEP: o.hide_render = f >= 18; w_.hide_render = f < 18
    for n, o in riv.items():
        o.hide_render = f < FLIP - 1
        for ch in o.children: ch.hide_render = o.hide_render
    for o, c_, m in BARS:
        o.hide_render = f > 24
        if m: m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 9 * seq(f, ((14, 1.), (15, .3), (16, .8), (17, 0.)))
    p = campos(f)
    for o, f0, pl, dr, s0, gr, life, al in PF:
        a = f - f0; on = 0 <= a < life; o.hide_render = not on
        if on: o.color[3] = al * min(1, (a + .4) / 1.6) * (1 - a / life) ** .8; o['face'] = tuple((p - (pl + dr * a)).to_track_quat('Z', 'Y').to_euler())
def campos(f):
    a = C0.lerp(C1, eio((f - 1) / (LAUNCH + 1), 1.7)); g = max(0, min(1, (f - LAUNCH) / 3)) * (1 - ease((f - passf - 1) / 5)); return a + V((nz(f, 1), nz(f, 2.4), nz(f, 5))) * (.002 + .012 * g)
def pose(f):
    y = ypos(f); root.location.y = y; u = f - LAUNCH; root.rotation_euler.x = D(seq(f, ((LAUNCH - 1, 0), (LAUNCH + 3, 1.5), (LAUNCH + 8, 1.1), (NF, .8)))); p = campos(f); look(cam, p, tpos(f)); c.dof.focus_distance = max(1.2, (V((0, y + (1.4 if f < passf else -1.2), .6)) - p).length)
    for w in ws: s = 1 if w.name.endswith('L') else -1; w.rotation_euler.x = s * (y / .345 + (0 if u < 0 or 'F' in w.name[-2:] else 11.2 * (1 - math.exp(-u / 6))))
    for n, o in riv.items(): o.location.y = RY[n](f); d = p - o.location; o.rotation_euler.z = math.atan2(d.x, -d.y) * .55
    for o, c_, m in BARS: a = max(0, f - 13.5) / 24; o.location = c_ + V((0, -9 * a * a - 1.2 * a, -4.9 * a * a if c_.z < .5 else 1.1 * a - 2.4 * a * a)); o.rotation_euler = (-2.6 * a, 0, 1.4 * a)
    for o, f0, pl, dr, s0, gr, life, al in PF:
        if not o.hide_render: a = f - f0; o.location = pl + dr * a; s = s0 + gr * max(a, 0) ** .92; o.scale = (s, s * .78, 1); o.rotation_euler = o['face']
def movers(): return [root, *ws, *riv.values(), *[b[0] for b in BARS]]
os.makedirs(OUT, exist_ok=True); shoot(pose, movers(), cam, FR, 317, OUT, W, SA, DEV, 15, ws, None, once)
