#pragma once
#include "watch.h"
struct Uniform {F4 X,Y,Z,aim,jitter,extra;F4 pose[64],offset[64];};
double ease(double a,double b,double x){
 double u=clamp((x-a)/(b-a),0.,1.);return u*u*u*(u*(6*u-15)+10);
}
double wrap(double t){return t-14*floor(t/14);}
double running(double t){return t-clamp(t-2.2,0.,4.4);}
Beat motion(double t){
 // Same 24 simulated beats. Park at an extremum during the exploded interval.
 double f=running(wrap(t))*30;
 int i=clamp(int(f),0,287);
 Beat a=beats[i],b=beats[i+1];double w=f-i;
 return {a.swing+(b.swing-a.swing)*w,a.train+(b.train-a.train)*w,a.pallet+(b.pallet-a.pallet)*w};
}
struct Mark{double t,eyeX,eyeY,eyeZ,x,y,z,width,bank;};
// World-space camera rail and focus marks. The sightline slips under the dial
// before passing through the gap between the two side bridges.
const Mark marks[]={
 {0, 21,-39,72, .94,1.0,.62,34, -11},
 {.84, 31,-50,56, .822,2.12,4,31.2,-6},
 {1.56,36,-58,47,0,2.5,9.3,32.42,0},
 {2.55,23,-74,42,0,2.5,12.43,33.42,3},
 {3.57,-9,-76,43,0,2.5,12.34,33.61,4},
 {4.08,-24,-63,40.5,0,2.5,11.3,31.35,4},
 {4.76,-10,-29,22.44,0,2.5,7.71,22,0},
 {5.21,-4.2,-14,14.91,-.914,.35,5.473,14.287,-7},
 {5.62,-2.01,-6.19,8.344,-.71,2.77,3.33,9.48,-12},
 {6.08,-.19,.16,6.61,-.27,5.4,2.55,7.05,-11},
 {6.61,.19,3.24,5.36,-.86,6.82,1.77,5.17,-7},
 {7.18,.37,4.78,3.968,-1.44,6.984,1.59,2.61,4},
 {7.83,-1.97,4.844,4.16,-1.31,6.75,1.6,3.66,11},
 {8.41,-3.353,2.18,5.094,-.883,4.86,1.32,4.95,11},
 {8.94,-2.419,-.12,5.18,-.22,2.691,1.55,4.55,4},
 {9.42,.199,-1.83,4.38,.09,1.439,1.605,3.803,0},
 {9.93,2.22,-3.939,7.542,.187,-.666,1.96,6.284,-10},
 {10.56,3.227,-6.762,6.146,0,-3.752,2.42,6.09,-16},
 {11,2.217,-8.257,8.458,0,-3.49,2.27,8.29,-12},
 {11.47,1.113,-14.86,13.562,0,.65,3.36,13.706,-4},
 {11.97,-6.16,-31.3,19.36,0,2.39,7.27,22,1},
 {12.61,-16,-62,36,0,2.5,12.47,34.69,6},
 {13.17,-3,-56,53,0,2.5,6.77,32.92,3},
 {13.655,15,-45,66,0,2.5,2.1,34.36,-5.35},
 {14,21,-39,72,.94,1.0,.62,34,-11}
};
Mark rail(double t){
 const int n=sizeof(marks)/sizeof(Mark)-1;
 int j=0;while(j<n-1&&t>marks[j+1].t)++j;
 Mark p=j?marks[j-1]:marks[n-1],a=marks[j],b=marks[j+1],q=j+1<n?marks[j+2]:marks[1];
 if(!j)p.t-=14;if(j==n-1)q.t+=14;
 Mark m{};double dt=b.t-a.t,u=(t-a.t)/dt;
 auto get=[&](double Mark::*k){
  double l=(a.*k-p.*k)/(a.t-p.t),d=(b.*k-a.*k)/dt,r=(q.*k-b.*k)/(q.t-b.t);
  auto slope=[](double a,double b){return a*b<=0.?0.:2*a*b/(a+b);};
  return a.*k+(3-2*u)*u*u*(b.*k-a.*k)+dt*u*(1-u)*((1-u)*slope(l,d)-u*slope(d,r));
 };
 return {t,get(&Mark::eyeX),get(&Mark::eyeY),get(&Mark::eyeZ),get(&Mark::x),get(&Mark::y),get(&Mark::z),get(&Mark::width),get(&Mark::bank)};
}
Uniform shot(double time){
 double t=wrap(time);Beat b=motion(t);Mark c=rail(t);
 F3 aim={float(c.x),float(c.y),float(c.z)};
 F3 eye={float(c.eyeX),float(c.eyeY),float(c.eyeZ)};
 F3 z=simd_normalize(eye-aim);
 F3 y0=simd_normalize(simd_cross(z,F3{1,0,0})),x0=simd_cross(y0,z);
 F3 x=x0*float(cos(c.bank*deg))+y0*float(sin(c.bank*deg));
 F3 y=simd_cross(z,x);
 Uniform u={simd_make_float4(x,2/c.width),simd_make_float4(y,1.125/c.width),simd_make_float4(z,simd_length(eye-aim)),simd_make_float4(aim,0)};
 auto state=[&](double a,double b,double c,double d){return ease(a,b,t)*(1-ease(c,d,t));};
 auto set=[&](int g,double h,P center=O,double a=0,P shift=P{}){
  u.pose[g]={float(center.x),float(center.y),float(cos(a)),float(sin(a))};
  u.offset[g]={float(shift.x),float(shift.y),float(h),0};
 };
 for(int i=0;i<COUNT;i++)set(i,0);
 double wide=clamp((c.width-7)/18,0.,1.);
 double blank=state(1.71,2.57,5.97,6.84);
 u.extra={float(1-blank),float(wide),float(clamp(6.15/c.width,.046,2.41)*(1.-.66*wide)),0};
 double base=state(1.6,3.42,5.91,6.77),housing=state(1.04,3.27,11.77,12.89);
 set(BASE,-5.96*base);
 set(SHELL,-11.26*housing);set(BAND,-11.26*housing);
 set(CROWN,-11.26*housing,O,0,{4.68*state(.9,2.28,12.89,13.69),0});
 set(REHAUT,-2.92*state(1.29,3.54,11.75,12.74));
 double dial=state(.961,3.028,12.29,13.115),bez=state(.39,2.87,12.46,13.61);
 double sapphire=.18*state(.0,1.05,13.22,14.)+.82*state(.44,2.53,12.77,13.63);
 set(GLASS,30.53*sapphire,O,.19*sapphire);
 set(BEZEL,25.795*bez,O,-.21*bez);
 set(FACE,15.527*dial,O,-.285*dial);
 set(SPINDLE,15.527*dial,O,-.285*dial);
 double clock=running(t)-(9.6*ease(7,10,t));
 double second=clock*.104719755;
 set(HOUR,18.61*state(.912,2.995,12.336,13.195),O,55*deg-second/720+.261*dial);
 set(MINUTE,20.65*state(.814,2.958,12.385,13.28),O,-56*deg-second/60-.369*dial);
 set(SECOND,22.83*state(.718,3.02,12.42,13.44),O,-151*deg-second-.788*dial);
 double bridge=state(1.77,3.55,11.61,12.66);
 double split=state(2.608,4,11.51,12.193);
 set(LEFT,7.61*bridge,O,0,{-2.17*split,0});
 set(RIGHT,8.567*bridge,O,0,{2.17*split,0});
 double cock=state(1.446,3.578,10.94,12.41);
 set(COCK,10.289*cock,B,0,{2.805*split,-.48*split});
 P pivots[]={{-4.495,-.169},{4.495,-.169},{-5.52,1.87},{5.52,1.87},{-5.329,-5.121},B+polar(-.46,3.17),B+polar(-.46,5.04)};
 for(int j=0;j<7;j++){
  double release=state(1.301+.064*(j%5),2.911+.093*(j%5),12.11+.036*j,12.815+.029*j);
  P travel=j<5?P{(j%2?1.:-1.)*(3.562+.497*(j%3)),.141*j}:P{4.15,-.507};
  if(j==4)travel={1.07,-3.76};
  set(BOLT1+j,(j<5?(j==4?10.79:12.08+.62*(j%4)):12.247+.73*(j-5))*release,pivots[j],tau*1.7*release,travel*split);
 }
 // Vertical lifts start at the uppermost pinion. Horizontal separation follows clearance.
 double gear=state(2.237,3.657,5.51,6.409),lift=state(2.418,3.79,5.29,6.527);
 double fan=state(3.238,4.08,4.94,5.663);
 set(ESC,0,E,b.train);
 set(FOURTH,-2.427*lift,A,-b.train*15/36,{-1.291*fan,0});
 set(THIRD,2.362*gear,D,b.train*15/72,{.305*fan,1.108*fan});
 set(BARREL,5.46*state(2.203,3.624,5.676,6.586),C,-b.train*15/144,{1.58*fan,.382*fan});
 set(LEVER,0,F,b.pallet);
 double bal=state(2.274,3.62,5.528,6.558);
 P shift={-.969*fan,-.618*fan};
 set(BAL,3.711*bal,B,b.swing,shift);set(COIL,3.711*bal,B,0,shift);set(STUD,3.711*bal,B,0,shift);
 return u;
}
