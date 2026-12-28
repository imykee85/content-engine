"""29: the smoke thins and drifts off (never holes with hard edges), the approved stadium with the three cars moving; a slow push in.
comp29.py <cars dir> <out> <first film frame>; also gives the last pictures of 28 the same living smoke"""
import cv2,numpy as np,sys,os,math
from concurrent.futures import ProcessPoolExecutor
E='/home/user/content-engine/Library/2026-12-26-eclipse-race-ad/stadium/07-morning-from-above.png';N=50;BG=cv2.imread(E).astype('f4');H,W=BG.shape[:2];SM=lambda x:(lambda x:x*x*(3-2*x))(max(0.,min(1.,x)))
Z=1024
def fbm(seed,base):
    r=np.random.default_rng(seed);o=np.zeros((Z,Z),'f4');a=1.
    for k in range(6):
        n=base*2**k
        if n>Z//2:break
        g=r.normal(0,1,(n,n)).astype('f4');g=np.pad(g,3,mode='wrap');b=cv2.resize(g,None,fx=Z/n,fy=Z/n,interpolation=cv2.INTER_CUBIC);p=int(3*Z/n);o+=b[p:p+Z,p:p+Z]*a;a*=.52
    o-=o.min();return o/o.max()
L=[fbm(3,3),fbm(8,4),fbm(21,5)];WX,WY=fbm(5,3),fbm(6,3)
y,x=np.mgrid[0:720,0:1280].astype('f4');u,v=(x-640)/1280,(y-380)/1280
def field(t):
    """thickness and lit colour of the smoke at time t (pictures); it swells toward the lens and slides off to the right and up"""
    D=0
    for i,(l,z0,rate,dx,dy,w) in enumerate(zip(L,(.62,.85,1.15),(.0125,.0085,.0055),(-.0042,-.0026,-.0015),(.0018,.0012,.0008),(.42,.34,.24))):
        z=z0*math.exp(-rate*(t+20));m=lambda a:(a%1.)*Z
        X=m(u*z+.5+dx*t+i*.31);Y=m(v*z+.5+dy*t+i*.17);wx=cv2.remap(WX,X.astype('f4'),Y.astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP);wy=cv2.remap(WY,X.astype('f4'),Y.astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
        X=m(u*z+.5+dx*t+i*.31+(wx-.5)*.20+t*.0006);Y=m(v*z+.5+dy*t+i*.17+(wy-.5)*.20);D=D+cv2.remap(l,X.astype('f4'),Y.astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)*w
    b=cv2.GaussianBlur(D,(0,0),7);sh=lambda dx,dy:cv2.warpAffine(b,np.array([[1,0,dx],[0,1,dy]],'f4'),(1280,720),borderMode=cv2.BORDER_REPLICATE);li=np.clip((sh(14,0)-b)*-2.2+(sh(0,14)-b)*1.9,-.12,.12);tone=np.clip(.94+li+(b-.5)*.20,.68,1.03)[...,None];col=np.array([228,238,247],'f4')*tone+np.array([8,2,-5],'f4')*(1-tone)*3;return D,np.clip(col,0,252)
def grain(i,n):return i+cv2.GaussianBlur(np.random.default_rng(n).normal(0,1,(720,1280)).astype('f4'),(0,0),.6)[...,None]*2.8
def one(a):
    f,src,o=a;im=BG.copy();c=cv2.imread(f'{src}/{f:04d}.png',-1).astype('f4');c=cv2.resize(c,(W,round(W*c.shape[0]/c.shape[1])),interpolation=cv2.INTER_CUBIC)[:H];hh=c.shape[0];al=c[...,3:]/255;im[:hh]=im[:hh]*(1-al)+c[...,:3]*al
    k=(f-1)/(N-1);z=1.0+.16*SM(k);ww,h_=W/z,W/z*9/16;x0=min(max(.40*W-ww*.42,0),W-ww)*SM(k)+(W-ww)/2*(1-SM(k));y0=min(max(.60*H-h_*.55,0),H-h_);i=cv2.warpAffine(im,np.array([[1280/ww,0,-x0*1280/ww],[0,720/h_,-y0*720/h_]],'f4'),(1280,720),flags=cv2.INTER_LINEAR)
    D,col=field(f);A=10.5*math.exp(-((f-1)/10.6)**1.15);d=np.clip((D-.30)/.36,.0,1.6);d=.20*math.exp(-f/14)+d**1.25;T=np.exp(-A*d)[...,None]
    g=cv2.GaussianBlur(i,(0,0),9)*.35+i*.65 if A>.15 else i;mixb=min(1,A/1.2);i=i*(1-mixb)+g*mixb;i=i*T+col*(1-T);cv2.imwrite(o,np.clip(grain(i,f),0,255).astype('u1'),[1,97])
def tail(a):
    n,o=a;i=cv2.imread(f'done/{n:04d}.jpg').astype('f4');k=SM((n-538)/12);_,col=field(n-556);lum=i.mean(2,keepdims=True);w=np.clip((lum-205)/28,0,1)*k;cv2.imwrite(o,np.clip(i*(1-w)+col*w,0,255).astype('u1'),[1,97])
if __name__=='__main__':
    src,dst,F0=sys.argv[1],sys.argv[2],int(sys.argv[3]);os.makedirs(dst,exist_ok=True);J=[(f,src,f'{dst}/{F0+f-1:04d}.jpg') for f in range(1,N+1)]
    with ProcessPoolExecutor(3) as p:list(p.map(one,J));list(p.map(tail,[(n,f'{dst}/{n:04d}.jpg') for n in range(539,557)]))
