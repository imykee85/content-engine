import bpy,sys,math,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector
import ecar,room,guts
a=sys.argv[sys.argv.index('--')+1:];out,which,W,SA=a[0],a[1].split(','),int(a[2]),int(a[3])
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;root,P=ecar.build();G=guts.build(root);room.build();LT=room.paint_light(root);H=guts.groups(root,P,G)
for k,o in P.items():
    if k.startswith(('hull','liner')):o.hide_render=True
c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);sc.collection.objects.link(co);sc.camera=co;c.clip_end=200
r=sc.render;r.engine='CYCLES';sc.cycles.samples=SA;sc.cycles.use_denoising=True;sc.cycles.max_bounces=6;sc.cycles.sample_clamp_indirect=6;r.resolution_x=W;r.resolution_y=W*9//16;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - High Contrast';r.use_persistent_data=True
def orbit(C,R,p,h):p=math.radians(p);return (C[0]+R*math.cos(p),C[1]+R*math.sin(p),h)
V={'guts':((3.6,-3.6,1.5),(0,-.15,.5),38,0,None),'apart':(orbit((0,-.1),9.4,20,2.3),(0,-.1,1.0),29,1,1),'low':(orbit((0,-.1),8.6,-62,.75),(0,-.1,1.25),26,1,1),'front':(orbit((0,-.1),8.2,62,.95),(0,-.1,1.15),26,1,1)}
for n in which:
    l,t,f,side,ex=V[n];co.location=l;c.lens=f;co.rotation_euler=(Vector(t)-Vector(l)).to_track_quat('-Z','Y').to_euler()
    for o in [q for q in sc.objects if q.name.startswith('f_')]:bpy.data.objects.remove(o)
    if ex:room.float_light(root,l)
    guts.explode(H,1.0 if ex else 0)
    for h,q in H.items():
        for o in q[0].children_recursive:o.hide_render=(n=='guts' and not h.startswith(('tub','engine','susp','corner')))
    for k in P: 
        if k.startswith(('hull','liner')):P[k].hide_render=True
    for o in sc.objects:
        if o.name.startswith(('pan1','strip1')) and side:o.visible_camera=False;o.visible_glossy=False if o.name.startswith('pan') else True;o.visible_shadow=False
    for o in sc.objects:
        if o.name.startswith('bar'):o.hide_render=((lambda q:Vector((q.x,q.y,0)))(o.matrix_world@(sum((Vector(k) for k in o.bound_box),Vector())/8))-Vector((l[0],l[1],0))).length<6 and bool(ex)
    r.filepath=f'{out}_{n}.png';bpy.ops.render.render(write_still=True)
