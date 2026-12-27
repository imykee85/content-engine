"""Frames 17 and 18: one shot, Escapement's 2G. The camera stands in front of the car and off to its right while the showroom breaks
apart behind it (17), then whips round to follow it down the straight, where the two rivals are already racing (18)."""
import bpy,sys,math,os,random;H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);sys.path.insert(0,'/home/user/astra-studio/External-Tools/escapement/lib')
from mathutils import Vector,Matrix
import ecar,room,stadium,act2lib as A
a=sys.argv[sys.argv.index('--')+1:];out,which,W,SA=a[0],a[1],int(a[2]),int(a[3]);FR=int(a[4]) if len(a)>4 else 27
F='/tmp/claude-0/s/829650476408/scratchpad/f17/'
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;R=random.Random(7)
def link(o):sc.collection.objects.link(o);return o
# ---------------------------------------------------------------- the showroom, as Escapement's shards
CUBE=.17
def shardmat(m):
    m=m.copy();t=m.node_tree
    for tc in [n for n in t.nodes if n.type=='TEX_COORD']:
        at=t.nodes.new('ShaderNodeAttribute');at.attribute_type='INSTANCER';at.attribute_name='rest'
        for l in list(tc.outputs['Object'].links):t.links.new(at.outputs['Vector'],l.to_socket)
    p=t.nodes.get('Principled BSDF')
    if p:
        s=p.inputs['Emission Strength'];s.default_value*=.10
        c=p.inputs['Base Color']
        if not c.is_linked:c.default_value=tuple(min(1,v*3.2+.030) for v in c.default_value[:3])+(1,)     # daylight on the broken panels
        if not p.inputs['Roughness'].is_linked:p.inputs['Roughness'].default_value=.7
    for n in t.nodes:
        if n.type=='EMISSION' and not n.inputs['Strength'].is_linked:n.inputs['Strength'].default_value*=.10
    return m
def breakup(name,P,m,seed,**k):
    me=bpy.data.meshes.new(name);me.from_pydata(P,[],[]);o=link(bpy.data.objects.new(name,me));o.modifiers.new('voxels','NODES').node_group=A._gn_debris_group(name+'_gn',CUBE,ORIGIN,seed,shardmat(m),avoid=((1.85,7.6,.62),1.3),**k)
def grid(p,q,r,s):
    nu=max(1,round((q-p).length/CUBE));nv=max(1,round((s-p).length/CUBE));return [tuple(round(c,3) for c in p.lerp(q,u/nu).lerp(s.lerp(r,u/nu),v/nv)) for u in range(nu+1) for v in range(nv+1)]
ORIGIN=(1.9,-10.5,1.5)
def showroom():
    room.build();bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();seed=1
    wave=dict(t0=10.,v=.46,acc=.032,A=8.,sink=(1.9,-22.,1.6))
    for o in list(sc.collection.all_objects):
        if o.type=='LIGHT':bpy.data.objects.remove(o);continue
        if o.type!='MESH':continue
        n=o.name;mw=o.matrix_world.copy();m=o.data.materials[0];sz=o.dimensions;A.VOX.update(wave);k=dict(up=.8,burst=1.6,big=.28,thin=.42,cull_y=-17.5);V=Vector
        if n.startswith(('redline','barfoot')):bpy.data.objects.remove(o);continue
        if max(sz)>40 and sz.z<.01:A.VOX.update(t0=2.,v=.9,acc=.05);P=grid(V((-6.4,-10,.02-CUBE/2)),V((6.4,-10,.02-CUBE/2)),V((6.4,9,.02-CUBE/2)),V((-6.4,9,.02-CUBE/2)));k.update(up=1.3,burst=.8,big=.08,thin=.55)
        elif max(sz)>40:P=grid(V((-6.6,-11,3.7)),V((6.6,-11,3.7)),V((6.6,10,3.7)),V((-6.6,10,3.7)));k.update(up=-.5,burst=1.2,big=.2,thin=.5)
        else:
            me=o.evaluated_get(dg).to_mesh();f_=sorted(me.polygons,key=lambda f:-f.area);S=set()
            for f in f_:
                if len(f.vertices)!=4 or (n.startswith(('pan','strip')) and f.area<f_[0].area*.5):continue
                v=[mw@me.vertices[i].co for i in f.vertices]
                if n.startswith(('pan','strip')) and abs(v[0].x)>6.46:continue
                S.update(grid(*v))
            P=[p for i,p in enumerate(sorted(S))]
            if n.startswith(('wall','curtain')):P=P[::3] if n.startswith('wall') else P[::6]
        if n.startswith('wall'):A.VOX.update(t0=15.5,v=.42,acc=.03);k.update(big=.22,thin=.10,burst=2.4,cull_y=-26)
        if n.startswith('ring'):A.VOX.update(t0=9.,v=.75,acc=.05);k.update(big=.05,thin=.35,up=1.2)
        if n.startswith('ring'):P=[p for p in P if abs(p[0])>1.7 and p[1]<1.4]
        if n.startswith('pan1') or n.startswith('pan-1') or max(sz)>40 and sz.z>.01:
            rr=random.Random(seed);red=[p for p in P if rr.random()<.075];P=[p for p in P if p not in set(red)];q=bpy.data.materials.get('redchip')
            if not q:q=bpy.data.materials.new('redchip');q.use_nodes=True;q.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.17,.002,.003,1);q.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.45
            if red:breakup('v_r'+n,red,q,seed+17,**k)
        if P:breakup('v_'+n,P,m,seed,**k)
        seed+=61;bpy.data.objects.remove(o)
# ---------------------------------------------------------------- dust and tyre smoke: soft cards that face the camera
def puff(p,size,al,col,cam,seed):
    me=bpy.data.meshes.new('puff');me.from_pydata([(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)],[],[(0,1,2,3)]);o=link(bpy.data.objects.new('puff',me));o.location=p;o.scale=(size,size*.72,1);o.rotation_euler=(Vector(cam)-Vector(p)).to_track_quat('Z','Y').to_euler();o.visible_shadow=False;o.visible_glossy=False
    if not hasattr(puff,'m'):
        m=bpy.data.materials.new('puff');m.use_nodes=True;t=m.node_tree;N=t.nodes.new;K=t.links.new;t.nodes.remove(t.nodes['Principled BSDF']);tc=N('ShaderNodeTexCoord');oi=N('ShaderNodeObjectInfo')
        ln=N('ShaderNodeVectorMath');ln.operation='LENGTH';K(tc.outputs['Object'],ln.inputs[0]);nz=N('ShaderNodeTexNoise');nz.noise_dimensions='4D';nz.inputs['Scale'].default_value=1.5;nz.inputs['Detail'].default_value=7;nz.inputs['Roughness'].default_value=.58;K(tc.outputs['Object'],nz.inputs['Vector']);w=N('ShaderNodeMath');w.operation='MULTIPLY';w.inputs[1].default_value=90;K(oi.outputs['Random'],w.inputs[0]);K(w.outputs[0],nz.inputs['W'])
        q=N('ShaderNodeMath');q.operation='MULTIPLY_ADD';q.inputs[1].default_value=1.5;q.inputs[2].default_value=-.35;K(nz.outputs[0],q.inputs[0]);f=N('ShaderNodeMath');f.operation='SUBTRACT';K(q.outputs[0],f.inputs[0]);l2=N('ShaderNodeMath');l2.operation='POWER';l2.inputs[1].default_value=2.;K(ln.outputs['Value'],l2.inputs[0]);K(l2.outputs[0],f.inputs[1])
        mr=N('ShaderNodeMapRange');mr.interpolation_type='SMOOTHSTEP';mr.inputs[1].default_value=-.05;mr.inputs[2].default_value=.75;K(f.outputs[0],mr.inputs[0]);al_=N('ShaderNodeMath');al_.operation='MULTIPLY';K(mr.outputs[0],al_.inputs[0]);K(oi.outputs['Alpha'],al_.inputs[1])
        tr=N('ShaderNodeBsdfTransparent');em=N('ShaderNodeEmission');K(oi.outputs['Color'],em.inputs[0]);mx=N('ShaderNodeMixShader');K(al_.outputs[0],mx.inputs[0]);K(tr.outputs[0],mx.inputs[1]);K(em.outputs[0],mx.inputs[2]);K(mx.outputs[0],t.nodes['Material Output'].inputs['Surface']);puff.m=m
    me.materials.append(puff.m);o.color=(*col,al);return o
def rival(name,x,y,w):
    im=bpy.data.images.load(F+name+'.png');h=w*im.size[1]/im.size[0];me=bpy.data.meshes.new(name);me.from_pydata([(-w/2,0,0),(w/2,0,0),(w/2,0,h),(-w/2,0,h)],[],[(0,1,2,3)]);u=me.uv_layers.new()
    for l,c in zip(u.data,((0,0),(1,0),(1,1),(0,1))):l.uv=c
    o=link(bpy.data.objects.new(name,me));o.location=(x,y,.0);o.visible_shadow=False;m=bpy.data.materials.new(name);m.use_nodes=True;t=m.node_tree;t.nodes.remove(t.nodes['Principled BSDF']);tx=t.nodes.new('ShaderNodeTexImage');tx.image=im;e=t.nodes.new('ShaderNodeEmission');e.inputs[1].default_value=1.05;t.links.new(tx.outputs[0],e.inputs[0]);tr=t.nodes.new('ShaderNodeBsdfTransparent');mx=t.nodes.new('ShaderNodeMixShader');t.links.new(tx.outputs[1],mx.inputs[0]);t.links.new(tr.outputs[0],mx.inputs[1]);t.links.new(e.outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],t.nodes['Material Output'].inputs['Surface']);me.materials.append(m)
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y+2.2,.62));b=bpy.context.object;b.scale=(1.85,4.3,1.0);b.visible_camera=False;b.visible_glossy=False
    return o
# ---------------------------------------------------------------- build
if which=='17':showroom();sc.frame_set(FR)
stadium.build();root,P=ecar.build()
c=bpy.data.cameras.new('c');co=link(bpy.data.objects.new('c',c));sc.camera=co;c.lens=24;c.clip_end=2500;c.dof.use_dof=True;c.dof.aperture_fstop=4
CAM=Vector((1.85,7.6,.62))
def lin(r,g,b):return tuple((v/255)**2.2 for v in (r,g,b))
if which=='17':
    root.location.y=.35;T=Vector((0,.55,.66));stadium.sky(171,10,.85);c.dof.focus_distance=5.2
    room.paint_light(root)
    for o in sc.collection.all_objects:
        if o.type=='LIGHT' and o.data.type=='AREA':o.data.energy*=.85
    for s in (-1,1):
        for i in range(9):puff((s*(.9+.10*i)+R.uniform(-.2,.2),-1.5-i*.42,.22+.07*i),.45+.20*i,.42*(1-i/11),lin(232,196,160),CAM,i)
    for i in range(16):puff((1.9+R.uniform(-2.6,2.6),-11-R.uniform(0,9),1.1+R.uniform(-.6,1.6)),2.4+R.uniform(0,1.6),.36,lin(255,214,168),CAM,i)
else:
    root.location.y=16.;T=Vector((0,15.6,.78));stadium.sky(24,14,.9).data.energy=4.;c.dof.focus_distance=8.
    rival('green',3.75,21.8,2.12);rival('orange',1.42,27.4,2.12)
    for x0,y0,g in ((3.75,21.8,1.),(1.42,27.4,.9),(0,13.9,.5)):
        for s in (-1,1):
            for i in range(12):puff((x0+s*(.78+.05*i)+R.uniform(-.12,.12),y0-.15-i*(.42 if y0>14 else .26),.12+.055*i),(.26+.13*i)*g,.50*(1-i/13)*g,lin(226,214,200),CAM,i)
def area(l,t,p,col,sx,sy,only=None):
    L=bpy.data.lights.new('a','AREA');L.shape='RECTANGLE';L.size=sx;L.size_y=sy;L.energy=p;L.color=col;o=link(bpy.data.objects.new('a',L));o.location=l;o.rotation_euler=(Vector(t)-Vector(l)).to_track_quat('-Z','Y').to_euler();o.visible_camera=False;o.visible_glossy=False
    if only:o.light_linking.receiver_collection=only
    return o
if which=='17':
    sh=bpy.data.collections.new('shards')
    for o in sc.collection.all_objects:
        if o.name.startswith('v_'):sh.objects.link(o)
    area((-2.5,8.5,1.2),(-5.5,-3,2.6),1500,(.50,.80,.90),4,2,sh);area((4.5,8.5,1.),(4.5,-4,2.8),900,(1,.70,.48),4,2,sh);area((0,6,.6),(0,-3,3.6),420,(.62,.82,.90),5,3,sh)
    area((1.9,-12.6,3.1),(1.8,3.5,0),2600,(1,.80,.58),1.1,.7);L=bpy.data.lights.new('core','POINT');L.energy=520;L.color=(1,.78,.55);L.shadow_soft_size=.5;q=link(bpy.data.objects.new('core',L));q.location=(1.9,-8.2,1.5)
else:
    room.paint_light(root)
    for o in sc.collection.all_objects:
        if o.type=='LIGHT' and o.data.type=='AREA':o.location.y+=16;o.data.energy*=.55
    import bmesh
    dk=bpy.data.materials.new('dk');dk.use_nodes=True;q=dk.node_tree.nodes['Principled BSDF'];q.inputs['Base Color'].default_value=(.045,.05,.055,1);q.inputs['Roughness'].default_value=.6;rd=dk.copy();rd.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.35,.012,.014,1)
    f=(T-CAM).normalized();rt=f.cross(Vector((0,0,1))).normalized();up=rt.cross(f)
    for i in range(130):                      # the last of the showroom, still flying past the edges of the lens
        z=R.uniform(2.6,11);an=R.uniform(-.35,math.pi+.35);e=R.uniform(.92,1.3);u=math.cos(an)*e*.75*z;v=math.sin(an)*e*.42*z;p=CAM+f*z+rt*u+up*v
        if p.z<.1:continue
        bm=bmesh.new()
        for k in range(9):bm.verts.new([R.uniform(-1,1)*w_ for w_ in (.19,.14,.06)])
        h=bmesh.ops.convex_hull(bm,input=bm.verts);bmesh.ops.delete(bm,geom=[g for g in h['geom_interior'] if isinstance(g,bmesh.types.BMVert)],context='VERTS');me=bpy.data.meshes.new('chip');bm.to_mesh(me);bm.free();me.materials.append(rd if R.random()<.16 else dk);o=link(bpy.data.objects.new('chip',me));o.location=p;o.rotation_euler=[R.uniform(0,6) for _ in 'xyz'];o.scale=(R.uniform(.5,1.5),)*3
co.location=CAM;co.rotation_euler=(T-CAM).to_track_quat('-Z','Y').to_euler()
r=sc.render;r.engine='CYCLES';cy=sc.cycles;cy.samples=SA;cy.use_denoising=True;cy.max_bounces=5;cy.transparent_max_bounces=40;cy.sample_clamp_indirect=5;r.resolution_x=W;r.resolution_y=W*9//16;r.use_persistent_data=True
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.25;r.filepath=out+'.png';bpy.ops.render.render(write_still=True)
# distance pass for the morning haze
m=bpy.data.materials.new('z');m.use_nodes=True;t=m.node_tree;t.nodes.remove(t.nodes['Principled BSDF']);cd=t.nodes.new('ShaderNodeCameraData');q=t.nodes.new('ShaderNodeMath');q.operation='DIVIDE';q.inputs[1].default_value=500;t.links.new(cd.outputs['View Distance'],q.inputs[0]);e=t.nodes.new('ShaderNodeEmission');t.links.new(q.outputs[0],e.inputs[0]);t.links.new(e.outputs[0],t.nodes['Material Output'].inputs['Surface'])
for o in sc.collection.all_objects:
    if o.name.startswith('puff'):o.hide_render=True
if which=='17':sc.view_layers[0].material_override=m
else:
    for o in sc.collection.all_objects:
        if o.type!='MESH' or not o.data.materials:continue
        if o.name in ('green','orange'):
            g=o.data.materials[0].copy();o.data.materials[0]=g;h=g.node_tree;e2=[n for n in h.nodes if n.type=='EMISSION'][0];e2.inputs[1].default_value=1
            for l in list(e2.inputs[0].links):h.links.remove(l)
            v=(o.location-CAM).length/500;e2.inputs[0].default_value=(v,v,v,1)
        else:
            for i in range(len(o.data.materials)):o.data.materials[i]=m
sc.world.node_tree.nodes['Background'].inputs[1].default_value=9;cy.samples=12;cy.use_denoising=False;c.dof.use_dof=False;sc.view_settings.view_transform='Raw';sc.view_settings.look='None';sc.view_settings.exposure=0;r.image_settings.color_depth='16';r.filepath=out+'_z.png';bpy.ops.render.render(write_still=True)
