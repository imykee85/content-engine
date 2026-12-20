from base import *
from meshes import *
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d
def mri(name,n=0):
    a=np.load('work/'+name+'.npz');p=a['p'][:,[0,2,1]]*[-1,1,1]+[0,-26,32];f=a['f']
    if n:p,f=loop(p,f,n)
    return p,f,normals(p,f)
def insert(model,name,m,l):
    p,f,n=mri(name,l);model.add(p,n,f,m);return p
def brain():
    cortex=Model();deep=Model();vision=Model();wiring=Model()
    rng=np.random.default_rng(98)
    for side in ['Left','Right']:
        name='lh.pial' if side=='Left' else 'rh.pial';p,f,n=mri(name,1)
        # Sulcal occlusion, derived from the nearby surface samples on each bank.
        ring=p[::6];tree=cKDTree(ring)
        probe=tree.query(p+n*3.,k=1)[0]
        a=np.clip(.27+.75*(probe-.2)/2.8,.25,1)
        cortex.add(p,n,f,1,a)
        insert(cortex,side+'-Cerebellum-Cortex',2,1)
        insert(deep,side+'-Cerebellum-Cortex',2,0)
        insert(deep,side+'-Thalamus-Proper',6,2)
        insert(deep,side+'-Caudate',7,2)
        insert(deep,side+'-Hippocampus',6,1)
        insert(deep,side+'-Putamen',8,1)
        if side=='Right':insert(deep,name,17,0)
        insert(wiring,side+'-Accumbens-area',9,2)
        print(side,'sulcal',np.quantile(a,[.1,.5,.9]),flush=True)
        s=1 if side=='Left' else -1
        # An illustrative pial arbor, projected back to sulci and crowns.
        center=np.array([0.,-20.,13.]);radii=np.array([71.,62.,92.])
        src=ring[(ring[:,0]*s>1.)];rad=unit((src-center)/radii);lookup=cKDTree(rad)
        def surface(q):
            direction=unit((q-center)/radii)
            dist,id=lookup.query(direction,k=25)
            rr=np.linalg.norm((src[id]-center)/radii,axis=2)
            weight=np.exp((rr-rr.max(1)[:,None])*45-dist*24)
            radius=(rr*weight).sum(1)/weight.sum(1)
            out=center+(radius[:,None]+.005)*direction*radii
            return gaussian_filter1d(out,1.6,axis=0)
        def vessel(knots,size,order,mat):
            pts=surface(smooth(knots,int(80/(order+1))))
            drift=gaussian_filter1d(rng.normal(size=pts.shape),2,axis=0)*1.6
            pts=surface(pts+drift)
            pts[0]=knots[0] if order else pts[0]
            rr=np.linspace(size,.10 if not order else .037,len(pts))*(1+.047*np.sin(np.arange(len(pts))*.61))
            tube(cortex,pts,rr,mat,10)
            if order>=2:return
            idx=rng.integers(3,len(pts)-5,size=[9,3][order])
            for j,i in enumerate(idx):
                norm=unit(pts[i]-center)
                tangent=unit(pts[i+1]-pts[i-1])
                d=unit(tangent+(1 if j%2 else -1)*rng.uniform(.6,1.65)*np.cross(norm,tangent))
                branch=[pts[i]]
                for l in range(4):branch.append(branch[-1]+(d+rng.uniform(-.29,.29,3))*rng.uniform(5.,10.)/(order+1))
                if min(x[0]*s for x in branch)>3.:vessel(branch,rr[i]*.58,order+1,mat)
        for path,w,m in [
        ([(30,-53,60),(49,-41,51),(64,-29,32),(69,-21,8),(61,-4,-17),(42,16,-38)],1.36,4),
        ([(51,-41,51),(57,-21,51),(51,1,57),(29,25,44),(12,36,23)],.9,4),
        ([(62,-29,32),(65,-6,24),(53,20,7),(26,36,-15)],.95,4),
        ([(65,-23,16),(68,-38,-9),(54,-42,-36),(26,-55,-57)],.68,4),
        ([(6,32,-12),(33,30,-17),(52,10,-25),(65,-9,-16),(65,-40,-4)],.83,5),
        ([(5,20,66),(22,14,82),(46,-1,70),(52,-26,63)],.75,5),
        ([(22,-74,-23),(42,-67,-35),(48,-42,-43),(40,-19,-54),(10,-10,-72)],.6,4)]:
            vessel(np.array(path)*[s,1,1],w,0,m)
        # Mesolimbic projection ribbon between the medial midbrain and ventral striatum.
        for j in range(34):
            a=np.array([[5,-49,3.8],[6,-47.5,13.],[7.4,-45,23],[8,-44.1,30],[9,-45.2,36],[9,-46.,39.]])
            a+=rng.normal(size=a.shape)*[.95,.94,1.]
            line=smooth(a*[s,1,1],42)
            tube(wiring,line,np.linspace(.119,.065,len(line)),11,7,np.linspace(0,1,len(line)))
        # Landmarks localize the VTA area, not segmented delineations.
        u,v=coords(68,50);lon=u*2*np.pi;lat=v*np.pi
        n=many(np.cos(lon)*np.sin(lat),np.cos(lat),np.sin(lon)*np.sin(lat))
        # A soft regional marker within the midbrain section, not a VTA segmentation.
        d=1+.107*np.sin(lon*3+lat*4)*np.sin(lat)+.06*np.sin(lon*7-lat*5)*np.sin(lat)
        xyz=(np.array([5,-49,3.8])+n*[2.72,3.06,3.19]*d[:,None])*[s,1,1]
        xyz[:,2]+=.29*(xyz[:,1]+49)
        wiring.grid(68,50,xyz,n*[s,1,1],10)
        for left,right,mat in [(1317,1368,12),(1313,1364,13),(1771,1818,13),(1773,1820,13),(1766,1813,14)]:
            xyz,t=read('FJ'+str(left if s>0 else right));xyz,t=loop(xyz,t,1 if mat!=12 else 0)
            vision.add(xyz,normals(xyz,t),t,mat)
        # Two retinal bundles, partial decussation, geniculate relay and fanning optic radiations
        for j in range(26):
            flip=1 if j%2 else -1
            start=np.array([[28*s,-71,76],[21*s,-67,65],[10*s,-57,50],[3*s,-51,42],[1*s*flip,-50,39],[8*s*flip,-50,33],[18*s*flip,-50,23],[21*s*flip,-49.5,10]])
            line=smooth(start+rng.normal(size=start.shape)*.76,75)
            tube(vision,line,.202,15,7,np.linspace(0,.49,len(line)))
        for j in range(60):
            t=j/59;start=np.array([[21,-50,10],[28,-49,11+14*t],[34+6*t,-41-19*t,2+18*t],[38,-25-33*t,-16],[30,-24-32*t,-38],[12+7*t,-32-24*t,-56],[6+7*t,-34-20*t,-61]])
            line=smooth((start+rng.normal(size=start.shape)*1.18)*[s,1,1],60)
            tube(vision,line,rng.uniform(.10,.234),16,7,np.linspace(.5,1,len(line)))
    for obj in [cortex,deep,vision]:insert(obj,'Brain-Stem',3,1)
    for name in ('CC_Anterior','CC_Central','CC_Mid_Anterior','CC_Mid_Posterior','CC_Posterior'):insert(deep,name,6,1)
    cortex.write('brain');deep.write('deep');vision.write('optic');wiring.write('reward')
if __name__=='__main__':brain()
