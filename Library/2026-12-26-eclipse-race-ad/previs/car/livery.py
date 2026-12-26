"""Sharp livery traced from the car sheet, baked on the skin's own grid coordinates."""
import os,numpy as np,cv2
HERE=os.path.dirname(os.path.abspath(__file__))
from PIL import Image,ImageDraw,ImageFont
from shape import Field2D
K=2.6;INT='/usr/share/fonts/opentype/inter/Inter-Bold.otf'
RED=(176,5,9);WHT=(236,236,236);BLK=(5,5,7)
def chaikin(p,closed=True,it=3):
    p=np.asarray(p,float)
    for _ in range(it):
        if closed:q=np.roll(p,-1,0);p=np.stack([p*.8+q*.2,p*.2+q*.8],1).reshape(-1,2)
        else:
            q=np.stack([p[:-1]*.75+p[1:]*.25,p[:-1]*.25+p[1:]*.75],1).reshape(-1,2);p=np.vstack([p[:1],q,p[-1:]])
    return p
class Art:
    def __init__(s,box): s.o=np.array(box[:2],float);s.w,s.h=int((box[2]-box[0])*K),int((box[3]-box[1])*K);s.im=Image.new('RGB',(s.w,s.h),BLK);s.d=ImageDraw.Draw(s.im)
    def T(s,p): return [tuple(q) for q in (np.asarray(p,float)-s.o)*K]
    def poly(s,p,c,it=0): s.d.polygon(s.T(chaikin(p,True,it) if it else p),fill=c)
    def line(s,p,w,c,it=3):
        q=chaikin(p,False,it) if it else np.asarray(p,float);t=np.gradient(q,axis=0);t/=np.linalg.norm(t,axis=1)[:,None]+1e-9;n=np.stack([-t[:,1],t[:,0]],1)*w/2;s.d.polygon(s.T(np.vstack([q+n,(q-n)[::-1]])),fill=c)
    def stamp(s,rgba,cx,cy,w,rot=0,flip=False):
        r=w*K/rgba.width;g=rgba.resize((int(w*K),max(1,int(rgba.height*r))),Image.LANCZOS)
        if rot:g=g.rotate(rot,expand=True,resample=Image.BICUBIC)
        if flip:g=g.transpose(Image.FLIP_LEFT_RIGHT)
        s.im.paste(g,(int((cx-s.o[0])*K-g.width/2),int((cy-s.o[1])*K-g.height/2)),g)
def text(t,c=WHT):
    f=ImageFont.truetype(INT,420);L=Image.new('L',(2600,700));ImageDraw.Draw(L).text((60,60),t,font=f,fill=255);L=L.crop(L.getbbox());o=Image.new('RGBA',L.size,c+(255,));o.putalpha(L);return o
def logo():
    a=np.array(Image.open(HERE+'/../../references/eclipse-logo.png').convert('RGB'));a=a[444-240:444+240,451-240:451+240].astype(float);al=a.max(2);al=np.clip(al/235,0,1);rgb=np.clip(a/np.maximum(al,.02)[...,None],0,255);o=np.dstack([rgb,al*255]).astype('u1');return Image.fromarray(o,'RGBA').resize((1200,1200),Image.LANCZOS)
def side_art(left):
    a=Art((150,420,2450,1050))
    a.poly([(500,560),(520,577),(600,606),(690,647),(800,655),(952,671),(905,606),(868,540),(700,500),(560,500)],RED)
    a.line([(850,540),(880,585),(920,626),(975,680)],22,WHT)
    a.poly([(690,640),(700,656),(845,662),(872,688),(990,816),(795,779),(700,760),(600,700)],RED)
    a.line([(690,763),(795,784),(1000,822)],16,WHT,0)
    a.poly([(955,765),(1120,756),(1250,776),(1268,802),(1395,892),(1520,908),(1590,915),(1640,893),(1690,806),(1760,812),(1760,900),(1640,933),(1400,926),(1230,900),(1060,860),(985,816)],RED,1)
    a.poly([(1250,794),(1275,786),(1428,786),(1322,800),(1530,910),(1392,896)],WHT)
    a.poly([(1612,600),(1620,638),(1700,672),(1716,700),(1712,745),(1765,765),(1800,1000),(2100,1000),(2190,890),(2196,850),(2172,790),(2128,722),(2062,664),(1980,600)],RED)
    a.line([(2040,640),(2075,672),(2130,722),(2174,790),(2197,850),(2192,900)],14,WHT)
    a.poly([(2085,800),(2198,846),(2198,860),(2085,820)],WHT)
    a.poly([(300,788),(420,828),(420,884),(322,846)],RED)
    # number panel
    q=np.array([(1520,689),(1642,698),(1629,804),(1508,790)],float);a.poly(q,RED);u=np.array([0,7]);a.poly([q[0],q[1],q[1]+u,q[0]+u],WHT);a.poly([q[3]-u,q[2]-u,q[2],q[3]],WHT)
    a.stamp(text('1'),1576,745,27,-6,left)
    a.stamp(text('Eclipse'),1311,711,330,-6.6,left);a.stamp(text('Eclipse'),1014,565,82,-1,left);a.stamp(text('Eclipse',(196,196,198)),916,884,168,-2,left)
    return a
def top_art(left):
    a=Art((250,150,2300,735))                            # centre line at 717; drawn as the upper half
    a.poly([(1560,380),(1580,250),(1800,200),(1980,250),(2060,380),(2010,372),(1890,352),(1660,350),(1610,402)],RED)
    a.poly([(1585,400),(1610,402),(1905,455),(1990,490),(2065,540),(2092,585),(1990,535),(1800,475),(1635,425)],RED)
    a.poly([(1868,352),(1908,352),(1994,492),(1905,458),(1880,400)],RED)
    a.poly([(1618,402),(1662,356),(1836,355),(1884,398),(1908,452),(1800,432)],BLK)
    a.line([(1604,404),(1660,352),(1890,352)],7,WHT,0);a.line([(1886,350),(1992,496)],7,WHT,0);a.line([(1612,402),(1905,455)],7,WHT,0)
    a.line([(1628,426),(1800,477),(1960,524),(2090,586)],8,WHT)
    a.poly([(468,448),(600,320),(640,200),(960,200),(945,330),(850,400),(770,480),(735,497),(690,493)],RED)
    a.line([(392,435),(705,499),(745,497),(775,470),(835,392),(875,355),(960,318)],12,WHT)
    a.poly([(655,594),(752,594),(792,560),(900,490),(1045,445),(1045,430),(900,466),(760,520),(700,552)],RED)
    a.line([(650,594),(745,514)],7,WHT,0);a.line([(772,588),(800,552),(850,530),(918,504)],7,WHT);a.line([(775,585),(980,549)],7,WHT,0)
    a.stamp(logo(),505,562,140,0,left)
    return a
def centre_art():
    a=Art((250,560,2300,874));lg=logo().rotate(90)
    a.stamp(lg,1925,717,160);n=text('1').rotate(90,expand=True);a.stamp(n,2048,717,74);return a
def front_art():
    a=Art((-200,0,200,200));a.stamp(text('Eclipse'),0,100,74);return a          # 410 px per metre, z = .29 at y 100
def bake(left,TW=4200,TH=9000):
    d=np.load('skin.npz');P,N=d['P'],d['N'];a,b=P.shape[:2]
    U=np.linspace(0,a-1,TH,dtype='f4');W=np.linspace(0,b-1,TW,dtype='f4');out=np.zeros((TH,TW,3),'u1')
    sd,tp,ce,fr=[np.array(q.im) for q in (side_art(left),top_art(left),centre_art(),front_art())]
    Pf=P.astype('f4');Nf=N.astype('f4')
    for i0 in range(0,TH,1500):
        uu=U[i0:i0+1500];mw,mu=np.meshgrid(W,uu);p=np.dstack([cv2.remap(Pf[...,c],mw,mu,cv2.INTER_LINEAR) for c in range(3)]);nz=cv2.remap(Nf[...,2],mw,mu,cv2.INTER_LINEAR);ny=cv2.remap(Nf[...,1],mw,mu,cv2.INTER_LINEAR)
        X,Y,Z=p[...,0],p[...,1],p[...,2]
        g=lambda im,o,px,py:cv2.remap(im,((px-o[0])*K-.5).astype('f4'),((py-o[1])*K-.5).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        S_=g(sd,(150,420),1262.5+485.6*Y,993-485.6*Z);py=717-439*X/1.06;T_=g(tp,(250,150),322+439*(Y+2.054),py)
        sx=X*(-1 if left else 1);C=g(ce,(250,560),322+439*(Y+2.054),717+439*sx)
        F=g(fr,(-200,0),-410*sx,100-410*(Z-.292))
        t=(nz>.60)&(X<.93);o=np.where(t[...,None],T_,S_)
        pl=(np.abs(Y+.51)<.125)&(np.abs(Z-.88)<.04)&(X>.3);o=np.where(pl[...,None],np.maximum(S_,T_),o)
        cen=(X<.26)&(Y>1.3)&(nz>.3);o=np.where(cen[...,None],C,o);fc=(X<.25)&(Y>1.95)&(Z<.36);o=np.where(fc[...,None],F,o);o=np.where((Y>1.95)[...,None]&(ny>.75)[...,None]&~fc[...,None],np.array(BLK,'u1'),o)
        out[i0:i0+1500]=o
    return out
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor as E
    with E(2) as e:
        for n,o in zip('RL',e.map(bake,(False,True))): cv2.imwrite(f'liv_{n}.png',o[::-1][...,::-1])     # image rows run top-down, uv v runs up
    side_art(False).im.resize((1495,410)).save('a1.png');top_art(False).im.resize((1495,426)).save('a2.png');centre_art().im.resize((1495,229)).save('a3.png')
