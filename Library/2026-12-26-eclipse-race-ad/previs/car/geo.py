"""Eclipse race car body: one smooth measured surface r(theta, v), then cut into panels by scalar fields.
Metres. +Y forward, +X the car's right, Z up. Wheelbase 2.70."""
import numpy as np
from scipy.interpolate import PchipInterpolator as PC, CubicSpline as CS
from scipy.ndimage import gaussian_filter1d as G1, gaussian_filter as GF, distance_transform_edt as EDT
def tab(s): return np.array([[float(q) for q in l.split()] for l in s.strip().splitlines()])
# v, half width, sill z, mid x scale, crown x, crown z, inner x, inner z, centre z
A=tab("""
-2.10 .80 .30 .99 .62 .690 .32 .690 .690
-1.95 .88 .20 .99 .70 .755 .36 .715 .705
-1.75 .94 .15 1.0 .74 .815 .38 .735 .720
-1.50 .975 .13 1.0 .76 .858 .40 .752 .735
-1.30 .98 .12 1.0 .765 .871 .42 .760 .740
-1.05 .972 .11 1.0 .77 .860 .44 .765 .745
-.75 .952 .105 1.0 .78 .815 .48 .765 .745
-.40 .932 .10 1.0 .78 .782 .50 .755 .74
.00 .925 .10 1.0 .78 .765 .50 .745 .73
.40 .932 .10 1.0 .78 .752 .50 .735 .73
.75 .955 .10 1.0 .77 .748 .50 .725 .73
1.05 .975 .11 1.0 .76 .755 .48 .715 .725
1.30 .98 .12 1.0 .75 .757 .46 .700 .712
1.50 .975 .13 1.0 .74 .735 .44 .668 .682
1.70 .955 .14 1.0 .71 .682 .42 .612 .628
1.88 .91 .15 1.0 .66 .575 .40 .515 .528
2.00 .85 .155 1.0 .60 .470 .36 .430 .440
2.08 .79 .16 1.0 .54 .395 .33 .372 .380
2.15 .72 .17 1.0 .47 .335 .29 .328 .332
""")
# cabin / teardrop: v, half width at the base, roof height
B=tab("""
-2.10 .17 .60
-1.95 .21 .67
-1.75 .25 .745
-1.55 .30 .805
-1.30 .37 .870
-1.00 .475 .940
-.73 .585 .990
-.54 .655 1.030
-.335 .70 1.068
-.13 .73 1.091
.057 .742 1.098
.283 .738 1.085
.448 .725 1.055
.571 .705 1.018
.695 .69 .974
.90 .605 .893
1.107 .48 .800
1.23 .39 .738
1.40 .26 .64
1.60 .15 .52
""")
NV,NT=900,420
v=np.linspace(-2.10,2.15,NV)
Zc=G1(np.interp(v,[-2.2,.9,1.5,1.9,2.15],[.42,.42,.40,.32,.275]),30,mode='nearest')
th=np.linspace(-np.pi/2,np.pi/2,NT)      # -90 = floor centre, 0 = side, +90 = roof centre (right half)
def col(T,i,s=14): return G1(PC(T[:,0],T[:,i],extrapolate=True)(np.clip(v,T[0,0],T[-1,0])),s,mode='nearest')
def bodyA():
    w,zb,mx,cx,cz,ix,iz,zt=[col(A,i) for i in range(1,9)]
    R=np.zeros((NV,NT))
    for i in range(NV):
        Z0=Zc[i];zs=cz[i]-np.interp(cz[i],[.37,.7],[.045,.105]);zm=np.interp(cz[i],[.37,.6],[.24,.42])
        P=np.array([(q,zb[i]) for q in np.linspace(0,w[i]-.10,24)]+[(w[i]-.022,zb[i]+.045),(w[i]*mx[i],zb[i]+(zm-zb[i])*.55),(w[i],zm),
                    (w[i]-.012,zm+(zs-zm)*.6),(w[i]-.055,zs+.03),(cx[i]+.06,cz[i]-.022),(cx[i],cz[i]),(ix[i]+.12,(iz[i]+cz[i])/2-.004),(ix[i],iz[i])]+[(q*ix[i],zt[i]+(iz[i]-zt[i])*q*q*(3-2*q)) for q in (.75,.5,.25,.12,0)])
        t=np.arctan2(P[:,1]-Z0,P[:,0]);r=np.hypot(P[:,0],P[:,1]-Z0)
        o=np.argsort(t);t,r=t[o],r[o];k=np.r_[True,np.diff(t)>.004];t,r=t[k],r[k]
        R[i]=PC(t,r)(th)
    f=np.interp(v,[-2.1,-1.8,1.5,1.9],[1,0,0,1])[:,None];return GF(R,(10,4.5),mode=('nearest','mirror'))*(1-f)+GF(R,(18,6),mode=('nearest','mirror'))*f
def bodyB():
    wb,zr=col(B,1),col(B,2);wb=np.where(v>1.6,.15,wb);h=np.maximum(zr-Zc,.03)[:,None];wb=np.maximum(wb,.03)[:,None]
    c,s=np.cos(th)[None],np.maximum(np.sin(th),1e-3)[None]
    lo,hi=np.zeros((NV,NT)),np.full((NV,NT),1.6)
    for _ in range(40):
        m=(lo+hi)/2;f=(m*c/wb)**2.25+(m*s/h)**2.15;lo=np.where(f<1,m,lo);hi=np.where(f<1,hi,m)
    return np.where(th[None]>0,lo,0)
def smax(a,b,k): 
    h=np.clip(.5+.5*(b-a)/k,0,1);return a*(1-h)+b*h+k*h*(1-h)
def bend(V): return .40*np.clip((np.abs(V)-1.15)/.95,0,1)**1.5
def xyz(R,V=None):
    V=v[:,None] if V is None else V
    x=R*np.cos(th)[None];z=Zc[:,None]+R*np.sin(th)[None];y=V-np.sign(V)*bend(V)*x**2
    return x,y*np.ones_like(x),z
