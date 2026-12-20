"""Production-only conform of four new shots into an existing closed-GOP picture master.
For normal builds use movie.py which already includes the corrected closeup shader.
"""
from movie import *
import shutil
d=Path('work/edits')
cuts=[0,90,136,481,536,554,589,602,651,870]
def ff(args):
    sp.run(['ffmpeg','-v','error','-nostdin','-y',*args],check=True)
def part(p):
    return f"{p:02d}.mp4"
def conform():
    start=time.time()
    d.mkdir(exist_ok=True)
    ff(['-i','work/master.mp4','-map','0:v','-c','copy','-f','segment','-segment_frames',','.join(map(str,cuts[1:-1])),'-reset_timestamps','1',d/'orig%02d.mp4'])
    files=[]
    for i,(a,b) in enumerate(zip(cuts,cuts[1:])):
        phone=i%2
        fname=d/(('new' if phone else 'orig')+part(i))
        if phone:
            with sp.Popen(['work/render','1080','6',str(a),str(b),'1'],stdout=sp.PIPE) as proc:
                res=sp.run(encoder(1080,fname,14),stdin=proc.stdout)
                proc.stdout.close()
                if proc.wait() or res.returncode:raise RuntimeError(fname)
        length=int(sp.check_output(['ffprobe','-v','error','-show_entries','stream=nb_frames','-of','csv=p=0',fname]))
        if length!=b-a:raise ValueError((fname,length,a,b))
        files.append(f"file '{fname.name}'\nduration {(b-a)/30.:.8f}\n")
    (d/'parts.ffconcat').write_text('ffconcat version 1.0\n'+''.join(files))
    ff(['-f','concat','-safe','0','-i',d/'parts.ffconcat','-map','0:v:0','-c','copy','-movflags','+faststart',d/'revised.mp4'])
    pts=sorted(map(float,sp.check_output(['ffprobe','-v','error','-show_packets','-show_entries','packet=pts_time','-of','csv=p=0',d/'revised.mp4']).splitlines()))
    if len(pts)!=870 or max(abs(a-i/30) for i,a in enumerate(pts))>.0001:raise RuntimeError((len(pts),pts[:2],pts[-2:]))
    (d/'revised.mp4').replace('work/master.mp4')
    clock('phone inserts and conform',start)
if __name__=='__main__':conform()
