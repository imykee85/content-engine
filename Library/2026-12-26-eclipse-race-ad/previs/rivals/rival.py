"""The two rivals for Blender: build('green'|'orange') -> root empty, dict of parts (wheels are 'wheel_FR' ...). Bodies from rbody.py."""
import bpy, bmesh, math, os, sys, numpy as np; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from mathutils import Vector, Matrix
import ecar as E
V = Vector
def bodymat(n):
    M = bpy.data.materials.new('body_' + n); M.use_nodes = True; t = M.node_tree; p = t.nodes['Principled BSDF']; I = p.inputs
    for f, s in (('col', 'Base Color'), ('em', 'Emission Color')): x = t.nodes.new('ShaderNodeTexImage'); x.image = bpy.data.images.load(f'{HERE}/{n}_{f}.png', check_existing=True); x.interpolation = 'Cubic'; x.extension = 'EXTEND'; t.links.new(x.outputs[0], I[s])
    I['Emission Strength'].default_value = 3.2; I['Roughness'].default_value = .36; I['Coat Weight'].default_value = 1; I['Coat Roughness'].default_value = .02; I['Coat IOR'].default_value = 1.55; I['Specular IOR Level'].default_value = .35; return M
def build(n, root=None):
    keep = dict(E.MATS); E.MATS.clear(); root = root or E.link(bpy.data.objects.new('RIVAL_' + n, None)); P = {}; blk = E.mat('rv_black', (.010, .010, .011), .32, .3, .6); E.MATS['alu'] = blk; E.MATS['barrel'] = blk; E.MATS['tyrered'] = E.mat('rv_wall', (.05, .05, .05), .6); dk = E.mat('rv_dark', (.004, .004, .004), .7); C = E.carbon('rv_carbon'); d = np.load(f'{HERE}/{n}.npz'); bm_ = bodymat(n)
    for s, sx in (('R', 1), ('L', -1)):
        W, N, F, U = d['V'].copy(), d['N'].copy(), d['F'], d['UV'].copy(); U[:, 0] = U[:, 0] * .4992 + (.0004 if sx > 0 else .5004)
        if sx < 0: W[:, 0] *= -1; N[:, 0] *= -1; F = F[:, ::-1]
        me = bpy.data.meshes.new(f'{n}_{s}'); k = len(F); me.vertices.add(len(W)); me.vertices.foreach_set('co', W.ravel()); me.loops.add(k * 4); me.loops.foreach_set('vertex_index', F.astype('i4').ravel()); me.polygons.add(k); me.polygons.foreach_set('loop_start', np.arange(0, k * 4, 4, dtype='i4')); l = me.uv_layers.new(name='uv'); l.data.foreach_set('uv', U[F.ravel()].astype('f4').ravel()); me.materials.append(bm_); me.update(); me.polygons.foreach_set('use_smooth', np.ones(k, bool)); me.normals_split_custom_set_from_vertices(N); P['body_' + s] = E.link(bpy.data.objects.new(f'{n}_{s}', me), root)
        for (y, ra), nm, rear in zip(d['arch'], 'FR', (False, True)):
            o = E.revolve(f'liner{y}{s}', [(sx * .55, .05), (sx * .55, ra + .012), (sx * .955, ra + .004)], dk, root, 64); o.location = (0, y, .345); c = bpy.data.objects.new(f'{n}_corner_{nm}{s}', None); E.link(c, root); w = .335 if rear else .275; c.location = (sx * (.975 - w / 2), y, .349 if rear else .345); c.scale = (1, 1.012 if rear else 1.03, 1.012 if rear else 1.03)
            if sx < 0: c.rotation_euler = (0, 0, math.pi)
            E.brake(f'brk{nm}{s}', c, rear).location = (-.03, 0, 0); P[f'wheel_{nm}{s}'] = E.wheel(f'{n}_wheel_{nm}{s}', c, sx, rear)
    slab = lambda k, pts, th, m, b=.003: P.__setitem__(k, E.slab(f'{n}_{k}', pts, th, m, root, b))
    ell = lambda k, loc, sc, m, rot=(0, 0, 0): (bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, radius=1), setattr(bpy.context.object, 'scale', sc), setattr(bpy.context.object, 'location', loc), setattr(bpy.context.object, 'rotation_euler', rot), bpy.context.object.data.materials.append(m), bpy.ops.object.shade_smooth(), setattr(bpy.context.object, 'parent', root))
    slab('floor', [(-.90, -1.9, .10), (.90, -1.9, .10), (.90, 2.0, .10), (-.90, 2.0, .10)], .02, dk)
    if n == 'green':
        g = E.mat('rv_green', (.006, .27, .085), .32, 0, 1)
        sec = [(-2.24, 1.235), (-2.20, 1.262), (-2.10, 1.262), (-2.0, 1.235), (-1.955, 1.205), (-2.02, 1.205), (-2.12, 1.225)]; bm = bmesh.new(); A = [[bm.verts.new((x, y, z)) for y, z in sec] for x in (-.985, .985)]
        for j in range(len(sec)): q = (j + 1) % len(sec); bm.faces.new((A[0][j], A[0][q], A[1][q], A[1][j]))
        bm.faces.new(A[0]); bm.faces.new(A[1][::-1]); P['wing'] = E.bm_obj('green_wing', bm, E.mat('rv_wing', (.012, .012, .013), .5), root, ang=40)
        for s in (-1, 1):
            slab(f'plate{s}', [(s * .992, -2.31, 1.13), (s * .992, -1.99, 1.13), (s * .992, -1.99, 1.29), (s * .992, -2.31, 1.29)], .012, g)
            for o in (0, .05): slab(f'neck{s}{o}', [(s * (.585 + o * .2), -1.90 + o * 2, .92), (s * (.585 + o * .2), -1.80 + o * 2, .92), (s * (.585 + o * .2), -1.86 + o * 2, 1.24), (s * (.585 + o * .2), -1.98 + o, 1.285), (s * (.585 + o * .2), -2.12, 1.275), (s * (.585 + o * .2), -2.11, 1.255), (s * (.585 + o * .2), -1.95 + o, 1.255)], .008, blk)
            ell('mir', (s * .97, .26, .945), (.085, .06, .045), g); slab(f'mst{s}', [(s * .80, .30, .80), (s * .80, .36, .80), (s * .97, .29, .92), (s * .97, .24, .92)], .014, blk)
            for x in (.22, .46, .70): slab(f'dif{x}{s}', [(s * x, -1.75, .10), (s * x, -2.03, .13), (s * x, -2.05, .30), (s * x, -1.85, .30)], .010, C)
        sp, sz, tail = 2.17, .105, -2.05
    else:
        rd = blk
        for s in (-1, 1): ell('mir', (s * .98, .66, .835), (.085, .10, .048), blk, (0, 0, -.12 * s)); slab(f'mst{s}', [(s * .80, .80, .745), (s * .80, .87, .745), (s * .96, .74, .80), (s * .96, .66, .80)], .016, blk); E.revolve(f'exh{s}', [(0, .030), (0, .052), (.10, .052), (.10, .046), (.004, .044)], E.mat('rv_ti', (.30, .29, .28), .25, 1), root, 48).matrix_local = Matrix.Translation((s * .385, -2.055, .35)) @ Matrix.Rotation(math.pi / 2, 4, 'Z')
        sec = [(-2.02, .965), (-1.98, .955), (-1.84, .925), (-1.84, .905), (-1.98, .925), (-2.02, .950)]; bm = bmesh.new(); X = np.linspace(-.80, .80, 25); A = [[bm.verts.new((x, y + .16 * abs(x) ** 2.4, z - .035 * abs(x / .8) ** 3)) for y, z in sec] for x in X]
        for a, b in zip(A, A[1:]):
            for j in range(len(sec)): q = (j + 1) % len(sec); bm.faces.new((a[j], a[q], b[q], b[j]))
        bm.faces.new(A[0]); bm.faces.new(A[-1][::-1]); P['wing'] = E.bm_obj('orange_wing', bm, E.mat('rv_wing', (.012, .012, .013), .5), root, ang=40)
        for s in (-1, 1):
            for x in (.18, .50): slab(f'dif{x}{s}', [(s * x, -1.70, .10), (s * x, -2.02, .12), (s * x, -2.02, .28), (s * x, -1.8, .28)], .010, C)
        sp, sz, tail = 2.32, .125, -1.98
    bm = bmesh.new(); k = 41; T, Bt = [], []
    for i in range(k): u = -1 + 2 * i / (k - 1); x = .97 * u; ye = sp - .36 * abs(u) ** 2.6; T.append([bm.verts.new((x, y, sz + .008)) for y in (1.7, ye - .012, ye)]); Bt.append([bm.verts.new((x, y, sz - .008)) for y in (1.7, ye)])
    for i in range(k - 1): bm.faces.new((T[i][0], T[i + 1][0], T[i + 1][1], T[i][1])); bm.faces.new((T[i][1], T[i + 1][1], T[i + 1][2], T[i][2])); bm.faces.new((T[i][2], T[i + 1][2], Bt[i + 1][1], Bt[i][1])); bm.faces.new((Bt[i][0], Bt[i][1], Bt[i + 1][1], Bt[i + 1][0]))
    P['splitter'] = E.bm_obj(n + '_splitter', bm, C, root, ang=40); slab('diffuser', [(-.80, -1.62, .11), (.80, -1.62, .11), (.78, tail - .04, .23), (-.78, tail - .04, .23)], .014, C)
    for s in (-1, 1): slab(f'sill{s}', [(s * .78, -.98, .115), (s * .985, -.96, .105), (s * .975, .93, .105), (s * .78, 1.0, .12)], .014, C)
    E.MATS.clear(); E.MATS.update(keep); return root, P
if __name__ == '__main__':
    n, vw, out, W = sys.argv[sys.argv.index('--') + 1:][:4]; W = int(W); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; root, P = build(n); w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.35, .42, .5, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .6
    bpy.ops.mesh.primitive_plane_add(size=60); f = bpy.context.object; f.data.materials.append(E.mat('floor_', (.10, .10, .10), .5))
    for l, t, e, sx, sy in (((-4, 3, 5), (0, 0, .5), 700, 5, 3), ((5, -2, 4), (0, 0, .5), 350, 3, 5), ((0, 0, 6), (0, 0, 0), 300, 6, 2)): L = bpy.data.lights.new('a', 'AREA'); L.shape = 'RECTANGLE'; L.size = sx; L.size_y = sy; L.energy = e; o = E.link(bpy.data.objects.new('a', L)); o.location = l; o.rotation_euler = (V(t) - V(l)).to_track_quat('-Z', 'Y').to_euler()
    c = bpy.data.cameras.new('c'); c.lens = 55; o = E.link(bpy.data.objects.new('c', c)); sc.camera = o; p = dict(fq=(4.6, 6.4, 1.5), rq=(4.2, -6.6, 1.7), side=(8.2, .1, 1.0), top=(3., -4.5, 7.))[vw]; o.location = p; o.rotation_euler = (V((0, .1, .55)) - V(p)).to_track_quat('-Z', 'Y').to_euler(); r = sc.render; r.engine = 'CYCLES'; sc.cycles.samples = 20; sc.cycles.use_denoising = True; r.resolution_x = W; r.resolution_y = W * 9 // 16; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; r.filepath = out; bpy.ops.render.render(write_still=True)
