"""Build a 14 s loop using the original watch impulse, new locks and sliding sounds."""
from pathlib import Path
# Retain the first film's synthesized tick and case resonances.
code=Path('src/tick.py').read_text()
exec(code.split('for beat in range(24):')[0].replace('sr*96//10','sr*14'))
def snap(t,level,base,pan=0,bright=.78):
    tones=[(base,.23,226),(base*2.207,.177,311),(base*3.86,.153,247),
           (base*7.143,.094,182),(base*11.744,.068,134)]
    prev=0.
    for i in range(int(.175*sr)):
        u=i/sr
        n=rng.uniform(-1,1)
        dry=bright*(n-.35*prev)*math.exp(-u*624)
        prev=n
        y=dry+sum(a*math.sin(math.tau*f*u+.075*math.exp(-u*320))*math.exp(-u*d) for f,a,d in tones)
        y*=level*(1-math.exp(-u*14280))
        j=(round(t*sr)+i)%size
        L[j]+=y*(1-pan)
        R[j]+=y*(1+pan)
def click(t,level,scale,pan=0):
    snap(t,level*.643,918*scale,pan)
    strike(t+.002,level*.82,scale,pan,1.18)
    strike(t+.012,.39*level,scale*.816,-pan,1.1)
def air(start,end,gain,side,lo,hi):
    # Swept bandpass for machined surfaces sliding apart.
    x=y=z=0
    for i in range(int(sr*(end-start))):
        u=i/sr/(end-start)
        envelope=math.sin(u*math.pi)**2
        n=rng.uniform(-1,1)
        x+=(n-x)*(lo+hi*u); y+=(n-y)*lo*.296; z+=(x-y-z)*.069
        f=gain*envelope*z;pan=(2*u-1)*side
        j=(round(start*sr)+i)%size
        L[j]+=f*(1-pan);R[j]+=f*(1+pan)
for beat in range(24):
    t=beat*.4+(4.4 if beat>=6 else 0.)
    sign=(-1)**beat;pan=.084*sign
    mag=(.95 if 6.63<t<11.58 else .673)*rng.uniform(.93,1.)
    pitch=1+sign*.049
    strike(t+.002,.52*mag,pitch*1.11,pan,1.77)
    strike(t+.016,.92*mag,pitch,-pan,1.)
    strike(t+.034,.227*mag,pitch*.76,-pan,1.39)
for time,level,scale,pan in [
 (.127,.89,1.23,.1),(.566,.74,.741,-.15),(.879,.501,1.42,.18),(1.089,.8,.854,-.1),
 (1.297,.615,.764,.228),(1.585,.76,1.13,-.24),(1.738,.87,.71,.1),
 (2.035,.52,.881,-.23),(2.267,.622,.84,.16),(2.439,.532,1.21,-.12),
 (2.73,.4,1.33,.21),(3.021,.522,1.,.16),(3.216,.4,.812,-.18),
 (3.506,.54,.767,-.065),(3.757,.658,.797,.23),(4.01,.344,1.252,-.25),
 (5.594,.482,1.25,-.17),(6.281,.537,.677,-.18),(6.385,.82,.762,.1),
 (6.49,.731,.97,-.178),(6.57,.818,.81,.136),(6.701,.67,.754,.05),
 (11.49,.5,.974,-.14),(12.134,.524,.884,.11),(12.347,.68,1.11,.2),
 (12.616,.719,.854,-.1),(12.773,.716,.632,.216),(12.87,.757,1.168,-.24),
 (13.046,.7,.69,.06),(13.169,.58,1.079,-.075),(13.26,.46,1.283,.11),
 (13.408,.51,1.334,.063),(13.55,.883,.836,.2),(13.62,.743,1.17,-.15),
 (13.893,1.,1.235,.016)]:
    click(time,level,scale,pan)
for j in range(7):
    side=(-1)**j*.273
    for start in [1.419+.064*(j%5),12.569+.036*j]:
        for k in range(4):
            strike(start+k*.031,.123*rng.uniform(.8,1.3),1.23+.071*j,side,2.)
for t,g,f in [(.088,.277,242),(1.18,.318,182),(2.093,.247,171),(3.65,.41,189),
              (6.56,.473,141),(12.544,.419,261),(13.48,.344,239),(13.904,.73,171)]:
    snap(t,g,f,.01,.344)
air(.01,1.24,.278,-.37,.019,.049)
air(.981,3.718,.29,.327,.012,.031)
air(3.84,5.723,.346,-.581,.017,.053)
air(4.98,6.724,.344,.514,.02,.078)
air(6.533,7.824,.084,-.343,.028,.025)
air(7.5,9.51,.154,.21,.008,.049)
air(9.39,10.824,.146,-.54,.018,.06)
air(10.828,12.511,.39,.51,.048,-.026)
air(12.07,13.9,.292,-.314,.012,.064)
# Circular reflections preserve the decay over the seam.
exec(code[code.index('# Very short'):].replace('s=6920','s=19648').replace('build/tick.wav','v2/build/sound.wav'))
