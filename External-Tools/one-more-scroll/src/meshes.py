import numpy as np
from pathlib import Path
import struct
class Model:
 def __init__(self): self.v=[]; self.f=[]; self.count=0
 def add(self,p,n,f,m,occ=1):
    a=np.broadcast_to(np.asarray(m).reshape(-1,1),(len(p),1)); b=np.broadcast_to(np.asarray(occ).reshape(-1,1),(len(p),1))
    self.v.append(np.hstack([p,a,n,b])); self.f.append(f+self.count); self.count+=len(p)
 def grid(self,u,v,p,n,m,occ=1):
    j=np.arange((u+1)*(v+1)).reshape(v+1,u+1)[:-1,:-1].ravel()
    f=j[:,None]+np.array([0,1,u+1,1,u+2,u+1])
    self.add(p,n,f.reshape(-1,3),m,occ)
 def write(self,key):
    v=np.concatenate(self.v).astype('<f4');f=np.concatenate(self.f).astype('<u4')
    with open('work/'+key+'.bin','wb') as o:
        o.write(struct.pack('<ii',len(v),f.size));v.tofile(o); f.tofile(o)
    print(key,len(v),len(f))
def coords(u,v):
    a,b=np.meshgrid(np.linspace(0,1,u+1),np.linspace(0,1,v+1));return a.ravel(),b.ravel()
def many(*args):return np.stack(np.broadcast_arrays(*args),axis=-1)
from scipy.interpolate import CubicSpline
def unit(v):return v/np.maximum(1.e-10,np.linalg.norm(v,axis=-1,keepdims=True))
def smooth(points,n):
    p=np.array(points);return CubicSpline(np.linspace(0,1,len(p)),p,axis=0)(np.linspace(0,1,n))
def frame(axis):
    t=unit(np.gradient(axis,axis=0));ref=np.eye(3)[np.argmin(abs(t[0]))]
    a=np.empty_like(t);a[0]=unit(np.cross(t[0],ref))
    for i in range(1,len(t)):
        v=a[i-1]-t[i]*np.dot(t[i],a[i-1]);a[i]=v/np.sqrt(np.maximum(1e-15,v@v))
    return a,np.cross(t,a)
def tube(model,p,r,mat,k=10,attr=1.,irregular=0.):
    p=np.array(p,float);r=np.broadcast_to(r,(len(p),))
    a,b=frame(p);phi=np.linspace(0,2*np.pi,k+1)
    n=a[:,None]*np.cos(phi)[None,:,None]+b[:,None]*np.sin(phi)[None,:,None]
    fac=1+irregular*np.sin(np.arange(len(p))[:,None]*.59+phi*3)
    xyz=p[:,None]+r[:,None,None]*n*fac[:,:,None]
    model.grid(k,len(p)-1,xyz.reshape(-1,3),n.reshape(-1,3),mat,np.repeat(np.broadcast_to(attr,(len(p),)),k+1))
def ell(model,pos,r,mat,k=24,l=16,attr=1.,rotation=None):
    u,v=coords(k,l);a=2*np.pi*u;b=np.pi*v
    s=many(np.cos(a)*np.sin(b),np.cos(b),np.sin(a)*np.sin(b));p=s*r;n=unit(s/r)
    if rotation is not None:p=p@rotation.T;n=n@rotation.T
    model.grid(k,l,p+pos,n,mat,attr)
