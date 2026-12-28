"""29: the three real cars on the approved picture of the stadium, seen from that picture's own camera"""
import bpy,sys,os,math,random;HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
from mathutils import Vector as V
import circuit as C,plan,ecar,rival,stadium as S
SC=C.SC;A_=sys.argv[sys.argv.index('--')+1:];out,FRS,W,SA,DEV=A_[0],A_[1],int(A_[2]),int(A_[3]),A_[4]
from fr import frames_of,device
device(DEV)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;C.light()
c=bpy.data.cameras.new('c');cam=bpy.data.objects.new('c',c);sc.collection.objects.link(cam);sc.camera=cam;c.clip_end=4000;c.lens=24;cam.location=(0,0,plan.H*SC);cam.rotation_euler=(math.pi/2-plan.P,0,0)
root,P=ecar.build();g,_=rival.build('green');o,_=rival.build('orange')
K=1.5
def place(f):
    S0=1958+2.05*f
    for r,ds,l in((root,0,1.4),(g,13,.2),(o,25,1.6)):q=S0+ds;r.location=C.LOOP.point(q,l,.01);r.rotation_euler=(0,0,C.LOOP.yaw(q)-C.LOOP.k(q)*2);r.scale=(K,)*3;r.rotation_mode='XYZ'
me=bpy.data.meshes.new('g');me.from_pydata([(-900,-100,0),(900,-100,0),(900,1800,0),(-900,1800,0)],[],[(0,1,2,3)]);q=bpy.data.objects.new('g',me);sc.collection.objects.link(q);q.is_shadow_catcher=True
r=sc.render;r.engine='CYCLES';r.film_transparent=True;sc.cycles.samples=SA;sc.cycles.use_denoising=True;sc.cycles.max_bounces=3;r.resolution_x=W;r.resolution_y=W*904//1600;r.image_settings.color_mode='RGBA';sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.4;r.use_persistent_data=True;r.image_settings.color_depth='8'
for f in frames_of(FRS):place(f);r.filepath=f'{out}/{f:04d}.png';bpy.ops.render.render(write_still=True);print('FRAME',f,flush=True)
