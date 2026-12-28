"""31, alive: wheel, hands and sleeves are their own layers and steer; the display counts; the road turns with the wheel. cock.py <raw V/R dir> <out> <first film frame>"""
import cv2,numpy as np,sys,os,math
from concurrent.futures import ProcessPoolExecutor
from PIL import Image,ImageDraw,ImageFont
A=sys.argv[1:];sys.argv=['x','a','b','1'];import comp31 as K                       # the glass, the mirror, the sun flare
W,H=2560,1440;Q=W/2720.;SRC=cv2.resize(cv2.imread(K.E),(2560,1446),interpolation=cv2.INTER_AREA)[:1440].astype('f4')
def pm(polys,v=255,m=None):
    m=np.zeros((H,W),'u1') if m is None else m
    for p in polys:cv2.fillPoly(m,[np.int32(np.array(p,float)*Q*16)],v,cv2.LINE_AA,4)
    return m
sm=lambda p:K.smooth(p,10)
RIM=sm([(556,1235),(538,1100),(533,960),(545,900),(572,832),(610,772),(660,718),(712,696),(765,658),(850,636),(950,627),(1050,631),(1140,648),(1230,680),(1290,725),(1345,790),(1390,860),(1416,930),(1428,1000),(1420,1100),(1398,1210),(1360,1300),(1280,1362),(1160,1396),(1040,1406),(900,1402),(790,1388),(690,1352),(610,1300),(556,1235)])
HOLE=[(636,903),(650,872)]+sm([(650,872),(690,802),(750,752),(800,722),(900,699),(1000,691),(1080,699),(1180,726),(1242,762),(1282,820),(1312,880),(1342,942),(1352,992)])+[(1330,1010),(1300,1016),(1210,988),(1146,974)]+sm([(1146,974),(1102,926),(1042,900),(945,889),(860,898),(802,934),(780,953)])+[(755,962),(690,986),(682,986),(688,935),(680,908),(660,898)]
PAD=[[(738,862),(756,847),(760,868),(727,986),(681,988),(706,918)],[(1274,884),(1283,871),(1297,882),(1322,950),(1326,1004),(1290,1018),(1286,950)]]
HL=[(552,888),(520,893),(490,912),(452,943),(426,985),(414,1030),(402,1085),(386,1125),(368,1165),(344,1195),(560,1235),(660,1150),(690,1000),(692,930),(660,896),(600,890)]
HR=[(1396,928),(1428,930),(1468,952),(1500,990),(1520,1030),(1526,1070),(1522,1130),(1510,1200),(1512,1238),(1398,1222),(1330,1180),(1296,1050),(1292,960),(1310,942),(1345,940)]
AL=[(386,1110),(368,1165),(344,1195),(296,1228),(228,1287),(180,1320),(120,1368),(40,1432),(0,1470),(0,1545),(410,1545),(430,1440),(520,1330),(560,1240),(590,1180),(500,1080)]
AR=[(1522,1100),(1510,1200),(1512,1240),(1530,1290),(1560,1330),(1610,1390),(1650,1460),(1690,1545),(1385,1545),(1372,1440),(1360,1330),(1392,1230),(1380,1120),(1450,1080)]
MW=pm([RIM]);MW=pm([HOLE],0,MW);MW=pm(PAD+[HL,HR],255,MW);MA=pm([AL,AR]);f_=lambda m:cv2.GaussianBlur(m.astype('f4')/255,(0,0),1.1)[...,None]
MWf,MAf=f_(MW),f_(MA);ALL=cv2.dilate(cv2.max(MW,MA),np.ones((7,7),'u1'));s=.5;pl=cv2.inpaint(cv2.resize(SRC,None,fx=s,fy=s,interpolation=cv2.INTER_AREA).astype('u1'),cv2.resize(ALL,None,fx=s,fy=s),9,cv2.INPAINT_TELEA);pl=cv2.GaussianBlur(pl,(0,0),1.2);pl=cv2.resize(pl,(W,H),interpolation=cv2.INTER_CUBIC).astype('f4');pl+=cv2.GaussianBlur(np.random.default_rng(1).normal(0,1,(H,W)).astype('f4'),(0,0),1.0)[...,None]*3.5
m=ALL.astype('f4')[...,None]/255;PLATE=SRC*(1-m)+pl*m
# the glass without the wheel in front of it
G=np.zeros((720*K.K,1280*K.K),'u1');K.poly(G,K.top+K.right+K.fr+K.bon+[(1190,644),(1050,647),(900,648),(760,642),(745,622)]+K.lf,255)
K.poly(G,[(0,58),(38,108),(68,160),(135,312),(205,455),(262,556),(301,642),(290,700),(289,738),(243,745),(206,702),(150,668),(62,650),(30,642),(32,600),(18,560),(0,542)],255);K.poly(G,K.MO,0);K.poly(G,[(1590,318),(1680,316),(1650,338),(1610,338)],0);K.poly(G,[(1400,160),(1890,160),(1850,200),(1440,200)],0)
G=cv2.GaussianBlur(cv2.resize(G,(W,H),interpolation=cv2.INTER_AREA).astype('f4')/255,(0,0),1.1)[...,None];MI=cv2.resize(K.MI[...,0],(W,H),interpolation=cv2.INTER_LINEAR)[...,None];FL=cv2.resize(K.flare,(W,H),interpolation=cv2.INTER_LINEAR)
C=(945*Q,1087*Q);yy,xx=np.mgrid[0:H,0:W].astype('f4');WA=1-np.clip((yy/Q-1160)/330,0,1);WA=WA*WA*(3-2*WA)
g=lambda x,c,s_:math.exp(-((x-c)/s_)**2)
def steer(t):                                                                     # degrees, plus = clockwise. He pulls out to the left behind green, catches it, holds
    return -8.5*g(t,9,6.2)+6.2*g(t,20.5,5.6)-2.6*g(t,31,5)+.55*math.sin(t*1.25)+.30*math.sin(t*2.1+1)
YAW=np.cumsum([steer(t*.25) for t in range(4*40)])*.25
def yaw(t):return YAW[int(max(0,min(39.7,t))*4)]
def turn(a,w=None):                                                               # inverse map: where each picture point comes from
    a=-math.radians(a);dx,dy=xx-C[0],yy-C[1]
    if w is None:c,s=math.cos(a),math.sin(a);return(C[0]+dx*c-dy*s),(C[1]+dx*s+dy*c)
    a=a*w;c,s=np.cos(a),np.sin(a);return(C[0]+dx*c-dy*s),(C[1]+dx*s+dy*c)
def lay(img,ma,mx,my):return cv2.remap(img,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),cv2.remap(ma[...,0],mx,my,cv2.INTER_LINEAR)[...,None]
F=lambda z:ImageFont.truetype('Inter-Bold.otf',z)
def gauge(t):
    sh=23.;u=t/35;kmh=int(round(283+31*(1-(1-u)**1.25)))
    rpm=6900+(8450-6900)*(t/sh)**.9 if t<sh else 6350+(7050-6350)*(t-sh)/12
    a=Image.new('RGB',(1024,540),(9,12,17));d=ImageDraw.Draw(a);n=22;k=(rpm-5200)/(8500-5200)*n
    for i in range(n):
        x=math.radians(208+i*(332-208)/(n-1));cx,cy,r0,r1=512,500,382,432;w=math.radians(2.1);P=[(cx+r*math.cos(q),cy+r*math.sin(q)) for r,q in((r0,x-w),(r1,x-w),(r1,x+w),(r0,x+w))];on=i<k;red=i>=n-6
        d.polygon(P,fill=((236,30,26) if red else (232,236,240)) if on else ((64,14,15) if red else (44,49,56)))
    if rpm>8050:
        for i in range(8):d.ellipse([302+i*56,16,330+i*56,44],fill=(70,150,255) if int(t)%2 else (200,225,255))
    d.text((512,322),str(kmh),font=F(196),fill=(242,245,248),anchor='mm');d.text((512,450),'KM/H',font=F(46),fill=(150,158,168),anchor='mm');d.text((890,450),'6' if t<sh else '7',font=F(92),fill=(236,40,34),anchor='mm')
    return np.asarray(a)[...,::-1].astype('f4')
QD=np.array([(914,746),(1167,753),(1164,886),(907,879)],'f4')*Q
def one(j):
    f,src,o,n=j;t=f-901.
    v=cv2.imread(f'{src}/{f:04d}.png');tmp=o+'.v.png';cv2.imwrite(tmp,v);K.m.track(tmp,tmp+'.jpg',n);v=cv2.imread(tmp+'.jpg').astype('f4');os.remove(tmp);os.remove(tmp+'.jpg')
    y=yaw(t);sx=-y*1.05;z=2*1.055;R=cv2.getRotationMatrix2D((640,300),-steer(t-1.5)*.10,z);R[0,2]+=W/2-640+sx;R[1,2]+=H*300/720-300+math.sin(t*1.7)*1.1;v=cv2.warpAffine(v,R,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);v=v+(255-v)*np.clip(FL/255,0,1)
    lt=1+.045*math.sin(n*.9)*math.sin(n*.31);a=PLATE.copy();H_=cv2.getPerspectiveTransform(np.array([(0,0),(1024,0),(1024,540),(0,540)],'f4'),QD);ga=cv2.warpPerspective(gauge(t),H_,(W,H),flags=cv2.INTER_AREA);gm=cv2.GaussianBlur(cv2.warpPerspective(np.full((540,1024),1,'f4'),H_,(W,H)),(0,0),.8)[...,None];a=a*(1-gm)+(ga*.93+SRC*.10)*gm
    a=a*lt*(1-G)+v*G
    r=cv2.imread(f'{src}/{f+50:04d}.png')[:,::-1].astype('f4');x0,x1,y0,y1=[int(q*K.S*2) for q in(1418,1868,198,316)];h=int((x1-x0)*r.shape[0]/r.shape[1]);r=cv2.resize(r,(x1-x0,h),interpolation=cv2.INTER_CUBIC);r=np.roll(r,int(y*.35),1);c0=int(h*.47-(y1-y0)/2);r=r[max(0,c0):max(0,c0)+(y1-y0)];q=a.copy();q[y0:y0+r.shape[0],x0:x1]=np.clip((r/255)**.85*225,0,255);a=a*(1-MI)+q*MI
    b=None
    for k in(-.22,0,.22):                                                         # a little motion blur on the turning hands
        s=steer(t+k);e=a.copy();mx,my=turn(s*.96,WA)
        i,mk=lay(SRC,MAf,mx.astype('f4'),my.astype('f4'));e=e*(1-mk)+i*lt*mk;mx,my=turn(s);pull=max(0,1-abs(t-23.)/2.6)*9*Q
        for cx,cy,rx,ry in((1175*1.0,965,60,55),(1296,930,30,90)):mx=mx+pull*np.exp(-((xx/Q-cx)/rx)**2-((yy/Q-cy)/ry)**2)
        grip=2.2*math.sin(t*.55);my=my+grip*(np.exp(-((xx/Q-640)/60)**2-((yy/Q-940)/50)**2)+np.exp(-((xx/Q-1340)/60)**2-((yy/Q-985)/50)**2))
        i,mk=lay(SRC,MWf,mx.astype('f4'),my.astype('f4'));e=e*(1-mk)+i*lt*mk;b=e if b is None else b+e
    cv2.imwrite(o,np.clip(cv2.resize(b/3,(1280,720),interpolation=cv2.INTER_AREA),0,255).astype('u1'),[1,97])
if __name__=='__main__':
    src,dst,F0=A[0],A[1],int(A[2]);os.makedirs(dst,exist_ok=True);S=[int(x) for x in A[3].split(',')] if len(A)>3 else range(901,937)
    with ProcessPoolExecutor(3) as p:list(p.map(one,[(f,src,f'{dst}/{F0+f-901:04d}.jpg',F0+f-901) for f in S]))
