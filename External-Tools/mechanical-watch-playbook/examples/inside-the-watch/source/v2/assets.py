"""Extract the exterior fittings of the supplied model in its local XY dial plane."""
import json,struct,math
from pathlib import Path
b=Path('assets/watch/skeleton-watch.glb').read_bytes()
n=struct.unpack_from('<I',b,12)[0]
doc=json.loads(b[20:20+n])
def get(i):
    a=doc['accessors'][i];v=doc['bufferViews'][a['bufferView']]
    fmt='<'+{'SCALAR':'','VEC3':'3'}[a['type']]+{5126:'f',5123:'H',5125:'I',5121:'B'}[a['componentType']]
    pos=28+n+v.get('byteOffset',0)+a.get('byteOffset',0)
    return [struct.unpack_from(fmt,b,pos+j*v.get('byteStride',struct.calcsize(fmt))) for j in range(a['count'])]
def mesh(i,j=0):
    p=doc['meshes'][i]['primitives'][j]
    verts=get(p['attributes']['POSITION']);norms=get(p['attributes']['NORMAL'])
    return [tuple(1000*x for x in verts[k])+norms[k] for (k,) in get(p['indices'])]
if __name__=='__main__':
    with open('v2/build/fittings.bin','wb') as out:
        for i,j in [(0,8),(0,9),(10,0),(7,0),(8,0),(9,0)]:
            v=mesh(i,j)
            out.write(struct.pack('I',len(v)))
            for row in v:out.write(struct.pack('6f',*row))
