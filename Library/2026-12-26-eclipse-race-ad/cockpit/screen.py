import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
W,H=2000,1030;F=lambda s:ImageFont.truetype('../film/Inter-Bold.otf',s)
im=Image.new('RGB',(W,H));y=np.linspace(0,1,H)[:,None,None];x=np.linspace(0,1,W)[None,:,None];im=Image.fromarray(np.uint8(np.clip(np.array([24,30,38])*(1-.45*y)*(1-.25*x),0,255)));d=ImageDraw.Draw(im)
cx,cy,R=W/2,1420,1260;n=14;a0,a1=-41,41
for i in range(n):
    b=a0+(a1-a0)*i/n+.35;e=a0+(a1-a0)*(i+1)/n-.35;on=i<12;red=i>=10;c=((216,24,32)if red else(214,222,224))if on else(70,16,20)
    q=[(cx+r*np.sin(np.radians(t)),cy-r*np.cos(np.radians(t)))for r,ts in((R,np.linspace(b,e,12)),(R-105,np.linspace(e,b,12)))for t in ts];d.polygon(q,fill=c)
d.text((cx,630),'284',font=F(390),fill=(243,245,246),anchor='mm');d.text((cx,880),'KM/H',font=F(84),fill=(150,160,168),anchor='mm')
d.text((1690,665),'6',font=F(210),fill=(226,40,46),anchor='mm');d.text((1690,825),'GEAR',font=F(64),fill=(150,160,168),anchor='mm')
s=cv2.cvtColor(np.array(im),cv2.COLOR_RGB2BGR).astype(np.float32)
im=cv2.imread('pov2.png').astype(np.float32);off=np.array([876,710]);Q=np.float32([(188,164),(1168,180),(1150,706),(160,664)])/4+off;S=6
o=(860,700,460,230) # work area, 6 times larger for smooth edges
M=cv2.getPerspectiveTransform(np.float32([(0,0),(W,0),(W,H),(0,H)]),((Q-np.float32(o[:2]))*S).astype(np.float32));w=cv2.warpPerspective(s,M,(o[2]*S,o[3]*S),flags=cv2.INTER_AREA);m=cv2.warpPerspective(np.ones((H,W),np.float32),M,(o[2]*S,o[3]*S))
w=cv2.resize(w,(o[2],o[3]),interpolation=cv2.INTER_AREA);m=cv2.resize(m,(o[2],o[3]),interpolation=cv2.INTER_AREA)[...,None];w=cv2.GaussianBlur(w,(0,0),.55);w+=cv2.GaussianBlur(w,(0,0),5)*.10+cv2.GaussianBlur(np.random.default_rng(1).normal(0,1,w.shape[:2]).astype(np.float32),(0,0),.7)[...,None]*2.2
r=im[o[1]:o[1]+o[3],o[0]:o[0]+o[2]];r[:]=r*(1-m)+np.minimum(w,250)*m;im=np.clip(im,0,255).astype(np.uint8);cv2.imwrite('pov3.png',im);cv2.imwrite('s.png',cv2.resize(im[710:922,876:1209],None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC))
