float sat(float t){return clamp(t,0.f,1.f);}
float ramp(float x,float a,float b){float t=sat((x-a)/(b-a));return t*t*(3-2*t);}
F pack(V p,float x){return F{p.x,p.y,p.z,x};}
// World units are millimetres in the atlas. Each magnification has its own local coordinates.
struct Cut {int a,b;float mix;};
Cut shots(float t){
 if(t<2.97)return{0,1,ramp(t,.21,1.54)};
 if(t<4.53)return{6,6,0};
 if(t<8.18)return{1,2,.80f-.53f*ramp(t,7.32,8.18)};
 if(t<11.7)return{1,3,min(1.f,.078f+.87f*ramp(t,8.18,9.21)+.08f*ramp(t,10.94,11.41))};
 if(t<14.04)return{4,5,ramp(t,13.62,14.04)};
 if(t<16.03)return{5,5,0};
 if(t<17.84)return{6,6,0};
 if(t<18.46)return{4,4,0};
 if(t<19.61)return{6,6,0};
 if(t<20.06)return{3,3,0};
 if(t<21.7)return{6,6,0};
 if(t<22.87)return{4,4,0};
 if(t<24.41)return{5,4,ramp(t,23.92,24.41)};
 if(t<25.75)return{4,1,ramp(t,25.14,25.75)};
 return{0,1,1-ramp(t,26.47,27.94)};
}
Params direct(int frame,int sample,int samples,int layer){
 float delta=(sample+.5f)/samples-.5f;
 float t=(frame+delta*.46f)/30.f, time=frame/30.f;
 Cut cut=shots(time);int mode=layer?cut.b:cut.a;
 float orbit=0.,dist=300.,wide=210.,pitch=0.,roll=0.,focus=0.,ap=.7,exposure=1.;
 float scroll=0.,slide=0.,lift=0.;V target={0,-28,15};
 float events[]={.02,3.11,3.91,5.21,6.16,7.1,16.16,17.03,18.48,19.15,20.2,27.99};
 for(float ev:events){
   float dt=t-ev; scroll+=ramp(dt,.01,.315);if(t>28.5&&ev<.1)dt-=29;
   slide+=ramp(dt,-.11,.138)-ramp(dt,.165,.5);lift+=ramp(dt,.11,.21)-ramp(dt,.27,.48);
 }
 float beat=ramp(t,20.3,20.61)-ramp(t,22.37,22.9);
 if(mode==0||(mode==1&&time<3.)){
    float k=time<3?ramp(t,.02,2.53):1-ramp(t,25.84,28.32);
    orbit=1.568-.343*k;pitch=.095+.16*k;roll=-.37+.33*k;
    target=V{12,-111,114}+(V{0,-22,15}-V{12,-111,114})*k;
    dist=542-252*k;wide=342-145*k;focus=34+12*k;ap=.64+.31*k;
 }else if(mode==6){
    float a=time<5?t-3:time<18?t-16:time<20?t-18.5:t-20.1;
    orbit=time<5?-.52+.22*a:time<18?.34-.23*a:time<20?-.41+.26*a:.15-.22*a;
    roll=time<5?-.135+.14*a:time<18?.1:-.075+.09*a; pitch=-.14+.14*a;
    target=V{-3,-2+3*a,2};dist=208.-23.*a;wide=110.-11.*a;focus=5;ap=1.64;
 }else if(time<8.18f){
    float k=ramp(t,4.5,8.25);
    orbit=1.12+.91*k;pitch=-.06+.47*k;roll=-.16+.28*k;
    target=V{0,-52,39}+(V{0,-28,-8}-V{0,-52,39})*k;
    dist=300+30*sin(k*3.14159);wide=228+24*sin(k*3.14159)-31*k;ap=.47;focus=13;
 }else if(time<11.7||mode==3){
    float k=ramp(t,8.19,9.88),d=ramp(t,10.79,11.78);
    orbit=2.03-.48*k-.13*(t-9.7)*k-.3*d; pitch=.41-.29*k-.17*d; roll=.12-.41*k;
    target=V{0,-28,-8}+(V{5,-47,22}-V{0,-28,-8})*k+V{3,1,15}*d;
    dist=300-166*k-43*d;wide=176-107*k-55*d;ap=.75;focus=2;
    if(time>17){dist=118;wide=72.-23.*(t-19.61);target=V{5,-46,22};orbit=1.25+.42*(t-19.61);}
 }else if(mode==4){
    float a=time<16?t-11.7:time<19?t-17.84:time<23?t-21.7:t-24.1;
    float m=time<16?sat(a/2.38):time<19?.18+.52*a:time<23?.22+.51*a:1.-sat(a/1.7);
    orbit=-.52+.9*m;roll=.12-.32*m;pitch=.15-.33*m;
    target=V{0,1,0}+V{7,-8,1}*m;dist=115-69*m;wide=66-48*m;focus=5;ap=1.13;
 }else if(mode==5){
    float k=time<17?sat((t-13.66)/2.4):1-sat((t-22.87)/1.54);
    orbit=.36-.72*k;pitch=.13-.17*k;roll=-.3+.5*k;
    target=V{0,0,0};dist=65-21*k;wide=37-15*k;ap=1.24;focus=3.;
 }else{
    float m=ramp(t,25.04,26.1),k=ramp(t,25.84,28.32);
    orbit=.42+.805*m+.343*k;pitch=.55-.295*m-.16*k;roll=.15-.19*m-.33*k;
    target=V{0,-22,15}+(V{12,-111,114}-V{0,-22,15})*k;
    dist=123+167*m+252*k;wide=46+151*m+145*k;focus=49-15*k;ap=.95-.31*k;
 }
 V z={sinf(orbit)*cosf(pitch),sinf(pitch),cosf(orbit)*cosf(pitch)};
 V x=simd_normalize(simd_cross(V{0,1,0},z));V y=simd_cross(z,x);V e=target+z*dist;
 float j=samples==4?((sample*2+sample/2)%4-1.5f)/4.f:delta;
 float jy=samples==4?((sample*3+1)%4-1.5f)/4.f:-delta;
 if(samples==6){const int nx[6]={1,4,0,5,2,3},ny[6]={5,0,2,3,1,4};j=(nx[sample]-2.5f)/6.f;jy=(ny[sample]-2.5f)/6.f;}
 if(samples==12){j=((sample*5)%12-5.5f)/12.f;jy=(((sample*7+3)%12)-5.5f)/12.f;}
 return {pack(e,t),pack(x*cosf(roll)+y*sinf(roll),wide/dist),pack(y*cosf(roll)-x*sinf(roll),dist-focus),pack(-z,ap),
 {scroll,slide,lift,beat},{float(mode),cut.mix,float(layer),exposure},{float(W),float(H),j,jy},{float(sample),float(samples),float(frame),float(cut.a)},{0,0,0,0}};
}
