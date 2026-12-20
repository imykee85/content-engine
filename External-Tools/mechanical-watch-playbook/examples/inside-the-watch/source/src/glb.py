"""Read the native mesh stream. Package a portable, animated glTF 2.0 scene."""
import sys,struct,json,math
src=sys.stdin.buffer
data=bytearray()
def read(layout):
    return struct.unpack('<'+layout,src.read(struct.calcsize('<'+layout)))
def add(a,v):
    a.append(v)
    return len(a)-1
views=[]; accessors=[]; nodes=[]; meshes=[]; samplers=[]; channels=[]
def view(blob,stride=0):
    v=dict(buffer=0,byteOffset=len(data),byteLength=len(blob))
    if stride:v['byteStride']=stride
    data.extend(blob)
    return add(views,v)
def accessor(v,n,kind,typ=5126,ofs=0,bounds=None):
    a=dict(bufferView=v,componentType=typ,count=n,type=kind,byteOffset=ofs)
    if bounds is not None:
        a.update(min=[min(q) for q in bounds],max=[max(q) for q in bounds])
    return add(accessors,a)
def attributes(n):
    packed=src.read(n*24);v=view(packed,24)
    cols=[memoryview(packed).cast('f')[j::6] for j in range(3)]
    return dict(POSITION=accessor(v,n,'VEC3',bounds=cols),NORMAL=accessor(v,n,'VEC3',ofs=12))
mats=[]
def material(name,c,r,m=1):
    mats.append(dict(name=name,doubleSided=True,pbrMetallicRoughness=dict(baseColorFactor=[*c,1],roughnessFactor=r,metallicFactor=m)))
material('Champagne gold',[.90,.53,.162],.2)
material('Brass',[.77,.41,.08],.24)
material('Steel',[.63,.67,.745],.25)
material('Heat blued',[.009,.034,.16],.17)
material('Corundum',[.62,.003,.045],.106,.21)
material('Perlage',[.047,.062,.09],.41)
material('Anthracite',[.112,.164,.23],.307)
material('Rhodium',[.274,.328,.413],.334)
material('Polished steel',[.63,.67,.74],.124)
material('Polished gold',[.998,.64,.25],.14)
material('Tempered spring',[.185,.31,.49],.23)
material('Recess',[.007,.008,.01],.52)
material('Midnight blue',[.016,.025,.05],.28)
material('Bevel',[.6,.7,.8],.14)
material('Rose gold',[.66,.225,.064],.162)
material('Ruby',[.667,.004,.039],.099,.13)
material('Satin',[.68,.723,.768],.29)
samples=[i for i in range(-6,7) if i]
names=['Bridges and mainplate','Escape and pinion','Fourth wheel','Third wheel','Barrel','Lever and pallets','Balance and roller','Hairspring']
for k,name in enumerate(names):
    x,y,npr=read('ffI');pr=[]
    for _ in range(npr):
        mat,n,ni=read('III')
        a=attributes(n)
        indices=src.read(ni*4)
        assert max(memoryview(indices).cast('I'))<n
        elem=dict(attributes=a,indices=accessor(view(indices),ni,'SCALAR',5125),material=mat-1)
        if k==7:elem.update(targets=[attributes(n) for _ in samples])
        pr.append(elem)
    obj=dict(name=name,primitives=pr)
    if k==7:obj.update(weights=[0]*12,extras={'targetNames':['Breathe %d'%i for i in samples]})
    nodes.append(dict(name=name,translation=[x,y,0],mesh=add(meshes,obj)))
tracks=[read('10f') for _ in range(289)]
assert not src.read(1)
def floats(seq):
    return view(struct.pack('<%df'%len(seq),*seq))
times=accessor(floats([i/30 for i in range(289)]),289,'SCALAR',bounds=[[0,9.600000381469727]])
def key(node,path,arr,d=4):
    vals=[v for row in arr for v in row]
    out=accessor(floats(vals),len(vals)//d,{1:'SCALAR',3:'VEC3',4:'VEC4'}[d])
    channels.append(dict(sampler=add(samplers,dict(input=times,output=out,interpolation='LINEAR')),target=dict(node=node,path=path)))
for k,ratio in enumerate([1,-15/36,15/36*15/30,-15/36*15/30*18/36,1,1],1):
    a=[row[max(0,k-4)]*ratio/2 for row in tracks]
    key(k,'rotation',[[0,0,math.sin(v),math.cos(v)] for v in a])
key(7,'weights',[[float(round(6-math.fabs((i-6+12)%24-12))==k) for k in samples] for i in range(289)],1)
nodes.append(dict(name='Macro camera',camera=0,translation=list(tracks[0][3:6]),rotation=list(tracks[0][6:])))
key(8,'translation',[a[3:6] for a in tracks],3)
key(8,'rotation',[a[6:] for a in tracks])
cam=dict(type='perspective',perspective=dict(yfov=2*math.atan(8/9/3.37),aspectRatio=9/16,znear=.0005,zfar=1.))
doc=dict(asset=dict(version='2.0',generator='Calibre / local Metal scene',copyright='Palette and dimensions adapted from Skeleton Watch by vinish.dev, CC BY 4.0. See CREDITS.md.'),
 scene=0,scenes=[dict(nodes=list(range(len(nodes))))],nodes=nodes,meshes=meshes,cameras=[cam],materials=mats,
 accessors=accessors,bufferViews=views,buffers=[dict(byteLength=len(data))],animations=[dict(name='24 beats',samplers=samplers,channels=channels)])
j=json.dumps(doc,separators=(',',':'),allow_nan=False).encode()
j+=b' '*(-len(j)%4)
with open('movement.glb','wb') as out:
    out.write(struct.pack('<4sIII4s',b'glTF',2,len(j)+len(data)+28,len(j),b'JSON')+j)
    out.write(struct.pack('<I4s',len(data),b'BIN\0'))
    out.write(data)
print(len(data),'bytes of mesh and animation data;',len(channels),'channels')
