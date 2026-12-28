"""The camera only. Escapement's idea (out of the picture, the run, the dive), as one steady glide: a near straight way, even speed, hardly any tilt.
A 1-56: the picture fills the frame, then a smooth pull back to the desk. B 1-172: along the keys, over the mat, under the headphones, up over the phone and in, without a cut"""
import math,numpy as np
from mathutils import Vector as V,Matrix as M
import mesa
ss=lambda x:(lambda x:x*x*x*(x*(x*6-15)+10))(max(0.,min(1.,x)))
def look(pos,tgt,up=V((0,0,1)),roll=0.):
    f=(V(tgt)-V(pos)).normalized();r=f.cross(V(up)).normalized();u=r.cross(f).normalized();return M((r,u,-f)).transposed()@M.Rotation(roll,3,'Z')
def gauss(X,sg):
    """smooth along the frames; the first and last value stay exactly where they are"""
    X=np.asarray(X,float);n=len(X);k=int(sg*4);w=np.exp(-.5*(np.arange(-k,k+1)/sg)**2);w/=w.sum();P=np.concatenate([2*X[:1]-X[1:k+1][::-1],X,2*X[-1:]-X[-k-1:-1][::-1]]);return np.stack([(P[i:i+2*k+1]*w.reshape(-1,*[1]*(X.ndim-1))).sum(0) for i in range(n)])
K=lambda x,y,z:mesa.lap((x,y,z));KZ=.0168
RUN,NB=118,190
W=[K(-.150,.046,KZ+.026),K(-.080,.047,KZ+.018),K(.0,.049,KZ+.015),K(.090,.051,KZ+.0145),K(.160,.052,KZ+.013),(-.050,.1165,.0215),(.060,.1080,.0165),(.180,.1020,.0165),(.290,.0985,.0200),(.362,.0905,.0240),(.425,.0660,.0330)]
def make():
    c,n,up=mesa.phone_frame();c,up=np.array(c),np.array(up);D=np.array([mesa.spline(W,t) for t in np.linspace(0,len(W)-1,900)]);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(D,axis=0),axis=1))]
    # even speed: eases in from the cut, eases a little as it starts to climb
    t=np.arange(RUN)/(RUN-1);v=.45+.55*np.clip(t/.16,0,1)**1;v*=1-.25*np.clip((t-.86)/.14,0,1);S=np.r_[0,np.cumsum((v[1:]+v[:-1])/2)];S=S/S[-1]*L[-1];P=[np.array([np.interp(s,L,D[:,i]) for i in range(3)]) for s in S]
    end=c+np.array([0,0,1])*(mesa.FILM[0]*26/36*.992);top=c-up*.030+np.array([0,0,.250]);p0=P[-1];v0=P[-1]-P[-3];N1=46;N2=NB-RUN-N1
    for i in range(1,N1+1):u=i/N1;e=ss(u);m=p0+v0*8+np.array([0,0,.075]);P.append((1-e)**2*p0+2*(1-e)*e*m+e*e*top)
    for i in range(1,N2+1):P.append(top+(end-top)*ss(i/N2*.5+.5)*1 if 0 else top+(end-top)*(lambda u:u*u*(3-2*u))(i/N2))
    P=gauss(P,4.5)
    # where it looks: well ahead along the way, then it tips down onto the phone
    F=[]
    for f in range(NB):
        a=P[min(NB-1,f+9)]-P[f] if f<RUN else P[RUN]-P[RUN-8];a=a/np.linalg.norm(a);a=a+np.array([0,0,-.13-.02]);d=c-P[f];d/=np.linalg.norm(d);u=ss((f-(RUN-20))/54);w=a/np.linalg.norm(a)*(1-u)+d*u;F.append(w/np.linalg.norm(w))
    F=gauss(F,6.);F/=np.linalg.norm(F,axis=1,keepdims=True);F[-1]=np.array([0,0,-1.])
    U=[np.array([0,0,1.])*(1-ss((f-(RUN-12))/50))+up*ss((f-(RUN-12))/50) for f in range(NB)];U=gauss(U,5.)
    hd=np.unwrap(np.arctan2(F[:,1],F[:,0]));tr=np.gradient(gauss(hd,8.));R=np.clip(-tr*2.2,-.05,.05);R=gauss(R,7.)*np.array([1-ss((f-(RUN-25))/25) for f in range(NB)])
    G=gauss([15/36+(26/36-15/36)*ss((f-RUN+8)/50) for f in range(NB)],4.);dist=np.linalg.norm(c-P,axis=1);fd=[]
    near=[(0,.070),(40,.085),(58,.085),(80,.085),(100,.10),(118,.10)]
    for f in range(NB):x=np.interp(f,*zip(*near));u=ss((f-(RUN-16))/22);fd.append(x*(1-u)+dist[f]*u)
    return P,F,U,R,G,gauss(fd,5.)
_c={}
def tab():
    if not _c:_c['t']=make()
    return _c['t']
def path():return[tuple(p) for p in tab()[0][:RUN]]
def shotB(f):
    P,F,U,R,G,D=tab();i=max(0,min(NB-1,int(f)-1));p=V(P[i]);S=8.+28.*ss((i-(RUN-10))/50);return p,look(p,p+V(F[i]),V(U[i]),R[i]),G[i]*S,S,D[i],4.5
NA=56
def makeA():
    """out of the screen just far enough to see it is a laptop, then one curve down onto the keys, turning along them; it ends exactly in picture 1 of the run"""
    c,n,up=mesa.screen_frame();P,F,U,R,G,D=tab();c,n,up=[np.array(q) for q in(c,n,up)];P0=c+n*(mesa.SCR[0]*22/36);p1=P[0];v1=P[1]-P[0]
    W_=[tuple(P0),tuple(P0),K(-.012,-.128,.172),K(-.075,-.152,.150),K(-.152,-.128,.112),K(-.200,-.060,.074),K(-.196,.010,.052),tuple(p1)]
    Dn=np.array([mesa.spline(W_,t) for t in np.linspace(0,len(W_)-1,900)]);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Dn,axis=0),axis=1))];end=np.linalg.norm(v1);k=np.arange(NA);sp=np.clip((k-4)/16,0,1)**1.4;sp=sp*(1-np.clip((k-44)/12,0,1));S=np.cumsum(sp);S=S/S[-1]*(L[-1]-end*0);X=np.array([[np.interp(q,L,Dn[:,a]) for a in range(3)] for q in S])
    q=np.arange(NA)[:,None];w=np.clip((q-(NA-14))/14,0,1);X=X*(1-w*w*(3-2*w))+(p1-v1*(NA-q))*(w*w*(3-2*w));X=np.concatenate([np.repeat(P0[None],24,0),X,P[:40]]);X=gauss(X,4.);X=X[24:24+NA]
    d0=-n;f0=F[0];T=[]
    for i in range(NA):
        u=ss((i-7)/(NA-7));tg=c+np.array([0,0,-.030])*ss(i/24);a=tg-X[i];a/=np.linalg.norm(a);kz=np.array(K(.030,.050,KZ));b=kz-X[i];b/=np.linalg.norm(b);m=a*(1-ss((i-8)/26))+b*ss((i-8)/26);m=m*(1-ss((i-28)/27))+f0*ss((i-28)/27);T.append(m/np.linalg.norm(m))
    T=np.concatenate([np.repeat(d0[None],24,0),np.array(T),F[:40]]);T=gauss(T,4.);T=T[24:24+NA];T/=np.linalg.norm(T,axis=1,keepdims=True);w=np.clip((np.arange(NA)-(NA-10))/10,0,1)[:,None]
    # an even turn: the same line of sight, but swept at one calm speed with long soft ends, meeting the run's own pace
    st=np.degrees(np.arccos(np.clip((T[1:]*T[:-1]).sum(1),-1,1)));cu=np.r_[0,np.cumsum(st)];i=np.arange(NA);sp=np.array([ss((q-2)/15)*(1-ss((q-(NA-17))/17)) for q in i]);e=.28*np.array([ss((q-(NA-17))/17) for q in i]);sp=sp*(cu[-1]-e.sum())/sp.sum()+e;tg_=np.clip(np.cumsum(sp),0,cu[-1]);tg_-=tg_[0];tg_*=cu[-1]/tg_[-1];T=np.stack([np.interp(tg_,cu,T[:,a]) for a in range(3)],1);T/=np.linalg.norm(T,axis=1,keepdims=True)
    Uu=np.array([up*(1-ss((i-5)/34))+np.array([0,0,1.])*ss((i-5)/34) for i in range(NA)]);le=[22+(G[0]*36-22)*ss((i-8)/44) for i in range(NA)];di=[3.9+(G[0]*8/4.5-3.9)*ss((i-6)/40) for i in range(NA)];fo=[np.linalg.norm(c-X[i])*(1-ss((i-14)/34))+D[0]*ss((i-14)/34) for i in range(NA)];ro=[R[0]*ss((i-30)/26) for i in range(NA)]
    return X,T,Uu,le,di,fo,ro
def shotA(f):
    if 'a' not in _c:_c['a']=makeA()
    X,T,U,le,di,fo,ro=_c['a'];i=max(0,min(NA-1,int(f)-1));p=V(X[i]);return p,look(p,p+V(T[i]),V(U[i]),ro[i]),le[i],36.,fo[i],le[i]/di[i]
SH=dict(A=(shotA,56),B=(shotB,NB))
