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
def shotA(f):
    c,n,up=mesa.screen_frame();L=22.;P0=c+n*(mesa.SCR[0]*L/36);E=V((.02,-.80,.545));T=V((.045,.045,.035));u=max(0,(f-6)/40.);s=ss(u) if u<1 else 1.
    mid=c+n*.50+V((0,0,.12));p=(1-s)**2*P0+2*(1-s)*s*mid+s*s*E;t=c.lerp(T,ss(u*1.05));u_=up.lerp(V((0,0,1)),ss(u*1.05)).normalized();return p,look(p,t,u_,0),L,36.,(c-p).length*(1-s)+(V((-.03,.08,.03))-p).length*s,5.6
SH=dict(A=(shotA,56),B=(shotB,NB))
