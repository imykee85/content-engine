"""The circuit, traced from stadium/07-morning-from-above.png and laid flat. plan.jpg pixels -> full picture (1600 wide) -> metres on the ground."""
import numpy as np
import os
try:from scipy.interpolate import splprep,splev
except ImportError:splprep=None                      # Blender's own Python: the loop is read from loop.npy
F=1600*24/36;CX,CY,HZ=800,452,186;P=np.arctan((CY-HZ)/F);H=92.
def ground(p):
    p=np.asarray(p,float);u=432+p[:,0]*752/1800;v=298.3+p[:,1]*752/1800;a=(v-CY)/F;d=P+np.arctan(a);y=H/np.tan(d);x=(u-CX)/F*H/np.sin(d)*np.cos(np.arctan(a));return np.stack([x,y],1)
def pixel(q):
    q=np.asarray(q,float);d=np.arctan2(H,q[:,1]);a=np.tan(d-P);v=CY+a*F;u=CX+q[:,0]*F*np.sin(d)/H/np.cos(np.arctan(a));return np.stack([(u-432)/752*1800,(v-298.3)/752*1800],1)
# the racing loop, up the left straight first
LOOP=[(262,960),(280,800),(300,640),(322,470),(340,330),(352,280),(385,248),(450,237),(530,238),(577,256),(590,290),(570,335),(545,375),(560,405),(620,422),(720,432),(830,428),(940,408),(1030,372),(1075,330),(1072,295),(1020,262),(950,232),(905,200),(905,165),(940,130),(990,95),(1060,68),(1140,60),(1210,68),(1243,95),(1225,140),(1205,180),(1230,205),(1310,228),(1400,248),(1440,285),(1420,335),(1370,385),(1290,430),(1180,470),(1060,500),(970,525),(925,560),(935,595),(970,632),(940,664),(850,682),(720,692),(630,703),(600,730),(630,762),(720,780),(860,785),(1000,797),(1100,832),(1135,880),(1095,935),(980,990),(820,1045),(660,1100),(520,1150),(400,1175),(310,1165),(262,1110),(254,1040)]
PIT=[(1020,1110),(1130,1070),(1270,990),(1360,900),(1440,780),(1510,690),(1590,560),(1670,440),(1700,375)]
def loop(step=2.):
    if splprep is None:q=np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'loop.npy'));return q,len(q)*1.
    g=ground(LOOP);t,_=splprep(np.vstack([g,g[:1]]).T,s=len(g)*1.2,per=1);u=np.linspace(0,1,8000);q=np.array(splev(u,t)).T;d=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))];n=int(d[-1]/step);s=np.linspace(0,d[-1],n,endpoint=False);return np.stack([np.interp(s,d,q[:,i]) for i in (0,1)],1),d[-1]
def curve(p,closed=False,n=24):
    """a smooth line through the points (centripetal Catmull-Rom)"""
    p=np.asarray(p,float);e=np.vstack([p[-1:],p,p[:2]]) if closed else np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]);o=[]
    for a,b,c,d in zip(e,e[1:],e[2:],e[3:]):
        t=[0.]
        for u,v in((a,b),(b,c),(c,d)):t.append(t[-1]+max(np.hypot(*(v-u)),1e-6)**.5)
        q=np.linspace(t[1],t[2],n,endpoint=False)[:,None];L=lambda x,y,i,j:(t[j]-q)/(t[j]-t[i])*x+(q-t[i])/(t[j]-t[i])*y
        A,B,C=L(a,b,0,1),L(b,c,1,2),L(c,d,2,3);A2,B2=L(A,B,0,2),L(B,C,1,3);o.append(L(A2,B2,1,2))
    o=np.concatenate(o);return np.vstack([o,o[:1] if closed else p[-1:]])
if __name__=='__main__':
    import cv2
    im=cv2.imread('plan.jpg');q,L=loop();print('length',round(L),'m');nx=np.roll(q,-1,0)-np.roll(q,1,0);nx/=np.hypot(*nx.T)[:,None];n=np.stack([nx[:,1],-nx[:,0]],1);k=np.unwrap(np.arctan2(nx[:,1],nx[:,0]));c=np.gradient(k)/2.;print('tightest radius',round(1/abs(c).max(),1))
    for w,col in((0,(0,255,255)),(5.5,(255,0,255)),(-5.5,(255,0,255))):cv2.polylines(im,[np.int32(pixel(q+n*w))],True,col,2,cv2.LINE_AA)
    for i in range(0,len(q),50):p=np.int32(pixel(q[i:i+1]))[0];cv2.putText(im,str(i*2),tuple(int(v) for v in p),0,.7,(255,255,255),3);cv2.putText(im,str(i*2),tuple(int(v) for v in p),0,.7,(0,0,255),2)
    cv2.imwrite('trace.jpg',im)
