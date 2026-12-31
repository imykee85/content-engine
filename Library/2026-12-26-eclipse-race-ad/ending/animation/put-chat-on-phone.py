import cv2,numpy as np,urllib.request,subprocess
B='https://d8j0ntlcm91z4.cloudfront.net/user_2zMLtNXVIrWGk8g6EeKoXbIuXzk/'
for n,f in [('pov','hf_20261231_122603_b3b5c217-7929-4b75-bc80-3385a5d5f6d1'),('pickup','hf_20261231_122600_a4f8ec46-57e3-4aab-9e43-e5017949ad4f'),('smile','hf_20261231_122601_b21a2e5a-d170-49a9-b1c8-9b8a543c6ba2')]:
    d=urllib.request.urlopen(urllib.request.Request(B+f+'.png',headers={'User-Agent':'client'}),timeout=60).read()
    cv2.imwrite(n+'.jpg',cv2.imdecode(np.frombuffer(d,np.uint8),1),[1,95])
a=cv2.imread('pov.jpg'); hsv=cv2.cvtColor(a,cv2.COLOR_BGR2HSV)
g=((hsv[...,0]>40)&(hsv[...,0]<85)&(hsv[...,1]>120)&(hsv[...,2]>60)).astype(np.uint8)*255
c=max(cv2.findContours(g,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)[0],key=cv2.contourArea)
h=cv2.convexHull(c)
pts=h.reshape(-1,2).astype(np.float32)
x0,y0=pts.min(0); x1,y1=pts.max(0); H_,W_=y1-y0,x1-x0
def fit(sel,vert):
    p=pts_all[sel]; return np.polyfit(p[:,1],p[:,0],1) if vert else np.polyfit(p[:,0],p[:,1],1)
pts_all=max(cv2.findContours(g,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=cv2.contourArea).reshape(-1,2).astype(np.float64)
X,Y=pts_all[:,0],pts_all[:,1]; mid=(Y>y0+.1*H_)&(Y<y0+.55*H_)
L_=fit(mid&(X<x0+.2*W_),True); R_=fit(mid&(X>x1-.2*W_),True)
T_=fit((Y<y0+.012*H_)&(((X<x0+.22*W_)&(X>x0+.1*W_))|((X>x1-.22*W_)&(X<x1-.1*W_))),False)
B__=fit((Y>y1-.02*H_)&(X>x0+.1*W_)&(X<x1-.1*W_),False)
def cross(v,h_):
    x=(v[0]*h_[1]+v[1])/(1-v[0]*h_[0]); return [x,h_[0]*x+h_[1]]
q=np.float32([cross(L_,T_),cross(R_,T_),cross(R_,B__),cross(L_,B__)])
s=q.sum(1); d=np.diff(q,axis=1)[:,0]
Q=np.float32([q[s.argmin()],q[d.argmin()],q[s.argmax()],q[d.argmax()]])
subprocess.run(['ffmpeg','-v','error','-y','-ss','6.0','-i','out.mp4','-frames:v','1','ui.png'],check=True)
u=cv2.imread('ui.png'); uh,uw=u.shape[:2]
M=cv2.getPerspectiveTransform(np.float32([[0,0],[uw,0],[uw,uh],[0,uh]]),Q)
w=cv2.warpPerspective(u,M,(a.shape[1],a.shape[0]),flags=cv2.INTER_AREA if False else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
area=np.zeros(g.shape,np.uint8); cv2.fillConvexPoly(area,np.int32(Q),255)
f=a.astype(np.float32); Bc,Gc,Rc=f[...,0],f[...,1],f[...,2]; mx=np.maximum(Bc,Rc)
al=np.clip(((Gc-mx)/(Gc+1)-0.06)/0.34,0,1)*(cv2.dilate(area,np.ones((7,7),np.uint8))>0)
# clean screen outline: rounded corners and notch, keying only where thumbs can be
x0q,y0q=Q[:,0].min(),Q[:,1].min(); x1q,y1q=Q[:,0].max(),Q[:,1].max(); Hs=y1q-y0q
r=int((x1q-x0q)*0.105); S=np.zeros(g.shape,np.uint8)
ix0,iy0,ix1,iy1=int(x0q)+2,int(y0q)+2,int(x1q)-2,int(y1q)-2
cv2.rectangle(S,(ix0+r,iy0),(ix1-r,iy1),255,-1); cv2.rectangle(S,(ix0,iy0+r),(ix1,iy1-r),255,-1)
for c_ in [(ix0+r,iy0+r),(ix1-r,iy0+r),(ix0+r,iy1-r),(ix1-r,iy1-r)]: cv2.circle(S,c_,r,255,-1,cv2.LINE_AA)
dark=((Gc-mx)<30).astype(np.uint8)*255
top=np.zeros(g.shape,np.uint8); top[iy0:int(y0q+.06*Hs), int(x0q+.2*(x1q-x0q)):int(x1q-.2*(x1q-x0q))]=255
notch=cv2.morphologyEx(dark&top,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
Sf=(S.astype(np.float32)/255)*(1-notch/255.)
low=np.arange(g.shape[0])[:,None]>y0q+.62*Hs
al=np.where(low,Sf*np.minimum(1,al*(al>0.04)),Sf)
al=cv2.GaussianBlur(al.astype(np.float32),(0,0),1.0)[...,None]
# thumbs: clean outline by graph cut, then give them back their skin colour
ratio=(Gc-mx)/(Gc+1)
ys=int(y0q+.62*Hs); Y0,Y1,X0,X1=ys-40,int(y1q)+40,int(x0q)-60,int(x1q)+60
# the screen is one flat green, so anything else is thumb
crop=a[Y0:Y1,X0:X1].astype(np.float32)
ref=np.median(crop[(ratio[Y0:Y1,X0:X1]>0.36)],axis=0)
dist=np.sqrt(((cv2.GaussianBlur(crop,(0,0),0.8)-ref)**2).sum(2))
th=((dist>26)&(cv2.dilate(S,np.ones((25,25),np.uint8))[Y0:Y1,X0:X1]>0)).astype(np.uint8)*255
n,lb,st,_=cv2.connectedComponentsWithStats(th)
th=np.isin(lb,[i for i in range(1,n) if st[i,4]>3000]).astype(np.uint8)*255
th=cv2.morphologyEx(th,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)))
th=cv2.morphologyEx(th,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15)))
th=(cv2.GaussianBlur(th,(0,0),4)>127).astype(np.uint8)*255
th=cv2.erode(th,np.ones((5,5),np.uint8))
full=np.zeros(g.shape,np.float32); full[Y0:Y1,X0:X1]=cv2.GaussianBlur(th,(0,0),1.3)/255.
al=np.where(low,Sf*(1-full),Sf); al=cv2.GaussianBlur(al.astype(np.float32),(0,0),0.7)[...,None]
near=cv2.dilate(area,np.ones((121,121),np.uint8))>0
lab=cv2.cvtColor(a,cv2.COLOR_BGR2LAB).astype(np.float32)
skin=near&(ratio<-0.25)&low&(lab[...,0]>25)&(lab[...,0]<120)
ra,rb=np.median(lab[...,1][skin]),np.median(lab[...,2][skin])
La,A,Bl=lab[...,0],lab[...,1],lab[...,2]
green=np.clip((ra-A)/14,0,1)*near*((A<ra)&(ratio<0.55))
green=cv2.GaussianBlur(green.astype(np.float32),(0,0),2)
lab2=lab.copy(); lab2[...,1]=A+(np.maximum(A,ra)-A)*near; lab2[...,2]=Bl+(rb-Bl)*green; lab2[...,0]=La*(1-0.38*green)
fg=cv2.cvtColor(np.clip(lab2,0,255).astype(np.uint8),cv2.COLOR_LAB2BGR).astype(np.float32)
# soft contact shadow of the thumbs on the glass
sh=cv2.GaussianBlur(np.roll(full,(-10,0),(0,1)),(0,0),9)*(1-full)
ui=w.astype(np.float32)*0.96*(1-0.28*sh[...,None])
o=fg*(1-al)+ui*al
cv2.imwrite('pov-ui.jpg',o.clip(0,255).astype(np.uint8),[1,95])
print(Q.tolist())
cv2.imwrite('sheet.jpg',np.vstack([np.hstack([cv2.resize(cv2.imread(n+'.jpg'),(960,540),interpolation=cv2.INTER_AREA) for n in p]) for p in [['pov-ui','pickup'],['smile','pov']]]),[1,92])

cv2.imwrite('z.jpg',cv2.imread('pov-ui.jpg')[300:1650,1450:2400])
