import cv2,os,glob,subprocess,sys,numpy as np
from concurrent.futures import ProcessPoolExecutor
from scipy.io import wavfile
import assemble3 as Z
def up(a):cv2.imwrite(a[1],cv2.resize(cv2.imread(a[0]),(1280,720),interpolation=cv2.INTER_CUBIC))
def ln(s,t):
    if os.path.lexists(t):os.remove(t)
    os.symlink(os.path.abspath(s),t)
if __name__=='__main__':
    for d in('dF','dA','doneD'):os.makedirs(d,exist_ok=True)
    with ProcessPoolExecutor(3) as p:
        list(p.map(up,[(f,'dF/'+os.path.basename(f)) for f in glob.glob('pF/*.png')]+[(f,'dA/'+os.path.basename(f)) for f in glob.glob('../desk3d/pa/*.png')]))
        subprocess.run([sys.executable,'finish_film.py','dF','dgF'],check=True,stdout=subprocess.DEVNULL)
        for n in range(557,1150):
            s=f'done3/{n:04d}.jpg'
            if n<607:s=f't29/{n:04d}.jpg'
            elif 639<=n<675:s=f't31/{n:04d}.jpg'
            elif n>=1078:s=f'dgF/{841+n-1078:04d}.jpg'
            if not 741<=n<797:ln(s,f'doneD/{n:04d}.jpg')
        for n in range(741,797):
            if os.path.lexists(f'doneD/{n:04d}.jpg'):os.remove(f'doneD/{n:04d}.jpg')
        list(p.map(Z.desk,[(f'dA/A{f:03d}.png',f'doneD/{740+f:04d}.jpg',Z.S((f-4)/28),740+f) for f in range(1,57)]))
    print('missing',[n for n in range(557,1150) if not os.path.exists(f'doneD/{n:04d}.jpg')][:9])
    b=wavfile.read('snd/mix3.wav')[1].astype('f8')/32767*.72;wavfile.write('snd/draft.wav',48000,(b*32767).astype('int16'))
    subprocess.run(['ffmpeg','-v','error','-y','-framerate','24','-start_number','557','-i','doneD/%04d.jpg','-i','snd/draft.wav','-c:v','libx264','-crf','19','-preset','veryfast','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest','draft-fixes.mp4'],check=True);print('made')
