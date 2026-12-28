"""29 to 37 and the desk: every picture into done3/ in film order, then the film with its sound"""
import cv2,numpy as np,os,glob,subprocess,sys
from concurrent.futures import ProcessPoolExecutor
from scipy.io import wavfile
D='../desk3d/'
def desk(a):
    f,o,k,n=a;x=cv2.imread(f).astype('f4')/255;h,w=x.shape[:2];q=w/1600;a0=x
    b=np.clip(x-.62,0,None);x=x+sum(cv2.GaussianBlur(b,(0,0),s*q)*g for s,g in((6,.35),(24,.35),(80,.40)))*.55;Y=(x@np.array([.114,.587,.299],'f4'))[...,None];s=np.clip(1-Y/.40,0,1);x=x*(1+s*np.array([.10,.0,-.09],'f4'));hi=np.clip((Y-.45)/.5,0,1);x=x*(1+hi*np.array([-.05,0,.03],'f4'));c=np.clip(x,0,1);x=x+(c*c*(3-2*c)-c)*.16
    y,xx=np.mgrid[0:h,0:w].astype('f4');x=x*(1-.30*np.clip((xx/w-.5)**2*3+(y/h-.5)**2*3,0,1))[...,None];x=a0*(1-k)+x*k;x=x+cv2.GaussianBlur(np.random.default_rng(n).normal(0,1,(h,w)).astype('f4'),(0,0),.6*q)[...,None]*.011;cv2.imwrite(o,(np.clip(x,0,1)*255).astype('u1'),[1,96])
S=lambda x:(lambda x:x*x*(3-2*x))(max(0.,min(1.,x)))
M=[('gK',601,632,607),('gG',641,672,675),('gS',671,704,707),('gT',712,740,987),('gP',801,832,1016),('gW',761,790,1048),('gF',841,912,1078)]
if __name__=='__main__':
    os.makedirs('done3',exist_ok=True)
    for d in('P','W','F','K','G','S','T'):subprocess.run([sys.executable,'finish_film.py',f'raw2/{d}',f'g{d}'],check=True,stdout=subprocess.DEVNULL)
    os.makedirs('vr',exist_ok=True)
    for k in'VR':
        for f in glob.glob(f'raw2/{k}/*.png'):
            t='vr/'+os.path.basename(f)
            if not os.path.lexists(t):os.symlink(os.path.abspath(f),t)
    subprocess.run([sys.executable,'cock.py','vr','done3','639'],check=True);subprocess.run([sys.executable,'comp29.py','raw2/29','done3','557'],check=True)
    for d,a,b,n0 in M:
        for f in range(a,b+1):
            t=f'done3/{n0+f-a:04d}.jpg'
            if os.path.lexists(t):os.remove(t)
            if os.path.exists(f'{d}/{f:04d}.jpg'):os.symlink(os.path.abspath(f'{d}/{f:04d}.jpg'),t)
    J=[(f'raw2/A/A{f:03d}.png',f'done3/{740+f:04d}.jpg',S((f-4)/28),740+f) for f in range(1,57)]+[(f'raw2/B/B{f:03d}.png',f'done3/{796+f:04d}.jpg',1-S((f-148)/40),796+f) for f in range(1,191)]
    with ProcessPoolExecutor(4) as p:list(p.map(desk,[j for j in J if os.path.exists(j[0])]))
    miss=[n for n in range(557,1150) if not os.path.exists(f'done3/{n:04d}.jpg')];print('missing',len(miss),miss[:12])
    if miss:sys.exit()
    a=wavfile.read('snd/all.wav')[1].astype('f8')/32767;b=wavfile.read('snd/mix3.wav')[1].astype('f8')/32767;A=round(556/24*48000);a=np.pad(a[:A],((0,max(0,A-len(a))),(0,0)))
    r=lambda x:np.sqrt((x**2).mean());g=float(os.environ.get('G',.78));b=b*g;fo=2400;a[-fo:]*=np.linspace(1,0,fo)[:,None]**.5;b[:fo]*=np.linspace(0,1,fo)[:,None]**.5
    wavfile.write('snd/part3.wav',48000,(b*32767).astype('int16'));wavfile.write('snd/film.wav',48000,(np.concatenate([a,b])*32767).astype('int16'));v=['-c:v','libx264','-crf','17','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-movflags','+faststart','-shortest']
    os.makedirs('all3',exist_ok=True)
    for n in range(1,1150):
        s=os.path.abspath(f'../film/done/{n:04d}.jpg' if n<357 else f'done/{n:04d}.jpg' if n<539 else f'done3/{n:04d}.jpg');t=f'all3/{n:04d}.jpg'
        if os.path.lexists(t):os.remove(t)
        os.symlink(s,t)
    P=[subprocess.Popen(['ffmpeg','-v','error','-y','-framerate','24','-start_number',str(i),'-i','all3/%04d.jpg','-i',w,*v,o]) for i,w,o in((557,'snd/part3.wav','race-29-37.mp4'),(1,'snd/film.wav','race-1-37.mp4'))];[p.wait() for p in P];print('made')
