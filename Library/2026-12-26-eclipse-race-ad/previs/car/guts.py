"""What sits under the skin: carbon tub, V8 with twin turbos, gearbox, frames, radiators, suspension."""
import bpy,bmesh,math,random
from mathutils import Vector,Matrix
import ecar
from ecar import mat,carbon,bm_obj,link,revolve,slab,label
YF,YR=1.35,-1.35
def E(n,par,loc=(0,0,0)): o=link(bpy.data.objects.new(n,None),par);o.location=loc;return o
def M_():
    g=lambda *a,**k:mat(*a,**k)
    return dict(cast=g('g_cast',(.34,.345,.36),.42,1,bev=.002),alu=g('g_alu',(.74,.75,.77),.24,1,bev=.0015),steel=g('g_steel',(.55,.56,.58),.20,1),dark=g('g_dark',(.030,.031,.034),.38,.7,bev=.0015),hot=g('g_hot',(.42,.30,.22),.28,1),red=g('g_red',(.50,.006,.010),.30,.1,1,.04,bev=.0015),rub=g('g_rubber',(.012,.012,.013),.6),brass=g('g_brass',(.72,.50,.22),.25,1),core=g('g_core',(.10,.10,.11),.45,.8),blk=g('g_blk',(.008,.008,.009),.5),white=g('white',(.85,.85,.85),.35),C=carbon(),CM=carbon('carbon_satin',.25))
def tube(n,pts,r,m,par,seg=14,res=10):
    c=bpy.data.curves.new(n,'CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=4;c.resolution_u=res;c.use_fill_caps=True;s=c.splines.new('BEZIER' if len(pts)>2 else 'POLY')
    if len(pts)>2:
        s.bezier_points.add(len(pts)-1)
        for p,q in zip(s.bezier_points,pts):p.co=q;p.handle_left_type=p.handle_right_type='AUTO'
    else:
        s.points.add(1)
        for p,q in zip(s.points,pts):p.co=(*q,1)
    o=link(bpy.data.objects.new(n,c),par);c.materials.append(m);return o
def box(n,c,s,m,par,rot=None,bev=.006):
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);bmesh.ops.scale(bm,vec=s,verts=bm.verts)
    if rot:bmesh.ops.rotate(bm,cent=(0,0,0),matrix=rot,verts=bm.verts)
    bmesh.ops.translate(bm,vec=c,verts=bm.verts);return bm_obj(n,bm,m,par,bevel=bev,ang=30)
def lathe(n,prof,m,par,loc,axis='Y',seg=48,ang=30):
    o=revolve(n,prof,m,par,seg,ang);o.rotation_euler={'X':(0,0,0),'Y':(0,0,math.pi/2),'Z':(0,-math.pi/2,0),'-Y':(0,0,-math.pi/2)}[axis];o.location=loc;return o
def loft(n,secs,m,par,ang=45,sub=0,cap=True):
    bm=bmesh.new();R=[[bm.verts.new(p) for p in s] for s in secs];k=len(R[0])
    for a,b in zip(R,R[1:]):
        for j in range(k):q=(j+1)%k;bm.faces.new((a[j],a[q],b[q],b[j]))
    if cap:bm.faces.new(R[0]);bm.faces.new(R[-1][::-1])
    o=bm_obj(n,bm,m,par,ang=ang)
    if sub:s=o.modifiers.new('s','SUBSURF');s.levels=s.render_levels=sub
    return o
def sq(y,w,z0,z1,p=.35,n=32,x0=0):
    return [Vector((x0+w*math.copysign(abs(math.cos(a))**p,math.cos(a)),y,(z0+z1)/2+(z1-z0)/2*math.copysign(abs(math.sin(a))**p,math.sin(a)))) for a in (2*math.pi*k/n for k in range(n))]
def bolts(n,pts,r,m,par,axis='Y'):
    for i,p in enumerate(pts):lathe(f'{n}{i}',[(-.004,r),(.006,r),(.008,r*.8),(.008,.0001)],m,par,p,axis,6,20)
def tub(root,K):
    o=E('tub',root)
    # carbon cell, open at the top
    outer=[(-.78,.62,.13,.62),(-.55,.70,.115,.66),(-.10,.72,.11,.60),(.42,.70,.11,.60),(.74,.60,.12,.63),(1.02,.46,.14,.56),(1.36,.34,.17,.50)]
    loft('tub_cell',[sq(y,w,a,b,.28) for y,w,a,b in outer],K['C'],o,40)
    box('tub_bay',(0,-.10,.62),(1.02,1.12,.10),K['blk'],o,bev=.05)
    for s in (-1,1):
        box(f'tub_sill{s}',(s*.70,.0,.36),(.16,1.62,.30),K['C'],o,bev=.05)
        # shell seats with red harness
        secs=[]
        for t in range(9):
            u=t/8;y=.16-.52*u-.30*max(0,u-.45);z=.60+(.0 if u<.4 else (u-.4)*.62);w=.215-.05*max(0,u-.6);secs.append([Vector((s*.30+x,y+dy,z+dz)) for x,dy,dz in ((-w,.04,.09),(-w*.7,.0,.015),(0,-.012,0),(w*.7,.0,.015),(w,.04,.09),(w*.92,-.03,.06),(0,-.045,-.03),(-w*.92,-.03,.06))])
        loft(f'seat{s}',secs,K['CM'],o,60,1)
        for q in (-.07,.07):tube(f'belt{s}{q}',[(s*.30+q,-.45,.93),(s*.30+q*1.1,-.36,.80),(s*.30+q*.6,-.14,.66)],.012,K['red'],o)
    lathe('wheel_s',[(.0,.155),(.012,.165),(.024,.155),(.012,.145),(.0,.155)],K['blk'],o,(-.30,.36,.80),'Y');box('wheel_c',(-.30,.365,.80),(.29,.02,.05),K['CM'],o,bev=.006)
    # roll structure
    for s in (-1,1):
        tube(f'hoop{s}',[(s*.56,-.62,.60),(s*.50,-.60,.92),(s*.26,-.56,1.03),(0,-.55,1.045)],.022,K['alu'],o)
        tube(f'brace{s}',[(s*.42,-.60,.98),(s*.46,-1.02,.56)],.017,K['alu'],o)
        tube(f'apil{s}',[(s*.60,.66,.66),(s*.55,.50,.80),(s*.46,.18,.99),(s*.44,-.2,1.03),(s*.42,-.56,1.00)],.015,K['C'],o)
    # front frame, crash box, radiators, battery
    for s in (-1,1):
        tube(f'ff{s}a',[(s*.34,1.30,.44),(s*.36,1.86,.38)],.024,K['alu'],o);tube(f'ff{s}b',[(s*.34,1.30,.22),(s*.36,1.86,.24)],.024,K['alu'],o);tube(f'ff{s}c',[(s*.36,1.62,.40),(s*.36,1.62,.23)],.018,K['alu'],o);tube(f'ff{s}d',[(s*.35,1.32,.23),(s*.36,1.60,.40)],.014,K['alu'],o)
        rot=Matrix.Rotation(math.radians(-28),3,'X')@Matrix.Rotation(math.radians(s*14),3,'Z');box(f'rad{s}',(s*.62,1.86,.30),(.34,.05,.24),K['core'],o,rot,.004);box(f'radf{s}',(s*.62,1.862,.30),(.37,.035,.27),K['alu'],o,rot,.006)
        tube(f'hose{s}',[(s*.50,1.80,.36),(s*.46,1.55,.50),(s*.40,1.25,.50)],.022,K['rub'],o)
    box('crash',(0,1.90,.31),(.80,.10,.15),K['alu'],o,bev=.012);box('batt',(0,1.50,.34),(.36,.26,.17),K['dark'],o,bev=.012);box('battlid',(0,1.50,.432),(.37,.27,.02),K['red'],o,bev=.005)
    for s in (-1,1):lathe(f'res{s}',[(0,.0001),(0,.045),(.10,.045),(.115,.038),(.115,.0001)],K['alu'],o,(s*.17,1.20,.56),'Z')
    return o
def turbo(K,par,loc,s):
    t=E('turbo',par,loc)
    # compressor scroll, wheel, turbine housing
    for n,y,m,R in (('c',-.055,K['alu'],.088),('h',.060,K['hot'],.080)):
        bm=bmesh.new();N=56;Q=[]
        for k in range(N+1):
            a=2*math.pi*k/N;r=.024+.024*k/N;c=Vector((math.cos(a),0,math.sin(a)));Q.append([bm.verts.new(c*(R+r*.55*math.cos(b))+Vector((0,y+r*math.sin(b),0))) for b in (2*math.pi*j/16 for j in range(16))])
        for a_,b_ in zip(Q,Q[1:]):
            for j in range(16):q=(j+1)%16;bm.faces.new((a_[j],a_[q],b_[q],b_[j]))
        bm.faces.new(Q[0]);bm.faces.new(Q[-1][::-1]);bm_obj(f'scroll{n}',bm,m,t,ang=50);lathe(f'body{n}',[(-.02,.0001),(-.02,R),(.02,R),(.02,.0001)],m,t,(0,y,0))
    lathe('mid',[(-.05,.042),(.05,.042)],K['cast'],t,(0,0,0));lathe('inlet',[(0,.050),(-.045,.054),(-.050,.060),(-.056,.060),(-.056,.050),(.0,.046)],K['alu'],t,(0,-.075,0))
    lathe('hubc',[(-.030,.0001),(-.028,.010),(0,.018)],K['steel'],t,(0,-.075,0))
    for k in range(9):
        a=2*math.pi*k/9;p=[]
        for i in range(5):u=i/4;b=a+u*.75;r=.013+.034*u;p.append((r*math.cos(b),r*math.sin(b)))
        bm=bmesh.new();A=[bm.verts.new((x,-.098,z)) for x,z in p];B=[bm.verts.new((x*.96,-.078,z*.96)) for x,z in p]
        for i in range(4):bm.faces.new((A[i],A[i+1],B[i+1],B[i]))
        bm_obj(f'bl{k}',bm,K['steel'],t)
    return t
def engine(root,K):
    o=E('engine',root);y0=-1.02
    box('block',(0,y0,.335),(.40,.60,.26),K['cast'],o,bev=.018);box('sump',(0,y0,.185),(.34,.56,.07),K['dark'],o,bev=.014)
    for k in range(7):box(f'rib{k}',(0,y0-.26+k*.0867,.335),(.425,.012,.20),K['cast'],o,bev=.003)
    for s in (-1,1):
        R=Matrix.Rotation(s*math.radians(40),3,'Y');ax=R@Vector((0,0,1));P=lambda d,x=0,y=0:Vector((0,y0+y,.40))+ax*d+R@Vector((x,0,0))
        box(f'bank{s}',P(.09),(.20,.58,.17),K['cast'],o,R,.012);box(f'head{s}',P(.215),(.215,.60,.085),K['alu'],o,R,.010);box(f'cover{s}',P(.282),(.185,.57,.055),K['red'],o,R,.020)
        for k in range(4):
            y=-.21+k*.14;c=lathe(f'coil{s}{k}',[(-.01,.026),(.022,.026),(.028,.020),(.028,.0001)],K['blk'],o,P(.31,0,y),'Z',24);c.rotation_euler=(0,-math.pi/2+s*math.radians(40),0)
        for k in range(9):
            for q in (-.082,.082):b=lathe(f'cb{s}{k}{q}',[(0,.007),(.008,.007),(.008,.0001)],K['steel'],o,P(.309,q,-.25+k*.0625),'Z',6);b.rotation_euler=(0,-math.pi/2+s*math.radians(40),0)
        t=label(f'cname{s}','Eclipse',.052,P(.3105,0,-.0) ,(0,-s,0),ax.cross(Vector((0,-s,0))) ,K['white'],o)
        # headers sweeping back into the turbo
        for k in range(4):
            y=-.21+k*.14;a=P(.20,s*.108,y);tube(f'hdr{s}{k}',[a,a+Vector((s*.085,-.02,-.035)),Vector((s*(.46+.012*k),y0-.20-.02*k,.40-.012*k)),Vector((s*.44,y0-.36,.42))],.0195,K['hot'],o)
        turbo(K,o,(s*.44,y0-.47,.43),s).rotation_euler=(0,0,math.radians(s*8))
        tube(f'charge{s}',[(s*.40,y0-.53,.55),(s*.36,y0-.42,.70),(s*.20,y0-.30,.80),(s*.10,y0-.20,.79)],.034,K['alu'],o);tube(f'exh{s}',[(s*.42,y0-.40,.36),(s*.30,y0-.62,.40),(s*.12,y0-.80,.48),(s*.07,-1.93,.505)],.036,K['hot'],o)
    # carbon plenum with the eight runners
    loft('plenum',[sq(y0+y,w,.70,.70+h,.55,28) for y,w,h in ((-.27,.07,.06),(-.24,.115,.115),(0,.13,.135),(.24,.115,.115),(.27,.07,.06))],K['C'],o,50)
    for s in (-1,1):
        for k in range(4):y=y0-.21+k*.14;tube(f'run{s}{k}',[(s*.075,y,.735),(s*.13,y,.69),(s*.165,y,.62)],.022,K['alu'],o)
    # front drive: pulleys and belt
    yy=y0+.325
    pul=[(0,.30,.075),(-.15,.46,.045),(.15,.46,.045),(0,.55,.036),(.17,.29,.040),(-.17,.29,.040)]
    for i,(x,z,r) in enumerate(pul):lathe(f'pul{i}',[(-.016,.0001),(-.016,r),(-.012,r+.004),(-.010,r-.002),(.010,r-.002),(.012,r+.004),(.016,r),(.016,r*.6),(.008,r*.55),(.008,r*.25),(.018,r*.22),(.018,.0001)],K['alu'],o,(x,yy,z))
    pts=[(.0,.224),(.17,.249),(.212,.29),(.196,.46),(.15,.506),(0,.588),(-.15,.506),(-.196,.46),(-.212,.29),(-.17,.249)];c=tube('belt',[(x,yy,z) for x,z in pts],.007,K['rub'],o);c.data.splines[0].use_cyclic_u=True
    # gearbox and rear frame
    loft('gbox',[sq(y,w,a,b,.5,28) for y,w,a,b in ((-1.33,.19,.18,.50),(-1.42,.21,.17,.52),(-1.60,.17,.20,.47),(-1.76,.11,.24,.42))],K['cast'],o,40)
    for k in range(6):box(f'gr{k}',(0,-1.40-.055*k,.345),(.44-.045*k,.010,.33-.03*k),K['cast'],o,bev=.002)
    for s in (-1,1):lathe(f'drv{s}',[(0,.0001),(0,.05),(.04,.05),(.05,.03),(.26,.022),(.26,.0001)],K['steel'],o,(s*.17,YR,.345),'X' if s>0 else 'X').scale=(s,1,1)
    for s in (-1,1):
        tube(f'rf{s}a',[(s*.46,-.80,.30),(s*.40,-1.86,.33)],.022,K['alu'],o);tube(f'rf{s}b',[(s*.46,-.80,.58),(s*.40,-1.66,.58),(s*.40,-1.86,.34)],.020,K['alu'],o)
        for q,(a,b) in enumerate((((-.85,.58),(-1.15,.31)),((-1.15,.31),(-1.45,.58)),((-1.45,.58),(-1.70,.33)))):tube(f'rf{s}t{q}',[(s*.45,a[0],a[1]),(s*.42,b[0],b[1])],.014,K['alu'],o)
    tube('rfx',[(-.40,-1.86,.33),(.40,-1.86,.33)],.022,K['alu'],o)
    return o
def suspension(root,K):
    out={}
    for n,y,z in (('F',YF,.335),('R',YR,.345)):
        for s,t in ((1,'R'),(-1,'L')):
            o=E(f'susp_{n}{t}',root);hx=s*.70;ix=s*(.38 if n=='F' else .43)
            for dz,m in ((.115,K['C']),(-.115,K['C'])):
                for dy in (-.20,.20):tube(f'arm{n}{t}{dz}{dy}',[(hx,y,z+dz),(ix,y+dy,z+dz*.8)],.0145,m,o)
                lathe(f'ball{n}{t}{dz}',[(-.022,.0001),(-.022,.022),(.022,.022),(.022,.0001)],K['steel'],o,(hx,y,z+dz),'Z')
            loft(f'upr{n}{t}',[[Vector((hx+s*x*q,y+yy*q,z+dz)) for x,yy in ((-.03,-.035),(.03,-.035),(.03,.035),(-.03,.035))] for dz,q in ((-.13,.8),(-.06,1.4),(0,1.9),(.06,1.4),(.13,.8))],K['alu'],o,30)
            a=Vector((hx-s*.05,y-.02,z-.09));b=Vector((ix+s*.0,y-.02,z+.30 if n=='F' else z+.34));d=b-a;L=d.length;u=d.normalized();v=u.cross(Vector((0,1,0))).normalized();w=u.cross(v)
            tube(f'damp{n}{t}',[a,a+d*.55],.024,K['dark'],o);tube(f'rod{n}{t}',[a+d*.5,b],.011,K['steel'],o)
            pts=[a+d*(.22+.66*i/160)+(v*math.cos(i/160*2*math.pi*7)+w*math.sin(i/160*2*math.pi*7))*.043 for i in range(161)];bm=None
            c=bpy.data.curves.new('sp','CURVE');c.dimensions='3D';c.bevel_depth=.0072;c.bevel_resolution=3;sp=c.splines.new('POLY');sp.points.add(160)
            for p,q in zip(sp.points,pts):p.co=(*q,1)
            q=link(bpy.data.objects.new(f'spring{n}{t}',c),o);c.materials.append(K['red'])
            tube(f'track{n}{t}',[(hx,y+(.13 if n=='F' else -.13),z-.02),(ix,y+(.10 if n=='F' else -.10),z-.01)],.010,K['steel'],o);out[f'susp_{n}{t}']=o
    return out
def build(root):
    K=M_();P={'tub':tub(root,K),'engine':engine(root,K)};P.update(suspension(root,K));return P
# ------------------------------------------------------------------ floating apart: group, offset, own-centre turn (degrees); L side mirrored
EX={'tub':(0,(0,0,.28),(0,0,0)),'engine':(0,(0,-.55,.95),(-9,0,6)),'susp_F':(0,(.50,.35,.42),(0,0,10)),'susp_R':(0,(.50,-.55,.42),(0,0,-10)),
'corner_F':(1,(1.25,.45,.16),(0,0,0)),'corner_R':(1,(1.25,-.75,.16),(0,0,0)),
'nose':(2,(0,1.45,.95),(-11,0,0)),'bumper':(2,(0,2.05,.55),(-6,0,0)),'tail':(2,(0,-1.75,1.05),(10,0,0)),'door':(2,(1.15,.15,.95),(0,-22,0)),'blade':(2,(.95,-.25,.20),(0,0,-6)),
'roof':(3,(0,.05,1.62),(3,0,0)),'windscreen':(3,(0,.95,1.42),(-8,0,0)),'sideglass':(3,(.75,.10,1.62),(0,-14,0)),'spine':(3,(0,-.85,1.72),(12,0,0)),'fin':(3,(.22,-1.25,1.85),(12,8,0)),
'splitter':(3,(0,1.55,.03),(0,0,0)),'diffuser':(3,(0,-1.75,.02),(0,0,0)),'fascia':(3,(0,-2.15,.42),(6,0,0)),'sill':(3,(.62,.0,.02),(0,0,0)),
'headlight':(4,(.34,1.95,1.02),(-6,0,6)),'taillight':(4,(.30,-2.0,1.12),(6,0,-6)),'mirror':(4,(.75,.45,.80),(0,0,-20)),'undertray':(4,(0,0,0),(0,0,0))}
MAP=dict(nose='nose',louvre='nose',ventback='nose',bumper='bumper',mouth='bumper',mouthfin='bumper',tail='tail',door='door',blade='blade',intake='blade',roof='roof',frame='roof',windscreen='windscreen',wiper='windscreen',sideglass='sideglass',spine='spine',spineglass='spine',fin='fin',splitter='splitter',diffuser='diffuser',strake='diffuser',fascia='fascia',lowtail='fascia',exhaust='fascia',exhaust2='fascia',exhaustback='fascia',exhaustbar='fascia',plate='fascia',tailname='fascia',fog='fascia',sill='sill',skirt='sill',drl='headlight',hlcore='headlight',hlglass='headlight',lens='headlight',tlglow='taillight',tlcore='taillight',mirror='mirror',floor='undertray',tub='tub',engine='engine')
SIDED={'susp_F','susp_R','corner_F','corner_R','door','blade','sideglass','fin','sill','headlight','taillight','mirror'}
def groups(root,P,G):
    """put every part under a handle at its own centre; returns {handle: (group, offset, turn)}"""
    import re
    bpy.context.view_layer.update();bins={}
    for k,o in {**P,**G}.items():
        if k.startswith('wheel_') or k.startswith('hull') or k.startswith('liner'):continue
        if k[:7] in ('corner_','susp_FR','susp_FL','susp_RR','susp_RL'):h=k[:-1];s=k[-1]
        else:
            m=re.match(r'([a-z]+?2?)(-?[\d.]+)?_?([RL])?$',k);h=MAP.get(m.group(1) if m else k,MAP.get(k));s=(m.group(3) if m else None) or ('R' if k.endswith('R') else 'L' if k.endswith('L') else '')
        if h is None:print('unmapped',k);continue
        bins.setdefault(h+('_'+s if h in SIDED and s else ''),[]).append(o)
    H={}
    for h,os_ in bins.items():
        pts=[]
        for o in os_:
            for q in [o]+list(o.children_recursive):
                if q.type!='EMPTY':pts+=[q.matrix_world@Vector(c) for c in q.bound_box]
        lo=Vector([min(p[i] for p in pts) for i in range(3)]);hi=Vector([max(p[i] for p in pts) for i in range(3)]);c=(lo+hi)/2;e=link(bpy.data.objects.new('H_'+h,None),root);e.location=c;bpy.context.view_layer.update()
        for o in os_:mw=o.matrix_world.copy();o.parent=e;o.matrix_world=mw
        b=h[:-2] if h[:-2] in SIDED else h;g,off,rot=EX[b];s=-1 if h.endswith('_L') else 1;H[h]=(e,c.copy(),g,Vector((off[0]*s,off[1],off[2])),Vector((math.radians(rot[0]),math.radians(rot[1]*s),math.radians(rot[2]*s))))
    return H
def explode(H,f):
    """f: amount apart, a number or {group: number}"""
    for h,(e,c,g,off,rot) in H.items():
        k=f[g] if isinstance(f,dict) else f;e.location=c+off*k;e.rotation_euler=tuple(rot*k)
