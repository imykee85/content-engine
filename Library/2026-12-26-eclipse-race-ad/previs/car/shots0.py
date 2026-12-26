import bpy,sys,math;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from mathutils import Vector
import ecar
a=sys.argv[sys.argv.index('--')+1:];out,which,W,SA=a[0],a[1].split(','),int(a[2]),int(a[3])
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;root,P=ecar.build()
bpy.ops.mesh.primitive_plane_add(size=60);g=bpy.context.object;g.data.materials.append(ecar.mat('floor',(.012,.013,.015),.12,0,.6,.05))
def area(l,s,e,t,c=(1,1,1)):
    L=bpy.data.lights.new('a','AREA');L.shape='RECTANGLE';L.size,L.size_y=s;L.energy=e;L.color=c;q=bpy.data.objects.new('a',L);sc.collection.objects.link(q);q.location=l;q.rotation_euler=(Vector(t)-Vector(l)).to_track_quat('-Z','Y').to_euler()
area((0,-1.6,4.0),(3.4,3.2),420,(0,-.2,0),(.80,.92,1));area((6,0,2.4),(5,.5),170,(0,0,.5),(.8,.92,1));area((-6,1,1.7),(5,.35),160,(0,0,.5),(.8,.92,1));area((5.5,4.5,1.0),(2.2,1.4),150,(0,1.0,.35),(.9,.95,1));area((5.5,-4.5,1.0),(2.2,1.4),150,(0,-1.0,.35),(.95,.95,1));area((2.5,-7,2.2),(3,.8),90,(0,0,.5),(1,.75,.5));area((0,8,1.8),(5,.4),160,(0,0,.5))
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.012,.015,.02,1)
c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);sc.collection.objects.link(co);sc.camera=co
r=sc.render;r.engine='CYCLES';sc.cycles.samples=SA;sc.cycles.use_denoising=True;sc.cycles.max_bounces=6;r.resolution_x=W;r.resolution_y=W*9//16;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';r.use_persistent_data=True
views={'fq':((3.05,4.75,1.72),(0,.12,.40),40),'side':((11,.05,.70),(0,.05,.5),88),'rq':((4.1,-4.9,1.0),(.05,-.05,.46),42),'front':((0,9,1.15),(0,0,.5),88),'rear':((0,-9,.95),(0,0,.5),88),'top':((0,.0,11),(0,.05,0),80),'left':((-11,0,.70),(0,.05,.5),80),'wheel':((2.1,2.75,.62),(.78,1.40,.42),50)}
for n in which:
    l,t,f=views[n];co.location=l;c.lens=f;co.rotation_euler=(0,0,0) if 0 else (Vector(t)-Vector(l)).to_track_quat('-Z','Y').to_euler()
    if n=='top':co.rotation_euler=(0,0,math.pi/2)
    r.filepath=f'{out}_{n}.png';bpy.ops.render.render(write_still=True)
