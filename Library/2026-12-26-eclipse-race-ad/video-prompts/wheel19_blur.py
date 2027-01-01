import cv2,numpy as np,subprocess
c=cv2.VideoCapture('wheel19-cut.mp4'); F=[]
while True:
    ok,f=c.read()
    if not ok: break
    F.append(f)
H,W=F[0].shape[:2]; K=W/854
def lerp(i,a,b,c): 
    return np.array(a,float)+(np.array(b,float)-a)*i/8 if i<=8 else np.array(b,float)+(np.array(c,float)-b)*(i-8)/8
wh=[(272,312,51,97),(200,333,86,134),(35,335,122,188)]
rw=[(427,270,7,32),(428,272,7,40),(423,268,9,48)]
car=[[(0,175),(60,160),(170,145),(280,155),(345,185),(420,212),(438,240),(434,302),(345,345),(255,440),(0,480)],
     [(0,140),(80,128),(215,128),(300,165),(385,200),(440,232),(440,300),(362,335),(295,390),(245,480),(0,480)],
     [(0,60),(95,90),(185,105),(285,155),(422,215),(438,250),(436,305),(320,385),(215,470),(190,480),(0,480)]]
green=[(518,208,697,292),(525,214,682,290),(528,222,666,286)]
vp=[(475,252),(478,258),(476,264)]
def blurdisc(img,e):
    cx,cy,rx,ry=e*K
    S=256; A=np.float32([[120/rx,0,128-cx*120/rx],[0,120/ry,128-cy*120/ry]])
    d=cv2.warpAffine(img,A,(S,S),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    acc=0; angs=np.linspace(-34,34,45)
    for a in angs:
        acc=acc+cv2.warpAffine(d,cv2.getRotationMatrix2D((128,128),a,1),(S,S),borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    d=(acc/len(angs)).astype(np.uint8)
    back=cv2.warpAffine(d,A,(W,H),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    m=np.zeros((S,S),np.float32); cv2.circle(m,(128,128),112,1,-1); m=cv2.GaussianBlur(m,(0,0),3)
    m=cv2.warpAffine(m,A,(W,H),flags=cv2.WARP_INVERSE_MAP)[...,None]
    return (img*(1-m)+back*m).astype(np.uint8)
ff=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','24','-i','-','-i','wheel19-cut.mp4','-map','0:v','-map','1:a?','-c:v','libx264','-crf','15','-pix_fmt','yuv420p','-c:a','copy','wheel19-blur2.mp4'],stdin=subprocess.PIPE)
for i,f in enumerate(F):
    poly=(lerp(i,*car)*K).astype(np.int32)
    cm=np.zeros((H,W),np.uint8); cv2.fillPoly(cm,[poly],255)
    g=lerp(i,*green)*K; cv2.rectangle(cm,(int(g[0]),int(g[1])),(int(g[2]),int(g[3])),255,-1)
    mx,my,ax,ay,ex,ey=lerp(i,(372,176,21,15,330,204),(358,161,25,17,305,188),(319,132,31,21,243,172))*K
    cv2.ellipse(cm,(int(mx),int(my)),(int(ax),int(ay)),0,0,360,255,-1)
    cv2.line(cm,(int(mx),int(my)),(int(ex),int(ey)),255,int(9*K))
    # background without the cars, so they do not smear into the road
    bg=cv2.inpaint(cv2.resize(f,None,fx=.5,fy=.5),cv2.resize(cv2.dilate(cm,np.ones((7,7),np.uint8)),None,fx=.5,fy=.5,interpolation=cv2.INTER_NEAREST),3,cv2.INPAINT_TELEA)
    bg=cv2.resize(bg,(W,H)); src=np.where(cm[...,None]>0,bg,f)
    vx,vy=lerp(i,*vp)*K; N=33
    def zoom(st):
        acc=0
        for u in np.linspace(-.5,.5,N):
            M=cv2.getRotationMatrix2D((float(vx),float(vy)),0,1+st*u)
            acc=acc+cv2.warpAffine(src,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
        return acc/N
    road=np.clip((np.arange(H)-vy)/(30*K),0,1)[:,None,None]
    blur=zoom(0.045)*(1-road)+zoom(0.13)*road
    a=1-cv2.GaussianBlur(cm,(0,0),1.5).astype(np.float32)/255
    out=(f*(1-a[...,None])+blur*a[...,None]).astype(np.uint8)
    out=blurdisc(out,lerp(i,*wh)); out=blurdisc(out,lerp(i,*rw))
    ff.stdin.write(out.tobytes())
ff.stdin.close(); ff.wait(); print(len(F))
