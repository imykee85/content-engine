import cv2,numpy as np,sys,os,glob
import importlib.util as u
from PIL import Image,ImageDraw,ImageFont
sys.argv=['x','a','b'];sp=u.spec_from_file_location('f','finish_film.py');m=u.module_from_spec(sp);sp.loader.exec_module(m)
E='/home/user/content-engine/Library/2026-12-26-eclipse-race-ad/';UP='/root/.claude/uploads/9f2c49b9-a18b-53c1-bc62-a1b78d1a254c/'
os.makedirs('bd',exist_ok=True)
# 29: cars on the approved picture, last smoke parting round the lens
bg=cv2.imread(E+'stadium/07-morning-from-above.png').astype('f4');a=cv2.imread('aer.png',-1).astype('f4');al=a[...,3]/255;solid=(al>.97).astype('u1');inner=cv2.erode(solid,np.ones((3,3),'u1'));col=a[...,:3].copy();edge=(al>.03)&(inner==0);blur=cv2.blur(a[...,:3]*inner[...,None],(7,7))/np.maximum(cv2.blur(inner.astype('f4'),(7,7)),1e-3)[...,None];lum=a[...,:3].mean(2);fix=edge&(lum>60);col[fix]=np.where((cv2.blur(inner.astype('f4'),(7,7))>.02)[...,None],blur,col)[fix];r=bg*(1-al[...,None])+col*al[...,None]
h,w=r.shape[:2];rng=np.random.default_rng(5);n=sum(cv2.resize(rng.normal(0,1,(int(9*s*h/w)+2,9*s)).astype('f4'),(w,h),interpolation=cv2.INTER_CUBIC)/s**.9 for s in(1,2,4,8,16));n=(n-n.min())/(n.max()-n.min());y,x=np.mgrid[0:h,0:w].astype('f4');d=np.hypot((x/w-.5)/.62,(y/h-.60)/.66);k=np.clip((d-.72+(n-.5)*1.1)/.42,0,1);k=k*k*(3-2*k)*.93;r=r*(1-k[...,None])+np.array([226,236,245],'f4')*k[...,None]
cv2.imwrite('bd/29.jpg',cv2.resize(np.clip(r,0,255).astype('u1'),(1280,722),interpolation=cv2.INTER_AREA)[:720],[1,95])
def g(src,n,crop=None,up=.9):
    i=cv2.imread(src);i=cv2.resize(i,(1280,720),interpolation=cv2.INTER_CUBIC)
    if crop:z,cx,cy=crop;W,H=int(1280/z),int(720/z);x0=int(min(max(cx*1280-W/2,0),1280-W));y0=int(min(max(cy*720-H/2,0),720-H));i=cv2.resize(i[y0:y0+H,x0:x0+W],(1280,720),interpolation=cv2.INTER_CUBIC)
    cv2.imwrite('bd/_t.png',(np.clip((i/255.)**up,0,1)*255).astype('u1'));m.track('bd/_t.png',f'bd/{n}.jpg',int(n))
g('r3/0610.png','30');g('r1/0650.png','32',(1.12,.6,.5));g('r3/0690.png','33');g('r1/0730.png','34');g('r3/0810.png','35');g('r1/0770.png','36');g('r3/0850.png','37',(1.22,.52,.56))
cv2.imwrite('bd/31.jpg',cv2.resize(cv2.imread(E+'cockpit/01-driver-view.png'),(1280,720),interpolation=cv2.INTER_AREA));cv2.imwrite('bd/38.jpg',cv2.resize(cv2.imread('d2.png'),(1280,720),interpolation=cv2.INTER_CUBIC))
R={'30':'0b81cf09','32':'3be0f4f1','33':'7c22ecae','34':'a462b056','35':'a89f3f65','36':'0752efac','37':'adbe669f'}
T={'29':('Out of the smoke','Whole stadium from the air. They are still racing.'),'30':('Match cut: kerb','Green leads into the hairpin. You are on its tail.'),'31':("Driver's view",'Both hands on the wheel, green right ahead.'),'32':('Green goes wide','Brakes glowing red. You take the inside.'),'33':('Past green','Side on, crowd in streaks.'),'34':('Hunting orange','Tilted, right behind your back wheel.'),'35':('Side by side','Orange half a car ahead. Your floor throws sparks.'),'36':('Nose in front','Between the two cars, wheels almost touching.'),'37':('You win','Time slows on the line, then freezes.'),'38':('The displacement','Whip back: it was on your laptop, on our desk.')}
f=ImageFont.truetype('Inter-Bold.otf',30);f2=ImageFont.truetype('Inter-Bold.otf',21);w,h=880,495;pad=26;cap=92;C=Image.new('RGB',(2*w+3*pad,5*(h+cap)+pad),(14,14,16));D=ImageDraw.Draw(C)
for j,k in enumerate(T):
    x=pad+(j%2)*(w+pad);y=pad+(j//2)*(h+cap);C.paste(Image.open(f'bd/{k}.jpg').resize((w,h),Image.LANCZOS),(x,y))
    if k in R:q=Image.open(UP+R[k]+'-image.jpg').convert('RGB');q=q.resize((int(q.width*170/q.height),170),Image.LANCZOS);C.paste(Image.new('RGB',(q.width+4,174),(255,255,255)),(x+w-q.width-14,y+10));C.paste(q,(x+w-q.width-12,y+12))
    D.text((x,y+h+10),f'{k}  {T[k][0]}',font=f,fill=(255,255,255));D.text((x,y+h+48),T[k][1],font=f2,fill=(165,165,172))
C.save('board.jpg',quality=92);print(C.size)
