import numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
seg=dict(starter=(.45,1.35),catch=(1.36,2),valves=(2.08,2.58),spark=(2.7,3.16),pistons=(3.17,4.16),flight=(4.2,5.5),whistle=(5.55,6.45),wheel=(6.5,6.9),pullback=(6.95,7.7),slam1=(8.2,8.45),slam3=(9.2,9.45),slam5=(10.2,10.45),nut=(11.06,11.2),lamps=(11.35,12.1),rev=(12.2,12.95),brk=(13.17,13.45),launch=(13.5,14.15),passby=(14.2,14.5),race=(14.55,14.8))
s=butter(1,[200,8000],'band',fs=48000,output='sos');X={}
for k in ('engine','mech','fx','hit','air','room','mix'):
    x=wavfile.read(f'stem_{k}.wav' if k!='mix' else 'mix.wav')[1].astype(float)/32767*(3 if k!='mix' else 1);X[k]=np.stack([sosfilt(s,x[:,c]) for c in (0,1)],1)
print(f"{'':9}"+''.join(f'{k:>8}' for k in X))
for n,(a,b) in seg.items():print(f'{n:9}'+''.join(f'{20*np.log10(np.sqrt((x[int(a*48000):int(b*48000)]**2).mean())+1e-6):8.1f}' for x in X.values()))
