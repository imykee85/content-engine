"""real curled paper strips falling through the champagne shot: behind him, around him, and big and soft at the lens"""
import cv2,numpy as np
P=cv2.imread('driver-2-final.png').astype('f4');H,W=P.shape[:2]
# where he stands, so the far paper falls behind him
s=4;q=cv2.resize(P,(W//s,H//s),interpolation=cv2.INTER_AREA).astype('u1');g=np.full(q.shape[:2],cv2.GC_BGD,'u1');body=np.int32(np.array([(1010,225),(1240,215),(1390,390),(1390,640),(1340,700),(1420,960),(1640,970),(1760,980),(1760,1130),(1640,1150),(1440,1330),(1420,1536),(930,1536),(940,1180),(840,1080),(820,700),(900,560),(930,400)])/s);cv2.fillPoly(g,[body],cv2.GC_PR_FGD);core=np.int32(np.array([(1060,280),(1200,270),(1320,440),(1290,640),(1290,1000),(1370,1500),(1000,1530),(1000,1150),(880,1000),(870,720),(960,640),(1060,520)])/s);cv2.fillPoly(g,[core],cv2.GC_FGD);cv2.grabCut(q,g,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK)
M=((g==1)|(g==3)).astype('u1');M=cv2.morphologyEx(M,cv2.MORPH_OPEN,np.ones((3,3),'u1'));M=cv2.morphologyEx(M,cv2.MORPH_CLOSE,np.ones((5,5),'u1'));cv2.fillPoly(M,[np.int32(np.array([(1310,1290),(1310,1160),(1430,1080),(1560,1040),(1700,990),(1765,1035),(1650,1145),(1490,1275),(1420,1330)])/s)],1);M=np.clip(cv2.GaussianBlur(cv2.resize(M.astype('f4'),(W,H),interpolation=cv2.INTER_CUBIC),(0,0),2),0,1)[...,None];cv2.imwrite('mk.jpg',(M*255).astype('u1'))
r=np.random.default_rng(23);PAL=[((34,26,172),.42),((226,232,238),.30),((30,27,28),.13),((176,180,186),.15)];LG=np.array([.55,-.35,.75]);LG/=np.linalg.norm(LG)
def rot():
    A=r.normal(size=(3,3));Q,R=np.linalg.qr(A);return Q*np.sign(np.linalg.det(Q))
def strip(L,wd,col,k=4):
    """a strip of paper bent along its length; returns a small BGRA picture"""
    n=14;b=r.uniform(-1,1)*2.0;tw=r.uniform(-.7,.7);t=np.linspace(-.5,.5,n+1);an=b*t;x=np.cumsum(np.r_[0,np.cos(an[:-1])])/n;z=np.cumsum(np.r_[0,np.sin(an[:-1])])/n;x-=x.mean();z-=z.mean();R=rot();e=[]
    for i in range(n+1):
        c,s_=np.cos(tw*t[i]),np.sin(tw*t[i]);v=np.array([-np.sin(an[i])*s_,c,np.cos(an[i])*s_])*wd/2;o=np.array([x[i],0,z[i]])*L;e.append((R@(o-v),R@(o+v)))
    S=int(max(L,wd)*1.25+8);I=np.zeros((S*k,S*k,4),'f4');F=[]
    for (a,b_),(c,d) in zip(e,e[1:]):
        nn=np.cross(b_-a,c-a);nn/=np.linalg.norm(nn)+1e-9;li=nn@LG;front=abs(li);glow=.30*max(0,-li*np.sign(nn[2]));sh=.40+.72*front+glow;sp=max(0,abs(nn@np.array([.3,-.2,.93])))**22*(.55 if col[0]>150 else .22);F.append(((a+b_+c+d)[2],np.array([a,b_,d,c])[:,:2],np.array(col)*sh*np.array([.93,.99,1.05])+255*sp*.5))
    for _,p,c in sorted(F,key=lambda f:f[0]):cv2.fillConvexPoly(I,np.int32(np.round((p+S/2)*k*8)),(*[float(q) for q in np.clip(c,0,255)],1.),cv2.LINE_8,3)
    a=I[...,3:];I[...,:3]*=a;return cv2.resize(I,(S,S),interpolation=cv2.INTER_AREA)
def layer(n,L0,L1,blur,where,fall):
    PQ=[.52,.38,0.,.10] if L0>=150 else [p for _,p in PAL]
    lay=np.zeros((H+400,W+400,4),'f4')
    for _ in range(n):
        x,y=where();L=r.uniform(L0,L1);c=PAL[r.choice(4,p=PQ)][0];i=strip(L,L*r.uniform(.30,.46),c);h=i.shape[0];X,Y=int(x+200-h/2),int(y+200-h/2)
        if X<0 or Y<0 or X+h>W+400 or Y+h>H+400:continue
        m=int(fall*r.uniform(.5,1.4));
        if m>1:
            K=np.zeros((2*m+1,2*m+1),'f4');dx=r.uniform(-.35,.35);cv2.line(K,(int(m-dx*m),0),(int(m+dx*m),2*m),1);i=cv2.filter2D(cv2.copyMakeBorder(i,m,m,m,m,cv2.BORDER_CONSTANT),-1,K/K.sum());h=i.shape[0];X-=m;Y-=m
            if X<0 or Y<0 or X+h>W+400 or Y+h>H+400:continue
        d=lay[Y:Y+h,X:X+h];d[:]=i+d*(1-i[...,3:])
    if blur:lay=cv2.GaussianBlur(lay,(0,0),blur)
    return lay[200:200+H,200:200+W]
def over(p,l,m=1.):a=l[...,3:]*m;return p*(1-a)+l[...,:3]*m
U=lambda:(r.uniform(0,W),r.uniform(0,H))
def side():                                                                     # near paper stays off his helmet, his name and the bottle
    while 1:
        x,y=U()
        if not(840<x<1420 and 200<y<1050) and not(1200<x<1800 and 940<y<1360):return x,y
def edge():
    while 1:
        x,y=r.uniform(40,W-40),r.uniform(20,H-20)
        if x<620 or x>2050 or (y<150 and not 900<x<1450):return x,y
far=1-M
o=over(P,layer(170,14,28,2.2,U,1.),far);o=over(o,layer(95,30,54,1.0,U,3),far)
o=over(o,layer(58,46,82,.55,side,4));o=over(o,layer(8,64,88,.7,lambda:(r.uniform(930,1390),r.uniform(1385,1510)) if r.random()<.55 else (r.uniform(860,1400),r.uniform(30,170)),4));o=over(o,layer(8,150,240,13,edge,6));o=over(o,layer(4,260,360,30,edge,6))
g=cv2.GaussianBlur(r.normal(0,1,(H,W)).astype('f4'),(0,0),.7)[...,None]*1.2;o=np.clip(o+g*(np.abs(o-P).max(2,keepdims=True)>4),0,255).astype('u1');cv2.imwrite('driver-2-confetti.png',o);cv2.imwrite('celebration-2.jpg',cv2.resize(o,(1920,1084),interpolation=cv2.INTER_AREA),[1,95])
