"""Eclipse race car for Blender: build(root) -> {part name: object}. Metres, +Y forward, +X right, Z up."""
import bpy,bmesh,math,os,numpy as np
from mathutils import Vector,Matrix
HERE=os.path.dirname(os.path.abspath(__file__));WC=.338;FONT='/usr/share/fonts/opentype/inter/Inter-Bold.otf'
MATS={}
def mat(n,col=(.8,.8,.8),r=.4,m=0,coat=0,cr=.03,em=None,es=0,tr=0,bev=0,ior=1.5,aniso=0):
    if n in MATS:return MATS[n]
    M=bpy.data.materials.new(n);M.use_nodes=True;p=M.node_tree.nodes['Principled BSDF'];I=p.inputs
    I['Base Color'].default_value=(*col,1);I['Roughness'].default_value=r;I['Metallic'].default_value=m;I['Coat Weight'].default_value=coat;I['Coat Roughness'].default_value=cr;I['IOR'].default_value=ior;I['Transmission Weight'].default_value=tr;I['Anisotropic'].default_value=aniso
    if em:I['Emission Color'].default_value=(*em,1);I['Emission Strength'].default_value=es
    if bev:
        b=M.node_tree.nodes.new('ShaderNodeBevel');b.samples=4;b.inputs['Radius'].default_value=bev;M.node_tree.links.new(b.outputs[0],I['Normal'])
    MATS[n]=M;return M
def paint(side):
    n='paint_'+side
    if n in MATS:return MATS[n]
    M=bpy.data.materials.new(n);M.use_nodes=True;t=M.node_tree;p=t.nodes['Principled BSDF'];im=t.nodes.new('ShaderNodeTexImage');im.image=bpy.data.images.load(f'{HERE}/liv_{side}.png');im.interpolation='Cubic';im.extension='EXTEND'
    t.links.new(im.outputs[0],p.inputs['Base Color']);I=p.inputs;I['Roughness'].default_value=.34;I['Coat Weight'].default_value=1;I['Coat Roughness'].default_value=.018;I['Coat IOR'].default_value=1.6;I['Specular IOR Level'].default_value=.35
    fl=t.nodes.new('ShaderNodeTexNoise');fl.inputs['Scale'].default_value=2600;bp=t.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.06;bp.inputs['Distance'].default_value=.0004;t.links.new(fl.outputs[0],bp.inputs['Height']);t.links.new(bp.outputs[0],I['Normal'])
    MATS[n]=M;return M
def carbon(n='carbon',coat=1,s=420):
    if n in MATS:return MATS[n]
    M=bpy.data.materials.new(n);M.use_nodes=True;t=M.node_tree;p=t.nodes['Principled BSDF'];N=lambda k:t.nodes.new(k);L=t.links.new
    tc=N('ShaderNodeTexCoord');mp=N('ShaderNodeMapping');mp.inputs['Rotation'].default_value=(.0,.0,.785);L(tc.outputs['Object'],mp.inputs[0]);w=N('ShaderNodeTexChecker');w.inputs['Scale'].default_value=s*.55;L(mp.outputs[0],w.inputs['Vector']);w.inputs['Color1'].default_value=(.030,.031,.034,1);w.inputs['Color2'].default_value=(.009,.009,.011,1)
    L(w.outputs['Color'],p.inputs['Base Color']);mr=N('ShaderNodeMapRange');L(w.outputs['Fac'],mr.inputs[0]);mr.inputs[3].default_value=.42;mr.inputs[4].default_value=.28;L(mr.outputs[0],p.inputs['Roughness']);p.inputs['Metallic'].default_value=.25;p.inputs['Coat Weight'].default_value=coat;p.inputs['Coat Roughness'].default_value=.05
    MATS[n]=M;return M
def alu():
    if 'alu' in MATS:return MATS['alu']
    M=mat('alu',(.86,.87,.89),.25,1,aniso=.4,bev=.0016);t=M.node_tree;p=t.nodes['Principled BSDF'];b=[n for n in t.nodes if n.type=='BEVEL'][0];tc=t.nodes.new('ShaderNodeTexCoord');s=t.nodes.new('ShaderNodeTexNoise');mp=t.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(30,700,700);t.links.new(tc.outputs['Object'],mp.inputs[0]);t.links.new(mp.outputs[0],s.inputs['Vector']);s.inputs['Scale'].default_value=1.0;bp=t.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.05;bp.inputs['Distance'].default_value=.0004;t.links.new(s.outputs[0],bp.inputs['Height']);t.links.new(b.outputs[0],bp.inputs['Normal']);t.links.new(bp.outputs[0],p.inputs['Normal']);return M
def link(o,par=None):
    bpy.context.scene.collection.objects.link(o)
    if par:o.parent=par
    return o
def npmesh(name,V,N,T,U=None,R=None,mats=(),par=None):
    me=bpy.data.meshes.new(name);n=len(T);me.vertices.add(len(V));me.vertices.foreach_set('co',V.astype('f4').ravel());me.loops.add(n*3);me.loops.foreach_set('vertex_index',T.astype('i4').ravel());me.polygons.add(n);me.polygons.foreach_set('loop_start',np.arange(0,n*3,3,dtype='i4'))
    for m in mats:me.materials.append(m)
    if R is not None:me.polygons.foreach_set('material_index',R.astype('i4'))
    if U is not None:
        l=me.uv_layers.new(name='uv');uv=U[T.ravel()];uv=np.stack([uv[:,1],uv[:,0]],1);l.data.foreach_set('uv',uv.astype('f4').ravel())
    me.update();me.validate();me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool));me.normals_split_custom_set_from_vertices(N.astype('f4'))
    return link(bpy.data.objects.new(name,me),par)
def bm_obj(name,bm,m,par,smooth=True,bevel=0,ang=35):
    me=bpy.data.meshes.new(name);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free();o=link(bpy.data.objects.new(name,me),par)
    for k in (m if isinstance(m,(list,tuple)) else [m]):me.materials.append(k)
    if bevel:
        b=o.modifiers.new('b','BEVEL');b.width=bevel;b.segments=3;b.limit_method='ANGLE';b.angle_limit=math.radians(ang);b.harden_normals=True
    if smooth:
        me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool));me.set_sharp_from_angle(angle=math.radians(ang))
    return o
def revolve(name,prof,m,par,seg=128,ang=30,closed=False):
    """prof [(x,r)] around local X"""
    bm=bmesh.new();R=[[bm.verts.new((x,r*math.cos(a),r*math.sin(a))) for x,r in prof] for a in (2*math.pi*k/seg for k in range(seg))];n=len(prof)
    for k in range(seg):
        A,B=R[k],R[(k+1)%seg]
        for j in range(n if closed else n-1):
            q=(j+1)%n;bm.faces.new((A[j],B[j],B[q],A[q]))
    return bm_obj(name,bm,m,par,ang=ang)
def slab(name,pts,th,m,par,bevel=.002):
    """polygon of 3D points, thickened along its normal"""
    bm=bmesh.new();v=[Vector(p) for p in pts];n=Vector()
    for i in range(len(v)):a,b=v[i],v[(i+1)%len(v)];n+=a.cross(b)
    n.normalize();A=[bm.verts.new(p+n*th/2) for p in v];B=[bm.verts.new(p-n*th/2) for p in v];bm.faces.new(A);bm.faces.new(B[::-1])
    for i in range(len(v)):j=(i+1)%len(v);bm.faces.new((A[i],B[i],B[j],A[j]))
    return bm_obj(name,bm,m,par,bevel=bevel,ang=30)
def label(name,t,size,loc,xdir,ydir,m,par):
    c=bpy.data.curves.new(name,'FONT');c.body=t;c.font=bpy.data.fonts.get('Inter Bold') or bpy.data.fonts.load(FONT,check_existing=True);c.size=size;c.align_x='CENTER';c.align_y='CENTER';c.extrude=.0004;o=link(bpy.data.objects.new(name,c),par);c.materials.append(m)
    x=Vector(xdir).normalized();y=Vector(ydir);y=(y-x*y.dot(x)).normalized();z=x.cross(y);M=Matrix((x,y,z)).transposed().to_4x4();M.translation=Vector(loc);o.matrix_local=M;return o
def wheel(name,par,side,rear):
    """local X = outboard"""
    hub=bpy.data.objects.new(name,None);link(hub,par);ro,w=(.345,.335) if rear else (.335,.275);rr=ro-.066;h=w/2;f=h-.012
    rub=mat('tyre',(.012,.012,.013),.62,bev=.002);red=mat('tyrered',(.62,.012,.014),.5);A=alu();blk=mat('hubblack',(.012,.012,.013),.35,.4,bev=.001)
    tr=[(-h+.012,rr-.004),(-h+.002,rr+.02),(-h,ro-.03),(-h+.012,ro-.010),(-h+.035,ro-.001),(-h*.35,ro),(h*.35,ro),(h-.035,ro-.001),(h-.012,ro-.010),(h,ro-.03),(h-.002,rr+.02),(h-.012,rr-.004)]
    revolve(name+'_tyre',tr,rub,hub,160,50)
    for g in (-.25,0,.25): revolve(f'{name}_groove{g}',[(g*w-.004,ro+.0003),(g*w+.004,ro+.0003)],blk,hub,96)
    revolve(name+'_red',[(h-.0005,ro-.036),(h+.0006,ro-.034),(h+.0004,ro-.026),(h-.004,ro-.0215)],red,hub,160)
    # rim barrel with a stepped lip
    revolve(name+'_rim',[(-h+.02,rr-.002),(f-.03,rr-.030),(f-.012,rr-.027),(f-.004,rr-.020),(f+.002,rr-.018),(f+.004,rr-.012),(f+.003,rr-.003),(f-.006,rr)],A,hub,160,25)
    revolve(name+'_barrel',[(-h+.02,rr-.012),(f-.05,rr-.040)],mat('barrel',(.05,.05,.055),.35,1),hub,96)
    bm=bmesh.new();N=5                                           # five sculpted spokes
    for k in range(N):
        a=2*math.pi*k/N+math.pi/2;c,s=math.cos(a),math.sin(a);rings=[]
        for r,hw,xf,d,cr in ((.030,.034,f-.030,.040,.004),(.070,.030,f-.024,.040,.006),(.120,.023,f-.020,.036,.007),(.180,.021,f-.014,.032,.006),(rr-.040,.026,f-.008,.030,.004),(rr-.018,.036,f-.004,.028,.001)):
            pr=[(-hw,xf-d),(-hw,xf-.010),(-hw*.62,xf),(0,xf+cr*.0),(hw*.62,xf),(hw,xf-.010),(hw,xf-d)];rings.append([bm.verts.new((x,r*c-t*s,r*s+t*c)) for t,x in pr])
        for A0,B0 in zip(rings,rings[1:]):
            for j in range(len(A0)):q=(j+1)%len(A0);bm.faces.new((A0[j],B0[j],B0[q],A0[q]))
        bm.faces.new(rings[0]);bm.faces.new(rings[-1][::-1])
    bm_obj(name+'_spokes',bm,A,hub,bevel=.0022,ang=22)
    revolve(name+'_hubring',[(f-.055,.066),(f-.026,.066),(f-.018,.060),(f-.018,.046),(f-.030,.044)],A,hub,96)
    # centre lock
    bm=bmesh.new();n=24;R=[[],[],[],[]]
    for k in range(n*2):
        a=math.pi*k/n;q=.0375 if k%2 else .042
        for i,(x,r) in enumerate(((f-.030,q),(f+.002,q),(f+.006,q*.86),(f+.006,.022))):R[i].append(bm.verts.new((x,r*math.cos(a),r*math.sin(a))))
    for A0,B0 in zip(R,R[1:]):
        for j in range(n*2):q=(j+1)%(n*2);bm.faces.new((A0[j],A0[q],B0[q],B0[j]))
    bm_obj(name+'_lock',bm,blk,hub,bevel=.0008,ang=30);revolve(name+'_cap',[(f-.004,.022),(f-.006,.012),(f-.006,.0001)],mat('capblk',(.02,.02,.022),.25,.6,1),hub,48)
    return hub
def brake(name,par,rear):
    e=bpy.data.objects.new(name,None);link(e,par);revolve(name+'_disc',[(.0,.075),(.0,.196),(.028,.196),(.028,.075)],mat('disc',(.20,.20,.21),.32,1,bev=.001),e,128)
    for k in range(48):pass
    bm=bmesh.new()
    for i in range(13):
        a=math.radians(20+i*70/12)
        for x,r in ((-.03,.135),(-.03,.212),(.058,.212),(.066,.20),(.066,.145),(.058,.135)):bm.verts.new((x,-r*math.cos(a),r*math.sin(a)))
    bm.verts.ensure_lookup_table();n=6
    for i in range(12):
        for j in range(n):q=(j+1)%n;bm.faces.new([bm.verts[z] for z in (i*n+j,i*n+n+j,i*n+n+q,i*n+q)])
    bm.faces.new([bm.verts[j] for j in range(n)]);bm.faces.new([bm.verts[12*n+j] for j in range(n)][::-1]);bm_obj(name+'_caliper',bm,mat('caliper',(.015,.015,.017),.3,.2,1),e,bevel=.003);return e
def lampz(d,x,y):
    V=d['hlcore_V'];return float(V[np.argmin((V[:,0]-x)**2+(V[:,1]-y)**2),2])
def build(root=None):
    MATS.clear();d=np.load(f'{HERE}/car.npz');root=root or link(bpy.data.objects.new('CAR',None));P={}
    edge=mat('edge',(.006,.006,.007),.35);gb=mat('glossblack',(.004,.004,.005),.10,0,1,.01);dk=mat('dark',(.004,.004,.004),.7);C=carbon();CM=carbon('carbon_satin',.25)
    glass=mat('glass',(.004,.006,.009),.02,0,1,0,ior=1.55);frame=mat('frame',(.42,.42,.44),.28,1);drl=mat('drl',em=(.80,.92,1.0),es=6.5,col=(.1,.1,.1));tl=mat('tail',em=(1.0,.022,.004),es=5,col=(.1,0,0));tc=mat('tailcore',(.05,.001,.001),.12,0,1,0);clear=mat('clear',(1,1,1),0,0,0,tr=1,ior=1.12)
    for s,sx in (('R',1),('L',-1)):
        PT=paint(s);use=dict(windscreen=[glass,edge],sideglass=[glass,edge],frame=[frame,edge],fascia=[gb,edge],lowtail=[C,edge],mouth=[CM],intake=[CM],floor=[dk],skirt=[C,edge],spineglass=[glass,edge],spine=[C,edge],drl=[drl,drl],hlcore=[gb],hlglass=[clear],tlglow=[tl,tl],tlcore=[tc],louvre=[C,edge],ventback=[dk],hull=[dk])
        for k in sorted({q[:-2] for q in d.files}):
            V,N,T=d[k+'_V'].copy(),d[k+'_N'].copy(),d[k+'_T']
            if sx<0:V[:,0]*=-1;N[:,0]*=-1;T=T[:,::-1]
            P[k+'_'+s]=npmesh(k+'_'+s,V,N,T,d[k+'_U'],d[k+'_R'],use.get(k,[PT,edge]),root)
        # arch liners
        for y,r in ((1.35,.364),(-1.35,.378)):
            o=revolve(f'liner{y}{s}',[(sx*.60,.05),(sx*.60,r),(sx*.93,r)],dk,root,64);o.location=(0,y,WC);P[f'liner{y}{s}']=o
        # wheels
        for n,y,re in (('F',1.35,False),('R',-1.35,True)):
            w=.275 if not re else .335;c=bpy.data.objects.new(f'corner_{n}{s}',None);link(c,root);c.location=(sx*(.938-w/2),y,.345 if re else .335)
            if sx<0:c.rotation_euler=(0,0,math.pi)
            br=brake(f'brake_{n}{s}',c,re);br.location=(-.03,0,0)
            if sx<0:br.rotation_euler=(0,0,0)
            P[f'wheel_{n}{s}']=wheel(f'wheel_{n}{s}',c,sx,re);P[f'corner_{n}{s}']=c
        # fins
        f=slab(f'fin_{s}',[(sx*.170,-.64,.965),(sx*.205,-.76,1.005),(sx*.338,-1.50,1.050),(sx*.340,-1.548,1.038),(sx*.325,-1.545,1.008),(sx*.205,-1.27,.855),(sx*.165,-1.0,.86)],.009,C,root,.003);P['fin_'+s]=f
        a,b,c=Vector((sx*.205,-.76,1.0)),Vector((sx*.338,-1.50,1.050)),Vector((sx*.205,-1.27,.855));n=(b-a).cross(c-a).normalized();n=n if n.x*sx>0 else -n
        label(f'finname_{s}','Eclipse',.070,(a*.33+b*.67)+Vector((0,.0,-.038))+n*.0052+Vector((0,.05,0)),(a-b)*sx if 1 else 0,(0,0,1),mat('white',(.85,.85,.85),.35),f)
        # mirror
        m=bpy.data.objects.new('mirror_'+s,None);link(m,root);P['mirror_'+s]=m
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=32,radius=1);o=bpy.context.object;o.scale=(.078,.066,.046);o.location=(sx*.915,.445,.853);o.rotation_euler=(0,.12*sx,.12*sx);o.data.materials.append(C);bpy.ops.object.shade_smooth();o.parent=m
        bm=bmesh.new();path=[(.735,.575,.735),(.79,.565,.770),(.85,.530,.812),(.895,.49,.838)];wd=[(.046,.010),(.032,.008),(.024,.007),(.022,.007)];rg=[]
        for (x,y,z),(q,t) in zip(path,wd):rg.append([bm.verts.new((sx*x+t*math.sin(k)*-.5*sx,y+q*math.cos(k),z+t*math.sin(k))) for k in (2*math.pi*j/16 for j in range(16))])
        for A0,B0 in zip(rg,rg[1:]):
            for j in range(16):q=(j+1)%16;bm.faces.new((A0[j],A0[q],B0[q],B0[j]))
        bm_obj('mstalk_'+s,bm,C,m,ang=60)
        # headlamp projectors
        for x,y,z in ():
            bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,radius=.017,location=(sx*x,y,lampz(d,x,y)-.004));o=bpy.context.object;o.data.materials.append(mat('lens',(.02,.025,.03),.03,.2,1,0,em=(.7,.85,1),es=1.2));bpy.ops.object.shade_smooth();o.parent=root;P[f'lens{x}{s}']=o
        # tail fog
        P['fog_'+s]=slab('fog_'+s,[(sx*x,-1.999,z) for x,z in ((.37,.452),(.52,.458),(.52,.432),(.38,.428))],.012,mat('fog',(.20,.004,.004),.1,0,1,0,em=(1,.02,.01),es=.7),root)
    # splitter
    bm=bmesh.new();n=61;top=[];bot=[]
    for i in range(n):
        u=-1+2*i/(n-1);x=.955*u;ye=2.245-.40*abs(u)**2.6-.02;zz=.118+.020*(1-abs(u))**.5*0+.020*max(0,1-abs(u)*1.0)
        top.append([bm.verts.new((x,y,z+.007)) for y,z in ((1.70,.150),(ye-.12,zz+.010),(ye-.012,zz+.004),(ye,zz))]);bot.append([bm.verts.new((x,y,z-.007)) for y,z in ((1.70,.150),(ye-.12,zz+.008),(ye-.012,zz+.004),(ye,zz+.004))])
    for i in range(n-1):
        for j in range(3):bm.faces.new((top[i][j],top[i+1][j],top[i+1][j+1],top[i][j+1]));bm.faces.new((bot[i][j],bot[i][j+1],bot[i+1][j+1],bot[i+1][j]))
        bm.faces.new((top[i][3],top[i+1][3],bot[i+1][3],bot[i][3]));bm.faces.new((top[i][0],bot[i][0],bot[i+1][0],top[i+1][0]))
    for i in (0,n-1):
        for j in range(3):bm.faces.new((top[i][j],top[i][j+1],bot[i][j+1],bot[i][j]))
    P['splitter']=bm_obj('splitter',bm,C,root,ang=40)
    for sx,s in ((1,'R'),(-1,'L')):
        P['sill_'+s]=slab('sill_'+s,[(sx*.80,-.98,.120),(sx*.985,-.96,.112),(sx*.990,.0,.112),(sx*.975,.93,.118),(sx*.94,1.0,.135),(sx*.80,1.0,.135)],.012,C,root,.004)
        for x in (.18,.46): P[f'strake{x}{s}']=slab(f'strake{x}{s}',[(sx*x,-1.70,.105),(sx*x,-1.97,.120),(sx*x,-1.995,.19),(sx*x,-1.985,.29),(sx*x,-1.80,.28)],.010,C,root,.003)
        # nose fins inside the mouth
        P['mouthfin_'+s]=slab('mouthfin_'+s,[(sx*.40,1.93,.14),(sx*.40,2.03,.14),(sx*.40,2.00,.25),(sx*.40,1.93,.25)],.010,C,root,.002)
    P['diffuser']=slab('diffuser',[(-.62,-1.72,.115),(.62,-1.72,.115),(.60,-1.97,.215),(-.60,-1.97,.215)],.014,C,root,.004)
    # exhaust
    def oval(name,w,h,y0,y1,t,m,x0=0,z0=.505):
        bm=bmesh.new();n=64;R=[]
        for y,o in ((y0,0),(y1,0),(y1,-t),(y0,-t)):
            R.append([bm.verts.new((x0+(w+o)*math.copysign(abs(math.cos(a))**.55,math.cos(a)),y,z0+(h+o)*math.copysign(abs(math.sin(a))**.7,math.sin(a)))) for a in (2*math.pi*k/n for k in range(n))])
        for A0,B0 in zip(R,R[1:]):
            for j in range(n):q=(j+1)%n;bm.faces.new((A0[j],A0[q],B0[q],B0[j]))
        return bm_obj(name,bm,m,root,ang=40)
    P['exhaust']=oval('exhaust',.125,.046,-1.90,-2.075,.010,mat('titan',(.33,.31,.30),.24,1));P['exhaust2']=oval('exhaust2',.150,.066,-1.95,-2.050,.014,C);P['exhaustback']=slab('exb',[(-.12,-1.96,.46),(.12,-1.96,.46),(.12,-1.96,.55),(-.12,-1.96,.55)],.004,dk,root,0);P['exhaustbar']=slab('exbar',[(-.004,-2.07,.462),(-.004,-1.95,.462),(-.004,-1.95,.548),(-.004,-2.07,.548)],.008,MATS['titan'],root,.001)
    P['plate']=slab('plate',[(-.165,-2.052,.352),(.165,-2.052,.352),(.165,-2.062,.432),(-.165,-2.062,.432)],.008,gb,root,.004);W=MATS['white'];label('platename','Eclipse',.052,(0,-2.0625,.390),(1,0,0),(0,0,1),W,P['plate']);P['tailname']=label('tailname','Eclipse',.036,(.49,-2.0,.505),(1,0,0),(0,0,1),mat('grey',(.55,.55,.55),.4),root)
    P['wiper']=slab('wiper',[(-.007,.72,.976),(.007,.72,.976),(.010,1.215,.768),(-.010,1.215,.768)],.012,mat('wiper',(.01,.01,.01),.4),root,.003)
    return root,P
