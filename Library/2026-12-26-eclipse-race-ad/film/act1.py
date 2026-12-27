"""Film frames 1 to 156, inside the engine. blender -b -P act1.py -- out frames width samples device"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scenes1 as S
from scenes1 import *
from fr import *
A = sys.argv[sys.argv.index('--') + 1:]; OUT, FR, W, SA, DEV = A[0], frames_of(A[1]), int(A[2]), int(A[3]), A[4]
def settings(volume):
    sc = bpy.context.scene; c = sc.cycles; c.max_bounces = 8; c.glossy_bounces = 5; c.diffuse_bounces = 2; c.transmission_bounces = 6; c.volume_bounces = 0; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 6.0
    if volume and hasattr(c, 'volume_biased'): c.volume_biased = True; c.volume_step_rate = 1.0; c.volume_max_steps = 160
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = 0
def new():
    reset(); S.H.clear(); S.M.clear(); S.M.update(library()); return S.H
def ride(cam, o):
    bpy.context.view_layer.update(); mw = o.matrix_world.copy(); o.parent = cam; o.matrix_parent_inverse = cam.matrix_world.inverted(); o.matrix_world = mw
def expo(v): bpy.context.scene.view_settings.exposure = v
def emk(prefix, k):
    for m in bpy.data.materials:
        if m.name.startswith(prefix):
            for n in m.node_tree.nodes:
                if n.type in ('EMISSION', 'BSDF_PRINCIPLED'):
                    q = n.inputs['Strength' if n.type == 'EMISSION' else 'Emission Strength']; key = 'k_' + n.name; m[key] = m.get(key, q.default_value); q.default_value = m[key] * k
SHOTS = {}
def shot(first, n):
    def d(f): SHOTS[first] = (n, f); return f
    return d
@shot(1, 48)
def s1(fr):
    H = new(); gears(False); settings(False); cam = H['cam']; T = Vector((.06, 0, .06)); P0 = cam.location.copy(); F0 = cam.data.dof.focus_distance; ride(cam, H['bg']); L = H['L']; E = [l.data.energy for l in L]; k0 = L[0].location.copy(); p1, p2, ra = H['ph']; g1, g2 = H['g1'][0], H['g2'][0]; z1, z2 = g1.rotation_euler.z, g2.rotation_euler.z
    def turn(t):                                                       # the starter bites, a small kick back, then it runs up
        if t < 30: return .0
        if t < 33: return -.012 * ease((t - 30) / 3)
        u = t - 33; return -.012 + (.0021 * u * u if u < 13 else .3549 + .0546 * (u - 13))
    def pose(t):
        a = turn(t); g1.rotation_euler.z = z1 + a; g2.rotation_euler.z = z2 - a * ra
        kick = .012 * math.exp(-max(0, t - 33) / 3.) * math.sin((t - 33) * 2.4) if t > 33 else 0
        d = lerp(1.13, .90, eio(t / 47, 1.35)); p = T + (P0 - T) * d + Vector((0, 0, kick)); look(cam, p, T + Vector((0, 0, kick * .4))); cam.data.dof.focus_distance = F0 + (P0 - T).length * (d - 1)
        sw = ease((t - 3) / 30); L[0].data.energy = E[0] * (.02 + .98 * sw) * (0 if t < 1 else 1); L[0].location = k0 + Vector((2.6, 1.8, -3.2)) * (1 - sw); L[0].rotation_euler = (Vector((.5, 0, .1)) - L[0].location).to_track_quat('-Z', 'Y').to_euler() if L[0].rotation_mode != 'QUATERNION' else L[0].rotation_euler
        for l, e, s0 in zip(L[1:], E[1:], (15, 8, 18)): l.data.energy = e * (.03 + .97 * ease((t - s0) / 22))
        b = .06 + .94 * ease((t - 9) / 28); emk('haze', b); emk('bk', b); emk('d', .25 + .75 * b); expo(-7 * (1 - ease((t + 1) / 9)))
    return pose, [g1, g2], cam, []
@shot(49, 14)
def s2(fr):
    H = new(); port(); settings(True); cam = H['cam']; T = Vector((.02, 0, 0)); P0 = cam.location.copy(); F0 = cam.data.dof.focus_distance; ride(cam, H['bg']); V, Sp, C = H['valve'], H['spray'], H['cone'][0]
    def pose(t):
        for k, v in enumerate(V):
            u = t - 2.2 - k * .5; z = -.34 * (ease(u / 4.4) if u < 4.4 else 1 - .045 * math.exp(-(u - 4.4) / 1.4) * abs(math.sin((u - 4.4) * 1.5))); v.location.z = z
        for k, o in enumerate(Sp): s = max(1e-4, (t - 2.6 - k * 1.15) / 5.2); o.scale = (s,) * 3 if s < 1.35 else (1e-4,) * 3
        g = ease((t - 2.4) / 3.2); C.scale = (max(g, 1e-3),) * 3; H['sprayflow'].default_value = (0, 0, -.32 * t)
        a = D(-3.4 * t / 13); d = 1.035 - .07 * t / 13; v = P0 - T; v = Vector((v.x * cos(a) - v.y * sin(a), v.x * sin(a) + v.y * cos(a), v.z)) * d; j = .018 * math.exp(-max(0, t - 6.6) / 1.3) * math.sin((t - 6.6) * 2.6) if t > 6.6 else 0; look(cam, T + v + Vector((0, 0, j)), T + Vector((0, 0, j * .5))); cam.data.dof.focus_distance = F0 + (P0 - T).length * (d - 1)
    return pose, V + Sp + [C], cam, []
@shot(63, 14)
def s3(fr):
    H = new(); bore(); settings(True); cam = H['cam']; T = Vector((.05, .1, .42)); P0 = cam.location.copy(); F0 = cam.data.dof.focus_distance; ride(cam, H['bg']) if 'bg' in H else None; pi = H['piston'][0]; fi, bl = H['fire'][0], H['blue'][0]; zf = fi.location.z; Pt = H['P']; Ep = [p.data.energy for p in Pt]
    fl = [0, 0, 0, .7, .2, 1., .8, 1., .6, .9, .5, .25, .1, 0, 0, 0]
    def pose(t):
        i = int(max(0, min(14, t))); sp = lerp(fl[i], fl[i + 1], max(0, min(1, t - i))); emk('arc', sp * 1.15)
        for k, o in enumerate(H['arc']): o.rotation_euler.z = 0; o.hide_render = sp < .02 or (int(t + .5) + k) % 3 == 2 and k > 0
        g = max(0, (t - 4.2) / 8.); pi.location.z = -1.15 * max(0, (t - 6.4) / 7.) ** 1.8; fi.location.z = zf + pi.location.z * .5; k = ease((t - 4.) / 2.6); fi.scale = (lerp(.35, 1.12, ease(g * 1.25)),) * 2 + (lerp(.45, 1., ease(g * 1.3)) + max(0, -pi.location.z) * .55,)
        H['fire_r'].default_value = lerp(1.25, .27, ease(g * 1.2)); H['fire_k'].default_value = k * lerp(1.35, 1., g); H['blue_k'].default_value = max(sp * .5, k) * (1 - .55 * ease(g)); H['fireroll'].default_value = (-.085 * t, 0, -.05 * t); H['firelick'].default_value = (0, 0, -.13 * t)
        Pt[0].data.energy = Ep[0] * (sp * 2.2 + .8 * k); Pt[1].data.energy = Ep[1] * k * lerp(1.7, 1.1, g); Pt[2].data.energy = Ep[2] * k * lerp(1.7, 1.1, g)
        for p, z in zip(Pt[1:], (.30, .28)): p.location.z = z + pi.location.z * .6
        a = D(-3.2 * t / 13); d = 1.03 - .06 * t / 13; v = P0 - T; v = Vector((v.x * cos(a) - v.y * sin(a), v.x * sin(a) + v.y * cos(a), v.z)) * d; j = .03 * math.exp(-max(0, t - 5) / 1.6) * math.sin((t - 5) * 2.3) if t > 5 else 0; look(cam, T + v + Vector((j * .5, 0, j)), T + Vector((0, 0, j * .5))); cam.data.dof.focus_distance = F0 + (P0 - T).length * (d - 1)
    return pose, [pi, fi, bl], cam, []
@shot(77, 24)
def s4(fr):
    H = new(); crank(); settings(False); cam = H['cam']; T = Vector((-.35, 0, .6)); P0 = cam.location.copy(); F0 = cam.data.dof.focus_distance; r, Lc, a0 = .46, 1.85, .35; ride(cam, H['bg']); bpy.context.view_layer.update(); f = (T - P0).normalized(); rt = f.cross(Vector((0, 0, 1))).normalized()
    dk = metal('pillar', (.05, .05, .05), (.3, .5), 'ground'); q0 = P0 - rt * 1.55
    for s_, x in ((3.0, -.10), (3.4, 2.55)): rod(.10, 9, dk, None, q0 + f * s_ + rt * x)
    zA, zB = H['gA'][0].rotation_euler.z, H['gB'][0].rotation_euler.z; near = 11.2
    def pose(t):
        a = a0 + .235 * t
        for e, h in zip(H['web'], H['webt']): e.rotation_euler.x = -(h + a)
        for o, (x, h) in zip(H['pin'], H['pint']): o.location = (x, r * sin(h + a), r * cos(h + a))
        for e, p, (xo, h, b) in zip(H['con'], H['pist'], H['cont']):
            ax = Vector((0, -sin(b), cos(b))); pin = Vector((0, r * sin(h + a), r * cos(h + a))); al = pin.dot(ax); per = pin - ax * al; top = ax * (al + math.sqrt(max(Lc * Lc - per.length_squared, .01))); v = (top - pin).normalized(); e.rotation_mode = 'QUATERNION'; q = Matrix((Vector((1, 0, 0)), v.cross(Vector((1, 0, 0))), v)).transposed().to_quaternion(); e.rotation_quaternion = q if q.dot(e.rotation_quaternion) >= 0 else -q; e.location = (xo, pin.y, pin.z); p.location = Vector((xo, 0, 0)) + top + ax * .86 * .62
        H['gA'][0].rotation_euler.z = zA - .235 * t; H['gB'][0].rotation_euler.z = zB + .235 * t * 34 / 20
        for o, (p, v, ph) in zip(H['fly'], H['flyv']): u = (t + ph) % 26; o.location = p + v * u + Vector((0, 0, -.0085)) * u * u if 0 < u < 25 else Vector((0, 0, -50))
        u = eio(t / 23, 1.5); s = lerp(-1.55, 1.25, u); look(cam, P0 + rt * s + Vector((0, 0, -.12 * u)), T + rt * s * .80); cam.data.dof.focus_distance = lerp(near, F0 - .1 * s, ease(t / 6))
    return pose, H['web'] + H['pin'] + H['con'] + H['pist'] + H['gA'] + H['gB'] + H['fly'], cam, []
@shot(101, 32)
def s5(fr):
    H = new(); tunnel(); settings(True); cam = H['cam']; w = H['turbo'][0]; E0 = {o.name: o.data.energy for o in bpy.context.scene.objects if o.type == 'LIGHT'}; END = Vector((.9, 10.9, 1.15)); v = [.42 + 1.0 * ease((f - 4) / 20) for f in range(36)]; tot = sum(v[:32])
    def pos(t):
        t = max(0, t); i = int(min(34, t)); y = (sum(v[:i]) + v[i] * (t - i)) / tot * 10.9; q = y / 10.9; k = 1 - ease((q - .55) / .45); return Vector((lerp(.15, .9, q) + .32 * sin(y * .62) * k * ease(q * 5), y, lerp(.35, 1.15, q) + .20 * sin(y * .5 + .5) * k * ease(q * 5)))
    def pose(t):
        p = pos(t); fw = (pos(t + 1.6) - pos(t - .6)).normalized(); b = ease((t - 14) / 14); fw = (fw * (1 - b) + (Vector((.9, 15, 1.15)) - p).normalized() * b).normalized(); acc = pos(t + 2) - pos(t) * 2 + pos(max(0, t - 2)); look(cam, p, p + fw * 5, D(-4) * (1 - b) + max(-.35, min(.35, -acc.x * 3.2)) * (1 - b)); cam.data.dof.focus_distance = lerp(7., (Vector((.9, 15, 1.15)) - p).length, ease((t - 12) / 12))
        w.rotation_euler.z = .4 - (.10 * t + .0105 * max(0, t - 6) ** 2); H['gasflow'].default_value = (0, -.42 * t - .012 * t * t, 0); k = 1 + 1.6 * ease((t - 22) / 9); emk('gas', k)
        for o in bpy.context.scene.objects:
            if o.name in E0: o.data.energy = E0[o.name] * (1 + .5 * ease((t - 22) / 9))
        expo(.9 * ease((t - 26) / 5))
    return pose, [w], cam, [w] + list(w.children_recursive)
@shot(133, 24)
def s6(fr):
    H = new(); wheel(); settings(False); cam = H['cam']; w = H['turbo'][0]; ride(cam, H['bg'])
    ang = [0.]
    for i in range(30): ang.append(ang[-1] + D(lerp(9, 26, min(1, i / 19) ** 1.5)))
    def pose(t):
        i = int(max(0, min(28, t))); w.rotation_euler.z = -(ang[i] + (ang[i + 1] - ang[i]) * (t - i)); u = 1 - (1 - min(1, max(0, (t + .3) / 15))) ** 2.6; d = lerp(14.6, 12.0, u); s = .02 * ease((t - 8) / 15); look(cam, Vector((s * sin(t * 2.1) * .6, -d, s * cos(t * 2.7) * .6)), Vector((0, 0, 0))); cam.data.dof.focus_distance = d - .1; expo(.8 * math.exp(-max(0, t) / 2.6))
    S.H['shutter'] = lambda t: lerp(.5, 1.25, ease((t - 6) / 14)); return pose, [w], cam, [w] + list(w.children_recursive)
os.makedirs(OUT, exist_ok=True)
for first, (n, fn) in SHOTS.items():
    fr = [f for f in FR if first <= f < first + n]
    if fr: pose, mv, cam, st = fn(fr); shoot(pose, mv, cam, fr, first, OUT, W, SA, DEV, 0, st, S.H.get('shutter'))
