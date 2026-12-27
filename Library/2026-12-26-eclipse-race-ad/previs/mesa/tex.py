"""pictures printed on the desk's things: key letters, notebook pages, prints, swatches, ruler, notes"""
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np,random,os
os.makedirs('tex',exist_ok=True);F=lambda s:ImageFont.truetype('Inter-Bold.otf',s);R=random.Random(4)
# ---------- keyboard: rows of (label, width); 1 unit = 19 mm. keys.npy: x,y,w,h in metres from the block's middle
rows=[[('esc',1.5)]+[('',1)]*12+[('',1)],[('` ~',1)]+[(c,1) for c in'1234567890-=']+[('delete',1.5)],[('tab',1.5)]+[(c,1) for c in'QWERTYUIOP[]']+[('\\',1)],[('caps lock',1.75)]+[(c,1) for c in"ASDFGHJKL;'"]+[('return',1.75)],[('shift',2.25)]+[(c,1) for c in'ZXCVBNM,./']+[('shift',2.25)],[('fn',1),('control',1),('option',1),('command',1.25),('',5),('command',1.25),('option',1),('',1),('',1),('',1)]]
U=.0190;G=.0027;K=[];S=8000;W,H=14.5*U,6*U;im=Image.new('L',(int(W*S),int(H*S)),0);d=ImageDraw.Draw(im)
for r,row in enumerate(rows):
    x=0;tot=sum(w for _,w in row);sc=14.5/tot
    for l,w in row:
        w*=sc;kx,ky=x*U-W/2+w*U/2,H/2-(r+.5)*U;K.append((kx,ky,w*U-G,U-G));cx,cy=(kx+W/2)*S,(H/2-ky)*S
        if l:
            if len(l)<=1:d.text((cx,cy),l,font=F(46),fill=235,anchor='mm')
            else:d.text((cx-(w*U-G)*S/2+14,cy+(U-G)*S/2-14),l,font=F(23),fill=215,anchor='ls')
            if r==1 and l in'1234567890':d.text((cx,cy),l,font=F(46),fill=235,anchor='mm')
        elif r==0:d.ellipse([cx-9,cy-9,cx+9,cy+9],outline=190,width=4)
        x+=w
im.filter(ImageFilter.GaussianBlur(.7)).save('tex/keys.png');np.save('tex/keys.npy',np.array(K))
# ---------- notebook: the circuit in pencil, notes as scribbles
def scrib(d,x,y,w,c=(70,70,76),n=1,lh=26):
    for i in range(n):
        p=[];q=x
        while q<x+w*(1 if i<n-1 else R.uniform(.4,.9)):p.append((q,y+i*lh+R.uniform(-6,6)));q+=R.uniform(3,8)
        d.line(p,fill=c,width=3,joint='curve')
L=np.load('loop.npy');L=(L-L.mean(0));L=L/np.abs(L).max()
def page(n,side):
    a=Image.new('RGB',(1100,1500),(214,204,184));d=ImageDraw.Draw(a)
    for y in range(70,1480,44):d.line([(50,y),(1050,y)],fill=(196,190,178),width=2)
    if side==0:
        for k in range(3):
            pts=[(560+(p[0])*(430)*1.6+R.uniform(-3,3)+k*3,770-p[1]*520+R.uniform(-3,3)) for p in L[::9]];d.line(pts+pts[:1],fill=(52,52,58),width=5-k,joint='curve')
        pts=[(560+(p[0])*430*1.6*1.0+26,770-p[1]*520+16) for p in L[::9]];d.line(pts+pts[:1],fill=(120,118,118),width=2)
        for x,y,w,m in((90,120,330,2),(720,210,260,3),(80,1290,420,3),(760,1130,240,2)):scrib(d,x,y,w,n=m)
        d.ellipse([300,1040,420,1150],outline=(176,30,30),width=6);d.line([(415,1070),(560,1000)],fill=(176,30,30),width=6)
    else:
        for y in(130,480,830,1180):
            d.rectangle([90,y,560,y+264],outline=(60,60,66),width=5);scrib(d,610,y+40,380,n=5,lh=44)
        d.line([(120,340),(330,260),(540,300)],fill=(60,60,66),width=5);d.ellipse([200,560,330,690],outline=(60,60,66),width=5);d.ellipse([390,590,480,680],outline=(60,60,66),width=5);d.line([(100,1010),(550,930)],fill=(60,60,66),width=5);d.arc([200,1220,480,1500],180,360,fill=(60,60,66),width=6)
    n_=np.random.default_rng(side).normal(0,3,(1500,1100,1));Image.fromarray(np.clip(np.asarray(a)+n_,0,255).astype('u1')).save(n)
page('tex/page0.png',0);page('tex/page1.png',1)
# ---------- prints of our own film, white border
J='/home/user/content-engine/Library/2026-12-26-eclipse-race-ad/';src=[J+'previs/drawn/frame-24.jpg','../chase/bd/29.jpg','../chase/bd/34.jpg','../chase/bd/35.jpg','../chase/done/0410.jpg','../chase/done/0366.jpg','../film/done/0300.jpg']
for i,s in enumerate(src):
    a=Image.open(s).convert('RGB').resize((1200,675),Image.LANCZOS);b=Image.new('RGB',(1280,755),(226,222,214));b.paste(a,(40,40));b.save(f'tex/print{i}.jpg',quality=93)
# ---------- colour cards, ruler, sticky notes, card label
pal=[[(128,20,22),(166,36,32),(196,72,56),(214,128,100)],[(150,56,24),(196,92,40),(216,132,74),(228,176,130)],[(70,70,74),(108,108,112),(150,148,146),(192,188,182)],[(150,140,90),(180,168,116),(200,190,150),(216,210,184)],[(34,48,58),(56,78,92),(96,120,132),(150,166,172)]]
for i,p in enumerate(pal):
    a=Image.new('RGB',(400,900),(232,229,222));d=ImageDraw.Draw(a)
    for j,c in enumerate(p):d.rectangle([24,24+j*200,376,24+j*200+180],fill=c)
    scrib(d,40,860,180);a.save(f'tex/sw{i}.png')
a=Image.new('RGB',(3000,300),(150,152,154));d=ImageDraw.Draw(a)
for i in range(301):h=110 if i%10==0 else 75 if i%5==0 else 48;d.line([(i*10,0),(i*10,h)],fill=(24,24,26),width=2)
for i in range(1,30):d.text((i*100,118),str(i),font=F(38),fill=(24,24,26),anchor='mt')
a.save('tex/ruler.png')
for n,c in(('y',(222,196,48)),('r',(206,54,58))):
    a=Image.new('RGB',(500,500),c);d=ImageDraw.Draw(a);scrib(d,60,120,360,(40,36,40),4,70);a.save(f'tex/note_{n}.png')
print('ok',len(K))
