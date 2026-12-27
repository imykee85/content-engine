import numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
s=butter(1,[200,8000],'band',fs=48000,output='sos')
def L(x,a,b):return 20*np.log10(np.sqrt((x[int(a*48000):int(b*48000)]**2).mean())+1e-6)
F=dict(wheel=(357,373),mirror=(373,387),orange=(389,394),drift=(403,409),above=(417,441),over=(444.5,448),ours=(449,453),tail=(461,473),bang=(462.5,464.5),drone=(473,501),three=(503,512),smoke=(520,535),white=(545,556))
X={}
for k in('engine','mech','fx','hit','air','mix'):
    x=wavfile.read(f'stem_{k}.wav' if k!='mix' else 'mix.wav')[1].astype(float)/32767*(3 if k!='mix' else 1);X[k]=np.stack([sosfilt(s,x[:,c]) for c in(0,1)],1)
print(' '*9+''.join(f'{k:>8}' for k in X))
for n,(a,b) in F.items():print(f'{n:9}'+''.join(f'{L(x,(a-357)/24,(b-357)/24):8.1f}' for x in X.values()))
m=wavfile.read('first.wav')[1].astype(float)/32767;m=np.stack([sosfilt(s,m[:,c]) for c in(0,1)],1);print('first film: launch',L(m,13.5,14.15).round(1),'pass',L(m,14.2,14.5).round(1),'race',L(m,14.55,14.8).round(1))
