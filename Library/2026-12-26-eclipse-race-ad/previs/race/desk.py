"""The desk (our own): the winning picture is on a laptop; phone, model car, sketches beside it. draft for the storyboard"""
import bpy,sys,os,math,random;HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
from mathutils import Vector as V
import ecar
pic,out,W,SA,LOC,TGT,LENS=sys.argv[sys.argv.index('--')+1:][:7];W=int(W)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
def link(o):sc.collection.objects.link(o);return o
def mat(n,c,r=.5,me=0.,coat=0.,em=None):
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=me;b.inputs['Coat Weight'].default_value=coat
    if em:b.inputs['Emission Color'].default_value=(*em[0],1);b.inputs['Emission Strength'].default_value=em[1]
    return m
def box(n,s,loc,m,rot=(0,0,0),bev=.002,par=None):
    bpy.ops.mesh.primitive_cube_add(size=1);o=bpy.context.object;o.name=n;o.scale=s;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.location=loc;o.rotation_euler=rot;o.data.materials.append(m)
    if bev:b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=4;bpy.ops.object.shade_smooth()
    if par:o.parent=par
    return o
def screen(n,w,h,img,par,loc,rot,em=1.0):
    me=bpy.data.meshes.new(n);me.from_pydata([(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)],[],[(0,1,2,3)]);uv=me.uv_layers.new()
    for i,q in enumerate(((0,0),(1,0),(1,1),(0,1))):uv.data[i].uv=q
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF'];im=t.nodes.new('ShaderNodeTexImage');im.image=bpy.data.images.load(img);b.inputs['Base Color'].default_value=(0,0,0,1);b.inputs['Roughness'].default_value=.12;t.links.new(im.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=em;me.materials.append(m);o=link(bpy.data.objects.new(n,me));o.parent=par;o.location=loc;o.rotation_euler=rot;return o
wood=mat('wood',(.045,.026,.017),.38,0,.25);t=wood.node_tree;n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=3;n.inputs['Detail'].default_value=9;tc=t.nodes.new('ShaderNodeTexCoord');mp=t.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1.2,16,1);t.links.new(tc.outputs['Object'],mp.inputs[0]);t.links.new(mp.outputs[0],n.inputs[0]);r=t.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(.018,.010,.007,1);r.color_ramp.elements[1].color=(.085,.050,.032,1);r.color_ramp.elements[0].position=.3;r.color_ramp.elements[1].position=.72;t.links.new(n.outputs[0],r.inputs[0]);t.links.new(r.outputs[0],t.nodes['Principled BSDF'].inputs['Base Color'])
box('desk',(2.2,1.0,.04),(0,.1,-.02),wood,bev=.004);alu=mat('alu',(.10,.10,.11),.34,1);key=mat('key',(.012,.012,.013),.5);pl=mat('pl',(.02,.02,.021),.35)
L=link(bpy.data.objects.new('lap',None));L.rotation_euler=(0,0,.0);box('base',(.345,.235,.013),(0,0,.0075),alu,par=L)
for i in range(6):
    for j in range(14):box('k',(.0195,.0165,.0016),(-.143+j*.022,.062-i*.0195,.0146),key,bev=.0006,par=L)
box('pad',(.13,.075,.0006),(0,-.078,.0142),pl,bev=0,par=L);a=math.radians(-17);H=link(bpy.data.objects.new('lid',None));H.parent=L;H.location=(0,.118,.012);H.rotation_euler=(a,0,0);box('lidb',(.345,.006,.222),(0,.0035,.111),alu,par=H);box('bez',(.340,.001,.217),(0,.0002,.111),pl,bev=0,par=H);screen('scr',.330,.330*9/16+.0,pic,H,(0,-.0006,.112),(0,0,0),1.05)
ph=link(bpy.data.objects.new('ph',None));ph.location=(.30,-.10,.0);ph.rotation_euler=(0,0,-.32);box('phb',(.074,.155,.008),(0,0,.0045),mat('phb',(.03,.03,.032),.25,1),bev=.0035,par=ph);box('phs',(.068,.149,.0004),(0,0,.0088),mat('phs',(.004,.004,.005),.06),bev=0,par=ph)
root,P=ecar.build();root.scale=(1/26,)*3;root.location=(-.31,-.03,.0);root.rotation_euler=(0,0,math.radians(152));root.rotation_mode='XYZ'
pap=mat('pap',(.42,.40,.36),.8);box('p1',(.21,.297,.0006),(-.40,.20,.0008),pap,(0,0,.25),0);box('p2',(.21,.297,.0006),(-.34,.17,.0016),pap,(0,0,-.12),0);box('pen',(.007,.15,.007),(-.29,.16,.006),mat('pen',(.5,.02,.02),.3,0,.6),(0,0,.9),.003)
hp=mat('hp',(.014,.014,.015),.42);
bpy.ops.mesh.primitive_torus_add(major_radius=.085,minor_radius=.008);o=bpy.context.object;o.data.materials.append(hp);o.location=(.36,.17,.012);bpy.ops.object.shade_smooth()
for s in(-1,1):
    bpy.ops.mesh.primitive_torus_add(major_radius=.032,minor_radius=.014);o=bpy.context.object;o.data.materials.append(hp);o.location=(.36+s*.085,.15,.018);o.rotation_euler=(.15,s*.2,0);bpy.ops.object.shade_smooth()
def area(loc,tgt,size,e,c):l=bpy.data.lights.new('a','AREA');l.size=size;l.energy=e;l.color=c;o=link(bpy.data.objects.new('a',l));o.location=loc;o.rotation_euler=(V(tgt)-V(loc)).to_track_quat('-Z','Y').to_euler()
area((-1.0,.7,.75),(-.2,0,0),.35,5.5,(1,.66,.38));area((1.1,-.3,1.1),(.2,0,0),.8,2.2,(.52,.68,1));area((0,1.4,.9),(0,0,.1),1.2,3.0,(.55,.70,1))
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.004,.005,.007,1)
wall=mat('wall',(.03,.032,.037),.8);box('wall',(6,.02,3),(0,1.9,1),wall,bev=0);rb=random.Random(3)
for i in range(9):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=rb.uniform(.012,.03));o=bpy.context.object;o.location=(rb.uniform(-1.4,1.4),1.75,rb.uniform(.25,.9));o.data.materials.append(mat(f'l{i}',(0,0,0),em=((1,.6,.3) if i%3 else (.4,.6,1),6)))
c=bpy.data.cameras.new('c');cam=link(bpy.data.objects.new('c',c));sc.camera=cam;c.lens=float(LENS);p=V(eval(LOC));q=V(eval(TGT));cam.location=p;cam.rotation_euler=(q-p).to_track_quat('-Z','Y').to_euler();c.dof.use_dof=True;c.dof.aperture_fstop=3.2;c.dof.focus_distance=(V((0,.12,.12))-p).length;c.clip_start=.005
r=sc.render;r.engine='CYCLES';sc.cycles.samples=int(SA);sc.cycles.use_denoising=True;sc.cycles.max_bounces=5;r.resolution_x=W;r.resolution_y=W*9//16;v=sc.view_settings;v.view_transform='AgX';v.look='AgX - Medium High Contrast';v.exposure=.3;r.filepath=out;bpy.ops.render.render(write_still=True)
