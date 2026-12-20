from base import *
from meshes import *
import struct
from PIL import Image
def scan():
    raw=open('assets/head.glb','rb').read()
    off=28+struct.unpack_from('<I',raw,12)[0]
    f=np.frombuffer(raw,'<u2',53052,off).reshape(-1,3).astype(np.int32)
    p=np.frombuffer(raw,'<f4',9279*3,off+106104).reshape(-1,3).astype(float)
    uv=np.frombuffer(raw,'<f4',9279*2,off+328800).reshape(-1,2)
    p,f=loop(np.hstack([p,uv]),f,2)
    uv=p[:,3:];p=p[:,:3]*[49.,54.,52.]+[3,-157,10]
    return p,f,uv
def human():
    p,f,uv=scan()
    # Proportion changes for a fictional adult and a downward, half-lidded gaze.
    x,y,z=p.T
    p[:,0]*=1-.052*np.exp(-((y+122)/37)**2)
    p[:,2]-=3*np.exp(-((y+101)/18)**2-(x/16)**2)
    p[:,1]+=1.8*np.sin(x*.029)*np.exp(-((y+75)/66)**2)
    # regularize the orbital margin around the eyes
    u=(np.abs(x)-31.)/15;v=(y+73.)/5.
    blend=np.exp(-.77*(u*u+v*v*.28))*np.clip((z-82)/14.,0,1)
    p[:,2]+=blend*(103.-5.*u-3.*u*u-1.6*v*v-z)*.68
    normal=normals(p,f)
    # Encode texture coordinates as a single two-channel attribute in the face position slot.
    mod=Model()
    mod.add(p,normal,f,20,uv[:,0])
    # The mesh format carries a parallel UV stream for the skin only.
    with open('work/headUV.bin','wb') as file:uv.astype('f4').tofile(file)
    im=Image.merge('RGBA',(*Image.open('assets/head.jpg').convert('RGB').split(),Image.open('assets/head_normal.jpg').convert('RGB').resize(Image.open('assets/head.jpg').size).getchannel('R')))
    im.resize((1024,1024),Image.Resampling.LANCZOS).tobytes()
    open('work/skin.bin','wb').write(im.resize((1024,1024),Image.Resampling.LANCZOS).tobytes())
    # Short swept hair with individual flyaways, brows and stubble in the rim light.
    rng=np.random.default_rng(126)
    x,y,z=p.T
    hairline=y+12+44*np.clip((76-z)/69,0,1)+62*np.clip((15-z)/90,0,1)-9*np.sin(.065*x)-7*np.cos(.095*x)
    scalp=(hairline>0)&(z<83+np.minimum(y+6,0)*.54+11*np.cos(.043*x))&(y>-150)
    inds=np.where(scalp & (np.abs(x)<78))[0]
    i=rng.choice(inds,31000,replace=True)
    root=p[i];n=unit((root-[0,-48,11])/[75,95,94])
    l=np.clip((root[:,1]+55)/80,0,1)[:,None]
    root=root+np.cross(n,rng.normal(size=n.shape))*.91-n*.55
    t=np.linspace(0,1,8)[None,:,None]
    direction=unit(rng.normal(size=n.shape)*.22+np.array([-.15,-.74,-.53])+l*np.array([-.34,1.3,-.52]))
    bend=unit(direction-(n*direction).sum(1)[:,None]*n)
    lengths=rng.uniform(.4,1.35,(len(n),1))*(13+22*l)
    path=root[:,None]+lengths[:,None]*(bend[:,None]*t+n[:,None]*(.6*t-.67*t**2))
    path+=rng.normal(size=n.shape)[:,None]*np.sin(t*np.pi)*1.8
    vx=unit(np.cross(bend,n));a=np.linspace(0,6.28318,4)
    norm=vx[:,None,:]*np.sin(a)[None,:,None]+n[:,None,:]*np.cos(a)[None,:,None]
    thick=rng.uniform(.13,.46,(len(n),1,1))
    pts=path[:,:,None,:]+norm[:,None,:,:]*((1.-.94*t)*thick)[:,:,:,None]
    face=np.arange(len(n)*32).reshape(-1,8,4)[:,:-1,:-1].reshape(-1,1)+[0,1,4,1,5,4]
    mod.add(pts.reshape(-1,3),np.broadcast_to(norm[:,None,:,:],pts.shape).reshape(-1,3),face.reshape(-1,3),21,np.repeat(rng.uniform(.17,1.,len(n)),32))
    # Collar and clothed shoulders
    for pos,r in [([0,-379,-2],[233,124,119]),([0,-296,-28],[105,61,93])]:ell(mod,pos,r,22,96,64)
    mod.write('human')
def roundrect(model,w,h,r,profile,material):
    t=np.linspace(0,np.pi*.5,32);a=np.concatenate([t+j*np.pi/2 for j in range(4)]+[[np.pi*2]])
    signs=np.repeat([[1,1],[-1,1],[-1,-1],[1,-1],[1,1]],[32,32,32,32,1],axis=0)
    rows=[]
    for z,shrink in profile:
        xy=(signs*[w/2-r,h/2-r]+many(np.cos(a),np.sin(a))*r)*(1-shrink)
        rows.append(np.c_[xy,np.full(len(xy),z)])
    p=np.vstack(rows);u=len(a)-1;v=len(rows)-1;j=np.arange((u+1)*(v+1)).reshape(v+1,-1)[:-1,:-1].ravel()
    f=(j[:,None]+[0,1,u+1,1,u+2,u+1]).reshape(-1,3)
    model.add(p,normals(p,f),f,material)
def finger(obj,nodes,radii,m,slender=1):
    p=smooth(nodes,70);r=smooth(radii,70)
    a,b=frame(p);ang=np.linspace(0,2*np.pi,33)
    n=a[:,None]*np.cos(ang)[None,:,None]+b[:,None]*np.sin(ang)[None,:,None]
    pts=p[:,None]+n*r[:,None,None]*np.array([1,1,slender])
    u=32;v=len(p)-1;j=np.arange((u+1)*(v+1)).reshape(v+1,-1)[:-1,:-1].ravel()
    f=(j[:,None]+[0,1,u+1,1,u+2,u+1]).reshape(-1,3)
    pts=pts.reshape(-1,3);obj.add(pts,normals(pts,f),f,m,np.repeat(np.linspace(0,1,len(p)),33))
def phone():
    ob=Model()
    roundrect(ob,75,152,11,[(-4,.999),(-4,.05),(-3.7,.019),(-3.1,0),(3.1,0),(3.8,.01),(4,.026),(4,.99999)],23)
    roundrect(ob,71,148,9,[(4.16,0),(4.24,.029),(4.26,.999999)],24)
    # flush pill-shaped camera housing and two metal switches
    ell(ob,[0,67.7,4.39],[9.,2.36,.27],25)
    for y in (19.,35.):ell(ob,[-37.72,y,0],[.64,6,1.32],23)
    # Folded fingers behind the phone, supporting wrist and thenar pad.
    for i,(y,d) in enumerate([(14,1),(-5,1),(-24,.96),(-41,.83)]):
        nodes=[[-52,y-33,-22],[-40,y-14,-24],[-14,y-4,-21],[15,y,-16],[32,y-1,-14],[41,y-2,-9],[43,y-3,-1],[41,y-5,4],[38,y-6,6.2]]
        finger(ob,nodes,np.array([9,12,10,9.6,9.3,8.6,7.7,5.5,.2])*d,26,.91)
    finger(ob,[[-128,-215,-50],[-104,-166,-36],[-84,-126,-24],[-60,-92,-16],[-46,-67,-15],[-42,-46,-17],[-39,-26,-20],[-43,-13,-22],[-45,-8,-23]],[41,37,33,31,33,33,26,15,.5],26,.82)
    finger(ob,[[-138,-253,-62],[-109,-178,-39],[-91,-138,-28],[-85,-129,-24],[-83,-126,-24]],[52,48,41,42,36],29,.87)
    # Thumb parameter is the skinning weight from base through both joints.
    finger(ob,[[-56,-80,-12],[-54,-61,-2],[-51,-45,8],[-44,-32,15],[-33,-23,18],[-23,-15,19],[-13,-8,17.1],[-7,-4,14.3],[-3,-2,13.4],[-1,-1,14.3]],[13,22,20,16.2,13,12,11.9,10.4,7,.4],27,.92)
    from scipy.spatial.transform import Rotation
    ell(ob,[-11,-6.1,25.64],[9.7,7.6,2.86],28,50,30,1,Rotation.from_euler('zyx',[.56,.19,-.1]).as_matrix())
    ob.write('phone')
if __name__=='__main__':human();phone()
