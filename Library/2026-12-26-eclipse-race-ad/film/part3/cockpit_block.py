import numpy as np,cv2,math
S=1280/2576.; K=4
L=open('comp31_src.py').read().split('\n'); a=next(i for i,l in enumerate(L) if l.startswith('S=1280')); b=next(i for i,l in enumerate(L) if l.startswith('yy,xx'))
exec('\n'.join(L[a:b]))
C_=open('cock_src.py').read().split('\n')
for l in C_:
    if l.startswith(('RIM=','HOLE=','PAD=','HL=','HR=','AL=','AR=')): 
        exec(l.replace('sm(','smooth(').replace('smooth([','smooth([') ) if False else None
W_,H_=1280,720
sm=lambda p:smooth(p,10)
src=open('cock_src.py').read(); i0=src.index('RIM=sm'); i1=src.index('MW=pm(')
exec(src[i0:i1])
i2=src.index('g=lambda x,c,s_'); i3=src.index('YAW=')
exec(src[i2:i3])
Q=1280/2720.
def pm(m,polys,v):
    for p in polys: cv2.fillPoly(m,[np.int32(np.array(p,float)*Q*16)],v,cv2.LINE_AA,4)
base=np.full((720,1280),48,'u1')
glass=G[...,0]
# dashboard, frame, mirror, screen: flat greys
def fill(pts,v): cv2.fillPoly(base,[np.int32(np.array(pts,float)*S*16)],v,cv2.LINE_AA,4)
fill([(0,720),(620,640),(1190,650),(1850,650),(2350,705),(2576,560),(2576,1449),(0,1449)],85)
fill([(1750,720),(2200,740),(2300,1449),(1900,1449)],62)
fill([(745,640),(1180,640),(1190,690),(745,690)],95)
C=(945*Q,1087*Q)
for k in range(36):
    v=cv2.imread('../redo/out/%04d.png'%(901+k)); v=cv2.resize(v,(1280,720))
    a=base[...,None].repeat(3,2).astype('f4')*(1-glass[...,None])+v*glass[...,None]
    a=a.astype('u1')
    cv2.fillPoly(a,[np.int32(np.array(MO,float)*S*16)],(115,115,115),cv2.LINE_AA,4)
    cv2.fillPoly(a,[np.int32(np.array([(1423,240),(1455,206),(1640,203),(1836,205),(1862,245),(1800,298),(1660,311),(1448,281)],float)*S*16)],(55,55,55),cv2.LINE_AA,4)
    ang=steer(k)
    w=np.zeros((720,1280),'u1'); pm(w,[RIM],255); pm(w,[HOLE],0); pm(w,PAD+[HL,HR],255)
    M=cv2.getRotationMatrix2D(C,-ang,1); w=cv2.warpAffine(w,M,(1280,720)); arms=np.zeros((720,1280),'u1'); pm(arms,[AL,AR],255)
    hands=np.zeros((720,1280),'u1'); pm(hands,[HL,HR],255); hands=cv2.warpAffine(hands,M,(1280,720))
    for m,val in ((arms,130),(w,28),(hands,150)):
        al=(m/255.)[...,None]; a=(a*(1-al)+val*al).astype('u1')
    sc=np.zeros((720,1280),'u1'); cv2.circle(sc,(int(C[0]),int(C[1])),int(42*Q*3),255,-1); al=(sc/255.)[...,None]; a=(a*(1-al*.7)+70*al*.7).astype('u1')
    cv2.imwrite('out/%04d.png'%k,a)
