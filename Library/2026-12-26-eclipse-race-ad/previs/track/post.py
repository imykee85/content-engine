import sys,numpy as np,cv2
src,which,out=sys.argv[1:4];a=cv2.imread(src+'.png').astype(np.float32)/255;z=cv2.imread(src+'_z.png',-1)[...,:3].mean(2).astype(np.float32)/65535*500;h,w=a.shape[:2];k=w/1600
yy,xx=np.mgrid[0:h,0:w].astype(np.float32);vx,vy=((.334,.51) if which=='17' else (.655,.515));vx*=w;vy*=h
f=1-np.exp(-np.clip(z-14,0,None)/(260 if which=='18' else 170));f=np.clip(f,0,.72);f=np.where(z>470,.16,f)[...,None];d=np.exp(-(((xx-vx)/w)**2*9+((yy-vy)/h)**2*9))[...,None]
warm=np.array([.76,.86,.95],np.float32);cool=np.array([.84,.80,.74],np.float32);haze=cool*(1-d)+warm*d;a=a*(1-f)+haze*f
a*=(1.22 if which=='17' else 1.2);a+=warm*d**3*(.10 if which=='17' else .05)
# speed: the outer picture streaks towards the vanishing point, the car stays sharp
def streak(img,amt,n=18):
    o=np.zeros_like(img)
    for i in range(n):s=1-amt*i/n;o+=cv2.remap(img,vx+(xx-vx)*s,vy+(yy-vy)*s,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    return o/n
if which=='18':
    r=np.hypot((xx-vx)/w,(yy-vy)/h*.8);m=np.clip((r-.10)/.40,0,1)
    car=np.clip(1.25-np.maximum(abs(xx-.485*w)/(.125*w),abs(yy-.535*h)/(.13*h)),0,.25)*4;m=cv2.GaussianBlur(m*(1-np.clip(car,0,1)),(0,0),6*k)[...,None];a=a*(1-m)+streak(a,.075)*m
b=np.clip(a-.72,0,None);g=sum(cv2.GaussianBlur(b,(0,0),s*k)*q for s,q in ((5,.5),(18,.45),(60,.5)));a=a+g*.5
Y=(a@np.array([.114,.587,.299],np.float32))[...,None];sh=np.clip(1-Y/.45,0,1)**1.4;a=a*(1-sh*.35)+(a*.55+Y*.45)*np.array([1.12,1.04,.86],np.float32)*sh*.35;hi=np.clip((Y-.5)/.5,0,1);a*=1+hi*np.array([-.08,0,.05],np.float32)
a=np.clip(a,0,None);a=np.where(a>.8,.8+.2*(1-np.exp(-(a-.8)/.2)),a);a=a**1.04
a*=(1-.30*np.clip(((xx/w-.5)**2*3.2+(yy/h-.5)**2*3.2),0,1))[...,None];a+=cv2.GaussianBlur(np.random.default_rng(3).normal(0,1,(h,w)).astype(np.float32),(0,0),.6*k)[...,None]*.012
cv2.imwrite(out,(np.clip(a,0,1)*255).astype(np.uint8),[1,94])
