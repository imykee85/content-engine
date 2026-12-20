from meshes import Model,many,coords
import numpy as np,re,zipfile,sys
from scipy import sparse
from pathlib import Path
z=zipfile.ZipFile('assets/bp.zip')
labels={}
for item in open('assets/parts.txt'):
 k,n,f=item.strip().split('\t')[:3];labels.setdefault(n,set()).add(f)
def read(f):
 s=z.read('isa_BP3D_4.0_obj_99/'+f+'.obj')
 p=np.fromstring(b' '.join(re.findall(rb'^v (.*)',s,re.M)),sep=' ').reshape(-1,3)
 tri=np.fromstring(re.sub(rb'//\d+',b'',b' '.join(re.findall(rb'^f (.*)',s,re.M))),sep=' ',dtype=np.int32).reshape(-1,3)-1
 p,idx=np.unique(p,axis=0,return_inverse=True);tri=idx[tri].astype(np.int32)
 return p[:,[0,2,1]]*[1,1,-1]-[0,1590,65],tri
def loop(p,f,n):
 for _ in range(n):
    # Loop subdivision using a sparse 1-ring and boundary-preserving edge stencils
    N=len(p);e=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);edge=np.sort(e,axis=1)
    keys,inds,cnt=np.unique(edge[:,0].astype(np.int64)*N+edge[:,1],return_inverse=True,return_counts=True)
    a=keys//N;b=keys%N;ix,iy,iz=inds.reshape(3,-1)+N
    opp=np.concatenate([f[:,2],f[:,0],f[:,1]])
    mid=(p[a]+p[b])*.375+np.array(sparse.csr_matrix((np.ones(len(opp))*.125,(inds,opp)),shape=(len(a),N))@p)
    mid[cnt!=2]=(p[a[cnt!=2]]+p[b[cnt!=2]])*.5
    adj=sparse.csr_matrix((np.ones(len(a)),(a,b)),shape=(N,N));adj=adj+adj.T
    count=np.maximum(1.,np.ravel(adj.sum(axis=1)))[:,None]
    blend=np.where(count<=3,.5625,.375)
    new=p*(1.-blend)+blend*(adj@p)/count
    bound=np.unique(np.r_[a[cnt!=2],b[cnt!=2]]);new[bound]=p[bound]
    p=np.concatenate([new,mid])
    f=np.concatenate([many(f[:,0],ix,iz),many(ix,f[:,1],iy),many(iz,iy,f[:,2]),many(ix,iy,iz)]).astype(np.int32)
 return p,f
def normals(p,f):
 n=np.zeros_like(p)
 x,y,z=p[f[:,0]],p[f[:,1]],p[f[:,2]]
 nf=np.cross(y-x,z-x);nf/=np.linalg.norm(nf,axis=1)[:,None]+1.e-12
 for i in range(3):np.add.at(n,f[:,i],nf)
 return n/(np.linalg.norm(n,axis=1)[:,None]+1.e-12)
