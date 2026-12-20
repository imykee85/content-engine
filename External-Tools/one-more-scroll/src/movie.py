"""Local frame renderer and H.264 muxer. Render the scene once and reuse it for both cuts."""
import json, subprocess as sp, time, sys, os
from pathlib import Path
credit='Adapted from Brain for Blender by Anderson Winkler, CC BY-SA 3.0 https://brainder.org/research/brain-for-blender/ and Infinite 3D head scan by Lee Perry-Smith, CC BY 3.0 https://github.com/mrdoob/three.js/tree/dev/examples/models/gltf/LeePerrySmith. Rendered adaptation CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/. BodyParts3D, © The Database Center for Life Science, CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Adapted, subdivided, textured and animated. https://dbarchive.biosciencedbc.jp/en/bodyparts3d/'
def clock(label,start):
    now=time.time()
    with open('work/times.jsonl','a') as f:f.write(json.dumps(dict(stage=label,start=start,stop=now,seconds=now-start))+'\n')
    print(f'{label} {now-start:.3f} seconds',file=sys.stderr)
def encoder(w,path,crf):
 return ['ffmpeg','-y','-nostdin','-loglevel','error','-f','rawvideo','-pixel_format','rgba','-video_size',f'{w}x{w*16//9}','-framerate','30','-i','pipe:0','-an','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd,format=yuv420p','-c:v','libx264','-preset','fast','-threads','6','-crf',str(crf),'-maxrate','23M','-bufsize','32M','-profile:v','high','-level:v','4.2','-g','60','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart','-metadata','title=Why your brain wants one more scroll','-metadata','comment='+credit,path]
def render(preview):
    w,samples,path=(270,1,'work/preview.mp4') if preview else (1080,6,'work/master.mp4')
    start=time.time()
    with sp.Popen(['work/render',str(w),str(samples),'0','870','1'],stdout=sp.PIPE) as proc:
        res=sp.run(encoder(w,path,16 if preview else 14),stdin=proc.stdout)
        proc.stdout.close()
        if proc.wait() or res.returncode:raise SystemExit('Render or encode failed')
    import shutil
    shutil.copyfile('work/projected.tsv',path+'.tsv')
    clock('preview video' if preview else 'full picture render',start)
if __name__=='__main__':render('preview' in sys.argv)
