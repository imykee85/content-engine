"""Frames 8 to 16 (and 13a): Escapement's shots 2A to 2F, same cameras and lenses, our car in our showroom.
blender -b -P shots3.py -- outprefix 8,9,10 width samples"""
import bpy,bmesh,sys,math,os,random;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector,Matrix,Quaternion
import ecar,room,guts
a=sys.argv[sys.argv.index('--')+1:];out,which,W,SA=a[0],a[1].split(','),int(a[2]),int(a[3])
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;root,P=ecar.build();G=guts.build(root);room.build();LT=room.paint_light(root)
def bb(k):
    p=[o.matrix_world@Vector(c) for q in [P[k]] for o in [q]+list(q.children_recursive) if o.type!='EMPTY' for c in o.bound_box];return Vector([min(v[i] for v in p) for i in range(3)]),Vector([max(v[i] for v in p) for i in range(3)])
bpy.context.view_layer.update();HL=bb('drl_R');print('HL',HL,[k for k in P if k.endswith('_R')])
H=guts.groups(root,P,G);E0={o.name:o.data.energy for o in sc.objects if o.type=='LIGHT'}
for k,o in P.items():
    if k.startswith(('hull','liner')):o.hide_render=True
c=bpy.data.cameras.new('c');co=ecar.link(bpy.data.objects.new('c',c));sc.camera=co;c.clip_start=.02;c.clip_end=200;fo=ecar.link(bpy.data.objects.new('fo',None));c.dof.use_dof=True;c.dof.focus_object=fo
r=sc.render;r.engine='CYCLES';cy=sc.cycles;cy.samples=SA;cy.use_denoising=True;cy.max_bounces=6;cy.sample_clamp_indirect=6;r.resolution_x=W;r.resolution_y=W*9//16;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - High Contrast';r.motion_blur_shutter=.5
eio=lambda u,p:(lambda u:.5*(2*u)**p if u<.5 else 1-.5*(2-2*u)**p)(max(0,min(1,u)))
def orbit(C,R,p,h):p=math.radians(p);return Vector((C[0]+R*math.cos(p),C[1]+R*math.sin(p),h))
def look(l,t,roll=0):return ((Vector(t)-Vector(l)).to_track_quat('-Z','Y')@Quaternion((0,0,1),math.radians(roll))).to_euler()
WC=(H['corner_R_R'][1]+H['corner_R_R'][3]);WC=Vector((WC.x,WC.y,WC.z));EC=Vector((0,-.1,1.));LIP=WC.x+.17;D=2.42
def camA(f):
    u=eio((f-15)/21,2.6);p=Vector((LIP+D,WC.y,WC.z)).lerp(orbit(EC,9.4,20,2.3),u);p.z+=.3*math.sin(math.pi*u);t=WC.lerp(EC,eio((f-15)/21,2.2));return p,t,50+(29-50)*max(0,min(1,(f-15)/21))
C0=Vector((0,-.1,.75))
def camB(f):
    u=(f-1)/77;return orbit(C0,8.6-2.4*u,-62+150*eio(u,1.5),.6+.55*math.sin(math.pi*min(1,u*1.15))-.1*u),C0+Vector((0,0,.55-.3*eio((f-1)/78,1.4))),26
def area(l,t,p,col,sx,sy,only=None,cam=False):
    L=bpy.data.lights.new('t','AREA');L.shape='RECTANGLE';L.size=sx;L.size_y=sy;L.energy=p;L.color=col;o=ecar.link(bpy.data.objects.new('tmp_l',L));o.location=l;o.rotation_euler=look(l,t);o.visible_camera=False
    if only:o.light_linking.receiver_collection=only
    return o
SP=None
def sparks(p,n,seed,sp=1.,sz=1.):
    global SP
    if not SP:SP=ecar.mat('spark',(0,0,0),.5,em=(1,.42,.10),es=38)
    R=random.Random(seed);bm=bmesh.new()
    for i in range(n):
        d=Vector((R.gauss(0,1),R.gauss(0,1),abs(R.gauss(.3,.8)))).normalized();t=R.uniform(.03,.22);v=d*R.uniform(1.,4.5)*sp;x=lambda t:Vector(p)+v*t+Vector((0,0,-4.9))*t*t*sp;q0,q1=x(t),x(t+.016);u=(q1-q0).cross(Vector((.3,1,.2))).normalized()*.0028*sz*R.uniform(.5,1.2);w=(q1-q0).cross(u).normalized()*u.length
        V=[bm.verts.new(z) for z in (q0+u*.2,q0-u*.2,q1-u,q1+u,q0+w*.2,q0-w*.2,q1-w,q1+w)];bm.faces.new(V[:4]);bm.faces.new(V[4:])
    me=bpy.data.meshes.new('sp');bm.to_mesh(me);bm.free();me.materials.append(SP);o=ecar.link(bpy.data.objects.new('tmp_sp',me));o.visible_shadow=False
def key(o,path,v0,v1):
    for f,v in ((1,v0),(3,v1)):setattr(o,path,v);o.keyframe_insert(path,frame=f)
    for fc in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
        for k in fc.keyframe_points:k.interpolation='LINEAR'
# ---- number: camera, how far apart each group is, room light, focus, f-stop, spin of the wheels in degrees a frame
hm=(HL[0]+HL[1])/2
S={'8':dict(cam=camA(6),mv=(camA(5),camA(7)),ex=1,room=.05,solo=1,fs=1.4,spin=24),'9':dict(cam=camA(21.6),mv=(camA(21.0),camA(22.2)),ex=1,room=.3,fs=2.,spin=9),
'10':dict(cam=camB(9),ex=1,fs=4),'11':dict(cam=camB(35),ex={0:0,1:0,2:.92,3:1,4:1},fs=4,sp=[((.95,1.35,.34),70),((.95,-1.35,.34),70),((0,-1.,.5),60)]),
'12':dict(cam=camB(53),ex={0:0,1:0,2:0,3:.42,4:.9},fs=4,sp=[((.6,1.7,.75),60),((.95,-.5,.5),60),((.3,-1.5,.95),50)]),'13':dict(cam=camB(75),ex=0,fs=4,sp=[((.62,1.8,.62),60),((-.62,1.8,.62),60),((.9,.45,.85),40),((-.9,.45,.85),40)]),
'13a':dict(cam=(Vector((1.62,1.02,.43)),Vector((.97,1.33,.345)),60),ex=0,fs=2.2,foc=(1.0,1.35,.335),nut=1),
'14':dict(cam=(Vector((1.62,-4.75,.17)),Vector((-.28,-1.95,.14)),35),ex=0,fs=2,foc=(.3,-2.0,.6),tail=1),
'15':dict(cam=(hm+Vector((.95,1.55,.62)),hm+Vector((-.035,-.09,.075)),128),ex=0,fs=2.,foc=tuple(hm),roll=-24),
'16':dict(cam=(Vector((2.95,3.72,.31)),Vector((.1,.6,.5)),28),ex=0,fs=2.8)}
A8='8'
for n in which:
    s=S[n];l,t,f=s['cam']
    for o in [q for q in sc.objects if q.name.startswith(('f_','tmp_'))]:bpy.data.objects.remove(o)
    apart=s['ex']!=0
    for o in LT:o.data.energy=E0[o.name]*(.45 if n in('8','9') else 1)
    if apart and n not in('8',):room.float_light(root,l)
    guts.explode(H,s['ex']);co.animation_data_clear();c.lens=f;c.dof.aperture_fstop=s['fs'];co.location=l;co.rotation_euler=look(l,t,s.get('roll',0));r.use_motion_blur='spin' in s;sc.frame_set(2)
    if 'mv' in s:
        q0,q1=(look(m[0],m[1]) for m in s['mv']);key(co,'location',s['mv'][0][0],s['mv'][1][0]);key(co,'rotation_euler',q0,q1)
    for k,o in P.items():
        if k.startswith('wheel_'):
            o.animation_data_clear();o.rotation_euler=(.35,0,0)
            if 'spin' in s:
                w=math.radians(s['spin'])*(1 if k=='wheel_RR' else .3);key(o,'rotation_euler',(.35-w,0,0),(.35+w,0,0))
        if k.startswith(('hull','liner')):o.hide_render=apart
    fo.location=s.get('foc') or (WC if n in('8','9') else Vector((0,0,.7)))
    if n=='13':fo.location=(0,1.7,.6)
    if n=='16':fo.location=(.9,1.5,.5)
    rl=s.get('room',1.)
    for m in bpy.data.materials:
        if m.name in ('panel','ringred','stripwhite','amber','ledwarm','glowwall','redline'):
            q=m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'];m['e']=m.get('e',q.default_value);q.default_value=m['e']*rl
    solo=[P['corner_R_R']]+list(P['corner_R_R'].children_recursive) if 'corner_R_R' in P else [P['corner_RR']]+list(P['corner_RR'].children_recursive)
    for h,q in H.items():
        for o in q[0].children_recursive:o.hide_render=bool(s.get('solo')) and o not in solo
    for k in P:
        if k.startswith(('hull','liner')):P[k].hide_render=apart
    if n in('10','13'):
        for o in sc.objects:
            if o.name.startswith('f_') and 'wash' not in o.name:o.data.energy*=1.5
        for o in LT:o.data.energy*=1.35 if n=='13' else 1
    for o in sc.objects:
        if o.type=='LIGHT' and o.name in E0 and o not in LT:o.data.energy=E0[o.name]*rl
        if o.name.startswith(('pan1','strip1','curtain1')) and l.x>5.2:o.visible_camera=False;o.visible_glossy=not o.name.startswith('pan');o.visible_shadow=False
        elif o.name.startswith(('pan1','strip1','curtain1')):o.visible_camera=o.visible_glossy=o.visible_shadow=True
        if o.name.startswith('bar'):o.hide_render=((lambda q:Vector((q.x,q.y,0)))(o.matrix_world@(sum((Vector(k) for k in o.bound_box),Vector())/8))-Vector((l[0],l[1],0))).length<4.2
    for q,m in enumerate(s.get('sp',[])):sparks(m[0],m[1],q+int(n[:2])*7)
    if n=='8':
        area(WC+Vector((1.9,-1.2,.9)),WC,26,(1,.60,.30),.5,.9);area(WC+Vector((1.6,1.3,.8)),WC,30,(.70,.88,1),.6,.6);area(WC+Vector((-.9,.0,1.1)),WC,60,(1,.50,.20),.4,1.4)
    if s.get('tail'):
        area((1.9,-3.4,1.5),(.7,-1.9,.6),40,(.70,.90,1),1.6,.25);area((-2.2,-3.2,1.3),(-.5,-1.95,.6),26,(1,.62,.36),.3,1.1);
        for x in (-.66,.66):L=area((x,-2.12,.60),(x,-4,.0),7,(1,.02,.01),.34,.05);L.visible_glossy=False
        area((3.2,-1.2,1.6),(1.,-1.2,.6),70,(.72,.90,1),1.8,.5)
    if n=='15':
        for im in bpy.data.images:
            if im.filepath.endswith('liv_R.png'):im.filepath=im.filepath.replace('liv_R','livs_R');im.reload()
        L=area((3.0,.9,1.7),hm,5,(.80,.93,1),.05,1.8);L.visible_glossy=True;L=area((-.6,2.4,2.9),hm,7,(.80,.93,1),2.4,.10);L.visible_glossy=True
    lock=P['wheel_FR']
    if s.get('nut'):
        for q in lock.children:
            if q.name.endswith(('_lock','_cap')):q.location.x=.115;q.rotation_euler=(.4,0,0)
        x=.938+.135/2;area((1.75,1.75,.95),(1.,1.35,.34),16,(.75,.92,1),.5,.18);area((1.6,.75,.25),(1.,1.35,.34),9,(1,.55,.28),.25,.5);sparks((1.0,1.35,.335),46,5,.22,.22)
    else:
        for q in lock.children:
            if q.name.endswith(('_lock','_cap')):q.location.x=0
    r.filepath=f'{out}{n}.png';bpy.ops.render.render(write_still=True)
