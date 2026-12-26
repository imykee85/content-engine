import bpy,sys,math,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector
import ecar,room
a=sys.argv[sys.argv.index('--')+1:];out,which,W,SA=a[0],a[1].split(','),int(a[2]),int(a[3])
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;root,P=ecar.build();room.build();room.paint_light(root)
c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);sc.collection.objects.link(co);sc.camera=co;c.clip_end=200
r=sc.render;r.engine='CYCLES';sc.cycles.samples=SA;sc.cycles.use_denoising=True;sc.cycles.max_bounces=6;sc.cycles.sample_clamp_indirect=6;r.resolution_x=W;r.resolution_y=W*9//16;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - High Contrast';r.use_persistent_data=True
views={'front':((0,7.35,1.1),(0,-1,1.0),25),'hero':((3.35,4.3,.40),(.05,.25,.52),31),'rear':((3.6,-4.9,.55),(.1,-.4,.50),30)}
for n in which:
    l,t,f=views[n];co.location=l;c.lens=f;co.rotation_euler=(Vector(t)-Vector(l)).to_track_quat('-Z','Y').to_euler();r.filepath=f'{out}_{n}.png';bpy.ops.render.render(write_still=True)
