"""29: out of the white smoke, the approved stadium picture with the three cars moving; a slow push in. comp29.py <cars dir> <out> <first film frame> [frames]"""
import cv2,numpy as np,sys,os
from concurrent.futures import ProcessPoolExecutor
E='/home/user/content-engine/Library/2026-12-26-eclipse-race-ad/stadium/07-morning-from-above.png';N=50;BG=cv2.imread(E).astype('f4');H,W=BG.shape[:2];SM=lambda x:x*x*(3-2*x)
rng=np.random.default_rng(5);w,h=1280,720;NO=sum(cv2.resize(rng.normal(0,1,(int(9*s*h/w)+4,9*s+8)).astype('f4'),(w+320,h+180),interpolation=cv2.INTER_CUBIC)/s**.9 for s in(1,2,4,8,16));NO=(NO-NO.min())/(NO.max()-NO.min())
def one(a):
    f,src,o=a;im=BG.copy();c=cv2.imread(f'{src}/{f:04d}.png',-1).astype('f4');c=cv2.resize(c,(W,round(W*c.shape[0]/c.shape[1])),interpolation=cv2.INTER_CUBIC)[:H];hh=c.shape[0];al=c[...,3:]/255;im[:hh]=im[:hh]*(1-al)+c[...,:3]*np.where(al>0,1,0)*al if False else im[:hh]*(1-al)+c[...,:3]*al
    u=(f-1)/(N-1);z=1.0+.16*SM(u);cx,cy=.40,.60;ww,hh=W/z,W/z*9/16;x0=min(max(cx*W-ww*.42,0),W-ww)*SM(u)+(W-ww)/2*(1-SM(u));y0=min(max(cy*H-hh*.55,0),H-hh);M=np.array([[1280/ww,0,-x0*1280/ww],[0,720/hh,-y0*720/hh]],'f4');i=cv2.warpAffine(im,M,(1280,720),flags=cv2.INTER_AREA if 0 else cv2.INTER_LINEAR);i=i if W/ww*0 else cv2.addWeighted(i,1,i,0,0)
    # the smoke opens from the middle, drifts and clears
    t=min(1,(f-1)/34);n=NO[int(90+20*u):int(90+20*u)+720,int(160*u*1.5):int(160*u*1.5)+1280];y,x=np.mgrid[0:720,0:1280].astype('f4');d=np.hypot((x/w-.5)/.62,(y/h-.58)/.66);k=np.clip((d-(-.75+2.35*SM(t)**.8)+(n-.5)*1.25)/.50,0,1);k=SM(k);k=np.maximum(k,1-SM(min(1,(f-1)/9)))[...,None];col=np.array([226,236,245],'f4')-14*(1-n[...,None])*(1-k);i=i*(1-k)+col*k
    i+=cv2.GaussianBlur(np.random.default_rng(f).normal(0,1,(720,1280)).astype('f4'),(0,0),.6)[...,None]*2.6;cv2.imwrite(o,np.clip(i,0,255).astype('u1'),[1,97])
if __name__=='__main__':
    src,dst,F0=sys.argv[1],sys.argv[2],int(sys.argv[3]);os.makedirs(dst,exist_ok=True);J=[(f,src,f'{dst}/{F0+f-1:04d}.jpg') for f in range(1,N+1) if os.path.exists(f'{src}/{f:04d}.png')]
    with ProcessPoolExecutor(3) as p:list(p.map(one,J))
