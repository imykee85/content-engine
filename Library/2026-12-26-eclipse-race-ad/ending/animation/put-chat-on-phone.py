import cv2,numpy as np,urllib.request,subprocess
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
hh=cv2.convexHull(max(cv2.findContours(g,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=cv2.contourArea))
# a line along each straight side, then where they meet
P=max(cv2.findContours(g,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=cv2.contourArea).reshape(-1,2).astype(np.float64)
X,Y=P[:,0],P[:,1]; x0,x1,y0,y1=X.min(),X.max(),Y.min(),Y.max(); Ws,Hh=x1-x0,y1-y0
def rob(u,v):
    k=np.polyfit(u,v,1)
    for _ in range(5):
        e=np.abs(np.polyval(k,u)-v); k=np.polyfit(u[e<=max(2,np.percentile(e,70))],v[e<=max(2,np.percentile(e,70))],1)
    return k
m=(Y>y0+.12*Hh)&(Y<y0+.5*Hh)
L_=rob(Y[m&(X<x0+.2*Ws)],X[m&(X<x0+.2*Ws)]); R_=rob(Y[m&(X>x1-.2*Ws)],X[m&(X>x1-.2*Ws)])
mx_=(X>x0+.15*Ws)&(X<x1-.15*Ws)
T_=rob(X[mx_&(Y<y0+.04*Hh)],Y[mx_&(Y<y0+.04*Hh)]); B__=rob(X[mx_&(Y>y1-.04*Hh)],Y[mx_&(Y>y1-.04*Hh)])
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
ww,hh_=int(np.linalg.norm(Q[1]-Q[0])),int(np.linalg.norm(Q[3]-Q[0])); r=int(ww*.09)
rm=np.zeros((hh_,ww),np.uint8)
cv2.rectangle(rm,(r,0),(ww-r,hh_),255,-1); cv2.rectangle(rm,(0,r),(ww,hh_-r),255,-1)
for c_ in [(r,r),(ww-r,r),(r,hh_-r),(ww-r,hh_-r)]: cv2.circle(rm,c_,r,255,-1,cv2.LINE_AA)
big=Q.mean(0)+(Q-Q.mean(0))*np.float32([1.012,1.006])
S=cv2.warpPerspective(rm,cv2.getPerspectiveTransform(np.float32([(0,0),(ww,0),(ww,hh_),(0,hh_)]),big),(g.shape[1],g.shape[0]))
M=cv2.getPerspectiveTransform(np.float32([[0,0],[uw,0],[uw,uh],[0,uh]]),big)
w=cv2.warpPerspective(u,M,(a.shape[1],a.shape[0]),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
S=np.zeros(g.shape,np.uint8); cv2.fillConvexPoly(S,hh.reshape(-1,2),255,cv2.LINE_AA)
S=cv2.dilate(S,np.ones((5,5),np.uint8))
notch=np.zeros(g.shape,np.uint8)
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
thumb=(cv2.dilate((full>0.05).astype(np.uint8),np.ones((15,15),np.uint8))>0)&(La>22)
cast=cv2.GaussianBlur((thumb&(ratio>-0.22)).astype(np.float32),(0,0),3)*thumb
lab2=lab.copy()
lab2[...,1]=np.where(thumb,np.maximum(A,ra)*(1-cast)+ra*cast,A)
lab2[...,2]=np.where(thumb,Bl*(1-cast)+rb*cast,Bl)
lab2[...,0]=np.where(thumb,La*(1-cast)+np.minimum(La*0.6,55)*cast,La)
fg=cv2.cvtColor(np.clip(lab2,0,255).astype(np.uint8),cv2.COLOR_LAB2BGR).astype(np.float32)
fg=np.where(thumb[...,None],fg,f)
rim=cv2.dilate(area,np.ones((21,21),np.uint8))>0
fg[...,1]=np.where(rim&(fg[...,1]>np.maximum(fg[...,0],fg[...,2])*1.05),np.maximum(fg[...,0],fg[...,2])*1.05,fg[...,1])
# soft contact shadow of the thumbs on the glass
sh=cv2.GaussianBlur(np.roll(full,(-10,0),(0,1)),(0,0),9)*(1-full)
ui=w.astype(np.float32)*0.96*(1-0.28*sh[...,None])
o=fg*(1-al)+ui*al
cv2.imwrite('pov-ui.jpg',o.clip(0,255).astype(np.uint8),[1,95])
print(Q.tolist())
cv2.imwrite('sheet.jpg',np.vstack([np.hstack([cv2.resize(cv2.imread(n+'.jpg'),(960,540),interpolation=cv2.INTER_AREA) for n in p]) for p in [['pov-ui','pickup'],['smile','pov']]]),[1,92])

cv2.imwrite('z.jpg',cv2.imread('pov-ui.jpg')[300:1650,1450:2400])
