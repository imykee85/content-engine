import numpy as np,cv2
D='/home/user/content-engine/Library/2026-12-26-eclipse-race-ad/car-sheet/';O='/tmp/claude-0/s/829650476408/scratchpad/f17/'
for name,f,box in (('green','rival-1-green.png',(2000,975,560,365)),('orange','rival-2-orange-black.png',(1960,1070,620,360))):
    im=cv2.imread(D+f);m=np.zeros(im.shape[:2],np.uint8);b=np.zeros((1,65));g=np.zeros((1,65))
    cv2.grabCut(im,m,box,b,g,6,cv2.GC_INIT_WITH_RECT)
    a=np.where((m==1)|(m==3),255,0).astype(np.uint8)
    n,l,st,_=cv2.connectedComponentsWithStats(a);a=((l==1+np.argmax(st[1:,4]))*255).astype(np.uint8)
    x,y,w,h=cv2.boundingRect(a);cv2.imwrite(O+name+'.png',np.dstack([im,cv2.GaussianBlur(a,(3,3),0)])[y:y+h,x:x+w])
    print(name,w,h)
