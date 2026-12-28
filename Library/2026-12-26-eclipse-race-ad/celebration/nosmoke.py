import cv2,numpy as np
F=cv2.imread('driver-1-clean.png');b=cv2.imread('../chase/ns/0912.png',1);Y=720;X1=1000;H=700
A=F[Y:Y+H,:X1].copy()
s=np.float32([(0,255),(765,177),(735,636),(880,342),(370,440)]);d=np.float32([(0,240),(750,168),(727,632),(866,333),(362,432)]);T=np.linalg.lstsq(np.c_[s,np.ones(5)],d,rcond=None)[0].T.astype('f4');print(T.round(3).tolist(),np.abs(np.c_[s,np.ones(5)]@T.T-d).max())
q=b[Y:Y+H+60,:924];q=cv2.copyMakeBorder(q,0,0,0,200,cv2.BORDER_REPLICATE);w=cv2.warpAffine(q,T,(X1,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype('f4');w=cv2.GaussianBlur(w,(0,0),.9)
car=np.int32([(1000,296),(962,322),(952,328),(898,324),(888,316),(858,316),(838,328),(842,344),(866,352),(896,346),(930,372),(905,374),(800,372),(748,384),(724,402),(712,424),(722,446),(712,480),(708,560),(711,600),(724,632),(745,630),(880,662),(940,692),(1000,699)])
g=np.full((H,X1),cv2.GC_BGD,'u1');cv2.fillPoly(g,[car],cv2.GC_FGD);band=np.zeros_like(g);cv2.polylines(band,[car],False,1,13);g[band>0]=np.where(g[band>0]==1,cv2.GC_PR_FGD,cv2.GC_PR_BGD);cv2.grabCut(A,g,None,np.zeros((1,65)),np.zeros((1,65)),5,cv2.GC_INIT_WITH_MASK);C=((g==1)|(g==3)).astype('u1');C=cv2.morphologyEx(cv2.morphologyEx(C,cv2.MORPH_OPEN,np.ones((3,3))),cv2.MORPH_CLOSE,np.ones((7,7)));C=cv2.GaussianBlur(C.astype('f4'),(0,0),1.0)
yy,xx=np.mgrid[0:H,0:X1].astype('f4');line=238-xx*.044                      # the dark shadow line under the upper tier is the seam
sm=lambda a,b_,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b_-a),0,1))
m=sm(-3,5,yy-line)*(1-sm(590,660,yy))*(1-C)*(1-sm(870,925,xx)*(1-sm(300,420,yy)))
a=A.astype('f4');road=w[640:668,50:650].reshape(-1,3).mean(0);ro=a[640:668,50:650].reshape(-1,3).mean(0);k=ro/road;print('road gain',k);cr=(a[260:300,600:820].reshape(-1,3).mean(0)/w[260:300,600:820].reshape(-1,3).mean(0));print('crowd gain',cr)
G=np.where((yy>518)[...,None],1,0)*0+cr*(1-sm(505,560,yy))[...,None]+k*sm(505,560,yy)[...,None];w=w*np.clip(G,.4,1.4)
# contact with our car: a little of its shadow on the road
o=a*(1-m[...,None])+(w+np.random.default_rng(2).normal(0,1.6,(H,X1,1)))*m[...,None];F[Y:Y+H,:X1]=np.clip(o,0,255).astype('u1');cv2.imwrite('driver-1-final.png',F);cv2.imwrite('celebration-1.jpg',cv2.resize(F,(1920,1084),interpolation=cv2.INTER_AREA),[1,95]);cv2.imwrite('z.jpg',F[Y-100:Y+H,:1100])
