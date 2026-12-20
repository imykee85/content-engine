"""Impulse responses for the unlock and drop. One period with wrap-around tails."""
import math, random, wave, array
sr=48000
size=sr*96//10
L,R=[0.]*size,[0.]*size
rng=random.Random(84)
def strike(time,level,scale,pan,short):
    tones=[(625,.24,97),(1452,.29,253),(2523,.36,296),(3230,.25,322),
           (4685,.16,340),(7287,.105,411),(921,.12,171),(2037,.09,197)]
    last=0
    for i in range(sr//10):
        t=i/sr
        env=1-math.exp(-t*15834)
        n=rng.uniform(-1,1)
        x=(1.18*n-.63*last)*math.exp(-t*1127)+.13*n*math.exp(-t*179)
        last=n
        for f,a,d in tones:
            x+=a*math.sin(math.tau*f*scale*t)*math.exp(-t*d*short)
        j=(int(time*sr)+i)%size
        L[j]+=level*(1-pan)*x*env
        R[j]+=level*(1+pan)*x*env
for beat in range(24):
    sign=(-1)**beat
    t=beat*.4
    mag=.947+.047*math.sin(beat*.261799)+rng.uniform(-.025,.025)
    pan=.062*sign
    pitch=1+sign*.049
    strike(t+.002,.52*mag,pitch*1.11,pan,1.77)
    strike(t+.016,.92*mag,pitch,-pan,1.)
    strike(t+.034,.227*mag,pitch*.76,-pan,1.39)
# Very short case and room returns, with the same circular boundary as the camera.
for chan in [L,R]:
    for lag,gain in [(101,.11),(208,.08),(790,.036),(1289,.022)]:
        lag+=rng.randrange(19)
        old=chan[-lag:]+chan[:-lag]
        for i,x in enumerate(old):
            chan[i]+=x*gain
s=6920/max(max(map(abs,L)),max(map(abs,R)))
out=array.array('h',(round(s*x) for pair in zip(L,R) for x in pair))
with wave.open('build/tick.wav','wb') as f:
    f.setparams((2,2,sr,0,'NONE','uncompressed'))
    f.writeframes(out.tobytes())
