"""The race stadium's start straight in 3D, after stadium/08-morning-road-level.png. Metres; the track runs along Y, 14 m wide."""
import bpy,bmesh,math,random
import numpy as np
from mathutils import Vector,Matrix
TAU=math.tau;M={}
def link(o,par=None):
    bpy.context.scene.collection.objects.link(o)
    if par:o.parent=par
    return o
def mat(n,c,r=.7,m=0.,noise=0.,scale=1.5,alpha=None,em=None):
    if n in M:return M[n]
    x=bpy.data.materials.new('st_'+n);x.use_nodes=True;t=x.node_tree;p=t.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r;p.inputs['Metallic'].default_value=m
    if noise:
        g=t.nodes.new('ShaderNodeNewGeometry');z=t.nodes.new('ShaderNodeTexNoise');z.inputs['Scale'].default_value=scale;z.inputs['Detail'].default_value=6;t.links.new(g.outputs['Position'],z.inputs['Vector'])
        q=t.nodes.new('ShaderNodeMapRange');q.inputs[1].default_value=.3;q.inputs[2].default_value=.7;q.inputs[3].default_value=1-noise;q.inputs[4].default_value=1+noise*.5;t.links.new(z.outputs[0],q.inputs[0])
        k=t.nodes.new('ShaderNodeMix');k.data_type='RGBA';k.blend_type='MULTIPLY';k.inputs[0].default_value=1;k.inputs[6].default_value=(*c,1);t.links.new(q.outputs[0],k.inputs[7]);t.links.new(k.outputs[2],p.inputs['Base Color'])
    if em:p.inputs['Emission Color'].default_value=(*em[:3],1);p.inputs['Emission Strength'].default_value=em[3]
    if alpha is not None:p.inputs['Alpha'].default_value=alpha
    M[n]=x;return x
class Mesh:
    """collects boxes and quads, one material slot per colour"""
    def __init__(s):s.v=[];s.f=[];s.i=[];s.mats=[]
    def slot(s,m):
        if m not in s.mats:s.mats.append(m)
        return s.mats.index(m)
    def quad(s,a,b,c,d,m):k=len(s.v);s.v+=[a,b,c,d];s.f.append((k,k+1,k+2,k+3));s.i.append(s.slot(m))
    def box(s,x0,x1,y0,y1,z0,z1,m):
        k=len(s.v);s.v+=[(x,y,z) for z in (z0,z1) for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))];q=s.slot(m)
        for f in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):s.f.append(tuple(k+j for j in f));s.i.append(q)
    def beam(s,a,b,w,m):
        a,b=Vector(a),Vector(b);d=(b-a).normalized();u=d.cross(Vector((0,1,0)) if abs(d.y)<.9 else Vector((1,0,0))).normalized()*w/2;v=d.cross(u).normalized()*w/2;k=len(s.v)
        s.v+=[tuple(p+q) for p in (a,b) for q in (u+v,u-v,-u-v,-u+v)];q=s.slot(m)
        for f in ((0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):s.f.append(tuple(k+j for j in f));s.i.append(q)
    def data(s,n):
        me=bpy.data.meshes.new(n);me.from_pydata(s.v,[],s.f)
        for m in s.mats:me.materials.append(m)
        me.polygons.foreach_set('material_index',s.i);me.update();return me
def crowd_mesh(rows,seed,L):
    """one bay of spectators, each a torso, a head and sometimes raised arms, coloured per person"""
    r=np.random.default_rng(seed);V=[];F=[];C=[]
    shirts=np.array([(.62,.60,.57),(.55,.53,.50),(.05,.05,.06),(.03,.035,.05),(.30,.03,.03),(.42,.05,.04),(.06,.10,.22),(.10,.16,.26),(.22,.20,.18),(.50,.44,.34),(.55,.34,.05),(.12,.20,.12)]);skin=np.array([(.50,.32,.22),(.36,.21,.13),(.18,.10,.06),(.09,.05,.035)])
    def solid(c,hw,hd,h,tw,col):
        k=len(V);x,y,z=c
        for zz,q in ((0,1),(h*.8,1.05),(h,tw)):V.extend([(x-hd*q,y-hw*q,z+zz),(x+hd*q,y-hw*q,z+zz),(x+hd*q,y+hw*q,z+zz),(x-hd*q,y+hw*q,z+zz)])
        for b in (0,4):
            for j in range(4):F.append((k+b+j,k+b+(j+1)%4,k+b+4+(j+1)%4,k+b+4+j));C.append(col)
        F.append((k+8,k+9,k+10,k+11));C.append(col)
    for x,z in rows:
        for y in np.arange(.3,L-.1,.56):
            if r.random()>.90 or abs(y-L/2)<.55:continue
            yy=y+r.normal(0,.05);st=r.random()<.22;h=(.98 if st else .60)*r.uniform(.92,1.08);b=z+(.35 if st else .42);col=shirts[r.integers(len(shirts))]*r.uniform(.7,1.15);xx=x+r.normal(0,.05)
            solid((xx,yy,b),.215,.13,h,.55,col);s=skin[r.integers(4)];solid((xx-.02,yy+r.normal(0,.02),b+h+.02),.085,.10,.23,.75,s if r.random()<.55 else s*.35)
            if st and r.random()<.45:
                for sg in (-1,1):solid((xx,yy+sg*.23,b+h*.75),.045,.045,.62*r.uniform(.8,1.1),.8,col)
    me=bpy.data.meshes.new('crowd');me.from_pydata(V,[],F);a=me.color_attributes.new('c','FLOAT_COLOR','CORNER');n=np.repeat(np.array(C),[len(f) for f in F],0);a.data.foreach_set('color',np.concatenate([n,np.ones((len(n),1))],1).ravel())
    if 'crowd' not in M:
        x=bpy.data.materials.new('st_crowd');x.use_nodes=True;t=x.node_tree;q=t.nodes.new('ShaderNodeVertexColor');q.layer_name='c';t.links.new(q.outputs[0],t.nodes['Principled BSDF'].inputs['Base Color']);t.nodes['Principled BSDF'].inputs['Roughness'].default_value=.85;M['crowd']=x
    me.materials.append(M['crowd']);return me
L=10.
LOW=[(18.6+.82*i,2.55+.42*i) for i in range(14)];UP=[(28.2+.80*i,11.2+.55*i) for i in range(16)]
def stand_bay():
    con=mat('concrete',(.40,.375,.34),.8,noise=.28);dark=mat('under',(.045,.043,.042),.9);roof=mat('roof',(.56,.51,.44),.6,noise=.10,scale=.4);st=mat('steel',(.30,.30,.30),.45,.8);seat=mat('seat',(.05,.13,.24),.5);rail=mat('rail',(.5,.5,.5),.35,.9);glass=mat('glass',(.02,.025,.03),.08);m=Mesh()
    m.box(17.6,17.95,0,L,0,2.5,con);m.box(17.95,31,0,L,0,.1,dark);m.box(17.55,18.0,0,L,2.5,2.62,con)
    for x,z in LOW:m.box(x-.40,x+.42,0,L,z-.45,z,con);m.box(x+.02,x+.16,0,L,z+.02,z+.42,seat)
    m.box(29.9,30.2,0,L,2,8.6,dark);m.box(30.2,30.4,0,L,7.6,10.6,glass)
    m.box(27.0,27.35,0,L,9.6,11.25,con);m.box(27.35,41,0,L,9.55,9.9,con)
    for k in range(5):m.box(27.35+k*2.6,27.65+k*2.6,0,L,9.2,9.6,con)
    for x,z in UP:m.box(x-.40,x+.41,0,L,z-.58,z,con);m.box(x+.02,x+.16,0,L,z+.02,z+.42,seat)
    m.box(40.8,41.1,0,L,9,22.5,con)
    for h in (2.95,3.3,3.65):m.beam((17.8,0,h),(17.8,L,h),.045,rail)
    for h in (11.6,11.95,12.3):m.beam((27.15,0,h),(27.15,L,h),.045,rail)
    for y in np.arange(0,L,1.25):m.beam((17.8,y,2.6),(17.8,y,3.7),.05,rail);m.beam((27.15,y,11.2),(27.15,y,12.35),.05,rail)
    # the big roof, higher at the track side, on deep ribs
    a,b=(20.0,25.6),(43.5,21.6)
    for dz,s in ((0,1),(.42,-1)):
        q=[(a[0],0,a[1]+dz),(a[0],L,a[1]+dz),(b[0],L,b[1]+dz),(b[0],0,b[1]+dz)];m.quad(*(q if s>0 else q[::-1]),roof)
    m.box(a[0]-.12,a[0]+.08,0,L,a[1]-.25,a[1]+.55,roof)
    for y in (0,L/2):m.beam((a[0]+.4,y,a[1]-.35),(b[0],y,b[1]-.35),.55 if y==0 else .28,st if y else roof)
    for k in range(1,6):t=k/6;m.beam((a[0]+(b[0]-a[0])*t,0,a[1]+(b[1]-a[1])*t-.14),(a[0]+(b[0]-a[0])*t,L,a[1]+(b[1]-a[1])*t-.14),.2,roof)
    m.beam((36.4,0,16.5),(36.4,0,22.6),.55,con);m.beam((36.4,0,19.5),(30.0,0,23.7),.25,st);m.beam((30.6,0,0),(30.6,0,9.6),.7,con)
    for y in (2.5,5,7.5):m.box(23.5,24.1,y-.25,y+.25,24.45,24.6,dark)
    # aisles
    m.box(18.2,30,L/2-.45,L/2+.45,0,.1,con)
    return m.data('stand')
def fence_bay():
    con=mat('concrete',(.40,.375,.34),.8);rail=mat('armco',(.42,.42,.43),.38,.85,noise=.15,scale=.7);post=mat('post',(.16,.16,.16),.5,.7);m=Mesh()
    for z in (.28,.62,.96):
        for k,(x0,z0,x1,z1) in enumerate(((13.05,z-.15,12.97,z-.06),(12.97,z-.06,13.03,z),(13.03,z,12.97,z+.06),(12.97,z+.06,13.05,z+.15))):m.quad((x0,0,z0),(x0,L,z0),(x1,L,z1),(x1,0,z1),rail)
    for y in (0,2.5,5,7.5):m.box(13.06,13.2,y-.06,y+.06,0,1.15,post)
    for y in (0,5):m.beam((14.6,y,0),(14.6,y,3.6),.13,post);m.beam((14.6,y,3.6),(13.7,y,4.5),.11,post)
    for z in (1.0,1.9,2.8,3.6):m.beam((14.6,0,z),(14.6,L,z),.03,post)
    m.beam((13.7,0,4.5),(13.7,L,4.5),.03,post)
    if 'net' not in M:
        x=bpy.data.materials.new('st_net');x.use_nodes=True;t=x.node_tree;p=t.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(.16,.16,.16,1);p.inputs['Metallic'].default_value=.6
        g=t.nodes.new('ShaderNodeNewGeometry');w=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(g.outputs['Position'],w.inputs[0])
        def mm(op,a,b=0.):
            n=t.nodes.new('ShaderNodeMath');n.operation=op
            for i,v in enumerate((a,b)):
                if isinstance(v,(int,float)):n.inputs[i].default_value=v
                else:t.links.new(v,n.inputs[i])
            return n.outputs[0]
        d=[mm('LESS_THAN',mm('ABSOLUTE',mm('SUBTRACT',mm('FRACT',mm('MULTIPLY',mm(o,w.outputs[1],w.outputs[2]),8.)),.5)),.055) for o in ('ADD','SUBTRACT')]
        cd=t.nodes.new('ShaderNodeCameraData');far=mm('MINIMUM',mm('DIVIDE',cd.outputs['View Distance'],40.),1.);wire=mm('MAXIMUM',*d);t.links.new(mm('ADD',mm('MULTIPLY',wire,mm('SUBTRACT',1.,far)),mm('MULTIPLY',far,.20)),p.inputs['Alpha']);M['net']=x
    m.quad((14.6,0,.9),(14.6,L,.9),(14.6,L,3.6),(14.6,0,3.6),M['net']);m.quad((14.6,0,3.6),(14.6,L,3.6),(13.7,L,4.5),(13.7,0,4.5),M['net'])
    m.box(15.6,17.6,0,L,0,.03,con);return m.data('fence')
def kerb_bay():
    r=mat('kerb_red',(.42,.018,.022),.55,noise=.25,scale=3);w=mat('kerb_white',(.62,.60,.57),.55,noise=.22,scale=3);ln=mat('line',(.68,.67,.64),.5,noise=.18,scale=5);m=Mesh()
    for k in range(5):
        c=r if k%2 else w;y=k*2.
        for a,b,z0,z1 in ((7.0,7.45,.012,.045),(7.45,8.05,.045,.06)):m.quad((a,y,z0),(b,y,z1),(b,y+2,z1),(a,y+2,z0),c)
        m.quad((8.05,y,.06),(8.12,y,0),(8.12,y+2,0),(8.05,y+2,.06),c)
    m.quad((6.72,0,.006),(6.92,0,.006),(6.92,L,.006),(6.72,L,.006),ln);return m.data('kerb')
def road_mat():
    x=bpy.data.materials.new('st_road');x.use_nodes=True;t=x.node_tree;p=t.nodes['Principled BSDF'];N=t.nodes.new;K=t.links.new;g=N('ShaderNodeNewGeometry');s=N('ShaderNodeSeparateXYZ');K(g.outputs['Position'],s.inputs[0])
    def nz(sc,d,sx=1,sy=1):
        q=N('ShaderNodeMapping');q.inputs['Scale'].default_value=(sx,sy,1);K(g.outputs['Position'],q.inputs[0]);n=N('ShaderNodeTexNoise');n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=d;K(q.outputs[0],n.inputs['Vector']);return n.outputs[0]
    def mr(v,a,b,c,d):n=N('ShaderNodeMapRange');K(v,n.inputs[0]);[setattr(n.inputs[i+1],'default_value',q) for i,q in enumerate((a,b,c,d))];return n.outputs[0]
    def mm(op,a,b):
        n=N('ShaderNodeMath');n.operation=op
        for i,v in enumerate((a,b)):
            if isinstance(v,(int,float)):n.inputs[i].default_value=v
            else:K(v,n.inputs[i])
        return n.outputs[0]
    big=nz(.12,6);streak=nz(1.3,5,1.,.02);grit=nz(90,3);stone=nz(260,2)
    v=mm('MULTIPLY',mr(big,.3,.7,.82,1.15),mm('MULTIPLY',mr(streak,.35,.65,.62,1.18),mr(grit,.3,.7,.72,1.28)));c=N('ShaderNodeMix');c.data_type='RGBA';c.blend_type='MULTIPLY';c.inputs[0].default_value=1;c.inputs[6].default_value=(.062,.058,.055,1);K(v,c.inputs[7]);K(c.outputs[2],p.inputs['Base Color'])
    K(mr(streak,.35,.65,.44,.66),p.inputs['Roughness']);b=N('ShaderNodeBump');b.inputs['Strength'].default_value=.55;b.inputs['Distance'].default_value=.006;K(mm('ADD',grit,mm('MULTIPLY',stone,.6)),b.inputs['Height']);K(b.outputs[0],p.inputs['Normal']);return x
def sky(az,el,strength=1.):
    """clear morning: pale blue above, cream at the horizon, the sun's glow at azimuth az (degrees from +Y towards +X)"""
    w=bpy.data.worlds.new('sky');bpy.context.scene.world=w;w.use_nodes=True;t=w.node_tree;N=t.nodes.new;K=t.links.new;bg=t.nodes['Background'];tc=N('ShaderNodeTexCoord');s=N('ShaderNodeSeparateXYZ');K(tc.outputs['Generated'],s.inputs[0]);r=N('ShaderNodeValToRGB');e=r.color_ramp.elements
    e[0].position=0;e[0].color=(.86,.70,.52,1);e[1].position=1;e[1].color=(.10,.22,.42,1)
    for q,c in ((.08,(.80,.72,.62,1)),(.22,(.52,.62,.70,1)),(.5,(.24,.40,.60,1))):e.new(q).color=c
    K(s.outputs[2],r.inputs[0]);a=math.radians(az);h=math.radians(el);d=(math.sin(a)*math.cos(h),math.cos(a)*math.cos(h),math.sin(h));dt=N('ShaderNodeVectorMath');dt.operation='DOT_PRODUCT';K(tc.outputs['Generated'],dt.inputs[0]);dt.inputs[1].default_value=d
    def mm(op,a_,b=0.):
        n=N('ShaderNodeMath');n.operation=op
        for i,v in enumerate((a_,b)):
            if isinstance(v,(int,float)):n.inputs[i].default_value=v
            else:K(v,n.inputs[i])
        return n.outputs[0]
    c=mm('MAXIMUM',dt.outputs['Value'],0.);g=mm('ADD',mm('MULTIPLY',mm('POWER',c,900.),9.),mm('ADD',mm('MULTIPLY',mm('POWER',c,60.),1.1),mm('MULTIPLY',mm('POWER',c,7.),.35)))
    mp=N('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1,1,5);K(tc.outputs['Generated'],mp.inputs[0]);nz=N('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=1.7;nz.inputs['Detail'].default_value=9;nz.inputs['Roughness'].default_value=.6;K(mp.outputs[0],nz.inputs['Vector']);cl=mm('MULTIPLY',mm('MAXIMUM',mm('SUBTRACT',nz.outputs[0],.52),0.),1.5)
    m1=N('ShaderNodeMix');m1.data_type='RGBA';K(cl,m1.inputs[0]);K(r.outputs[0],m1.inputs[6]);m1.inputs[7].default_value=(.95,.84,.74,1);m2=N('ShaderNodeMix');m2.data_type='RGBA';m2.blend_type='ADD';m2.clamp_factor=False;K(g,m2.inputs[0]);K(m1.outputs[2],m2.inputs[6]);m2.inputs[7].default_value=(1,.74,.44,1);K(m2.outputs[2],bg.inputs[0]);bg.inputs[1].default_value=strength
    S=bpy.data.lights.new('sun','SUN');S.energy=5.5;S.color=(1,.72,.44);S.angle=math.radians(.8);o=link(bpy.data.objects.new('sun',S));o.rotation_euler=(-Vector(d)).to_track_quat('-Z','Y').to_euler();return o
def build(y0=-330,y1=330):
    col=[]
    def put(me,x=0,y=0,rz=0,sx=1,n='s'):
        o=link(bpy.data.objects.new(n,me));o.matrix_world=Matrix.Translation((x,y,0))@Matrix.Rotation(rz,4,'Z')@Matrix.Diagonal((sx,1,1,1));col.append(o);return o
    st=stand_bay();fe=fence_bay();ke=kerb_bay();cr=[crowd_mesh(LOW+UP,k+3,L) for k in range(4)];rn=random.Random(2)
    m=Mesh();m.quad((-7.05,y0-400,0),(7.05,y0-400,0),(7.05,y1+400,0),(-7.05,y1+400,0),road_mat());r=link(bpy.data.objects.new('road',m.data('road')));col.append(r)
    m=Mesh();gr=mat('grass',(.075,.135,.028),.9,noise=.45,scale=1.2);pv=mat('paving',(.16,.15,.14),.85,noise=.2)
    for s in (-1,1):m.quad(*[(s*a,b,-.012) for a,b in ((7,y0-400),(13.6,y0-400),(13.6,y1+400),(7,y1+400))][::s],gr);m.quad(*[(s*a,b,-.02) for a,b in ((13.6,y0-400),(500,y0-400),(500,y1+400),(13.6,y1+400))][::s],pv)
    col.append(link(bpy.data.objects.new('ground',m.data('ground'))))
    for i in range(int((y1-y0)/L)):
        y=y0+i*L
        for s in (-1,1):
            put(ke,0,y,0,s,'kerb');put(fe,0,y,0,s,'fence')
            if s>0 and 90<=y<200:continue                        # the pit building stands here
            if abs(y)>250 and s<0 and y>0:continue
            put(st,0,y,0,s,'stand');put(cr[rn.randrange(4)],0,y,0,s,'crowd')
    # pit building
    con=mat('concrete',(.40,.375,.34),.8);wht=mat('pitwhite',(.56,.54,.50),.5);gl=mat('glass',(.02,.025,.03),.08);m=Mesh()
    m.box(19,36,96,196,0,4.2,con);m.box(18.4,37,95,197,4.2,4.9,wht);m.box(20.5,35,97,195,4.9,8.4,gl);m.box(17.2,38,93.5,198,8.4,9.2,wht)
    for k in range(20):m.box(18.95,19.0,97+k*5,100.6+k*5,.2,3.6,mat('garage',(.03,.03,.035),.5));m.box(20.4,20.55,97+k*5,97.18+k*5,4.9,8.4,wht)
    col.append(link(bpy.data.objects.new('pit',m.data('pit'))))
    # start gantry
    k_=mat('gantry',(.022,.023,.026),.4);tr=mat('truss',(.40,.40,.40),.4,.8);m=Mesh();Y=78
    for s in (-1,1):
        for a,b in ((9.2,Y-.6),(10.4,Y-.6),(9.2,Y+.6),(10.4,Y+.6)):m.beam((s*a,b,0),(s*a,b,8.4),.16,tr)
        for q in range(8):m.beam((s*9.2,Y-.6,q*1.05),(s*10.4,Y-.6,q*1.05+1.05),.08,tr)
    m.box(-11,11,Y-.9,Y+.9,7.0,9.0,k_);m.box(-1.7,1.7,Y-1.3,Y-1.0,6.15,6.75,k_)
    for q in range(5):m.box(-1.45+q*.65,-1.05+q*.65,Y-1.34,Y-1.3,6.25,6.65,mat('lampoff',(.05,.008,.008),.3))
    col.append(link(bpy.data.objects.new('gantry',m.data('gantry'))))
    # floodlight masts
    m=Mesh();po=mat('mast',(.28,.28,.27),.5,.7);lm=mat('lamp',(.55,.55,.52),.25,.3);m.beam((0,0,0),(0,0,36),.55,po)
    for a in range(5):
        m.beam((0,-2,34.4+a*.85),(0,2,34.4+a*.85),.12,po)
        for b in range(5):m.box(-.35,.05,-2.1+b*.95,-1.5+b*.95,34.1+a*.85,34.7+a*.85,lm)
    me=m.data('mast')
    for y in range(-300,330,75):
        for s in (-1,1):put(me,s*46.5,y+20,0,-s,'mast')
    # trees and the far ends
    r=np.random.default_rng(5);bm=bmesh.new()
    for k in range(9):
        q=bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1.);c=r.normal(0,1.5,3)*(1,1,.8);sc=r.uniform(1.6,2.6)
        for v in q['verts']:v.co=v.co*sc*(1+r.normal(0,.13))+Vector((c[0],c[1],6+c[2]))
    me=bpy.data.meshes.new('tree');bm.to_mesh(me);bm.free();me.materials.append(mat('leaf',(.045,.075,.02),.9,noise=.5,scale=.9))
    for k in range(420):
        e=1 if k%2 else -1;o=put(me,r.uniform(-260,260),e*r.uniform(395,470),r.uniform(0,6),1,'tree');o.scale=(r.uniform(1.3,2.6),)*3
    for e in (-1,1):
        for k in range(-9,10):
            for me in (st,cr[k%4]):o=link(bpy.data.objects.new('end',me));o.matrix_world=Matrix.Translation((k*L,e*352,0))@Matrix.Rotation(math.pi/2*e,4,'Z')@Matrix.Translation((0,-L/2,0));col.append(o)
    return col
if __name__=='__main__':
    import sys
    out,vw=sys.argv[sys.argv.index('--')+1:][:2];bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;build();sky(28,13)
    c=bpy.data.cameras.new('c');o=link(bpy.data.objects.new('c',c));sc.camera=o;c.lens=24;c.clip_end=2000;o.location=(0,0,.62 if vw=='f' else 34);t=Vector((0,60,3.) if vw=='f' else (0,90,0));o.rotation_euler=(t-o.location).to_track_quat('-Z','Y').to_euler()
    r=sc.render;r.engine='CYCLES';sc.cycles.samples=10;sc.cycles.use_denoising=True;sc.cycles.max_bounces=4;r.resolution_x=1000;r.resolution_y=562;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=-.3;r.filepath=out;bpy.ops.render.render(write_still=True)
