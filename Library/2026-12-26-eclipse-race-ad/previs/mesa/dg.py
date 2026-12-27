"""the desk's finish: soft glow on the lights, warm/cool split, a little contrast, vignette, grain"""
import cv2,numpy as np,sys,glob,os
for f in sys.argv[1:]:
    a=cv2.imread(f).astype('f4')/255;h,w=a.shape[:2];k=w/1600;b=np.clip(a-.62,0,None);a=a+sum(cv2.GaussianBlur(b,(0,0),s*k)*q for s,q in((6,.35),(24,.35),(80,.40)))*.55
    Y=(a@np.array([.114,.587,.299],'f4'))[...,None];s=np.clip(1-Y/.40,0,1);a*=1+s*np.array([.10,.0,-.09],'f4');hi=np.clip((Y-.45)/.5,0,1);a*=1+hi*np.array([-.05,0,.03],'f4');c=np.clip(a,0,1);a=a+(c*c*(3-2*c)-c)*.16
    y,x=np.mgrid[0:h,0:w].astype('f4');a*=(1-.30*np.clip((x/w-.5)**2*3+(y/h-.5)**2*3,0,1))[...,None];a+=cv2.GaussianBlur(np.random.default_rng(len(f)).normal(0,1,(h,w)).astype('f4'),(0,0),.6*k)[...,None]*.010
    cv2.imwrite('g/'+os.path.basename(f)[:-4]+'.jpg',(np.clip(a,0,1)*255).astype('u1'),[1,95])
