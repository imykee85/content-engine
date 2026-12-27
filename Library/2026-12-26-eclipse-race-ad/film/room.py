"""The Eclipse showroom in 3D, laid out from showroom/01-empty.png. Metres; the car stands at the origin facing +Y."""
import bpy,bmesh,math,random
from mathutils import Vector
import ecar
from ecar import mat,bm_obj,link
def emis(n,c,s,cam=True):
    M=mat(n,(0,0,0),.5,em=c,es=s);return M
def box(n,c,s,m,par=None,bev=0):
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);bmesh.ops.scale(bm,vec=s,verts=bm.verts);bmesh.ops.translate(bm,vec=c,verts=bm.verts);return bm_obj(n,bm,m,par,smooth=False,bevel=bev)
def area(n,l,s,e,t,c=(1,1,1),cam=False,gloss=True):
    L=bpy.data.lights.new(n,'AREA');L.shape='RECTANGLE';L.size,L.size_y=s;L.energy=e;L.color=c;o=link(bpy.data.objects.new(n,L));o.location=l;o.rotation_euler=(Vector(t)-Vector(l)).to_track_quat('-Z','Y').to_euler();o.visible_camera=cam;o.visible_glossy=gloss;return o
def floor_mat():
    M=bpy.data.materials.new('wetfloor');M.use_nodes=True;t=M.node_tree;p=t.nodes['Principled BSDF'];N=t.nodes.new;L=t.links.new;tc=N('ShaderNodeTexCoord')
    def noise(s,d,r=.6,dist=0):n=N('ShaderNodeTexNoise');n.inputs['Scale'].default_value=s;n.inputs['Detail'].default_value=d;n.inputs['Roughness'].default_value=r;n.inputs['Distortion'].default_value=dist;L(tc.outputs['Object'],n.inputs['Vector']);return n.outputs[0]
    def mr(v,a,b,c,d):n=N('ShaderNodeMapRange');n.interpolation_type='SMOOTHSTEP';L(v,n.inputs[0]);[setattr(n.inputs[i+1],'default_value',q) for i,q in enumerate((a,b,c,d))];return n.outputs[0]
    wet=noise(.55,6,.55,.4);grain=noise(9,8,.65);fine=noise(60,4)
    cr=N('ShaderNodeMix');cr.data_type='RGBA';L(mr(grain,.3,.7,0,1),cr.inputs['Factor']);cr.inputs[6].default_value=(.010,.012,.014,1);cr.inputs[7].default_value=(.022,.026,.030,1);L(cr.outputs[2],p.inputs['Base Color'])
    rm=N('ShaderNodeMath');rm.operation='ADD';L(mr(wet,.42,.62,.035,.20),rm.inputs[0]);L(mr(grain,.35,.75,0,.10),rm.inputs[1]);L(rm.outputs[0],p.inputs['Roughness'])
    # slab joints
    sx=N('ShaderNodeSeparateXYZ');L(tc.outputs['Object'],sx.inputs[0]);j=[]
    for ax,step in ((0,3.2),(1,3.2)):
        a=N('ShaderNodeMath');a.operation='PINGPONG';L(sx.outputs[ax],a.inputs[0]);a.inputs[1].default_value=step/2;j.append(mr(a.outputs[0],.004,.012,1,0) if ax==9 else mr(a.outputs[0],.003,.010,0,1))
    mm=N('ShaderNodeMath');mm.operation='MINIMUM';L(j[0],mm.inputs[0]);L(j[1],mm.inputs[1])
    ad=N('ShaderNodeMath');ad.operation='MULTIPLY_ADD';L(fine,ad.inputs[0]);ad.inputs[1].default_value=.05;L(mm.outputs[0],ad.inputs[2]);b=N('ShaderNodeBump');b.inputs['Strength'].default_value=.12;b.inputs['Distance'].default_value=.004;L(ad.outputs[0],b.inputs['Height']);L(b.outputs[0],p.inputs['Normal']);p.inputs['Specular IOR Level'].default_value=.62
    return M
def wall_mat():
    M=bpy.data.materials.new('glowwall');M.use_nodes=True;t=M.node_tree;p=t.nodes['Principled BSDF'];N=t.nodes.new;L=t.links.new;tc=N('ShaderNodeTexCoord');s=N('ShaderNodeSeparateXYZ');L(tc.outputs['Object'],s.inputs[0]);r=N('ShaderNodeValToRGB');d=N('ShaderNodeMath');d.operation='DIVIDE';L(s.outputs[2],d.inputs[0]);d.inputs[1].default_value=3.6;L(d.outputs[0],r.inputs[0]);e=r.color_ramp;e.interpolation='EASE';e.elements[0].color=(1,.20,.025,1);e.elements[1].position=1;e.elements[1].color=(.004,.0015,.002,1)
    for q,c in ((.07,(.75,.055,.012,1)),(.22,(.28,.010,.008,1)),(.50,(.060,.003,.004,1))):k=e.elements.new(q);k.color=c
    L(r.outputs[0],p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=.62;p.inputs['Base Color'].default_value=(.02,.018,.02,1);p.inputs['Roughness'].default_value=.6;return M
def build(ring=2.95,panel_y=(-7.3,-1.3)):
    dark=mat('roomblack',(.0055,.0065,.008),.36);ceil=mat('ceil',(.0025,.003,.0035),.85);H=3.6
    bpy.ops.mesh.primitive_plane_add(size=60);bpy.context.object.data.materials.append(floor_mat())
    box('ceiling',(0,0,H+.1),(60,60,.1),ceil)
    # curved glowing wall
    bm=bmesh.new();n=80;R=[]
    for i in range(n+1):
        u=-1+2*i/n;x=5.6*u;y=-10.6+3.4*u*u;R.append((bm.verts.new((x,y,0)),bm.verts.new((x,y,3.55))))
    for a,b in zip(R,R[1:]):bm.faces.new((a[0],b[0],b[1],a[1]))
    bm_obj('wall',bm,wall_mat(),None)
    def ribbon(n_,pts,w,h,m):
        bm=bmesh.new();V=[(bm.verts.new((x,y,h[0])),bm.verts.new((x,y,h[1]))) for x,y in pts]
        for a,b in zip(V,V[1:]):bm.faces.new((a[0],b[0],b[1],a[1]))
        return bm_obj(n_,bm,m,None)
    ribbon('wallled',[(5.55*u,-10.55+3.4*u*u) for u in [-1+2*i/80 for i in range(81)]],0,(.015,.045),emis('ledwarm',(1,.20,.035),9))
    # floor ring: channel, glowing line
    def ringmesh(n_,r0,r1,z,m):
        bm=bmesh.new();k=220;A=[(bm.verts.new((r0*math.cos(a),r0*math.sin(a),z)),bm.verts.new((r1*math.cos(a),r1*math.sin(a),z))) for a in (2*math.pi*i/k for i in range(k))]
        for i in range(k):a,b=A[i],A[(i+1)%k];bm.faces.new((a[0],a[1],b[1],b[0]))
        o=bm_obj(n_,bm,m,None);return o
    ringmesh('ringbed',ring-.09,ring+.09,.002,mat('ringbed',(.006,.006,.007),.35));ringmesh('ring',ring-.032,ring+.032,.006,emis('ringred',(1,.006,.008),4.2))
    box('redline',(0,ring+5.2,.0015),(.13,10,.003),mat('redline',(.50,.006,.010),.6,em=(1,.01,.012),es=.22))
    # ceiling light panel + the part over the car that only the paint sees
    y0,y1=panel_y;box('panel',(0,(y0+y1)/2,H+.03),(6.3,y1-y0,.03),emis('panel',(.66,.88,1.0),3.4));area('panel_l',(0,(y0+y1)/2,H),(6.2,y1-y0),120,(0,(y0+y1)/2,0),(.74,.91,1),gloss=False)
    for sx in (-1,1):
        # panelled side walls with a slim light strip
        for i in range(12):box(f'pan{sx}{i}',(sx*6.45,9.2-1.65*i,1.8),(.08,1.63,3.6),dark,bev=.006)
        box(f'strip{sx}',(sx*6.38,1.0,3.40),(.03,17,.035),emis('stripwhite',(.72,.90,1),5));area(f'strip_l{sx}',(sx*6.3,1.0,3.35),(16,.1),20,(sx*5.6,1.0,0),(.75,.91,1),gloss=False)
        # curtains
        bm=bmesh.new();n=260;V=[]
        for i in range(n+1):
            u=i/n;x=sx*(5.45+1.0*u);y=-7.25+.55*u*0+.085*math.sin(u*62)+.03*math.sin(u*27+1);V.append((bm.verts.new((x,y,.0)),bm.verts.new((x,y+.02*math.sin(u*62),3.6))))
        for a,b in zip(V,V[1:]):bm.faces.new((a[0],b[0],b[1],a[1]))
        bm_obj(f'curtain{sx}',bm,mat('curtain',(.012,.012,.014),.9),None,ang=80)
        # amber light bars
        for x,y in ((2.75,-6.0),(2.05,-7.7)):
            box(f'bar{sx}{y}',(sx*x,y,.80),(.055,.055,1.32),emis('amber',(1,.34,.05),9));box(f'barfoot{sx}{y}',(sx*x,y,.07),(.16,.16,.14),dark,bev=.01)
            L=bpy.data.lights.new('bar','AREA');L.shape='RECTANGLE';L.size=.06;L.size_y=1.3;L.energy=16;L.color=(1,.50,.18);o=link(bpy.data.objects.new('bar',L));o.location=(sx*x,y+.05,.8);o.rotation_euler=(math.pi/2,0,math.pi);o.visible_camera=False;o.visible_glossy=False
    w=bpy.data.worlds.new('w');bpy.context.scene.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.0015,.0025,.003,1)
def paint_light(root):
    """soft lights that touch only the car, as on a real car shoot"""
    col=bpy.data.collections.new('car_only')
    def walk(o):
        col.objects.link(o) if o.name not in col.objects else None
        for c in o.children:walk(c)
    walk(root);out=[]
    for n,l,s,e,t,c in (('over',(0,-.75,3.3),(3.2,1.7),32,(0,-.3,.6),(.74,.91,1)),
                        ('keyR',(4.8,4.6,2.3),(3.0,1.1),170,(.6,.7,.4),(.86,.95,1)),('keyL',(-4.8,4.6,2.3),(3.0,1.1),130,(-.6,.7,.4),(.80,.93,1)),
                        ('front',(0,7.6,1.9),(4.6,.55),105,(0,1.9,.35),(.86,.95,1)),('lowR',(4.6,.2,.55),(4.4,.5),16,(.9,0,.4),(.92,.96,1)),('lowL',(-4.6,.2,.55),(4.4,.5),14,(-.9,0,.4),(.92,.96,1)),
                        ('backR',(4.2,-4.8,1.9),(2.4,.8),80,(.5,-1.6,.5),(1,.70,.46)),('backL',(-4.2,-4.8,1.9),(2.4,.8),80,(-.5,-1.6,.5),(1,.70,.46))):
        o=area(n,l,s,e,t,c);o.light_linking.receiver_collection=col;out.append(o)
    return out

def float_light(root,cam,C=(0,-.1,1.2)):
    """for the floating parts: a wide cool ceiling glow, a hard rim from behind and a soft fill by the camera; car only"""
    col=bpy.data.collections['car_only'];d=(Vector(C)-Vector(cam));d.z=0;d.normalize();s=Vector((-d.y,d.x,0));out=[]
    for n,l,z,e,t,c in (('f_top',Vector((0,-.1,3.5)),(6.5,7.5),210,C,(.70,.89,1)),('f_rim1',Vector(C)+d*4.6+s*2.6+Vector((0,0,1.7)),(3.0,.9),330,C,(.55,.82,1)),('f_rim2',Vector(C)+d*4.6-s*2.6+Vector((0,0,1.2)),(2.2,.9),240,C,(1,.60,.34)),('f_fill',Vector(C)-d*6.0+s*2.4+Vector((0,0,1.4)),(3.6,2.2),190,C,(.88,.95,1)),('f_low',Vector((C[0],C[1],.12))-d*3.6,(5,.4),40,C,(1,.30,.16))):
        o=area(n,l,z,e,t,c);o.light_linking.receiver_collection=col;out.append(o)
    # a teal wash up the side walls, so black parts read against them
    W=bpy.data.collections.get('walls') or bpy.data.collections.new('walls')
    for q in bpy.data.objects:
        if q.name.startswith('pan') and not q.name.startswith('panel') and q.name not in W.objects:W.objects.link(q)
    for sx in (-1,1):o=area(f'f_wash{sx}',(sx*5.2,-.5,.10),(13,.35),1500,(sx*6.45,-.5,1.7),(.22,.62,.85),gloss=False);o.light_linking.receiver_collection=W;out.append(o)
    return out
