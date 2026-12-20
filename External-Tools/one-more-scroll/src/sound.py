"""One More Scroll. Original circular score and foley synthesized entirely from signals."""
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile
from movie import clock
import time
start=time.time()
sr=48000
N=29*sr
out=np.zeros((N,2),float)
rng=np.random.default_rng(2649)
pi=np.pi
def vector(sec):return np.arange(round(sec*sr))/sr
def freq(key):return 440*2**((key-69)/12.)
def noise(t,lo,hi):
    a=sosfilt(butter(3,[lo,hi],fs=sr,btype='bandpass',output='sos'),rng.standard_normal(len(t)))
    return a/max(.000001,a.std())
def env(t,a=.007,b=.07):
    return np.clip(t/a,0,1)**1.35*np.clip((t[-1]-t)/b,0,1)**1.45
def send(pos,wave,level,pan=0,wet=.12):
    # Small room, alternating first reflections and soft crossed delay
    for off,g,p in [(0,1,pan),(.027,.52*wet,-.65),(.049,.43*wet,.75),(.182,.47*wet,-pan),(.363,.25*wet,.16),(.548,.14*wet,-.22)]:
        j=round((pos+off)*sr)%N
        a=wave[:,None]*level*g*np.sqrt(.5+np.array([-1,1])*np.asarray(p).reshape(-1,1)*.43)
        l=min(len(a),N-j);out[j:j+l]+=a[:l];out[:len(a)-l]+=a[l:]
def strike(pos,key,g=.09,s=.8,p=0,bright=1.):
    t=vector(s);a=2*pi*freq(key)*t
    bell=np.sin(a+.65*bright*np.sin(2*a)*np.exp(-t*65))+.24*np.sin(a*2.001)*np.exp(-t*12)+.164*bright*np.sin(a*3.019)*np.exp(-t*21)
    send(pos,bell*np.exp(-t*4./s)*env(t,.004,.064),g,p,.65)
def hit(pos,g=.19,deep=48):
    t=vector(.79)
    send(pos,np.sin(2*pi*(deep*t+4.13*(1-np.exp(-t*34))))*env(t,.004,.24)*np.exp(-t*7.8),g,0,.07)
def rush(pos,s,level=.036,polarity=1):
    t=vector(s);x=t/s
    swell=np.sin(pi*x)**2
    glide=2*pi*s*(54*x+123*x**3/3.)
    whoosh=noise(t,144,1630)*1.2+noise(t,54,350)+noise(t,1700,6100)*.32+np.sin(glide)*.63
    if polarity==-1:whoosh=whoosh[::-1]
    send(pos-s*.51,whoosh*swell**1.92,level,polarity*(x*2-1)*.66,.29)
def swipe(pos,num):
    # Short friction lead-in, then the page landing and a quiet haptic double tick
    t=vector(.33);v=t/.33
    fb=noise(t,470,2600)*np.sin(pi*v)**3+.328*noise(t,2500,9200)*np.sin(pi*v)**6
    send(pos-.086,fb,.062 if num not in (3,4,5) else .023,v-.5,.073)
    t=vector(.068)
    ch=(.55*noise(t,960,3790)+np.sin(2*pi*(.8*(num%4+1)*80*t+6.1*(1-np.exp(-90*t)))))*np.exp(-90*t)*env(t,.001,.026)
    send(pos+.021,ch,.17,-.03,.02)
    send(pos+.256,ch[::-1]*.17,.21,.1,.0)
    if num not in (3,4,5):strike(pos+.229,[81,73,76,73,81,80,73,71,69,68,88,76][num],.038,.24,.18)
def pulse(pos,key,p):
    t=vector(.216)
    send(pos,env(t,.015,.08)*np.exp(-13*t)*np.sin(2*pi*(freq(key)*t+14*(1-np.exp(-25*t)))),.062,p,.42)
# Eight overlapping soft chords with micro-detuned upper voices.
for pos,dur,ch in [
    (-.42,4.14,[38,50,57,61,64,69]),(3.0,3.54,[35,47,54,57,62,66]),
    (5.85,3.62,[30,42,54,57,61,64]),(8.74,4.56,[33,45,52,59,61,66]),
    (12.55,4.13,[35,47,54,57,62,66]),(16.1,4.68,[30,42,49,56,57,61]),
    (20.24,4.63,[38,50,57,61,64,69]),(24.07,5.07,[33,45,52,57,59,64])]:
    t=vector(dur)
    for i,k in enumerate(ch):
        a=2*pi*freq(k)*t
        w=np.sin(a+.37*np.sin(t*4.+i))+.57*np.sin(a*1.0029+.6)+.16*np.sin(2*a+.31*np.sin(t*3.))
        p=[0,.07,-.46,.48,-.63,.61][i]
        send(pos,w*env(t,.54+.061*i,.65)*(.89+.11*np.cos(2*pi*1.35*t)),[.074,.048,.031,.024,.017,.013][i],p,.41)
# Subdued pulse, subdivisions tighten under the second run of swipes.
for p in [.19,.89,1.6,2.29,3.11,3.91,4.55,5.39,6.22,7.16,8.15,9.45,10.33,11.72,12.59,13.28,14.48,15.08,16.18,17.04,17.84,18.48,19.15,19.63,20.22,20.52,21.69,22.16,22.66,23.12,23.61,24.39,25.62,26.42,27.14,28.01]:
    hit(p,.128 if 16<p<20 else .157)
for i,p in enumerate([.02,3.11,3.91,5.21,6.16,7.1,16.16,17.03,18.48,19.15,20.2,27.99]):swipe(p,i)
for i,(p,d,g) in enumerate([(.78,1.38,.061),(2.95,.48,.043),(4.54,.63,.039),(8.43,1.33,.037),(11.69,1.09,.062),(13.93,.56,.038),(16.03,.36,.038),(17.85,.36,.031),(19.61,.29,.036),(20.41,.95,.059),(21.7,.59,.054),(22.87,.39,.028),(24.24,.68,.039),(25.5,.83,.046),(27.29,1.85,.043)]):
    rush(p,d,g,1 if i<12 else -1)
for p in [4.63,5.54,6.46,7.37,9.43,12.04,21.83,22.34,24.7]:
    pulse(p,76,-.37);pulse(p+.23,81,.43)
for p in [14.56,23.12]:
    for j in range(19):
        strike(p+rng.uniform(.01,.54),rng.choice([86,90,93,97,100]),rng.uniform(.005,.016),rng.uniform(.104,.46),rng.uniform(-.88,.88),.44)
    strike(p+.48,74,.083,1.07,-.19)
for p,k,g in [(.74,76,.084),(1.08,81,.064),(2.22,73,.039),(5.1,78,.037),(7.52,76,.051),(9.52,69,.069),(10.3,76,.067),(11.69,62,.082),(12.54,74,.089),(13.19,78,.06),(20.44,62,.145),(20.53,69,.098),(20.68,76,.085),(20.93,81,.105),(21.71,78,.091),(22.15,73,.092),(22.61,76,.071),(24.32,69,.067),(25.61,73,.069),(26.62,71,.057),(27.31,69,.056)]:
    strike(p,k,g,1.55,.28*np.sin(p),.67)
out-=out.mean(axis=0)
mix=np.tanh(out*1.65)
mix*=.845/np.max(np.abs(mix))
print('seam',mix[0]-mix[-1],'peak',np.max(abs(mix)),'rms',np.sqrt(np.mean(mix**2)))
wavfile.write('work/sound.wav',sr,np.int16(mix*32767.))
clock('synthesis',start)
