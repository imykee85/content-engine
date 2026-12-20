"""Check the release, geometry interchange, decoded frames, and loop."""
from pathlib import Path
import subprocess as sp,json,hashlib,math,array,statistics,struct
# Reuse the accessor walker and normal checks from v1 with the v2 schema.
test=Path('src/verify.py').read_text().split('def video(')[0]
test=test.replace("Path('movement.glb')","Path('v2/movement_v2.glb')").replace('==8 and','==30 and').replace('==9','==52').replace("['meshes'][7]","['meshes'][19]").replace('289','421')
test=test.replace("if ch['target']['node']==8:","if ch['target'].get('node')==30:").replace("assert rows[0]==rows[-1]","assert math.dist(rows[0],rows[-1])<1e-6")
exec(test)
glb()
sums=Path('research/SHA256SUMS')
for s in (sums.read_text().splitlines() if sums.exists() else []):
    digest,name=s.split()
    assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==digest
    print(name,'original checksum intact')
p='final_v2.mp4'
v,a=json.loads(sp.check_output(['ffprobe','-v','error','-of','json','-show_streams',p]))['streams']
assert (v['width'],v['height'],v['avg_frame_rate'],v['codec_name'],v['nb_frames'],v['pix_fmt'])==(1080,1920,'30/1','h264','420','yuv420p')
assert float(v['duration'])==float(a['duration'])==14
assert a['codec_name']=='aac' and a['channels']==2 and int(a['sample_rate'])==48000
print('420 frames | 1080 x 1920 | H.264 30 fps | stereo AAC 48000 Hz | 14 s')
ff=['ffmpeg','-loglevel','error','-xerror','-i',p]
w=108*192
d=sp.check_output(ff+['-vf','scale=108:192:flags=area','-pix_fmt','gray','-f','rawvideo','-'])
f=[d[j:j+w] for j in range(0,len(d),w)]
assert len(f)==420
def mad(p,q):return sum(abs(a-b) for a,b in zip(p,q))/len(p)
diff=[mad(im,f[i-1]) for i,im in enumerate(f)];light=[sum(im)/w for im in f]
print('Mean frame luma range %.3f through %.3f'%(min(light),max(light)))
print('Frame difference min %.3f, max %.3f, seam %.3f, median over 5 frames either side %.3f'%(min(diff),max(diff),diff[0],statistics.median(diff[1:6]+diff[-5:])))
assert min(light)>10 and min(diff)>.035 and diff[0]<max(diff[-5:]+diff[1:6])*1.1
pcm=array.array('f',sp.check_output(ff+['-vn','-ac','1','-ar','48000','-f','f32le','-']))
pcm=pcm[:14*48000]
assert len(pcm)==14*48000 and max(map(abs,pcm))<.99
pulses=[max(map(abs,pcm[i*19200+int(i>5)*211200:i*19200+int(i>5)*211200+2180])) for i in range(24)]
print('24 tick windows, minimum peak %.3f, audio peak %.2f dBFS'%(min(pulses),20*math.log10(max(map(abs,pcm)))))
assert min(pulses)>.05
def proof(i):
 return sp.check_output(['ffmpeg','-loglevel','error','-i',f'v2/previews/d{i}.png','-pix_fmt','rgb24','-f','rawvideo','-'])
print('Opening to virtual frame 420 RGB difference %.5f/255'%mad(proof(0),proof(12)))
