"""Our own desk, built after the approved picture (desk-3). metres; mat top = z 0; x right, y away from us. every object is real scale"""
import bpy,bmesh,math,os,random,sys
import numpy as np
from mathutils import Vector as V,Matrix as M,noise as mn
H=os.path.dirname(os.path.abspath(__file__));T=lambda n:os.path.join(H,'tex',n);PH=lambda a:os.path.join(H,'ph',a,a+'.blend')
R=random.Random(7);pi=math.pi
sc=None
def link(o,par=None):
    sc.collection.objects.link(o)
    if par:o.parent=par
    return o
def E(n,loc=(0,0,0),yaw=0,par=None):o=link(bpy.data.objects.new(n,None),par);o.location=loc;o.rotation_euler=(0,0,yaw);return o
def mat(n,c,r=.5,me=0.,coat=0.,em=None,bump=0,bs=400,sheen=0,cr=.1,var=0):
    m=bpy.data.materials.get(n)
    if m:return m
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF'];I=b.inputs;I['Base Color'].default_value=(*c,1);I['Roughness'].default_value=r;I['Metallic'].default_value=me;I['Coat Weight'].default_value=coat;I['Coat Roughness'].default_value=cr;I['Sheen Weight'].default_value=sheen
    if em:I['Emission Color'].default_value=(*em[0],1);I['Emission Strength'].default_value=em[1]
    if bump or var:
        g=t.nodes.new('ShaderNodeNewGeometry');z=t.nodes.new('ShaderNodeTexNoise');z.inputs['Scale'].default_value=bs;z.inputs['Detail'].default_value=5;t.links.new(g.outputs['Position'],z.inputs['Vector'])
        if bump:u=t.nodes.new('ShaderNodeBump');u.inputs['Strength'].default_value=bump;u.inputs['Distance'].default_value=.0004;t.links.new(z.outputs['Fac'],u.inputs['Height']);t.links.new(u.outputs[0],I['Normal'])
        z2=t.nodes.new('ShaderNodeTexNoise');z2.inputs['Scale'].default_value=35;z2.inputs['Detail'].default_value=8;t.links.new(g.outputs['Position'],z2.inputs['Vector']);mr=t.nodes.new('ShaderNodeMapRange');mr.inputs['From Min'].default_value=.3;mr.inputs['From Max'].default_value=.7;mr.inputs['To Min'].default_value=max(.03,r-.10);mr.inputs['To Max'].default_value=min(1,r+.12);t.links.new(z2.outputs['Fac'],mr.inputs[0]);t.links.new(mr.outputs[0],I['Roughness'])
    return m
def imat(n,img,r=.5,em=0,coat=0,base=1.,alpha=False):
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF'];i=t.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(img if os.path.isabs(img) else T(img),check_existing=True);b.inputs['Roughness'].default_value=r;b.inputs['Coat Weight'].default_value=coat;b.inputs['Coat Roughness'].default_value=.06
    if em:
        i.image=i.image.copy();i.image.colorspace_settings.name='AgX Base sRGB'
    if em:b.inputs['Base Color'].default_value=(.004,.004,.005,1);t.links.new(i.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=em
    else:
        b.inputs['Specular IOR Level'].default_value=.35;mx=t.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1;mx.inputs[7].default_value=(base,base,base,1);t.links.new(i.outputs[0],mx.inputs[6]);t.links.new(mx.outputs[2],b.inputs['Base Color'])
    m['img']=i.name;return m
def mesh(n,v,f,m=None,par=None,smooth=False,uv=None,ang=35):
    me=bpy.data.meshes.new(n);me.from_pydata([tuple(p) for p in v],[],f)
    if uv is not None:
        l=me.uv_layers.new()
        for p in me.polygons:
            for k,vi in zip(p.loop_indices,p.vertices):l.data[k].uv=uv[vi]
    me.update();o=link(bpy.data.objects.new(n,me),par)
    if m:me.materials.append(m)
    if smooth:
        me.shade_smooth()
        try:me.set_sharp_from_angle(angle=math.radians(ang))
        except Exception:pass
    return o
def box(n,s,loc,m,rot=(0,0,0),bev=0,par=None,seg=3,vert=0):
    """vert: round the four standing corners by this much first"""
    if vert:
        P=[]
        for cx,cy,a0 in((1,1,0),(-1,1,pi/2),(-1,-1,pi),(1,-1,3*pi/2)):
            for k in range(9):a=a0+pi/2*k/8;P.append((cx*(s[0]/2-vert)+vert*math.cos(a),cy*(s[1]/2-vert)+vert*math.sin(a)))
        n_=len(P);v=[(x,y,-s[2]/2) for x,y in P]+[(x,y,s[2]/2) for x,y in P];f=[tuple(range(n_))[::-1],tuple(range(n_,2*n_))]+[(i,(i+1)%n_,n_+(i+1)%n_,n_+i) for i in range(n_)]
    else:
        v=[(x*s[0]/2,y*s[1]/2,z*s[2]/2) for x in(-1,1) for y in(-1,1) for z in(-1,1)];f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    o=mesh(n,v,f,m,par,True,ang=40);o.location=loc;o.rotation_euler=rot
    if bev:b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=seg;b.limit_method='ANGLE';b.angle_limit=math.radians(50);b.harden_normals=True
    return o
def lathe(n,prof,m,loc=(0,0,0),rot=(0,0,0),segs=96,par=None,mod=None,uvz=None,ang=32):
    """prof [(r,z)]; mod(r,z,a)->r for ribs; uvz=(z0,z1): wrap a picture round it"""
    v=[];f=[];uv=[];n_=len(prof)
    for i in range(segs+(1 if uvz else 0)):
        a=2*pi*i/segs
        for r,z in prof:
            q=mod(r,z,a) if mod else r;v.append((q*math.cos(a),q*math.sin(a),z))
            if uvz:uv.append((i/segs,(z-uvz[0])/(uvz[1]-uvz[0])))
    N=segs+(1 if uvz else 0)
    for i in range(segs):
        j=(i+1)%N
        for k in range(n_-1):f.append((i*n_+k,j*n_+k,j*n_+k+1,i*n_+k+1))
    o=mesh(n,v,f,m,par,True,uv or None,ang);o.location=loc;o.rotation_euler=rot;return o
def tube(n,pts,r,m,par=None,cyc=False,res=5,loc=(0,0,0)):
    c=bpy.data.curves.new(n,'CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=res;c.resolution_u=10;s=c.splines.new('NURBS' if len(pts)>3 else 'POLY');s.points.add(len(pts)-1)
    for p,q in zip(s.points,pts):p.co=(*q,1)
    s.use_cyclic_u=cyc;s.use_endpoint_u=not cyc;s.order_u=4;c.use_fill_caps=True;o=link(bpy.data.objects.new(n,c),par);o.location=loc;c.materials.append(m);return o
def sheet(n,w,h,m,loc,yaw,par=None,curl=.002,seed=0,rx=0,ry=0,cor=None):
    """a sheet of paper: a little curl, lifted corners"""
    N=14;v=[];f=[];uv=[];q=random.Random(seed);a,b,c,d=[q.uniform(0,1)**2*curl*1.6 for _ in range(4)]
    for i in range(N+1):
        for j in range(N+1):
            s,t=i/N,j/N;z=a*(1-s)**3*(1-t)**2+b*s**3*(1-t)**2+c*(1-s)**2*t**3+d*s**3*t**3+curl*.10*math.sin(s*5+seed)*math.sin(t*4);v.append(((s-.5)*w,(t-.5)*h,max(0,z)));uv.append((s,t))
    for i in range(N):
        for j in range(N):f.append((i*(N+1)+j,(i+1)*(N+1)+j,(i+1)*(N+1)+j+1,i*(N+1)+j+1))
    o=mesh(n,v,f,m,par,True,uv,180);so=o.modifiers.new('s','SOLIDIFY');so.thickness=.00022;so.offset=1;o.location=loc;o.rotation_euler=(rx,ry,yaw);return o
def grab(path,want,plain=False):
    with bpy.data.libraries.load(path) as(a,b):b.objects=[n for n in a.objects if want(n)]
    return[o for o in b.objects if o]
def spline(P,t):
    n=len(P);i=max(0,min(n-2,int(t)));u=t-i;g=lambda k:np.array(P[max(0,min(n-1,k))],float);a,b,c,d=g(i-1),g(i),g(i+1),g(i+2);return .5*((2*b)+(-a+c)*u+(2*a-5*b+4*c-d)*u*u+(-a+3*b-3*c+d)*u**3)
# ------------------------------------------------------------------ where things stand
LAP=(-.300,.045);LYAW=.24;MATZ=.0045           # laptop middle and turn; the mat is 4.5 mm thick, its top is z 0
LEN=(-.078,.180);CAN=(.004,.046);MOUSE=(.160,.018);HP=(.372,.120);HYAW=-.45;PHONE=(.560,-.010);PYAW=-.40
SCR=(.331,.331*9/16);FILM=(.1280,.0720);TILT=math.radians(-19);LIDH=.226
BZ=.0152                                       # top of the laptop's body
def lap(p):c,s=math.cos(LYAW),math.sin(LYAW);return(LAP[0]+p[0]*c-p[1]*s,LAP[1]+p[0]*s+p[1]*c,p[2])
def screen_frame():
    """middle of the laptop screen, its normal (toward us) and its up"""
    y0=.1175;zc=.0200+SCR[1]/2;up=(0,-math.sin(TILT),math.cos(TILT));n=(0,-math.cos(TILT),-math.sin(TILT));p=(0,y0+up[1]*zc,.0125+up[2]*zc);w=V(lap(p));Q=M.Rotation(LYAW,3,'Z');return w,Q@V(n),Q@V(up)
def phone_frame():
    Q=M.Rotation(PYAW,3,'Z');return V((*PHONE,.0088)),V((0,0,1)),Q@V((1,0,0))      # the picture's "up" is the way we arrive
def build(scene,lap_pic,phone_pic,fuzz=1.0,path=None):
    global sc;sc=scene;col={}
    black=mat('black',(.013,.013,.014),.46,bump=.25,bs=2600,var=1);gloss=mat('gloss',(.008,.008,.009),.12,0,.6);alu=mat('alu',(.125,.127,.134),.38,1,bump=.10,bs=5200);steel=mat('steel',(.42,.43,.44),.27,1,var=1);rub=mat('rub',(.010,.010,.0105),.62,bump=.3,bs=3000);paper=mat('paper',(.62,.59,.53),.85,bump=.3,bs=900);cable=mat('cable',(.011,.011,.012),.42,var=1);brassy=mat('brassy',(.45,.33,.16),.3,1,var=1)
    # ---- wall, desk, mat
    def wood(n,scale,dark,rot=0):
        m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF'];g=t.nodes.new('ShaderNodeTexCoord');p=t.nodes.new('ShaderNodeMapping');p.inputs['Scale'].default_value=scale;p.inputs['Rotation'].default_value=(0,0,rot);t.links.new(g.outputs['Object'],p.inputs[0])
        def im(k,cs):i=t.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(os.path.join(H,'pt',f'smoked_walnut_veneer_{k}.jpg'),check_existing=True);i.image.colorspace_settings.name=cs;i.projection='BOX';i.projection_blend=.1;t.links.new(p.outputs[0],i.inputs[0]);return i
        d=im('Diffuse','sRGB');mx=t.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1;mx.inputs[7].default_value=(*dark,1);t.links.new(d.outputs[0],mx.inputs[6]);t.links.new(mx.outputs[2],b.inputs['Base Color']);r=im('Rough','Non-Color');mr=t.nodes.new('ShaderNodeMapRange');mr.inputs['To Min'].default_value=.22;mr.inputs['To Max'].default_value=.62;t.links.new(r.outputs[0],mr.inputs[0]);t.links.new(mr.outputs[0],b.inputs['Roughness']);h=im('Displacement','Non-Color');u=t.nodes.new('ShaderNodeBump');u.inputs['Strength'].default_value=.35;u.inputs['Distance'].default_value=.0006;t.links.new(h.outputs[0],u.inputs['Height']);t.links.new(u.outputs[0],b.inputs['Normal']);return m
    wd=wood('wdesk',(1.6,1.6,1.6),(.24,.165,.125));ws=wood('wslat',(2.2,2.2,2.2),(.17,.125,.10),0)
    box('desk',(2.3,.98,.045),(0,.10,-MATZ-.0225),wd,bev=.003);box('wallb',(3.6,.02,2),(0,.665,.8),mat('wallb',(.006,.006,.007),.9))
    me=None
    for i in range(150):
        o=box('slat',(.033,.026,1.9),(-1.15+i*.0505,.642,.90),ws,bev=.0016)
    for s in(-1,1):box('side',(.02,5,2.2),(s*1.32,-1.8,.8),mat('side',(.028,.030,.034),.85))
    # the felt mat
    m=bpy.data.materials.new('felt');m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF'];g=t.nodes.new('ShaderNodeTexCoord');I=b.inputs;I['Roughness'].default_value=.95;I['Sheen Weight'].default_value=.35;I['Sheen Roughness'].default_value=.6
    def nz(s,d,vec=None,sc_=(1,1,1)):p=t.nodes.new('ShaderNodeMapping');p.inputs['Scale'].default_value=sc_;t.links.new(g.outputs['Object'],p.inputs[0]);z=t.nodes.new('ShaderNodeTexNoise');z.inputs['Scale'].default_value=s;z.inputs['Detail'].default_value=d;z.inputs['Distortion'].default_value=1.6;t.links.new(p.outputs[0],z.inputs['Vector']);return z
    a_=nz(420,6);b_=nz(90,5);c_=nz(1500,4);ad=t.nodes.new('ShaderNodeMath');ad.operation='ADD';t.links.new(a_.outputs[0],ad.inputs[0]);t.links.new(b_.outputs[0],ad.inputs[1]);cr=t.nodes.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].position=.30;cr.color_ramp.elements[1].position=.72;cr.color_ramp.elements[0].color=(.040,.043,.050,1);cr.color_ramp.elements[1].color=(.135,.143,.158,1);hf=t.nodes.new('ShaderNodeMath');hf.operation='MULTIPLY';hf.inputs[1].default_value=.5;t.links.new(ad.outputs[0],hf.inputs[0]);t.links.new(hf.outputs[0],cr.inputs[0]);t.links.new(cr.outputs[0],I['Base Color'])
    s2=t.nodes.new('ShaderNodeMath');s2.operation='ADD';t.links.new(hf.outputs[0],s2.inputs[0]);t.links.new(c_.outputs[0],s2.inputs[1]);u=t.nodes.new('ShaderNodeBump');u.inputs['Strength'].default_value=.55;u.inputs['Distance'].default_value=.0007;t.links.new(s2.outputs[0],u.inputs['Height']);t.links.new(u.outputs[0],I['Normal'])
    mc=(.055,.020);mw,mh=1.24,.53;box('mat',(mw,mh,MATZ),(mc[0],mc[1],-MATZ/2),m,bev=.0014,vert=.022)
    st=mat('stitch',(.20,.205,.215),.9);P=[]
    for cx,cy,a0 in((1,1,0),(-1,1,pi/2),(-1,-1,pi),(1,-1,3*pi/2)):
        for k in range(7):a=a0+pi/2*k/6;P.append((mc[0]+cx*(mw/2-.026)+.018*math.cos(a),mc[1]+cy*(mh/2-.026)+.018*math.sin(a)))
    P.append(P[0]);sv=[];sf=[]
    for p,q in zip(P[:-1],P[1:]):
        L=math.dist(p,q);n=max(1,int(L/.0045));dx,dy=(q[0]-p[0])/L,(q[1]-p[1])/L
        for k in range(n):
            c0=(k+.5)*L/n;x,y=p[0]+dx*c0,p[1]+dy*c0;b0=len(sv);l,w=.0014,.00035
            for sx,sy,z in((-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0),(-.7,-.4,.0005),(.7,-.4,.0005),(.7,.4,.0005),(-.7,.4,.0005)):sv.append((x+dx*l*sx-dy*w*sy,y+dy*l*sx+dx*w*sy,z))
            sf+=[(b0+4,b0+5,b0+6,b0+7),(b0,b0+1,b0+5,b0+4),(b0+1,b0+2,b0+6,b0+5),(b0+2,b0+3,b0+7,b0+6),(b0+3,b0,b0+4,b0+7)]
    mesh('stitch',sv,sf,st,None,True)
    if fuzz:                                   # loose wool fibres, thick where the lens skims, thin elsewhere
        rg=np.random.default_rng(5);way=np.array([p[:2] for p in(path or[(0,0)])]);n1=int(230000*fuzz);k=rg.integers(0,len(way),n1);A=way[k]+rg.normal(0,.022,(n1,2));B=np.stack([rg.uniform(mc[0]-mw/2+.004,mc[0]+mw/2-.004,int(90000*fuzz)),rg.uniform(mc[1]-mh/2+.004,mc[1]+mh/2-.004,int(90000*fuzz))],1);A=np.concatenate([A,B]);A=A[(abs(A[:,0]-mc[0])<mw/2-.003)&(abs(A[:,1]-mc[1])<mh/2-.003)];n=len(A);h_=bpy.data.hair_curves.new('fz');h_.add_curves([5]*n);a=rg.uniform(0,2*pi,n);L=rg.uniform(.0006,.0022,n);bend=rg.normal(0,1.3,n);hgt=rg.uniform(.00008,.00055,n);q=np.zeros((n,5,3))
        q[:,0,:2]=A
        for j in range(1,5):ang=a+bend*(j/4);q[:,j,0]=q[:,j-1,0]+np.cos(ang)*L/4;q[:,j,1]=q[:,j-1,1]+np.sin(ang)*L/4;q[:,j,2]=hgt*math.sin(pi*j/4.6)
        h_.position_data.foreach_set('vector',q.astype('f4').ravel());at=h_.attributes.get('radius') or h_.attributes.new('radius','FLOAT','POINT');rd=np.tile(np.array([1,1,.9,.7,.25]),(n,1))*rg.uniform(.000006,.000014,(n,1));at.data.foreach_set('value',rd.astype('f4').ravel());o=link(bpy.data.objects.new('fz',h_));h_.materials.append(mat('fibre',(.15,.158,.172),.75,sheen=.3))
    # ---- laptop
    L=E('lap',(*LAP,0),LYAW);W,D=.3557,.2482;box('base',(W,D,.0118),(0,0,.0093),alu,bev=.0022,par=L,vert=.0125,seg=4)
    for x in(-1,1):
        for y in(-1,1):lathe('foot',[(0,.0002),(.007,.0002),(.0078,.001),(.0078,.0036)],rub,(x*.155,y*.10,0),par=L,segs=40)
    kc=(0,.0415);KW,KH=14.5*.019,6*.019;box('well',(KW+.004,KH+.004,.0006),(kc[0],kc[1],BZ+.00012),mat('well',(.006,.006,.0065),.5,bump=.2,bs=3000),par=L,vert=.0035)
    K=np.load(os.path.join(H,'tex','keys.npy'));kt=BZ+.0016
    km=mat('key',(.0105,.0105,.0115),.43,bump=.22,bs=3600,var=1)
    for x,y,w,h in K:box('key',(w,h,.0013),(kc[0]+x,kc[1]+y,kt-.00065),km,bev=.00042,par=L,vert=.0017,seg=3)
    gm=bpy.data.materials.new('glyph');gm.use_nodes=True;t=gm.node_tree;i=t.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(T('keys.png'));b=t.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.5,.52,.55,1);b.inputs['Emission Color'].default_value=(.72,.84,1,1);b.inputs['Emission Strength'].default_value=.22;t.links.new(i.outputs[0],b.inputs['Alpha']);mesh('glyph',[(-KW/2,-KH/2,0),(KW/2,-KH/2,0),(KW/2,KH/2,0),(-KW/2,KH/2,0)],[(0,1,2,3)],gm,L,uv=[(0,0),(1,0),(1,1),(0,1)]).location=(kc[0],kc[1],kt+.00003)
    box('pad',(.150,.090,.0003),(0,-.0665,BZ+.00005),mat('padm',(.125,.127,.134),.28,.9,var=1),par=L,vert=.004);gr=mat('groove',(.02,.02,.022),.5);tube('padl',[(x*.0752,y*.0452-.0665,BZ+.0001) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))][:4],.00012,gr,L,True)
    hol=mat('hole',(.004,.004,.004),.8)
    for s in(-1,1):                             # speaker dots and side ports
        v=[];f=[]
        for a in range(5):
            for b_ in range(58):
                x,y=s*(.1545+a*.0021),kc[1]-.056+b_*.00196;k0=len(v)
                for q in range(6):v.append((x+.00052*math.cos(q*pi/3),y+.00052*math.sin(q*pi/3),BZ+.00006))
                f.append(tuple(range(k0,k0+6)))
        mesh('spk',v,f,hol,L)
        for y in(.082,.062):box('port',(.0012,.0090,.0032),(s*W/2,y,.0098),hol,par=L,bev=.0009)
    lid=E('lid',(0,.1175,.0125),0,L);lid.rotation_euler=(TILT,0,0)
    lathe('hinge',[(0,-.14),(.0042,-.14),(.0042,.14),(0,.14)],gloss,(0,.0015,.0015),(0,pi/2,0),par=lid,segs=32);LW=W-.001
    o=box('lidb',(LW,LIDH,.0042),(0,.0030,.003+LIDH/2),alu,(pi/2,0,0),.0014,lid,vert=.011);o=box('bez',(LW-.0022,LIDH-.0022,.0008),(0,.0006,.003+LIDH/2),gloss,(pi/2,0,0),0,lid,vert=.010)
    def scr(n,w,h,pic,par,e):
        ma=imat(n,pic,.10,e);return mesh(n,[(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],[(0,1,2,3)],ma,par,uv=[(0,0),(1,0),(1,1),(0,1)])
    o=scr('scr',*SCR,lap_pic,lid,.784);o.rotation_euler=(pi/2,0,0);o.location=(0,.0001,.0200+SCR[1]/2);col['screen']=o
    for n,c,x,z,a in(('y','note_y.png',-.1935,.190,.10),('r','note_r.png',.1935,.200,-.13)):
        o=sheet('st'+n,.050,.050,imat('n'+n,c,.8),(x,-.0010,z),0,lid,.004,3 if n=='y' else 8);o.rotation_euler=(pi/2,0,a)
    sheet('st3',.052,.052,imat('ny2','note_y.png',.8),(-.120,-.082,BZ+.0003),.16,L,.005,5)
    # ---- the lens, standing
    def lens(n,loc,rot,k=1.,cap=True):
        g=E(n,loc);g.rotation_euler=rot;S=lambda p:[(r*k,z*k) for r,z in p]
        lathe('l0',S([(0,.0),(.0325,.0),(.0330,.0008),(.0330,.006),(.0325,.0066)]),rub,par=g)
        lathe('l1',S([(.0315,.0064),(.0315,.0082),(.0336,.0084),(.0336,.0205),(.0330,.0212)]),black,par=g)
        rib=lambda n_,d:(lambda r,z,a:r+(d*k if math.sin(a*n_)>.15 else 0))
        lathe('l2',S([(.0330,.0212),(.0345,.0216),(.0345,.0385),(.0340,.0390)]),rub,par=g,segs=720,mod=lambda r,z,a:r+(.00075*k if(math.sin(a*96)>0 and .0222*k<z+1e-9) or r<.0342*k and 0 else 0))
        lathe('l3',S([(.0338,.0390),(.0338,.0396),(.0356,.0400),(.0366,.0425),(.0366,.0478),(.0360,.0482)]),black,par=g)
        lathe('l3b',S([(.03665,.0432),(.03672,.0434),(.03672,.0442),(.03665,.0444)]),mat('redring',(.42,.012,.012),.35,0,.4),par=g)
        lathe('l4',S([(.0360,.0482),(.0372,.0486),(.0372,.0785),(.0366,.0790)]),rub,par=g,segs=960,mod=lambda r,z,a:r+(.0009*k if math.sin(a*120)>0 and abs(math.sin((z/k-.0486)*pi/.0100))>.12 else 0))
        o=lathe('l5',S([(.0364,.0790),(.0364,.0905)]),imat(n+'num','lensnum.png',.42),par=g,uvz=(.0790*k,.0905*k))
        lathe('l6',S([(.0364,.0905),(.0378,.0912),(.0384,.0930),(.0384,.1040),(.0378,.1048),(.0352,.1048),(.0350,.1030),(.0335,.0985),(.0325,.0960)]),black,par=g)
        for j in range(3):lathe('l7',S([(.0349-j*.0006,.1022-j*.0016),(.0343-j*.0006,.1016-j*.0016),(.0349-j*.0006,.1010-j*.0016)]),black,par=g,segs=80)
        gl=bpy.data.materials.get('glass') or bpy.data.materials.new('glass');gl.use_nodes=True;q=gl.node_tree.nodes['Principled BSDF'].inputs;q['Base Color'].default_value=(.012,.010,.022,1);q['Roughness'].default_value=.02;q['Metallic'].default_value=0;q['Coat Weight'].default_value=1;q['Coat Roughness'].default_value=.01;q['Coat Tint'].default_value=(.55,.38,1,1);q['Specular IOR Level'].default_value=.9;q['Thin Film Thickness'].default_value=430;q['Thin Film IOR'].default_value=1.6
        lathe('l8',S([(.0326,.0958),(.028,.0978),(.021,.0994),(.012,.1004),(.004,.1007),(0,.1007)]),gl,par=g);return g
    lens('lensA',(*LEN,0),(0,0,.6));lens('lensB',(.115,.268,.0325*.93-.0045+.0045),(pi/2,0,1.02),.80)
    # ---- the can
    cn=E('can',(*CAN,0),-1.05);hc=.1340;rc=.0265
    lathe('canb',[(.0195,.0),(.0205,.0004),(.0222,.0030),(.0262,.0085),(rc,.0102),(rc,hc-.0150),(.0258,hc-.0125),(.0228,hc-.0050),(.0226,hc-.0030)],imat('canm','can.png',.30,coat=.35),par=cn,segs=160,uvz=(0,hc))
    cs=mat('cansil',(.62,.63,.64),.24,1,var=1);lathe('canr',[(.0226,hc-.0032),(.0234,hc-.0020),(.0236,hc-.0004),(.0230,hc+.0003),(.0223,hc-.0004),(.0220,hc-.0024),(.0208,hc-.0044),(.0196,hc-.0040),(.0190,hc-.0030),(0,hc-.0030)],cs,par=cn,segs=128)
    lathe('canbase',[(0,.003),(.0180,.0026),(.0195,.0002),(.0205,.0006)],cs,par=cn);box('mouth',(.0155,.0165,.0003),(.0075,0,hc-.00285),hol,par=cn,vert=.0077)
    tb=[(-.0145+.0045*math.cos(a)*1.0,.0068*math.sin(a),hc-.0012+.0006) for a in np.linspace(0,2*pi,13)[:-1]];tube('tab',tb,.0009,cs,cn,True);box('tab2',(.014,.0092,.0008),(-.0042,0,hc-.0016),cs,par=cn,bev=.0003,vert=.0038);lathe('rivet',[(.0021,hc-.003),(.0021,hc-.0008),(.0015,hc-.0003),(0,hc-.0003)],cs,par=cn,segs=24)
    # ---- mouse
    N1,N2=46,64;v=[];f=[]
    for i in range(N1+1):
        q=i/N1*pi/2
        for j in range(N2):
            a=2*pi*j/N2;ex=lambda c,p:math.copysign(abs(c)**p,c);ax,ay=ex(math.cos(a),.80),ex(math.sin(a),.80);rr=math.sin(q)**.72;x=.0325*ax*rr*(1-.10*math.exp(-((ay*rr-.05)/.35)**2));y=.0560*ay*rr;pk=.0385*(1-.42*max(0,ay*rr+.25)**1.6);z=pk*max(0,math.cos(q))**.62;v.append((x,y,z+.0012))
    for i in range(N1):
        for j in range(N2):f.append((i*N2+j,i*N2+(j+1)%N2,(i+1)*N2+(j+1)%N2,(i+1)*N2+j))
    mo=E('mouse',(*MOUSE,0),.42);o=mesh('mo',v,f,mat('mousem',(.012,.012,.013),.40,bump=.12,bs=3500,var=1),mo,True);ms=o
    def ontop(x,y):
        best=min(v,key=lambda p:(p[0]-x)**2+(p[1]-y)**2);return best[2]
    tube('mo1',[(0,y,ontop(0,y)+.00002) for y in np.linspace(.006,.052,14)],.00045,hol,mo);tube('mo2',[(x,.004-abs(x)*.25,ontop(x,.004)+.00002) for x in np.linspace(-.026,.026,13)],.0004,hol,mo);lathe('wheel',[(0,-.0034),(.0095,-.0034),(.0104,-.0024),(.0104,.0024),(.0095,.0034),(0,.0034)],rub,(0,.030,ontop(0,.030)-.0060),(0,pi/2,0),par=mo,segs=180,mod=lambda r,z,a:r+(.0004 if r>.010 and math.sin(a*30)>0 else 0));lathe('msk',[(0,.0002),(.02,.0002),(.02,.0012)],rub,par=mo)
    # ---- headphones on their stand; we fly through between the post and the left cup
    hp=E('hp',(*HP,0),HYAW);box('hbase',(.105,.150,.0050),(0,0,.0026),black,par=hp,bev=.0012,vert=.010);lathe('post',[(.0042,.004),(.0042,.222)],steel,(0,0,0),par=hp,segs=48);lathe('col',[(.0085,.005),(.0085,.0105),(.0070,.0125),(.0042,.0125)],black,par=hp,segs=48);box('hook',(.026,.034,.0050),(0,0,.2235),black,par=hp,bev=.0016,vert=.004)
    hb=mat('hband',(.012,.012,.013),.55,bump=.35,bs=1500);rc_=.0790;zt=.2390
    def arc(r0,z0,flat,k0=-1.0,k1=1.0,n=26):return[(0,r0*math.sin(a),z0+r0*flat*math.cos(a)) for a in np.linspace(k0*pi/2*1.06,k1*pi/2*1.06,n)]
    ba=arc(rc_,zt-rc_*1.02,1.02);v=[];f=[];ws_=20                       # the padded band: a flat soft strap
    for i,p in enumerate(ba):
        d=V(ba[min(len(ba)-1,i+1)])-V(ba[max(0,i-1)]);d.normalize();nrm=V((0,-d.z,d.y));w=.0145+.0035*math.cos((i/(len(ba)-1)-.5)*pi);th=.0050+.0028*math.cos((i/(len(ba)-1)-.5)*pi)
        for k in range(ws_):a=2*pi*k/ws_;c,s=math.cos(a),math.sin(a);v.append(tuple(V(p)+V((1,0,0))*w*math.copysign(abs(c)**.6,c)+nrm*th*math.copysign(abs(s)**.75,s)))
    for i in range(len(ba)-1):
        for k in range(ws_):f.append((i*ws_+k,i*ws_+(k+1)%ws_,(i+1)*ws_+(k+1)%ws_,(i+1)*ws_+k))
    mesh('band',v,f,hb,hp,True,ang=60)
    cu=mat('cush',(.010,.010,.0105),.50,bump=.45,bs=700)
    for s in(-1,1):
        ye=s*rc_*.985;ze=ba[0][2];tube('arm',[(0,ye,ze+.010),(0,ye*1.02,ze-.006),(0,ye*1.03,ze-.020),(0,ye*1.03,ze-.030)],.0042,steel,hp)
        c=E('cup',(0,ye*.985,ze-.055),0,hp);c.rotation_euler=(s*-.10,0,0);yk=[(.0385*math.sin(a),s*.011,.0385*math.cos(a)) for a in np.linspace(-1.9,1.9,17)];tube('yoke',yk,.0026,black,c)
        rot=(-s*pi/2,0,0);oval=lambda r,z,a:r*(1-.12*math.cos(a)**2)
        lathe('shell',[(0,.0185),(.012,.0183),(.022,.0170),(.029,.0140),(.0335,.0090),(.0352,.0030),(.0352,-.0030),(.0338,-.0046)],mat('hshell',(.013,.013,.014),.38,bump=.10,bs=3800,var=1),rot=rot,par=c,mod=oval)
        lathe('ringh',[(.0353,-.0002),(.0360,.0003),(.0360,.0013),(.0353,.0018)],steel,rot=rot,par=c,mod=oval)
        lathe('cushn',[(.0338,-.0046)]+[(.0258+.0100*math.cos(a),-.0135+.0098*math.sin(a)) for a in np.linspace(.85,-pi-.4,20)],cu,rot=rot,par=c,mod=oval);lathe('mesh_',[(.0175,-.0060),(0,-.0055)],mat('hmesh',(.006,.006,.006),.95),rot=rot,par=c,mod=oval)
    # ---- lamp
    lp=E('lamp',(.640,.300,-MATZ));lathe('lb',[(0,.021),(.030,.0205),(.062,.016),(.0745,.0095),(.076,.004),(.076,0)],black,par=lp);nk=[(0,0,.018),(0,0,.12),(.012,.008,.25),(.020,.012,.36),(-.012,-.004,.445),(-.075,-.030,.462),(-.135,-.058,.425),(-.158,-.070,.385)];tube('neck',nk,.0055,black,lp,res=8)
    hd=E('head',(-.166,-.075,.366),0,lp);ld=V((-.32,-.18,-1)).normalized();hd.rotation_mode='QUATERNION';hd.rotation_quaternion=(-ld).to_track_quat('Z','Y');lathe('shade',[(.007,.036),(.014,.034),(.0195,.022),(.0265,-.006),(.0330,-.020),(.0322,-.0202),(.0255,-.006),(.0185,.020),(.0,.026)],black,par=hd);lathe('bulb',[(0,-.0010),(.013,.0005),(.0185,.0045),(.0195,.010)],mat('bulb',(1,.8,.6),.5,em=((1,.56,.22),26)),par=hd);HW=V((.640-.166,.300-.075,.366-MATZ))
    # ---- drive, cables, small things
    dr=E('drive',(.232,.196,0),-.16);box('d1',(.112,.074,.0135),(0,0,.0070),rub,par=dr,bev=.0042,vert=.013,seg=4);box('d2',(.080,.048,.0010),(0,0,.0140),black,par=dr,bev=.0004,vert=.006)
    for s in(-1,1):
        for k in range(5):box('dr',(.010,.0016,.0150),(s*.052,-.016+k*.008,.0070),black,par=dr,bev=.0006)
    lx=lambda p:lap(p)
    p0=lx((.1779,.082,.0098));q0=lx((.205,.082,.0098));box('plug',(.020,.0082,.0056),lx((.190,.082,.0098)),rub,(0,0,LYAW),.0014,None);z=.0024;tube('cab1',[p0,q0,lx((.222,.086,.0050)),(-.062,.226,z),(-.010,.236,z),(.020,.226,z),(.060,.236,z),(.110,.232,z),(.150,.212,z+.002),(.170,.2065,.0070)],.0019,cable);box('plug2',(.018,.0082,.0056),(.171,.2063,.0070),rub,(0,0,-.16),.0014)
    tube('cab2',[lx((-.1779,.082,.0098)),lx((-.215,.080,.006)),(-.545,.02,z),(-.60,.05,z),(-.66,.10,z-.004),(-.78,.12,z-MATZ),(-.95,.10,z-MATZ)],.0021,cable)
    tube('cab3',[(.288,.187,.0070),(.312,.183,.004),(.330,.200,z),(.322,.235,z),(.316,.290,-.002),(.340,.40,-.002)],.0018,cable)
    co=[]
    for k in range(64):a=k/64*2*pi*4.3;r=.052+.012*math.sin(k*.7);co.append((-.625+r*math.cos(a),.235+r*.8*math.sin(a),-.002+k*.00022+.001*math.sin(k)))
    tube('coil',co,.0024,cable);co=[]
    for k in range(48):a=k/48*2*pi*3.2;r=.030+.006*math.sin(k*.9);co.append((.640+r*1.3*math.cos(a),.095+r*math.sin(a),z+k*.0002))
    tube('coil2',co,.0014,cable)
    def card(n,loc,yaw,lab,s=(.024,.032,.0021)):
        g=E(n,loc,yaw);box('c',s,(0,0,s[2]/2),black,par=g,bev=.0003,vert=.0012);box('cl',(s[0]*.8,s[1]*.55,.0001),(0,-.002,s[2]+.00006),mat('lab'+n,lab,.5),par=g,vert=.0008)
    card('c1',(.226,-.030,0),.55,(.36,.13,.01));card('c2',(.268,.232,-MATZ+.0001),.35,(.30,.29,.27),(.040,.028,.004));card('c3',(.215,.252,-MATZ+.0001),-.4,(.05,.09,.13),(.036,.027,.004));card('c4',(.255,.004,.0062),-.3,(.30,.29,.27))
    box('erase',(.050,.022,.0110),(.262,.010,.0056),mat('eras',(.50,.49,.46),.8,bump=.3,bs=600),(0,0,.25),.0018);box('buds',(.056,.045,.0200),(.292,.252,.0060),gloss,(0,0,.5),.0085,None,6,.020)
    # ---- open notebook, pen, glasses
    nb=E('nb',(-.005,-.128,0),.20);box('nbc',(.272,.196,.0022),(0,0,.0013),mat('cover',(.016,.013,.012),.55,bump=.4,bs=900),par=nb,bev=.0007,vert=.007)
    for s,im in((-1,'page0.png'),(1,'page1.png')):
        N=22;v=[];f=[];uv=[];wP=.1315
        for i in range(N+1):
            t_=i/N;zz=.0026+.0085*(1-math.exp(-t_*9))*math.exp(-t_*.35)-.0008*t_
            for y in(-.0925,.0925):v.append((s*t_*wP,y,zz));uv.append((.5+0*0+(t_ if s>0 else 1-t_)-.5+0,(y+.0925)/.185))
        for i in range(N):a=2*i;f.append((a,a+2,a+3,a+1) if s>0 else(a,a+1,a+3,a+2))
        mesh('pg',v,f,imat('p'+im,im,.85),nb,True,uv,180)
        e=[];ef=[]                                # the block of pages under it
        for i in range(N+1):
            t_=i/N;zz=.0025+.0085*(1-math.exp(-t_*9))*math.exp(-t_*.35)-.0008*t_
            for y,zq in((-.0925,.0022),(-.0925,zz),(.0925,zz),(.0925,.0022)):e.append((s*t_*wP,y,zq))
        for i in range(N):a=4*i;ef+=[(a,a+4,a+5,a+1),(a+2,a+6,a+7,a+3)]
        a=4*N;ef.append((a,a+1,a+2,a+3));mesh('blk',e,ef,mat('edges',(.50,.47,.41),.85,bump=.6,bs=2500),nb)
    pn=E('pen',(.028,-.004,.0142),1.95,nb);pr=[(0,-.070),(.0036,-.0695),(.0042,-.066),(.0046,-.040),(.0046,.012),(.0048,.0125),(.0048,.0155),(.0046,.016),(.0044,.046),(.0024,.060),(.0010,.0655),(.0004,.068),(0,.068)];lathe('pn',pr,gloss,rot=(0,pi/2,0),par=pn,segs=40);lathe('pnr',[(.0049,.0122),(.0050,.0126),(.0050,.0152),(.0049,.0156)],steel,rot=(0,pi/2,0),par=pn,segs=40);box('clip',(.034,.0022,.0008),(-.048,0,.0062),steel,par=pn,bev=.0003)
    gs=E('gls',(.078,.030,.0128),-.35,nb);wr=mat('wire',(.05,.046,.042),.3,1);gg=bpy.data.materials.new('clear');gg.use_nodes=True;q=gg.node_tree.nodes['Principled BSDF'].inputs;q['Transmission Weight'].default_value=1;q['Roughness'].default_value=.02;q['IOR'].default_value=1.05;q['Base Color'].default_value=(.96,.97,1,1)
    for s in(-1,1):
        rg_=[(s*.0335+.0225*math.cos(a),0,.0205+.0205*math.sin(a)) for a in np.linspace(0,2*pi,25)[:-1]];tube('rim',rg_,.00085,wr,gs,True);lathe('gl',[(0,-.0002),(.0205,-.0002)],gg,(s*.0335,0,.0205),(pi/2,0,0),par=gs,segs=48);tube('tmp',[(s*.056,0,.030),(s*.062,.004,.031),(s*.063,.05,.024),(s*.061,.10,.010),(s*.057,.122,.0015)],.0009,wr,gs)
    tube('brg',[(-.011,0,.024),(-.004,0,.029),(.004,0,.029),(.011,0,.024)],.0009,wr,gs)
    # ---- prints of our own film, swatches, ruler, pencils
    P=[('print4',-.400,-.158,.10),('print5',-.262,-.182,-.16),('print3',-.170,-.142,.22),('print2',-.120,-.208,-.12),('print6',.075,-.052,-.12),('print1',.215,-.205,.12),('print3',.262,-.190,-.16)]
    for k,(im,x,y,a) in enumerate(P):sheet('pr%d'%k,.150,.0885,imat('prm%d'%k,im+'.jpg',.50),(x,y,.0004+.0007*(k%4)),a,None,.0055,k)
    for k in range(5):sheet('sw%d'%k,.048,.108,imat('swm%d'%k,'sw%d.png'%k,.55),(-.530+.017*k,-.085+.006*k,.0006+.0009*k),.72-.26*k,None,.0012,20+k)
    box('rule',(.205,.0215,.0008),(.128,-.186,.0006),imat('rulm','ruler.png',.32),(0,0,.95),0);o=sc.objects['rule'];me=o.data;l=me.uv_layers.new()
    for p in me.polygons:
        for a,b in zip(p.loop_indices,p.vertices):c=me.vertices[b].co;l.data[a].uv=(c.x/.205+.5,.5-c.y/.0215)
    def pencil(n,loc,yaw,c,L_=.172,tilt=0):
        g=E(n,loc,yaw);g.rotation_euler=(0,tilt,yaw);hexr=lambda r,z,a:r*math.cos(pi/6)/math.cos(((a)%(pi/3))-pi/6) if r>.0030 else r
        lathe('pb',[(0,-L_/2+.012),(.0037,-L_/2+.012),(.0037,L_/2-.024)],mat('pc'+n,c,.28,0,.5),rot=(0,pi/2,0),par=g,segs=48,mod=hexr);lathe('pw',[(.0037,L_/2-.024),(.0012,L_/2-.006)],mat('cedar',(.46,.27,.13),.7,bump=.4,bs=1500),rot=(0,pi/2,0),par=g,segs=48,mod=hexr);lathe('pt',[(.0012,L_/2-.006),(.0002,L_/2),(0,L_/2)],mat('graph',(.03,.03,.032),.35),rot=(0,pi/2,0),par=g,segs=24);lathe('pf',[(.0039,-L_/2),(.0039,-L_/2+.012)],brassy,rot=(0,pi/2,0),par=g,segs=48,mod=lambda r,z,a:r+.00015*math.sin(z*4200));lathe('pe',[(0,-L_/2-.006),(.0030,-L_/2-.0058),(.0036,-L_/2-.004),(.0037,-L_/2)],mat('pinkr',(.42,.12,.10),.8),rot=(0,pi/2,0),par=g,segs=32)
    pencil('pA',(.058,-.186,.0038),.50,(.56,.24,.02));pencil('pB',(.098,-.206,.0038),.72,(.30,.012,.014),.120);pencil('pC',(.655,-.075,.0038),1.28,(.56,.24,.02))
    # ---- tablet with a print and stylus, phone
    tb_=E('tab',(.385,-.095,0),-.20);box('t1',(.250,.180,.0062),(0,0,.0033),mat('tabb',(.05,.05,.053),.35,.9),par=tb_,bev=.0016,vert=.012);box('t2',(.246,.176,.0003),(0,0,.0065),gloss,par=tb_,vert=.0105);sheet('prT',.158,.0930,imat('prTm','print1.jpg',.50),(-.040,.040,.0071),-.05,tb_,.006,31);sy=E('sty',(-.052,-.030,.0118),1.02,tb_);lathe('sy',[(0,-.083),(.0040,-.0825),(.0044,-.080),(.0044,.060),(.0012,.080),(0,.0808)],mat('white',(.70,.70,.69),.35,var=1),rot=(0,pi/2,0),par=sy,segs=40)
    pc=E('phone',(*PHONE,0),PYAW);side=mat('phside',(.045,.046,.050),.26,1,var=1)
    box('ph1',(.0778,.1630,.0083),(0,0,.0043),side,par=pc,bev=.0024,vert=.0135,seg=5);box('ph2',(.0764,.1616,.0003),(0,0,.0085),gloss,par=pc,vert=.0128)
    for bx,by,bl in((1,.030,.020),(-1,.046,.011),(-1,.028,.011)):box('phbtn',(.0012,bl,.0030),(bx*.0391,by,.0044),side,par=pc,bev=.0005)
    # the screen reaches almost to the edge, with rounded corners; its up is the way we arrive (+x of the phone)
    SW,SL,cr=.0734,.1586,.0100;P=[]
    for cx,cy,a0 in((1,1,0),(-1,1,pi/2),(-1,-1,pi),(1,-1,3*pi/2)):
        for k in range(13):a=a0+pi/2*k/12;P.append((cx*(SW/2-cr)+cr*math.cos(a),cy*(SL/2-cr)+cr*math.sin(a),0))
    uvf=lambda pw:[(.5-y/pw,.5+x/(pw*9/16)) for x,y,_ in P]
    o=mesh('phs',P,[tuple(range(len(P)))],imat('phm',phone_pic,.08,.784),pc,uv=uvf(SL));o.location=(0,0,.0089);col['phone']=o
    if o.data.polygons[0].normal.z<0:o.data.flip_normals()
    def setpic(pw,o=o):
        U=uvf(pw);L=o.data.uv_layers[0]
        for p in o.data.polygons:
            for li,vi in zip(p.loop_indices,p.vertices):L.data[li].uv=U[vi]
        o.data.update()
    col['setpic']=setpic
    box('phear',(.0009,.0130,.0002),(0,.0800,.0088),mat('earp',(.035,.036,.040),.5),par=pc)
    # ---- the back row: books, plant, brushes, mug, camera
    zz=-MATZ;pgm=mat('bpages',(.40,.36,.29),.9,bump=1.,bs=1800);cv=[(.030,.031,.034),(.055,.050,.044),(.020,.022,.026),(.10,.095,.085),(.045,.016,.014),(.026,.028,.031)]
    for k,(w,d_,h) in enumerate(((.250,.190,.030),(.245,.180,.022),(.230,.175,.026),(.235,.170,.018),(.215,.165,.024),(.225,.160,.014))):
        g=E('book',(-.100+R.uniform(-.008,.008),.392+R.uniform(-.006,.006),zz),R.uniform(-.07,.07));c=mat('bk%d'%k,cv[k],.62,bump=.35,bs=1400,var=1);box('bb',(w,d_,.0024),(0,0,.0012),c,par=g,bev=.0007);box('bt',(w,d_,.0024),(0,0,h-.0012),c,par=g,bev=.0007);box('bp',(w-.008,d_-.007,h-.0046),(0,.0,h/2),pgm,par=g);v=[];f=[]
        for x in(-w/2,w/2):
            for q in range(13):a=-pi/2+pi*q/12;v.append((x,-d_/2+.002-.0055*math.cos(a),h/2+h/2*math.sin(a)))
        for q in range(12):f.append((q,q+13,q+14,q+1))
        mesh('bs',v,f,c,g,True,ang=180);zz+=h
    pl=grab(PH('potted_plant_04'),lambda n:True);rt=E('plant',(.105,.365,-MATZ))
    for o in pl:
        if o.type=='MESH':link(o);o.parent=rt
        else:bpy.data.objects.remove(o)
    
    for o in rt.children:
        for sl in o.material_slots:
            mt=sl.material
            if mt and mt.use_nodes and 'pot' in(o.name+mt.name).lower():
                for q in[x for x in mt.node_tree.nodes if x.type=='BSDF_PRINCIPLED']:
                    for s_ in('Base Color',):
                        if q.inputs[s_].links:
                            t=mt.node_tree;fr=q.inputs[s_].links[0].from_socket;sm=t.nodes.new('ShaderNodeSeparateColor');gt=t.nodes.new('ShaderNodeMath');gt.operation='LESS_THAN';gt.inputs[1].default_value=.0;mx=t.nodes.new('ShaderNodeMix');mx.data_type='RGBA';hs=t.nodes.new('ShaderNodeSeparateColor');hs.mode='HSV';t.links.new(fr,hs.inputs[0]);mr=t.nodes.new('ShaderNodeMapRange');mr.inputs['From Min'].default_value=.22;mr.inputs['From Max'].default_value=.38;t.links.new(hs.outputs[1],mr.inputs[0]);t.links.new(mr.outputs[0],mx.inputs[0]);mx.inputs[6].default_value=(.022,.022,.024,1);t.links.new(fr,mx.inputs[7]);t.links.new(mx.outputs[2],q.inputs[s_])
    ms_=[o for o in rt.children];hh=max((c.matrix_basis@V(b)).z for c in ms_ for b in c.bound_box);col['ph']=hh;rt.scale=(.155/hh,)*3
    cup=(.205,.420);lathe('vase',[(0,.002),(.040,.0),(.047,.010),(.055,.050),(.054,.085),(.043,.108),(.040,.114),(.045,.120),(.041,.120),(.037,.112),(.050,.080),(.045,.012),(0,.008)],mat('vasem',(.030,.030,.033),.33,.0,.2,bump=.5,bs=120,var=1),(*cup,-MATZ))
    for k in range(7):
        a=k*2.4;tl=.10+.10*R.random();b=E('br',(cup[0]+.016*math.cos(a),cup[1]+.016*math.sin(a),.02));b.rotation_euler=(0,tl,a);hd_=R.uniform(.165,.215);wd_=R.choice([.004,.0055,.0075]);lathe('bh',[(0,-.02),(.0022,-.02),(.0042,hd_*.45),(.0030,hd_-.03),(.0034,hd_-.028)],mat('bh%d'%(k%4),[(.03,.03,.032),(.22,.10,.04),(.025,.03,.04),(.34,.22,.12)][k%4],.35,0,.4),par=b,segs=32);lathe('bf',[(.0036,hd_-.030),(wd_*.95,hd_-.006),(wd_,hd_)],steel,par=b,segs=40);lathe('bt',[(wd_,hd_),(wd_*1.18,hd_+.012),(wd_*.8,hd_+.026),(0,hd_+.032)],mat('bris%d'%(k%2),[(.20,.12,.06),(.42,.32,.20)][k%2],.8,bump=1.,bs=1500),par=b,segs=60)
    mg=(.268,.318);lathe('mug',[(0,.003),(.036,.0),(.040,.004),(.0415,.012),(.0415,.088),(.0408,.0900),(.0385,.0900),(.0378,.088),(.0378,.010),(0,.008)],mat('mugm',(.018,.018,.020),.42,0,.15,var=1),(*mg,-MATZ));lathe('coffee',[(.0378,.066),(0,.066)],mat('coff',(.012,.006,.003),.05),(*mg,-MATZ));tube('hdl',[(mg[0]+.040,mg[1]-.004,.070),(mg[0]+.060,mg[1]-.006,.072),(mg[0]+.071,mg[1]-.007,.050),(mg[0]+.060,mg[1]-.006,.022),(mg[0]+.040,mg[1]-.004,.020)],.0052,bpy.data.materials['mugm'],res=8)
    cg=E('cam',(.078,.196,0),pi+.30)
    for o in grab(PH('Camera_01'),lambda n:n=='Camera_01'):link(o);o.parent=cg;lo=min(b[2] for b in o.bound_box);o.location=(0,0,-lo)
    # ---- tape, paper balls
    lathe('tape',[(.0190,0),(.0400,0),(.0405,.001),(.0405,.0235),(.0400,.0245),(.0190,.0245),(.0190,0)],mat('tapem',(.014,.014,.015),.45,bump=.6,bs=60),(-.700,.110,-MATZ));lathe('core',[(.0188,.0005),(.0188,.024),(.0172,.024),(.0172,.0005),(.0188,.0005)],mat('card',(.34,.25,.16),.85),(-.700,.110,-MATZ))
    for k,(x,y,r) in enumerate(((.735,.060,.026),(.800,.150,.021),(-.030,.300,.017))):
        bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=5,radius=1)
        rq=random.Random(k*11+3);cu=[]
        for _ in range(150):
            z_=rq.uniform(-1,1);a=rq.uniform(0,2*pi);w_=math.sqrt(1-z_*z_);cu.append((V((w_*math.cos(a),w_*math.sin(a),z_)),rq.uniform(.80,1.06)))
        for q in bm.verts:
            p=q.co.normalized();r_=1.15
            for n_,h_ in cu:
                dt=p.dot(n_)
                if dt>.2:r_=min(r_,h_/dt)
            d=.26*(1-min(1,abs(mn.noise(p*2.3+V((k,2,1))))*7))+.10*(1-min(1,abs(mn.noise(p*5.3+V((k,5,1))))*6));q.co=p*(r_-d)
        me=bpy.data.meshes.new('ball');bm.to_mesh(me);o=link(bpy.data.objects.new('ball',me));o.scale=(r,r,r*.86);o.location=(x,y,r*.8-MATZ);me.materials.append(paper)
    # ---- light: a warm strip washing the wall, the warm lamp, cool from the window side
    def area(n,loc,tgt,sx,sy,e,c,sp=None):
        l=bpy.data.lights.new(n,'AREA');l.shape='RECTANGLE';l.size=sx;l.size_y=sy;l.energy=e;l.color=c
        if sp:l.spread=math.radians(sp)
        o=link(bpy.data.objects.new(n,l));o.location=loc;o.rotation_euler=(V(tgt)-V(loc)).to_track_quat('-Z','Y').to_euler();return o
    area('strip',(.10,.600,.86),(.10,.655,.2),.95,.015,11,(1,.55,.24));l=bpy.data.lights.new('lamp','SPOT');l.energy=7.5;l.color=(1,.70,.46);l.spot_size=math.radians(118);l.spot_blend=.75;l.shadow_soft_size=.016;o=link(bpy.data.objects.new('lampL',l));o.location=HW+ld*.012;o.rotation_euler=ld.to_track_quat('-Z','Y').to_euler()
    area('cool',(-1.05,-.75,1.05),(-.05,.05,0),.75,.9,11,(.42,.62,1.0));area('front',(.55,-1.25,1.2),(.1,.05,0),.8,.6,3.4,(.55,.70,1));area('rim',(-.75,.55,.75),(-.05,.05,0),.25,.5,3.0,(.45,.64,1));w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.0035,.0042,.006,1)
    for k,(y,z,r_,c_,e_) in enumerate(((.52,.30,.030,(1,.55,.25),9),(.10,.42,.018,(.45,.65,1),7),(-.30,.33,.022,(1,.6,.3),6),(-.55,.22,.016,(.5,.7,1),6),(-.95,.36,.020,(1,.58,.28),6),(-1.35,.28,.015,(.5,.7,1),5),(.33,.62,.016,(1,.6,.3),6))):
        lathe('bok',[(0,-r_),(r_*.7,-r_*.7),(r_,0),(r_*.7,r_*.7),(0,r_)],mat('bok%d'%k,(0,0,0),em=(c_,e_)),(1.26,y,z),segs=24)
    return col
