"""Final outer skin: blended body + sculpting + closed ends. Right half, rows = v, cols = theta."""
from geo import *
import cv2
S=lambda t:(lambda q:q*q*(3-2*q))(np.clip(t,0,1))
sy=lambda px:(np.asarray(px,float)-1262.5)/485.6; sz=lambda py:(993-np.asarray(py,float))/485.6     # side picture px -> metres
def smooth_poly(pts,n=40,it=3):
    p=np.asarray(pts,float)
    for _ in range(it):  # chaikin
        q=np.roll(p,-1,0);p=np.stack([p*.75+q*.25,p*.25+q*.75],1).reshape(-1,2)
    return p
class Field2D:
    """signed distance (metres, + inside) to a polygon drawn in a plane (a,b)"""
    def __init__(s,poly,a=(-2.4,2.5),b=(-.2,1.4),res=.002,blur=0):
        s.a,s.b,s.res=a,b,res;w,h=int((a[1]-a[0])/res),int((b[1]-b[0])/res);m=np.zeros((h*2,w*2),np.uint8)
        P=(np.asarray(poly)-[a[0],b[0]])/res*2;cv2.fillPoly(m,[np.round(P*16).astype(np.int32)],255,shift=4)
        d=(EDT(m>127)-EDT(m<=127))*res/2;d=cv2.resize(d.astype('f4'),(w,h),interpolation=cv2.INTER_AREA)
        s.d=cv2.GaussianBlur(d,(0,0),blur/res) if blur else d
    def __call__(s,A,B):
        u=((np.asarray(A)-s.a[0])/s.res-.5).astype('f4');w=((np.asarray(B)-s.b[0])/s.res-.5).astype('f4');sh=u.shape
        u=u.reshape(-1);w=w.reshape(-1);o=np.empty(len(u),'f4')
        for i in range(0,len(u),30000):
            o[i:i+30000]=cv2.remap(s.d,u[i:i+30000][None],w[i:i+30000][None],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)[0]
        return o.reshape(sh)
side=lambda pts,**k:Field2D(np.stack([sy([p[0] for p in pts]),sz([p[1] for p in pts])],1),**k)
WC=.338; RAF,RAR=.362,.374
RECESS=[(872,596),(885,690),(935,755),(985,815),(1060,856),(1200,886),(1350,905),(1500,915),(1585,914),(1635,890),(1668,840),(1690,785),(1712,740),(1716,700),(1702,660),(1690,596)]
def build():
    RA,RB=bodyA(),bodyB()
    fade=np.interp(v,[-2.1,-1.95,1.25,1.5],[.05,0,0,.4])[:,None];RB=RB-fade
    k=np.interp(v,[-2.0,-1.65,-.9,-.3,.4,1.3],[.015,.10,.11,.05,.03,.025])[:,None];R=smax(RA,RB,k)
    x,y,z=xyz(R)
    # sunk door / intake channel
    D=side(smooth_poly(RECESS),blur=.004)(y,z)
    dep=np.interp(y,sy([860,960,1060,1200,1400,1600,1700]),[.085,.105,.085,.055,.040,.052,.062])
    top=S((.790-z)/.115);x=x-dep*S(D/.036)*top*(z>.1)
    # shoulder crease: gentle hollow under the belt line
    # wheel arch flares
    for yc,ra in((1.35,RAF),(-1.35,RAR)):
        d=np.hypot(y-yc,z-WC)-ra;x=x+(.012+.034*S((z-.50)/.20))*np.exp(-(np.maximum(d,0)/.055)**2)*S((.80-z)/.10)*(x>.5)*S((z-.12)/.1)
    # rear leans in towards the bottom
    lean=S((-1.55-v)/.5)[:,None];y=y+lean*.17*(.68-z)
    # ---- closed ends: extra rows shrinking to the ring's centre
    def cap(i,sgn,n,rnd,dome):
        X,Y,Z=x[i],y[i],z[i];zc=Zc[i];Y0=y[i]+sgn*bend(abs(v[i]))*X**2 if sgn>0 else y[i]+sgn*bend(abs(v[i]))*X**2
        rows=[]
        a=np.linspace(0,np.pi/2,26)[1:];ext=np.maximum(np.hypot(X,Z-zc),.02)
        for q in a:
            t=1-rnd*(1-np.cos(q))/ext;rows.append((t,sgn*rnd*np.sin(q)*np.ones_like(X)))
        t1=1-rnd/ext
        for q in np.linspace(0,1,n)[1:]:
            t=t1*(1-q);rows.append((t,sgn*(rnd+dome*(1-(1-q)**2))*np.ones_like(X)))
        ox,oy,oz=[],[],[]
        for t,dy in rows:
            xx=X*t;zz=zc+(Z-zc)*t;ox.append(xx);oz.append(zz);oy.append(Y0+dy-sgn*bend(abs(v[i]))*xx**2+(.0))
        return np.array(ox),np.array(oy),np.array(oz)
    fx,fy,fz=cap(-1,1,150,.040,.0);rx,ry,rz=cap(0,-1,170,.012,.0)
    # rear lean on the cap follows z
    l0=lean[0,0];ry=ry-l0*.17*(.68-z[0])[None]+l0*.17*(.68-rz)
    X=np.concatenate([rx[::-1],x,fx]);Y=np.concatenate([ry[::-1],y,fy]);Z=np.concatenate([rz[::-1],z,fz])
    nr,nf=len(rx),len(fx);RBA=np.concatenate([np.full((nr,NT),-1.),RB-RA,np.full((nf,NT),-1.)])
    zone=np.concatenate([np.full(nr,-1),np.zeros(NV),np.full(nf,1)])[:,None]*np.ones((1,NT))
    # recessed tail panel (back view, x/z) and front intake
    TAIL=Field2D(smooth_poly([(-.80,.585),(-.45,.612),(0,.622),(.45,.612),(.80,.585),(.765,.40),(.70,.17),(0,.12),(-.70,.17),(-.765,.40)],it=2),a=(-1.2,1.2),blur=.004)
    back=S((-1.75-Y)/.1);dT=TAIL(X,Z);Y=Y+back*.085*S(dT/.022)
    FRONT=Field2D(smooth_poly([(-.80,.10),(-.735,.235),(-.60,.262),(0,.262),(.60,.262),(.735,.235),(.80,.10)],it=2),a=(-1.2,1.2),blur=.003)
    dF=np.where(Y>1.6,FRONT(X,Z),-1);Y=Y-.13*S(dF/.02)*(Y>1.6)
    X[:,0]=0;X[:,-1]=0
    P=np.stack([X,Y,Z],-1)
    du=np.gradient(P,axis=0);dv=np.gradient(P,axis=1);N=np.cross(dv,du);N/=np.linalg.norm(N,axis=-1,keepdims=True)+1e-12
    # orientation: outwards
    if N[nr+NV//2,NT//2,0]<0:N=-N
    N[:,[0,-1],0]=0;N/=np.linalg.norm(N,axis=-1,keepdims=True)+1e-12
    return dict(P=P,N=N,RBA=RBA,zone=zone,dT=np.where(back>0,dT,-1),dF=dF,nr=nr,nf=nf)
if __name__=='__main__':
    g=build();np.savez('skin.npz',**g);P=g['P'];a,b=P.shape[:2];n=a*b;print(P.shape,np.isnan(P).sum(),P.reshape(-1,3).min(0),P.reshape(-1,3).max(0))
    V=np.concatenate([P.reshape(-1,3),P.reshape(-1,3)*[-1,1,1]]);i=np.arange(a-1)[:,None]*b+np.arange(b-1)[None];q=np.stack([i,i+b,i+b+1,i+1],-1).reshape(-1,4)
    np.savez('m1.npz',V=V.astype('f4'),F=np.concatenate([q[:,::-1],q+n]).astype('i4'))
