import cv2,numpy as np
a=cv2.imread('A-pick.jpg').astype(np.float32); B,G,R=a[...,0],a[...,1],a[...,2]; mx=np.maximum(B,R)
ratio=(G-mx)/(G+1)
g=(ratio>0.36).astype(np.uint8)*255
c=max(cv2.findContours(g,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)[0],key=cv2.contourArea)
h=cv2.convexHull(c)
for e in np.arange(.004,.09,.002):
    ap=cv2.approxPolyDP(h,e*cv2.arcLength(h,True),True)
    if len(ap)==4: break
q=ap.reshape(4,2).astype(np.float32); s=q.sum(1); d=np.diff(q,axis=1)[:,0]
Q=np.float32([q[s.argmin()],q[d.argmin()],q[s.argmax()],q[d.argmax()]])
ctr=Q.mean(0); Q=ctr+(Q-ctr)*1.006
W=np.linalg.norm(Q[1]-Q[0]); H=np.linalg.norm(Q[3]-Q[0]); asp=W/H
src=cv2.imread('glory.png'); sh,sw=src.shape[:2]
if asp>sw/sh: n=int(sw/asp); y=min(int((sh-n)*.7),sh-n); src=src[y:y+n]
else: n=int(sh*asp); x=(sw-n)//2; src=src[:,x:x+n]
src=cv2.resize(src,(int(W),int(H)),interpolation=cv2.INTER_AREA)
M=cv2.getPerspectiveTransform(np.float32([(0,0),(src.shape[1],0),(src.shape[1],src.shape[0]),(0,src.shape[0])]),Q)
w=cv2.warpPerspective(src,M,(a.shape[1],a.shape[0]),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
area=np.zeros(g.shape,np.uint8); cv2.fillConvexPoly(area,np.int32(Q),255)
# no finger crosses the screen, so it is one clean rounded shape
big=ctr+(Q-ctr)*np.float32([1.008,1.02])
mw,mh=src.shape[1],src.shape[0]; rm=np.zeros((mh,mw),np.uint8); r=int(mh*.035)
cv2.rectangle(rm,(r,0),(mw-r,mh),255,-1); cv2.rectangle(rm,(0,r),(mw,mh-r),255,-1)
for p in [(r,r),(mw-r,r),(r,mh-r),(mw-r,mh-r)]: cv2.circle(rm,p,r,255,-1,cv2.LINE_AA)
M2=cv2.getPerspectiveTransform(np.float32([(0,0),(mw,0),(mw,mh),(0,mh)]),big)
al=cv2.warpPerspective(rm,M2,(a.shape[1],a.shape[0])).astype(np.float32)[...,None]/255
w=cv2.warpPerspective(src,M2,(a.shape[1],a.shape[0]),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
# his fingers cross the screen: whatever is not the flat green stays in front
a0=cv2.GaussianBlur(a,(0,0),0.8); ref=np.median(a[ratio>0.36],axis=0)
dist=np.sqrt(((a0-ref)**2).sum(2))
fing=((dist>28)&(ratio<0.30)&(cv2.dilate(area,np.ones((41,41),np.uint8))>0)).astype(np.uint8)*255
n,lb,st,_=cv2.connectedComponentsWithStats(fing)
fing=np.zeros(g.shape,np.uint8)
for i in range(1,n):
    if st[i,4]>6000:
        comp=(lb==i).astype(np.uint8)
        if (comp&(cv2.erode(area,np.ones((41,41),np.uint8))>0)).sum()>3000: fing|=comp*255
fing=cv2.morphologyEx(fing,cv2.MORPH_OPEN,np.ones((7,7),np.uint8))
fing=cv2.morphologyEx(fing,cv2.MORPH_CLOSE,np.ones((25,25),np.uint8))
fing=cv2.erode(fing,np.ones((5,5),np.uint8))
al=al*(1-cv2.GaussianBlur(fing,(0,0),1.2).astype(np.float32)[...,None]/255)
area=cv2.dilate(area,np.ones((31,31),np.uint8))
fg=a.copy()
# take the green glow off the skin
lim=np.minimum(mx,0.52*R+0.48*B)
near=(cv2.dilate(fing,np.ones((21,21),np.uint8))>0)|(cv2.dilate(area,np.ones((41,41),np.uint8))>0)
fg[...,1]=np.where(near&(G>lim),lim,G)
o=(fg*(1-al)+w*0.97*al).clip(0,255).astype(np.uint8)
cv2.imwrite('A-pick-ui.jpg',o,[1,95])
