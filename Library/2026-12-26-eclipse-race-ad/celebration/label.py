import cv2,numpy as np,subprocess
from PIL import Image,ImageDraw,ImageFont
P=cv2.imread('driver-2-clean.png').astype('f4');f=subprocess.run(['fc-match','-f','%{file}','Liberation Serif:bold'],capture_output=True,text=True).stdout
TW,TH=1040,840;I=Image.new('L',(TW,TH),0);d=ImageDraw.Draw(I);F=ImageFont.truetype(f,218);w=[d.textlength(c,font=F) for c in'COSMOS'];g=8;x=(TW-sum(w)-g*5)/2+10
for c,q in zip('COSMOS',w):d.text((x,415),c,font=F,fill=255,anchor='lm');x+=q+g
d.line([(330,285),(730,285)],fill=170,width=9);d.line([(330,548),(730,548)],fill=170,width=9);T=np.asarray(I).astype('f4')/255
B,M,C=np.array([1435,1155.]),np.array([1465,1196.]),np.array([1487,1246.]);K=2*M-(B+C)/2;sh=np.array([-71,43.]);k=6;X0,Y0,W,H=1340,1130,170,180
s=np.linspace(0,1,53);t=np.linspace(0,1,43);E=((1-s)**2)[:,None]*B+(2*s*(1-s))[:,None]*K+(s*s)[:,None]*C
o=np.zeros((H*k,W*k),'f4')
for i in range(52):                                                       # small tiles, each laid on the curve of the glass
    for j in range(42):
        src=np.float32([(s[i]*TW,t[j]*TH),(s[i+1]*TW,t[j]*TH),(s[i+1]*TW,t[j+1]*TH),(s[i]*TW,t[j+1]*TH)]);dst=np.float32([E[i]+sh*t[j],E[i+1]+sh*t[j],E[i+1]+sh*t[j+1],E[i]+sh*t[j+1]]);dst=(dst-[X0,Y0])*k;bx,by=np.floor(dst.min(0)).astype(int)-1;ex,ey=np.ceil(dst.max(0)).astype(int)+2
        bx,by=max(bx,0),max(by,0);A=cv2.getPerspectiveTransform(src,np.float32(dst-[bx,by]));q=cv2.warpPerspective(T,A,(ex-bx,ey-by),flags=cv2.INTER_AREA);mm=np.zeros(q.shape,'u1');cv2.fillConvexPoly(mm,np.int32(np.round(dst-[bx,by])),1);r=o[by:by+q.shape[0],bx:bx+q.shape[1]];q=q[:r.shape[0],:r.shape[1]];r[:]=np.maximum(r,q*mm[:r.shape[0],:r.shape[1]])
a=cv2.GaussianBlur(cv2.resize(o,(W,H),interpolation=cv2.INTER_AREA),(0,0),.55)[...,None]
R=P[Y0:Y0+H,X0:X0+W];sm=cv2.bilateralFilter(R,9,16,5);glove=(R.mean(2)<62).astype('f4');glove=cv2.GaussianBlur(cv2.dilate(glove,np.ones((3,3))),(0,0),.8)[...,None];in_=np.zeros((H,W),'f4');cv2.fillPoly(in_,[np.int32(np.concatenate([E,(E+sh)[::-1]])-[X0,Y0])],1.);in_=cv2.GaussianBlur(cv2.erode(in_,np.ones((15,15))),(0,0),1.5)[...,None]
N=np.random.default_rng(5).normal(0,1.3,(H,W,1));R=R*(1-in_)+(sm+N)*in_;ink=R*np.array([.20,.17,.19]);a=a*(1-glove)*.94;P[Y0:Y0+H,X0:X0+W]=R*(1-a)+ink*a;P=np.clip(P,0,255).astype('u1');cv2.imwrite('driver-2-final.png',P);cv2.imwrite('z.jpg',cv2.resize(P[1080:1340,1220:1640],None,fx=3.4,fy=3.4,interpolation=cv2.INTER_CUBIC))
