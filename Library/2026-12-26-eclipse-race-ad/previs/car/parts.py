"""Cut the skin into real panels along exact iso-lines."""
from shape import *
GAP=.0020
class M:
    def __init__(s,V,T): s.V,s.T=V,T           # V: (n, k) attributes: xyz(3) nrm(3) uv(2) rba dT dF
    def clean(s):
        u,i=np.unique(s.T,return_inverse=True);return M(s.V[u],i.reshape(-1,3))
def cut(m,f):
    """split along f(vertex)=0 -> (f>0, f<0) with exact interpolated edges"""
    f=np.where(np.abs(f)<1e-7,1e-7,f).astype(np.float64);p=f>0;T=m.T;c=p[T].sum(1);A,B=[T[c==3]],[T[c==0]];V=[m.V];n=len(m.V);cache={}
    mix=T[(c==1)|(c==2)]
    if len(mix):
        q=p[mix];lone=np.where(q.sum(1)==1,q.argmax(1),(~q).argmax(1));r=np.arange(len(mix))
        a,b,d=mix[r,lone],mix[r,(lone+1)%3],mix[r,(lone+2)%3]
        E=np.concatenate([np.stack([a,b],1),np.stack([a,d],1)]);E=np.sort(E,1);ue,inv=np.unique(E,axis=0,return_inverse=True);inv=inv.reshape(-1)
        t=(f[ue[:,0]]/(f[ue[:,0]]-f[ue[:,1]]))[:,None];V.append(m.V[ue[:,0]]*(1-t)+m.V[ue[:,1]]*t);ab,ad=n+inv[:len(a)],n+inv[len(a):]
        one=np.stack([a,ab,ad],1);two=np.concatenate([np.stack([ab,b,d],1),np.stack([ab,d,ad],1)])
        lp=p[a];A+= [one[lp],two[np.r_[~lp,~lp]]];B+=[one[~lp],two[np.r_[lp,lp]]]
    V=np.concatenate(V);return M(V,np.concatenate(A)).clean(),M(V,np.concatenate(B)).clean()
def take(m,fn,gap=GAP):
    """inside part and the rest, leaving a real gap"""
    i,r=cut(m,fn(m.V)-gap) if gap else cut(m,fn(m.V))
    if gap: r=cut(r,fn(r.V)+gap)[1]
    return i,r
X=lambda V:V[:,0]; Y=lambda V:V[:,1]; Z=lambda V:V[:,2]
mn=lambda *a:np.minimum.reduce(a); mx=lambda *a:np.maximum.reduce(a)
top=lambda pts,it=2:Field2D(smooth_poly(pts,it=it),a=(-2.4,2.5),b=(-.2,1.4))
HL=top([(1.49,.800),(1.63,.822),(1.79,.790),(1.885,.742),(1.895,.690),(1.825,.676),(1.70,.722)],1)
VT=top([(.935,.70),(1.01,.80),(1.37,.80),(1.485,.71),(1.55,.585),(1.32,.625)],1)
TL=Field2D(smooth_poly([(.56,.655),(.68,.640),(.82,.648),(.93,.690),(.965,.730),(.88,.738),(.72,.720),(.57,.690)]),a=(-.2,1.4),b=(-.2,1.4))
DOOR=side(smooth_poly([(1092,470),(1088,540),(1078,600),(1070,645),(1090,705),(1140,790),(1200,846),(1330,884),(1480,903),(1590,900),(1634,866),(1657,800),(1668,720),(1662,668),(1646,640),(1560,560),(1470,470)],it=3))
INT1=side(smooth_poly([(888,690),(960,684),(1040,700),(1120,722),(1050,740),(960,738),(915,722)],it=2))
INT2=side(smooth_poly([(930,752),(1040,756),(1130,772),(1178,812),(1160,846),(1070,842),(990,806)],it=2))
REC=side(smooth_poly(RECESS))
yr=lambda x:.66-.95*np.abs(x)**2.2                     # rear edge of the windscreen, seen from above
rail=lambda y:np.interp(y,[-.5,-.31,-.17,.08,.29,.6],[.925,.957,.978,.990,.998,.99])
pil=lambda V:Y(V)-(.29+(1.0-Z(V))*.93)
def windscreen(V): return mn(V[:,8]-.010,pil(V)-.012,Y(V)-yr(X(V)))
def sideglass(V):
    rear=.10-np.hypot(np.minimum(Y(V)+.20,0),np.minimum(Z(V)-.875,0)*1.0) if 0 else 1
    curve=np.interp(Z(V),[.76,.80,.86,.92,.98],[-.13,-.20,-.265,-.30,-.315])
    return mn(V[:,8]-.010,rail(Y(V))-Z(V),-pil(V)-.012,Y(V)-curve)
def band(V):   # window surround
    curve=np.interp(Z(V),[.76,.80,.86,.92,.98],[-.13,-.20,-.265,-.30,-.315])
    f=mx(mn(-pil(V)-.012,rail(Y(V))-Z(V)+.016,Y(V)-curve+.016),mn(pil(V)+.012,Y(V)-yr(X(V))+.016));return mn(V[:,8]-.001,f)
def make():
    d=np.load('skin.npz');P=d['P'];a,b=P.shape[:2];u,w=np.meshgrid(np.arange(a)/(a-1),np.arange(b)/(b-1),indexing='ij')
    V=np.concatenate([P.reshape(-1,3),d['N'].reshape(-1,3),u.reshape(-1,1),w.reshape(-1,1),d['RBA'].reshape(-1,1),d['dT'].reshape(-1,1),d['dF'].reshape(-1,1)],1)
    i=(np.arange(a-1)[:,None]*b+np.arange(b-1)[None]);T=np.concatenate([np.stack([i,i+b+1,i+b],-1).reshape(-1,3),np.stack([i,i+1,i+b+1],-1).reshape(-1,3)])
    a_,b_,c_=(V[T[:,k],:3] for k in range(3));T=T if (np.cross(b_-a_,c_-a_)*V[T[:,0],3:6]).sum()>0 else T[:,::-1];m=M(V,T);out={}
    for yc,ra in((1.35,RAF),(-1.35,RAR)):
        m=cut(m,mn(ra-np.hypot(Y(m.V)-yc,Z(m.V)-WC),X(m.V)-.58,.86-Z(m.V)))[1]
    out['headlight'],m=take(m,lambda V:mn(HL(Y(V),X(V)),Z(V)-.33))
    out['vent'],m=take(m,lambda V:mn(VT(Y(V),X(V)),Z(V)-.5),.0012)
    out['taillight'],m=take(m,lambda V:mn(TL(X(V),Z(V)),-1.60-Y(V),-V[:,9]-.004))
    out['windscreen'],m=take(m,windscreen,.0008);out['sideglass'],m=take(m,sideglass,.0008)
    out['frame'],m=take(m,band,.0010)
    out['fascia'],m=take(m,lambda V:V[:,9]-.004,.0008);out['mouth'],m=take(m,lambda V:mn(V[:,10]-.006,Y(V)-1.6),.0008)
    out['intake'],m=take(m,lambda V:mx(INT1(Y(V),Z(V)),INT2(Y(V),Z(V))),.0008)
    out['floor'],m=take(m,lambda V:mn(-V[:,5]-.75,.2-Z(V)),.0)
    out['skirt'],m=take(m,lambda V:mn(.158-Z(V),1.12-np.abs(Y(V))))
    out['door'],m=take(m,lambda V:mn(DOOR(Y(V),Z(V)),X(V)-.3))
    zl=lambda V:np.interp(Y(V),sy([600,700,862,1000,1660,1700,1760]),[.70,.702,.690,.70,.70,.45,.42])
    out['blade'],m=take(m,lambda V:mn(zl(V)-Z(V),1.20-Y(V),Y(V)+1.35,X(V)-.42))
    SPW=lambda V:np.interp(Y(V),[-1.70,-.56],[.105,.172])
    sp=lambda V:mn(SPW(V)-np.abs(X(V)),-.565-Y(V),Y(V)+1.69,Z(V)-.6)
    q,m=take(m,sp)
    out['spineglass'],out['spine']=take(q,lambda V:mn(SPW(V)-.042-np.abs(X(V)),-.62-Y(V),Y(V)+1.45,np.abs(Y(V)+1.13)-.008),.0008)
    out['tail'],m=take(m,lambda V:-.425-Y(V)+.05*(Z(V)-.8))
    out['bumper'],m=take(m,lambda V:mn(Y(V)-1.35,Y(V)+.45*X(V)**2-(2.085-3.0*np.maximum(X(V)-.62,0))))
    out['nose'],m=take(m,lambda V:mx(Y(V)-1.0,mn(Y(V)-.55,-V[:,8]-.004)))
    out['roof']=m
    return out

def push(m,d): m.V=m.V.copy();m.V[:,:3]-=m.V[:,3:6]*d;return m
def shell(m,t):
    """outer skin, inner skin and the wall between; returns verts, normals, tris, uv, is_outer"""
    m=m.clean();P,N,uv=m.V[:,:3],m.V[:,3:6],m.V[:,6:8];n=len(P);T=m.T
    e=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]);k=np.sort(e,1);u,i,c=np.unique(k,axis=0,return_inverse=True,return_counts=True);b=e[c[i.reshape(-1)]==1]
    b=b[~((np.abs(P[b[:,0],0])<1e-5)&(np.abs(P[b[:,1],0])<1e-5))]
    Q=P-N*t;a0,a1=P[b[:,0]],P[b[:,1]];w=np.cross(a1-a0,N[b[:,0]]);w/=np.linalg.norm(w,axis=1)[:,None]+1e-12
    # smooth the wall normals along the edge
    acc=np.zeros((n,3));np.add.at(acc,b[:,0],w);np.add.at(acc,b[:,1],w);acc/=np.linalg.norm(acc,axis=1)[:,None]+1e-12
    ids=np.unique(b);mp=np.full(n,-1);mp[ids]=np.arange(len(ids));r0=2*n;r1=r0+len(ids);r2=r1+len(ids);nb=acc[ids]*.7+N[ids]*.7
    V=np.concatenate([P,Q,P[ids],Q[ids]]);NN=np.concatenate([N,-N,nb/np.linalg.norm(nb,axis=1)[:,None],acc[ids]])
    A,B=mp[b[:,0]],mp[b[:,1]];rim=np.concatenate([np.stack([r0+B,r0+A,r1+A],1),np.stack([r0+B,r1+A,r1+B],1)]);g=np.cross(V[rim[:,1]]-V[rim[:,0]],V[rim[:,2]]-V[rim[:,0]]);bad=(g*NN[rim[:,2]]).sum(1)<0;rim[bad]=rim[bad][:,::-1]
    return V,NN,np.concatenate([T,T[:,::-1]+n,rim]),np.concatenate([uv,uv,uv[ids],uv[ids]]),np.r_[np.zeros(len(T),int),np.ones(len(T)+len(rim),int)]
def join(a,b): return M(np.concatenate([a.V,b.V]),np.concatenate([a.T,b.T+len(a.V)]))
def ringcut(m,fn,lo,hi):
    a,b=cut(m,fn(m.V)-lo);c,d=cut(a,hi-fn(a.V));return c,join(b,d)
def final():
    o=make()
    hl=o.pop('headlight');f=HL(Y(hl.V),X(hl.V));ring,core=ringcut(hl,lambda V:HL(Y(V),X(V)),.005,.0110);o['drl']=push(ring,.006);o['hlcore']=push(core,.016);o['hlglass']=M(hl.V.copy(),hl.T)
    tl=o.pop('taillight');f=TL(X(tl.V),Z(tl.V));ring,core=ringcut(tl,lambda V:TL(X(V),Z(V)),.005,.0125);r2,core=ringcut(core,lambda V:Z(V)-.694-.10*(X(V)-.75),-.004,.004);ring=join(ring,r2);o['tlglow']=push(ring,.004);o['tlcore']=push(core,.012)
    vt=o.pop('vent');sl,gp=cut(vt,np.sin((Y(vt.V)-.35*X(vt.V))*2*np.pi/.062)+.35);tilt=np.sin((Y(sl.V)-.35*X(sl.V))*2*np.pi/.062);sl=push(sl,.010-.006*tilt[:,None]);o['louvre']=sl;o['ventback']=push(gp,.045)
    fa,lo=cut(o['fascia'],Z(o['fascia'].V)-.335-.05*np.abs(X(o['fascia'].V))**2);o['fascia'],o['lowtail']=fa,push(lo,.018)
    push(o['intake'],.055);push(o['mouth'],.03);push(o['spine'],-.012);push(o['spineglass'],-.006);push(o['windscreen'],.0025);push(o['sideglass'],.0025)
    T_=dict(drl=.01,hlcore=0,hlglass=0,tlglow=.008,tlcore=0,ventback=0,louvre=.012,intake=0,mouth=0,fascia=.004,floor=0,windscreen=.004,sideglass=.004,frame=.008,spine=.016,spineglass=.004)
    S_={}
    for k,m in o.items():
        if not len(m.T):continue
        V,N,T,uv,r=shell(m,T_.get(k,.007)) if T_.get(k,.007) else (m.V[:,:3],m.V[:,3:6],m.T,m.V[:,6:8],np.zeros(len(m.T),int))
        S_.update({k+'_V':V.astype('f4'),k+'_N':N.astype('f4'),k+'_T':T.astype('i4'),k+'_U':uv.astype('f4'),k+'_R':r.astype('i4')})
    # sealing hull, a coarse copy 3 cm under the skin
    d=np.load('skin.npz');P=d['P'][::5,::5]-d['N'][::5,::5]*.034;N=d['N'][::5,::5];a,b=P.shape[:2];i=np.arange(a-1)[:,None]*b+np.arange(b-1)[None];T=np.concatenate([np.stack([i,i+b+1,i+b],-1).reshape(-1,3),np.stack([i,i+1,i+b+1],-1).reshape(-1,3)])
    a_,b_,c_=(P.reshape(-1,3)[T[:,k]] for k in range(3));T=T if (np.cross(b_-a_,c_-a_)*N.reshape(-1,3)[T[:,0]]).sum()>0 else T[:,::-1]
    h=M(np.concatenate([P.reshape(-1,3),N.reshape(-1,3),np.zeros((a*b,5))],1),T)
    for yc,ra in((1.35,RAF+.012),(-1.35,RAR+.012)): h=cut(h,mn(ra-np.hypot(Y(h.V)-yc,Z(h.V)-WC),X(h.V)-.56,.86-Z(h.V)))[1]
    S_.update(hull_V=h.V[:,:3].astype('f4'),hull_N=h.V[:,3:6].astype('f4'),hull_T=h.T.astype('i4'),hull_U=h.V[:,6:8].astype('f4'),hull_R=np.zeros(len(h.T),'i4'))
    np.savez('car.npz',**S_)
if __name__=='__main__':
    final()
