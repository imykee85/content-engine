import cv2,numpy as np,subprocess,sys
SRC,OUT,OFF=sys.argv[1],sys.argv[2],float(sys.argv[3])
cap=cv2.VideoCapture(SRC); fps=cap.get(cv2.CAP_PROP_FPS)
cap.set(cv2.CAP_PROP_POS_FRAMES,0)
first=int(round(OFF*fps))
F={}
n=0
while True:
    ok,f=cap.read()
    if not ok: break
    if first+int(7.3*fps)<=n<=first+int(10.7*fps): F[n-first]=f
    elif n==0: F0=f
    n+=1
H,W=next(iter(F.values())).shape[:2]; w,h=640,360
# stadium drift, so the view under the smoke keeps moving
i0,i1=int(9.95*fps),int(10.65*fps)
o=cv2.ORB_create(3000); k1,d1=o.detectAndCompute(F[i0],None); k2,d2=o.detectAndCompute(F[i1],None)
m=cv2.BFMatcher(cv2.NORM_HAMMING,crossCheck=True).match(d1,d2)
A,_=cv2.estimateAffinePartial2D(np.float32([k1[x.queryIdx].pt for x in m]),np.float32([k2[x.trainIdx].pt for x in m]),ransacReprojThreshold=2)
step=(np.vstack([A,[0,0,1]])-np.eye(3))/(i1-i0)
def stad(i):
    if i>=i0: return F[i]
    M=np.linalg.inv(np.eye(3)+step*(i0-i))
    return cv2.warpAffine(F[i0],M[:2],(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
rng=np.random.default_rng(7)
N=[rng.random((512,512)).astype(np.float32) for _ in range(7)]
yy,xx=np.mgrid[0:h,0:w].astype(np.float32); cx,cy=w/2,h*.52
def fbm(x,y,t):
    v=0; a=.5; s=1/150
    for o_ in range(6):
        v=v+a*cv2.remap(N[o_],(x*s+t*(.45+o_*.5))%512,(y*s-t*(.3+o_*.35))%512,cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP); a*=.55; s*=2.03
    return v/1.07
def ease(x): x=min(1,max(0,x)); return x*x*(3-2*x)
def smoke(t):
    z=1/(1+max(0,t-7.6)*.55)                       # we rise through it: the billows grow past us
    x=(xx-cx)*z; y=(yy-cy)*z
    wx=fbm(x*.6+300,y*.6+40,t*.55)-.5; wy=fbm(x*.6+90,y*.6+500,t*.55)-.5
    n=fbm(x+wx*190,y+wy*190,t)
    n=np.clip((cv2.GaussianBlur(n,(0,0),1.5)-.5)*2.0+.5,0,1)
    b_=cv2.GaussianBlur(n,(0,0),7)
    sh=cv2.warpAffine(b_,np.float32([[1,0,22],[0,1,30]]),(w,h),borderMode=cv2.BORDER_REFLECT)     # what lies toward the sun
    lit=np.clip(.68+(b_-sh)*1.6+(n-b_)*.9+(n-.5)*.25,0,1)[...,None]
    col=np.float32([168,172,180])*(1-lit)+np.float32([240,246,252])*lit
    d=np.sqrt(((xx-cx)/(w*.62))**2+((yy-cy)/(h*.66))**2)
    grow=ease((t-7.35)/.7); clear=ease((t-8.55)/1.45)
    cover=n*1.25+d*.55
    al=np.clip((cover-(1.55*clear+ .0)+.35)/.55,0,1)*grow
    al=np.maximum(al,grow*(1-ease((t-8.35)/.45)))   # fully closed at the peak
    al=al*(1-ease((t-9.75)/.45))
    return al.astype(np.float32),col.astype(np.float32)
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-i',SRC,'-map','0:v','-map','1:a?','-c:v','libx264','-crf','17','-pix_fmt','yuv420p','-c:a','copy',OUT],stdin=subprocess.PIPE)
cap=cv2.VideoCapture(SRC)
for n_ in range(n):
    ok,f=cap.read(); i=n_-first
    t=i/fps
    if 7.35<=t<10.2 and i in F:
        if t>=7.95:
            base=stad(i)
            if t<8.1: k=(t-7.95)/.15; base=cv2.addWeighted(F[i],1-k,base,k,0)
        else: base=f
        al,col=smoke(t)
        al=cv2.resize(al,(W,H))[...,None]; col=cv2.resize(col,(W,H),interpolation=cv2.INTER_CUBIC)
        g=rng.normal(0,2.2,(H,W,1)).astype(np.float32)
        f=np.clip(base*(1-al)+(col+g)*al,0,255).astype(np.uint8)
    p.stdin.write(f.tobytes())
p.stdin.close(); p.wait(); print(n,fps)
