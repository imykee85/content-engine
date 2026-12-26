"""Escapement finish: light bloom, teal shadows, icy highlights, warm lights kept, fine grain."""
import cv2,numpy as np,sys
a=cv2.imread(sys.argv[1]).astype('f4')/255;h,w=a.shape[:2];L=a.max(2)
m=np.clip((L-.72)/.28,0,1)[...,None]*a;b=sum(k*cv2.GaussianBlur(m,(0,0),w*s) for k,s in ((.30,.004),(.22,.014),(.20,.045)));a=1-(1-a)*(1-np.clip(b,0,1)*.8)
Y=a@np.array([.0722,.7152,.2126],'f4');B,G,R=a[...,0],a[...,1],a[...,2];warm=np.clip((R-np.maximum(B,G*.92)-.02)/.12,0,1);cool=(1-warm)[...,None]
t=np.clip(Y/.5,0,1)[...,None];tint=np.array([1.34,1.10,.62],'f4')*(1-t)+np.array([1.10,1.02,.88],'f4')*t;a=a*(1-cool*.7)+(a*.45+Y[...,None]*.55)*tint*cool*.7
m_=a.mean(2,keepdims=True);w_=warm[...,None];a=np.clip(a+(a-m_)*.42*w_,0,1)
a+=np.array([.012,.009,.001],'f4')*(1-np.clip(Y*5,0,1))[...,None];y,x=np.mgrid[0:h,0:w];v=1-.26*np.clip(((x/w-.5)**2*2.4+(y/h-.5)**2*2.4)-.15,0,1);a*=v[...,None]
a+=np.random.default_rng(int(sys.argv[3]) if len(sys.argv)>3 else 1).normal(0,.0085,(h,w))[...,None];cv2.imwrite(sys.argv[2],np.clip(a*255,0,255).astype('u1'),[cv2.IMWRITE_JPEG_QUALITY,95])
