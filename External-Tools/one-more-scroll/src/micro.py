"""Illustrative cell scale and a separate magnified chemical synapse."""
from meshes import *
from base import normals
from scipy.ndimage import gaussian_filter,gaussian_filter1d
from skimage.measure import marching_cubes
from scipy.spatial.transform import Rotation
rng=np.random.default_rng(27389)
def jitter(n):
    return rng.normal(0,1,(n,3))
def curve(nodes,l,amp):
    return smooth(nodes,l)+amp*gaussian_filter1d(jitter(l),2.5,axis=0)
def neuromesh():
    obj=Model()
    # Cell body and proximal processes are one continuous implicit surface.
    grid=np.mgrid[-14:14:130j,-14:14:130j,-14:14:130j].astype('f')
    x,y,z=grid;D=np.sqrt((x*.91)**2+(y*.95)**2+(z*1.08)**2)-6.92
    D+=.31*np.sin(x*.84+z*.23)*np.cos(y*.88+z*.5)+.14*np.sin(2*y+z)
    paths=[]
    # A long outgoing process descends, dendrites approach from many angles.
    for j in range(10):
        angle=-.93+j*.62
        d=unit(np.array([np.cos(angle),np.sin(angle),rng.uniform(-.7,.4)]))
        if j==9:d=unit(np.array([.58,-1.,.14]))
        root=d*4.2;axis=[root]
        for i in range(11):
            axis.append(axis[-1]+d*rng.uniform(4,7));d=unit(d+jitter(1)[0]*.27)
        path=curve(axis,185,.59)
        a=root*.83;b=path[27];direction=unit(b-a)
        t=((x-a[0])*direction[0]+(y-a[1])*direction[1]+(z-a[2])*direction[2])
        t=np.clip(t,0,np.linalg.norm(b-a))
        f=np.sqrt((x-a[0]-t*direction[0])**2+(y-a[1]-t*direction[1])**2+(z-a[2]-t*direction[2])**2)-np.maximum(.84,2.64-.26*t)
        h=np.maximum(2.45-abs(D-f),0)/2.45
        D=np.minimum(D,f)-h*h*.6125
        paths.append(path)
    p,f,n,_=marching_cubes(D,0);p=p*28/129-14
    obj.add(p,normals(p,f),f,30)
    def arbor(path,r,level=0,attr0=0.,kind=31):
        length=np.linalg.norm(np.diff(path,axis=0),axis=1)
        attr=attr0+np.r_[0,np.cumsum(length)]
        rr=r*(.21+.79*np.linspace(1,0,len(path))**1.55)*np.clip(1+gaussian_filter1d(rng.normal(size=len(path))*.24,1.5),.76,1.28)
        tube(obj,path,rr,kind,14 if not level else 8,attr,.093)
        if level>1:return
        for j in range(5 if level==0 else 3):
            h=rng.integers(15,len(path)-6)
            p=path[h];d=unit(path[h+1]-path[h-1])
            line=[p];d=unit(d*.54+unit(jitter(1)[0])*.91)
            for i in range(6):
                line.append(line[-1]+d*rng.uniform(2,6)/(level+1));d=unit(d+.43*jitter(1)[0])
            twig=curve(line,51,.35);twig[0]=p
            arbor(twig,rr[h]*.7,level+1,attr[h],kind)
        for j in range(len(path)//3):
            h=rng.integers(9,len(path)-1);d=unit(jitter(1)[0]);l=rng.uniform(.43,1.36)
            pt=path[h]+d*(rr[h]+l*.54)
            base=np.linspace(path[h],pt,5)
            tube(obj,base,np.array([.19,.113,.084,.123,.205])*.78,kind,6,attr[h])
            ell(obj,pt,rng.uniform(.133,.246,3),kind,8,6,attr[h])
    for i,path in enumerate(paths):arbor(path,1.65+(.12*i%1),0,0.,32 if i==9 else 31)
    # Surrounding neurons and receding bundles.
    for x,y,z in [(-25,22,-13),(33,12,-18),(-15,-29,-8),(17,-38,-25),(11,32,-27),(5,7,-54),(-37,-11,14)]:
        center=np.array([x,y,z])
        ell(obj,center,[5,6,5.5],33,48,36)
        for j in range(10):
            ray=unit(jitter(1)[0]);ray[2]*=.45;nodes=[center]
            for k in range(10):nodes.append(nodes[-1]+ray*3.8);ray=unit(ray+jitter(1)[0]*.29)
            line=curve(nodes,84,.7)
            tube(obj,line,np.linspace(1.5,.12,len(line)),33,10,np.linspace(0,1,len(line)),.17)
    for j in range(173):
        center=np.array([rng.uniform(-57,57),rng.uniform(-70,70),rng.uniform(-64,-14)])
        tangent=unit(jitter(1)[0]);tangent[2]*=.15
        pts=curve(center+np.linspace(-74,74,16)[:,None]*tangent+4.1*jitter(16),124,.82)
        tube(obj,pts,rng.uniform(.083,.48),34,7,np.linspace(0,1,len(pts)),.13)
    obj.write('neurons')
def synapse():
    m=Model()
    # A section of terminal and dendritic spine. Profile measured in illustrative local units.
    for top in (True,False):
        nodes=np.array([[0,2.32],[4,2.57],[8,2.71],[12,3.19],[15,5.1],[16.7,9.1],[16.2,13.4],[13.8,17.6],[8.8,22.1],[6.6,28.1],[6.,37.],[6.9,50.]])
        if not top:nodes[:,0]*=1.26;nodes[:,1]*=-1
        phi,v=coords(240,145);a=phi*2*np.pi
        if top:a=phi*(np.pi*1.19)+np.pi*.905
        r,y=CubicSpline(np.linspace(0,1,len(nodes)),nodes)(v).T
        r+=r*(.019*np.sin(a*5+v*13)+.009*np.cos(a*11-v*17))
        pp=many(r*np.cos(a),y+.18*np.cos(r*.6+a*3)*np.minimum(1.,r*.24),r*np.sin(a))
        u=240;h=145;j=np.arange((u+1)*(h+1)).reshape(h+1,-1)[:-1,:-1].ravel()
        f=(j[:,None]+[0,1,u+1,1,u+2,u+1]).reshape(-1,3)
        m.add(pp,normals(pp,f),f,40 if top else 41,v)
        # rounded membrane edge at the two exposed sides of the section
        if top:
            for i in [0,-1]:tube(m,pp.reshape(-1,241,3)[:,i],.45,42,14)
    # Vesicles and sectioned pre-synaptic matrix, with one at a release site
    centers=[np.array([.2,4.86,1.4])]
    for k in range(1200):
        pos=rng.uniform([-13.2,5.26,-10],[13.2,20.5,5.])
        if np.linalg.norm((pos-[0,11,0])/[14.,11.7,11])>1.:continue
        if np.min(np.linalg.norm(np.array(centers)-pos,axis=1))<4.86:continue
        centers.append(pos)
    for i,c in enumerate(centers):
        ell(m,c,rng.uniform(2.04,2.39,3),43,36,24,0 if i==0 else rng.uniform(.2,1.))
    # Thin strands in the interior, behind the release site
    for i in range(170):
        d=centers[rng.integers(1,len(centers))]
        a=centers[rng.integers(1,len(centers))]
        if np.linalg.norm(d-a)>14. or d[2]>2 or a[2]>2:continue
        v=curve([a,(a+d)/2+rng.normal(0,.81,3),d],30,.33)
        tube(m,v,rng.uniform(.038,.102),46,7)
    # Irregular membrane heads on the receiving side.
    for i in range(2900):
        a=rng.uniform(0,6.283);rad=np.sqrt(rng.uniform(.01,1.))*13
        x=rad*np.cos(a);z=rad*np.sin(a)
        y=-2.35-.055*rad-.18*np.cos(rad*.49+a*3)*min(1.,rad*.2)
        ell(m,[x,y,z],rng.uniform(.061,.174,3),47,7,5)
    for i in range(40):
        d=rng.uniform(-4.5,4.5,3);a=rng.normal(0,1,3)*[1.3,2.3,1.2]
        path=curve([d+[0,24,0],d+[0,30,0]+a,d+[0,38,0],d+[0,54,0]],44,.41)
        tube(m,path,rng.uniform(.18,.38),42,8)
    # Membrane proteins with 5 curved transmembrane subunits and a central pore.
    for j in range(23):
        x=(j%8-3.5)*3.43+rng.uniform(-.3,.3);z=(j//8-1)*3.94+1.7
        y=-2.76-.22*(x/8)**2
        for k in range(5):
            a=2*np.pi*(k/5+j*.23)
            axis=smooth([[x+r*np.cos(a),y+h,z+r*np.sin(a)] for h,r in [(-.61,.39),(.3,.41),(.86,.49),(1.36,.69),(1.51,.7)]],16)
            tube(m,axis,np.interp(np.arange(16),[0,4,10,14,15],[.25,.31,.43,.29,.05]),44,12,j)
    for i in range(89):
        ell(m,[rng.normal(0,.97),2.7+rng.normal(0,.18),1.4+rng.normal(0,.92)],rng.uniform(.065,.162,3),45,12,8,i/89.)
    m.write("synapse")
if __name__=='__main__':neuromesh();synapse()
