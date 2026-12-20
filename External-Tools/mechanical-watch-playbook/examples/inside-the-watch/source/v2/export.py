"""Bake the second shot into the original project's glTF exporter."""
from pathlib import Path
import subprocess as sp
body=Path('src/exchange.cpp').read_text().split('int main(){')[0].replace('"camera.h"','"../shot.h"')
body+="""
int main(){
 makeModel();group=COIL;mount(B);spring(0);
 Mesh parts[COUNT];
 for(int i=0;i<vertices.size();i++){
  auto v=vertices[i];int g=int(v.m)/32;
  int mat=i>=opaqueCount && i<opaqueCount+glassCount?23:int(v.m)%32;
  parts[g][mat].push_back(v);
 }
 auto start=shot(0);
 for(int i=0;i<COUNT;i++)emit(parts[i],P{start.pose[i].x,start.pose[i].y},i==COIL);
 for(int i=0;i<=420;i++){
  double time=min(13.999999999,i/30.);
  auto u=shot(time);
  for(int g=0;g<COUNT;g++){
   auto p=u.pose[g],s=u.offset[g];
   send(array<float,4>{(p.x+s.x)*.001f,(p.y+s.y)*.001f,s.z*.001f,atan2f(p.w,p.z)});
  }
  auto rot=simd_quaternion(simd_matrix(u.X.xyz,u.Y.xyz,u.Z.xyz)).vector;
  auto eye=(u.aim.xyz+u.Z.xyz*u.Z.w)*.001f;
  send(array<float,9>{eye.x,eye.y,eye.z,rot.x,rot.y,rot.z,rot.w,2*atanf(1.f/(u.Y.w*u.Z.w)),float(motion(time).swing)});
 }
}
"""
Path('v2/build/emit.cpp').write_text(body)
sp.run(['clang++','-O2','-std=c++20','v2/build/emit.cpp','-framework','OpenGL','-o','v2/build/emit'],check=True)
base=Path('src/glb.py').read_text()
b=base[:base.index('names=[')]+"""
material('Strap',[.009,.017,.033],.57,.0)
material('Stitch',[.38,.246,.145],.53,.0)
material('Midnight dial',[.01,.055,.137],.281)
material('Vermilion',[.64,.018,.014],.261,.217)
material('Lume',[.783,.861,.904],.32,.1)
material('Sapphire',[.496,.732,.997],.04,.05)
mats[-1]['alphaMode']='BLEND'
mats[-1]['pbrMetallicRoughness']['baseColorFactor'][-1]=.131
names=['Mainplate','Case','Chapter ring','Left bridge','Right bridge','Balance cock']+['Screw %02d'%i for i in range(1,8)]+['Escape wheel','Fourth wheel','Third wheel','Barrel','Pallet fork','Balance','Hairspring','Stud','Strap and lugs','Crown','Bezel','Dial','Hour','Minute','Seconds','Crystal','Spindle']
"""+base[base.index('for k,name'):base.index('tracks=[')].replace('k==7','k==19')+"""
poses=[[read('4f') for _ in names]+[read('9f')] for _ in range(421)]
"""+base[base.index('assert not src'):base.index('for k,ratio')].replace('289','421').replace('9.600000381469727','14.')+"""
for k in range(len(names)):
    loc=[list(x[k][:3]) for x in poses]
    angles=[x[k][3] for x in poses]
    for i in range(1,len(angles)):
        angles[i]=angles[i-1]+math.remainder(angles[i]-angles[i-1],math.tau)
    quat=[[0,0,math.sin(a/2),math.cos(a/2)] for a in angles]
    nodes[k].update(translation=loc[0],rotation=quat[0])
    if any(x!=loc[0] for x in loc):key(k,'translation',loc,3)
    if any(x!=quat[0] for x in quat):key(k,'rotation',quat)
def amplitude(q):
    return round(12*math.asin(max(-1.,min(1.,q/math.radians(108))))/math.pi)
key(19,'weights',[[float(amplitude(x[-1][8])==k) for k in samples] for x in poses],1)
eye=[x[-1][:3] for x in poses]
rot=[x[-1][3:7] for x in poses]
lens=[x[-1][7] for x in poses]
nodes.append(dict(name='Journey',camera=0,translation=eye[0],rotation=rot[0]))
key(30,'translation',eye,3)
key(30,'rotation',rot)
out=accessor(floats(lens),421,'SCALAR')
channels.append(dict(sampler=add(samplers,dict(input=times,output=out,interpolation='LINEAR')),target=dict(path='pointer',extensions={'KHR_animation_pointer':dict(pointer='/cameras/0/perspective/yfov')})))
cam=dict(type='perspective',perspective=dict(yfov=lens[0],aspectRatio=9/16,znear=.000035,zfar=1.))
"""+base[base.index('doc=dict(asset='):].replace('doc=dict(asset=',"doc=dict(extensionsUsed=['KHR_animation_pointer'],asset=").replace('Palette and dimensions','Exterior fittings, palette and dimensions').replace('See CREDITS.md','https://vinish.dev/free-3d-models/ CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ See v2/README.md').replace('movement.glb','v2/movement_v2.glb')
Path('v2/build/package.py').write_text(b)
with sp.Popen(['v2/build/emit'],stdout=sp.PIPE) as p:
    sp.run(['python3','-B','v2/build/package.py'],stdin=p.stdout,check=True)
    assert p.wait()==0
