"""Offline output checks using Python and FFmpeg."""
import array, json, math, statistics, struct, subprocess as sp, sys
from pathlib import Path
def glb():
    data=Path('movement.glb').read_bytes()
    magic,v,sz,n,tag=struct.unpack_from('<4sIII4s',data)
    assert (magic,v,sz,tag)==(b'glTF',2,len(data),b'JSON')
    doc=json.loads(data[20:20+n])
    binary=memoryview(data)[28+n:]
    assert len(binary)==doc['buffers'][0]['byteLength']
    assert len(doc['meshes'])==8 and len(doc['animations'][0]['channels'])==9
    def read(k):
        a=doc['accessors'][k]
        t=doc['bufferViews'][a['bufferView']]
        start=t['byteOffset']+a.get('byteOffset',0)
        size={'VEC3':3,'VEC4':4,'SCALAR':1}[a['type']]
        step=t.get('byteStride',4*size)
        assert start+step*(a['count']-1)+4*size<=t['byteOffset']+t['byteLength']<=len(binary)
        for i in range(a['count']):
            yield struct.unpack_from('<%d%s'%(size,'f' if a['componentType']==5126 else 'I'),binary,start+i*step)
    for a in range(len(doc['accessors'])):
        for x in read(a):
            assert all(map(math.isfinite,x))
    triangles=0
    for mesh in doc['meshes']:
        for part in mesh['primitives']:
            n=doc['accessors'][part['attributes']['POSITION']]['count']
            assert max(read(part['indices']))[0]<n
            triangles+=doc['accessors'][part['indices']]['count']//3
            for x in read(part['attributes']['NORMAL']):assert abs(math.hypot(*x)-1.)<.0001
    assert len(doc['meshes'][7]['primitives'][0]['targets'])==12
    a=doc['animations'][0]
    for ch in a['channels']:
        s=a['samplers'][ch['sampler']]
        ts=list(read(s['input']))
        assert len(ts)==289 and all(abs(t[0]-i/30)<1e-6 for i,t in enumerate(ts))
        rows=list(read(s['output']))
        path=ch['target']['path']
        assert len(rows)==(12 if path=='weights' else 1)*289
        if path=='rotation':
            assert all(abs(math.hypot(*x)-1.)<.0001 for x in rows)
        if ch['target']['node']==8:
            assert rows[0]==rows[-1]
    print('GLB structure, finite values, unit normals and tracks passed;',triangles,'triangles')
def video(path):
    info=json.loads(sp.check_output(['ffprobe','-loglevel','error','-of','json','-show_streams',path]))
    v,a=info['streams']
    assert v['codec_name']=='h264' and v['avg_frame_rate']=='30/1'
    assert v['pix_fmt']=='yuv420p' and int(v['nb_frames'])==288
    assert v['width']*16==v['height']*9
    if Path(path).name=='final.mp4':assert (v['width'],v['height'])==(1080,1920)
    assert float(v['duration'])==float(a['duration'])==9.6
    assert a['codec_name']=='aac' and int(a['sample_rate'])==48000
    print(path, v['codec_name'],v['width'],v['height'],v['avg_frame_rate'],v['duration'],a['codec_name'])
    cmd=['ffmpeg','-v','error','-xerror','-i',path]
    rgb=sp.check_output(cmd+['-an','-vf','scale=144:256:flags=area','-pix_fmt','gray','-f','rawvideo','-'])
    stride=144*256
    assert len(rgb)==stride*288
    imgs=[rgb[i:i+stride] for i in range(0,len(rgb),stride)]
    diffs=[sum(abs(a-b) for a,b in zip(im,imgs[i-1]))/stride for i,im in enumerate(imgs)]
    lum=[sum(x)/stride for x in imgs]
    print('Frame luma range %.2f .. %.2f. Frame-to-frame absolute difference %.2f .. %.2f.'%(min(lum),max(lum),min(diffs),max(diffs)))
    print('Wrapped difference %.2f. Median for the same beat phase %.2f.'%(diffs[0],statistics.median(diffs[24::24])))
    assert min(diffs)>.1 and diffs[0]<max(diffs[1:])*1.1
    pcm=array.array('f',sp.check_output(cmd+['-vn','-ac','1','-ar','48000','-f','f32le','-']))
    assert len(pcm)==460800
    pulses=[max(map(abs,pcm[i:i+19200])) for i in range(0,len(pcm),19200)]
    assert min(pulses)>.02 and max(pulses)<.95
    print('24 audio pulses, peak %.2f dBFS, first/last samples %.6f, %.6f'%(20*math.log10(max(pulses)),pcm[0],pcm[-1]))
if __name__=='__main__':
    glb()
    video(sys.argv[1] if len(sys.argv)>1 else 'final.mp4')
