"""29: the three real cars on the approved picture of the stadium, seen from that picture's own camera"""
import bpy,sys,os,math,random;HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
from mathutils import Vector as V
import circuit as C,plan,ecar,rival,stadium as S
SC=C.SC;W=int(sys.argv[-2]);SA=int(sys.argv[-1]);out=sys.argv[-3]
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;C.light()
c=bpy.data.cameras.new('c');cam=bpy.data.objects.new('c',c);sc.collection.objects.link(cam);sc.camera=cam;c.clip_end=4000;c.lens=24;cam.location=(0,0,plan.H*SC);cam.rotation_euler=(math.pi/2-plan.P,0,0)
root,P=ecar.build();g,_=rival.build('green');o,_=rival.build('orange')
S0=float(os.environ.get('S0',2016));K=float(os.environ.get('K',1.5))
for r,ds,l in((root,0,1.6),(g,13,.2),(o,25,2.0)):r.location=C.LOOP.point(S0+ds,l,.01);r.rotation_euler=(0,0,C.LOOP.yaw(S0+ds)-C.LOOP.k(S0+ds)*2);r.scale=(K,)*3;r.rotation_mode='XYZ'
me=bpy.data.meshes.new('g');me.from_pydata([(-900,-100,0),(900,-100,0),(900,1800,0),(-900,1800,0)],[],[(0,1,2,3)]);q=bpy.data.objects.new('g',me);sc.collection.objects.link(q);q.is_shadow_catcher=True
r=sc.render;r.engine='CYCLES';r.film_transparent=True;sc.cycles.samples=SA;sc.cycles.use_denoising=True;sc.cycles.max_bounces=3;r.resolution_x=W;r.resolution_y=W*904//1600;r.image_settings.color_mode='RGBA';sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.4;r.filepath=out;bpy.ops.render.render(write_still=True)
import json
from bpy_extras.object_utils import world_to_camera_view as wc
sc.view_layers[0].update();print('PX',[tuple(round(v,4) for v in wc(sc,cam,x.location)[:2]) for x in(root,g,o)],SC)
