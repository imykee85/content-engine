"""The camera only: Escapement's act 5 (whip out of the picture, low run, rise and dive), its own curves and ramps, on our desk"""
import math
from mathutils import Vector as V,Matrix as M
import mesa
smooth=lambda x:(lambda x:x*x*(3-2*x))(max(0.,min(1.,x)))
def look(pos,tgt,up=V((0,0,1)),roll=0.):
    f=(V(tgt)-V(pos)).normalized();r=f.cross(V(up)).normalized();u=r.cross(f).normalized();return M((r,u,-f)).transposed()@M.Rotation(roll,3,'Z')
def cat(P,t):
    n=len(P);i=max(0,min(n-2,int(math.floor(t))));u=t-i;a,b,c,d=P[max(0,i-1)],P[i],P[i+1],P[min(n-1,i+2)];return .5*((2*b)+(-a+c)*u+(2*a-5*b+4*c-d)*u*u+(-a+3*b-3*c+d)*u**3)
K=lambda x,y,z:V(mesa.lap((x,y,z)))
# the run: along the keys, off the edge, between lens and can, past the drive and the mouse, through the headphones, up over the phone
KZ=.0168
B=[(1,K(-.150,.050,KZ+.030)),(7,K(-.105,.046,KZ+.016)),(14,K(-.045,.040,KZ+.0085)),(21,K(.020,.047,KZ+.0070)),(28,K(.085,.052,KZ+.0075)),(34,K(.145,.052,KZ+.0100)),(39,V((-.092,.126,.0225))),(44,V((-.040,.1175,.0125))),(50,V((.018,.088,.0100))),(57,V((.082,.034,.0095))),(64,V((.142,.044,.0105))),(71,V((.222,.082,.0260))),(77,V((.296,.128,.0410))),(82,V((.354,.105,.0420))),(87,V((.420,.062,.0410))),(91,V((.462,.036,.0560))),(95,V((.495,.022,.0820)))]
NB=90
def path():return[tuple(posB(1+i*.5)) for i in range(int((95-1)*2))]
def posB(f):
    for k in range(len(B)-1):
        if B[k][0]<=f<=B[k+1][0]:return cat([p for _,p in B],k+(f-B[k][0])/(B[k+1][0]-B[k][0]))
    return B[-1][1]
def shotA(f):                               # 40 frames: 1-9 the picture fills the frame, then the whip out
    c,n,up=mesa.screen_frame();L=22.;P0=c+n*(mesa.SCR[0]*L/36);E=V((.02,-.80,.545));T=V((.045,.045,.035));fh,fw=9,34
    if f<=fh:s=0.
    else:
        u=(f-fh)/(fw-fh);rp=min(1,u/.10);e=(1-2**(-7*u))/(1-2**-7);s=1+.04*(f-fw)/18 if u>=1 else e*(.35+.65*rp)+(1-(.35+.65*rp))*u*u
    sp=min(s,1.);mid=c+n*.52+V((0,0,.10));p=(1-sp)**2*P0+2*(1-sp)*sp*mid+sp**2*E;p=p+(T-p).normalized()*.05*smooth((f-24)/22) if f>24 else p
    t=c.lerp(T,smooth(sp*1.1));u_=up.lerp(V((0,0,1)),smooth(sp*1.4)).normalized();rl=math.radians(14)*math.sin(math.pi*sp)*(1-sp)*2.2;return p,look(p,t,u_,rl),L,36.,(c-p).length if f<16 else (V((-.03,.08,.03))-p).length,5.6 if f<=fh else 3.2
def shotB(f):                               # the low run, just above the surface, leaning into the bends
    p=posB(f);a=posB(min(95.,f+3.5));fw=(a-p).normalized();g=p+fw*.05+V((0,0,-.0105));c,n,up=mesa.phone_frame()
    # over the keys look a little further along; through the headphones lift the nose; then turn down onto the phone
    g=g.lerp(p+fw*.05+V((0,0,.004)),smooth((f-66)/7)*(1-smooth((f-75)/6)));g=g.lerp(c,smooth((f-75)/8)*.92)
    ac=posB(min(95.,f+1.5))-2*p+posB(max(1.,f-1.5));lat=ac.dot(V((-fw.y,fw.x,0)))/2.25;rl=max(-.38,min(.38,-lat*300))
    near=[(24,.050),(34,.075),(41,.070),(52,.055),(62,.060),(72,.085),(84,.10),(95,.09)];fd=near[0][1]
    for (a0,v0),(a1,v1) in zip(near[:-1],near[1:]):
        if a0<=f<=a1:fd=v0+(v1-v0)*smooth((f-a0)/(a1-a0))
        elif f>a1:fd=v1
    return p,look(p,g,V((0,0,1)),rl),15*8/36,8.,fd,4.0
def shotC(f):                               # 36 frames: rise over the phone, then accelerate down into its picture until it fills the frame
    c,n,up=mesa.phone_frame();L=26.;A=c+V((-.085,.060,.085));Bp=c+V((-.040,.012,.265));w=mesa.FILM[0];C=c+n*(w*L/36*.992)
    if f<=14:u=smooth((f-1)/13);mid=c+V((-.095,.030,.215));p=(1-u)**2*A+2*(1-u)*u*mid+u*u*Bp;t=c+V((0,0,0));U=V((0,0,1)).lerp(up,.35+.65*u).normalized();rl=.16*(1-u)
    else:u=min(1,(f-14)/21);uu=u**1.25;e=uu*uu*uu*(uu*(uu*6-15)+10);p=Bp.lerp(C,e);t=c;U=up;rl=0
    return p,look(p,t,U,rl),L,36.,(c-p).length,4.0
SH=dict(A=(shotA,40),B=(shotB,NB),C=(shotC,35))
