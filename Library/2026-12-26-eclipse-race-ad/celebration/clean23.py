import cv2,numpy as np
def mask(sh,L,e=0):
    m=np.zeros(sh[:2],'u1');[cv2.fillPoly(m,[np.int32(p)],255) for p in L];return cv2.dilate(m,np.ones((2*e+1,)*2,'u1')) if e else m
def heal(P,L,r=5,n=1.8,seed=1):
    m=mask(P.shape,L,1);q=cv2.inpaint(P,m,r,cv2.INPAINT_TELEA).astype('f4');q+=np.random.default_rng(seed).normal(0,n,P.shape[:2])[...,None];a=cv2.GaussianBlur(m.astype('f4')/255,(0,0),1.)[...,None];return np.clip(P*(1-a)+q*a,0,255).astype('u1')
P=cv2.imread('driver-2.png')
S=[[(1686,982),(1700,978),(1714,988),(1728,1005),(1722,1016),(1700,1013),(1688,1002)],[(1626,1050),(1640,1028),(1655,1026),(1680,1028),(1700,1034),(1726,1052),(1731,1070),(1724,1086),(1702,1089),(1696,1103),(1684,1109),(1674,1123),(1655,1131),(1630,1125),(1620,1116),(1630,1100),(1622,1072)],[(1366,1204),(1378,1198),(1392,1207),(1395,1220),(1384,1232),(1368,1228)],[(1330,1296),(1350,1293),(1385,1297),(1408,1286),(1422,1297),(1417,1314),(1397,1329),(1372,1332),(1350,1323)]]
m=mask(P.shape,S);f=P.astype('f4');B,G,R=f[...,0],f[...,1],f[...,2];sk=((R>B*1.22)&(G<R*.84)&(R>45)).astype('u1')*255;sk=cv2.morphologyEx(sk&m,cv2.MORPH_CLOSE,np.ones((5,5),'u1'));sk=cv2.dilate(sk,np.ones((3,3),'u1'));a=cv2.GaussianBlur(sk.astype('f4')/255,(0,0),1.1)[...,None]
Y=f@np.array([.114,.587,.299],'f4');lo=cv2.GaussianBlur(Y,(0,0),1.2);t=np.random.default_rng(3).normal(0,1,Y.shape).astype('f4');t=cv2.GaussianBlur(t,(0,0),.8)*5;d=(9+np.clip(lo/190,0,1.2)**1.5*46+t*(.4+lo/300))[...,None]*np.array([1.03,1.,1.02],'f4');P=np.clip(f*(1-a)+d*a,0,255).astype('u1')
P=heal(P,[[(1501,1037),(1537,1036),(1533,1070),(1501,1062)],[(970,627),(1000,633),(1044,680),(1042,692),(1027,694),(988,650)]]);P=heal(P,[[(1156,1166),(1200,1178),(1190,1218),(1172,1232),(1148,1230),(1158,1195)]],7,2.2);P=heal(P,[[(0,1470),(78,1486),(78,1512),(0,1506)]],5,1.);cv2.imwrite('driver-2-clean.png',P)
Q=cv2.imread('driver-3.png');Q=heal(Q,[[(1460,870),(1480,870),(1555,904),(1555,922),(1535,917),(1461,888)],[(832,1320),(845,1322),(860,1368),(858,1386),(844,1406),(830,1350)]],6);t=mask(Q.shape,[[(1828,1399),(1880,1409),(1869,1493),(1806,1473)]],1);dx,dy=-72,-30;src=np.roll(Q,(-dy,-dx),(0,1));a=cv2.GaussianBlur(t.astype('f4')/255,(0,0),1.6)[...,None];Q=np.clip(Q*(1-a)+src*a,0,255).astype('u1');cv2.imwrite('driver-3-clean.png',Q)
cv2.imwrite('z5.jpg',cv2.convertScaleAbs(cv2.resize(Q[1250:1536,1600:2100],None,fx=2.4,fy=2.4),alpha=1.4,beta=8))
a=cv2.resize(P[950:1350,1100:1760],None,fx=1.5,fy=1.5);b=cv2.resize(P[570:850,900:1340],(int(440*600/280*1.0),600));c=cv2.resize(Q[640:1500,660:2100],(a.shape[1]+b.shape[1],int(860*(a.shape[1]+b.shape[1])/1440)));cv2.imwrite('z.jpg',cv2.convertScaleAbs(np.vstack([np.hstack([a,b]),c]),alpha=1.3,beta=6))
cv2.imwrite('z4.jpg',cv2.resize(cv2.imread('driver-2.png')[1420:1536,0:420],None,fx=3,fy=3))
