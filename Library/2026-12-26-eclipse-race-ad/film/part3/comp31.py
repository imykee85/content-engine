"""31: the approved driver's view with the real race behind the glass and in the mirror. comp31.py <dir V/R raw> <out dir> <first film frame>"""
import cv2,numpy as np,sys,os,math
import importlib.util as u
A=sys.argv[1:];sys.argv=['x','a','b'];sp=u.spec_from_file_location('f','finish_film.py');m=u.module_from_spec(sp);sp.loader.exec_module(m)
E='/home/user/content-engine/Library/2026-12-26-eclipse-race-ad/cockpit/01-driver-view.png';P=cv2.resize(cv2.imread(E),(1280,723),interpolation=cv2.INTER_AREA)[:720].astype('f4')
S=1280/2576.;K=4
def poly(m_,p,v):cv2.fillPoly(m_,[np.int32(np.array(p,float)*S*K)],v)
def smooth(p,n=8):
    p=np.array(p,float);o=[]
    for i in range(len(p)-1):
        a,b,c,d=p[max(0,i-1)],p[i],p[i+1],p[min(len(p)-1,i+2)]
        for t in np.linspace(0,1,n,endpoint=False):o.append(.5*(2*b+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    return[tuple(q) for q in o]+[tuple(p[-1])]
G=np.zeros((720*K,1280*K),'u1')
left=smooth([(527,648),(500,618),(470,560),(440,480),(410,380),(386,270),(374,180),(377,120),(392,72),(425,56),(470,57),(560,68),(700,92),(850,116),(1000,138),(1200,160),(1340,172),(1392,186),(1418,214)])
top=left+[(1430,196),(1870,196),(1880,192)]+smooth([(1880,192),(2000,190),(2200,182),(2400,170),(2576,158)])+[(2600,156),(2600,540)]
right=smooth([(2576,548),(2548,600),(2500,652),(2440,686),(2400,697),(2345,701)])
fr=smooth([(2345,701),(2250,670),(2150,648),(2050,638),(1950,641),(1840,655)]);bon=[(1440,652),(1300,646),(1190,642)]
wheel=smooth([(1190,652),(1120,622),(1060,604),(960,595),(880,598),(780,613),(745,622)]);lf=smooth([(745,618),(700,611),(620,612),(560,626),(527,648)])
poly(G,top+right+fr+bon+wheel+lf,255)
poly(G,[(0,58),(38,108),(68,160),(135,312),(205,455),(262,556),(301,642),(290,700),(289,738),(243,745),(206,702),(150,668),(62,650),(30,642),(32,600),(18,560),(0,542)],255)
MO=smooth([(1411,240),(1418,208),(1450,194),(1640,191),(1840,193),(1868,214),(1874,245),(1856,284),(1806,309),(1660,322),(1500,313),(1440,291),(1415,262),(1411,240)]);poly(G,MO,0);poly(G,[(1590,318),(1680,316),(1650,338),(1610,338)],0);poly(G,[(1400,160),(1890,160),(1850,200),(1440,200)],0)
MI=np.zeros_like(G);poly(MI,smooth([(1423,240),(1430,216),(1455,206),(1640,203),(1836,205),(1858,219),(1862,245),(1846,276),(1800,298),(1660,311),(1505,302),(1448,281),(1427,260),(1423,240)]),255)
G=cv2.GaussianBlur(cv2.resize(G,(1280,720),interpolation=cv2.INTER_AREA).astype('f4')/255,(0,0),.6)[...,None];MI=cv2.resize(MI,(1280,720),interpolation=cv2.INTER_AREA).astype('f4')[...,None]/255
yy,xx=np.mgrid[0:720,0:1280].astype('f4');sx,sy=1905*S,150*S;d=np.hypot(xx-sx,(yy-sy)*1.1)
flare=(np.exp(-(d/95)**2)*.50+np.exp(-(d/260)**1.4)*.17)[...,None]*np.array([120,190,255],'f4')
def one(n,V,R,o):
    v=cv2.imread(V);t=o+'.v.png';cv2.imwrite(t,(np.clip((v/255.)**1.0,0,1)*255).astype('u1'));m.track(t,t+'.jpg',n);v=cv2.imread(t+'.jpg').astype('f4');os.remove(t);os.remove(t+'.jpg');v=cv2.resize(v,(1280,720),interpolation=cv2.INTER_CUBIC)
    v=v+(255-v)*np.clip(flare/255,0,1)*1.0                                  # the low sun, as in the picture
    c=P*(1+.035*math.sin(n*.9)*math.sin(n*.31))                             # light flickers softly over the dashboard as the stands go by
    a=c*(1-G)+v*G;x0,x1,y0,y1=[int(q*S) for q in(1418,1868,198,316)]
    r=cv2.imread(R)[:,::-1].astype('f4');h=int((x1-x0)*r.shape[0]/r.shape[1]);r=cv2.resize(r,(x1-x0,h),interpolation=cv2.INTER_AREA);c0=int(h*.47-(y1-y0)/2);r=r[max(0,c0):max(0,c0)+(y1-y0)];q=a.copy();q[y0:y0+r.shape[0],x0:x1]=np.clip((r/255)**.85*225,0,255);a=a*(1-MI)+q*MI
    cv2.imwrite(o,np.clip(a,0,255).astype('u1'),[1,97])
if __name__=='__main__':
    src,dst,F0=A[0],A[1],int(A[2]);os.makedirs(dst,exist_ok=True)
    for f in range(901,937):
        if os.path.exists(f'{src}/{f:04d}.png'):
            rr=f'{src}/{f+50:04d}.png';one(F0+f-901,f'{src}/{f:04d}.png',rr if os.path.exists(rr) else f'{src}/0951.png',f'{dst}/{F0+f-901:04d}.jpg')
