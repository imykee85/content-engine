"""grade the stills like the launch (finish.py) and lay out the sheet"""
import cv2,os,sys,numpy as np
sys.argv=['x','fin','fin_g'];import importlib.util as u;sp=u.spec_from_file_location('f','finish_film.py');m=u.module_from_spec(sp);sp.loader.exec_module(m)
N={366:'19',379:'19a',392:'20',408:'21',428:'22',457:'23',463:'24',486:'25',504:'26',533:'27',545:'28'};os.makedirs('fin_g',exist_ok=True);I=[]
for f,n in N.items():
    p=f'fin/{f:04d}.png'
    if not os.path.exists(p):continue
    o=f'fin_g/frame-{n}.jpg';
    if f in(504,533):cv2.imwrite('_g.png',(np.clip((cv2.imread(p).astype('f4')/255)**.80,0,1)*255).astype('u1'));p='_g.png'          # lift the shaded foreground
    m.track(p,o,f)
    if f==545:w=np.full((720,1280,3),(226,236,245),'f4')+cv2.GaussianBlur(np.random.default_rng(1).normal(0,1,(720,1280)).astype('f4'),(0,0),.6)[...,None]*3;cv2.imwrite(o,np.clip(w,0,255).astype('u1'),[1,96])   # the lens never darkens pure white
    i=cv2.resize(cv2.imread(o),(900,506),interpolation=cv2.INTER_AREA);cv2.rectangle(i,(0,0),(20+26*len(n),44),(0,0,0),-1);cv2.putText(i,n,(10,32),0,1,(255,255,255),2,cv2.LINE_AA);I.append(i)
while len(I)%2:I.append(I[0]*0)
cv2.imwrite('sheet.jpg',np.vstack([np.hstack(I[k:k+2]) for k in range(0,len(I),2)]),[1,90]);print(len(os.listdir('fin_g')))
