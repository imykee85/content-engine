#pragma once
#include "shape.h"
// E and B lie on the escapement centre line. The train winds up the left flank.
const P B={0,-3.99},E={0,3.36},F={0,.65};
const double az=135*deg, bz=36*deg, cz=-33*deg;
const P A=E+polar(az,.151*25.5),D=A+polar(bz,.20*22.5),C=D+polar(cz,.18*27);
double mesh(double theta,int n,int k,double a){return theta+PI-PI/k+(theta-a)*n/k;}
Path teeth(int n,double mod){
 // Involute flanks. A 24-degree pressure angle permits the small, fifteen-leaf pinions.
 double a=24*deg,r=n*mod*.5,base=r*cos(a),root=r-mod*1.18, tip=r+mod*.92;
 auto width=[&](double d){double t=acos(min(1.,base/d));return PI*.474/n+tan(a)-a-tan(t)+t;};
 double w=width(root),pitch=tau/n;
 Path p;
 for(int j=0;j<n;j++){
  double center=j*pitch;
  p.push_back(polar(center-pitch*.5,root));
  p.push_back(polar(center-w-.095*mod/r,root));
  for(int i=0;i<7;i++){double d=root+(tip-root)*(i+.26)/6.36;p.push_back(polar(center-width(d),d));}
  p.push_back(polar(center-width(tip)*.75,tip));
  p.push_back(polar(center+width(tip)*.75,tip));
  for(int i=6;i>=0;i--){double d=root+(tip-root)*(i+.26)/6.36;p.push_back(polar(center+width(d),d));}
  p.push_back(polar(center+w+.095*mod/r,root));
 }
 return p;
}
Path window(double r,double R,double halfWidth,double span,double phase,double bend=0){
 // Fillets at both ends of each tapered spoke.
 Path p;
 for(int i=0;i<=30;i++) p.push_back(polar(phase+asin(halfWidth/R)+(span-2*asin(halfWidth/R))*i/30+bend,R));
 for(int i=0;i<=16;i++) p.push_back(polar(phase+span-asin(halfWidth/r)-(span-2*asin(halfWidth/r))*i/16,r));
 Path out;
 for(int i=0,n=p.size();i<n;i++){
  if(i!=0&&i!=30&&i!=31&&i!=n-1){out.push_back(p[i]);continue;}
  P a=p[(i+n-1)%n]-p[i],b=p[(i+1)%n]-p[i];
  for(int j=0;j<=5;j++){double t=j*.2;out.push_back(p[i]+a.unit()*(min(.11,.48*a.len())*(1-t)*(1-t))+b.unit()*(min(.11,.48*b.len())*t*t));}
 }return out;
}
void wheel(int n,double mod,int arms,double z,double h,int m,double angle){
 double rr=n*.5*mod-1.18*mod,r=rr-.32;
 vector<Path> p={teeth(n,mod),circle({},.23)};
 for(int i=0;i<arms;i++)p.push_back(window(.61,r,.107,tau/arms,tau*i/arms+angle,.09));
 extrude(p,z,h,m,.019);
 ring({},r+.08,r+.105,z+h,.009,COPPER,.004,182);
 ring({},rr-.088,rr-.058,z+h,.012,GILT,.005,182);
 ring({},.245,.564,z+h,.037,m,.016);
}
void screw(P c,double r,double z,double a,int m=BLUED){
 ring(c,r*.91,r*1.24,z,.045,POLISH,.016,56);
 disk(c,r*1.035,z,.048,GROOVE,.01,48);
 disk(c,r*.955,z+.048,.015,GROOVE,.005,48);
 Path p;
 double cut=.116;
 for(int i=0;i<=32;i++)p.push_back(polar(cut+(PI-2*cut)*i/32,r*.97));
 for(int i=0;i<2;i++)extrude({place(p,c,a+i*PI)},z+.049,.089,m,min(.023,r*.085),m==BLUED?BLUED:POLISH);
}
void stone(P c,double r,double z){
 lathe(c,JEWEL,{{.0,z,180},{.74*r,z,166},{r,z+.21*r,88},{.94*r,z+.45*r,58},{.69*r,z+.59*r,14},{.57*r,z+.62*r,2},{.41*r,z+.60*r,-16},{.23*r,z+.48*r,-48},{0,z+.47*r,0}},64);
 disk(c,r*.26,z+.43*r,.145*r,POLISH,.04*r,48);
}
void bearing(P c,double r,double z){
 ring(c,.51*r,r,z,r*.176,GILT,r*.057,88);
 ring(c,.45*r,.86*r,z+.143*r,r*.09,COPPER,r*.035,88);
 ring(c,.47*r,.74*r,z+.20*r,.097*r,GOLD,r*.036,80);
 stone(c,.595*r,z+.167*r);
}
void escape(){
 Path p;
 for(int i=0;i<15;i++){
  double t=i*tau/15-PI/2;
  for(auto [x,r]:vector<pair<double,double>>{{-17,1.69},{-13,1.69},{-11,1.718},{-6.2,1.972},{-5.2,2.075},{-5.1,2.178},{-1.2,2.19},{0,2.18},{0,2.115},{-1.05,2.038},{-.7,1.983},{3.7,1.736},{5.2,1.705}})p.push_back(polar(t+x*deg,r));
 }
 vector<Path> paths={p,circle({},.25)};
 for(int i=0;i<5;i++)paths.push_back(window(.514,1.467,.088,tau/5,i*tau/5,.22));
 extrude(paths,1.29,.275,GOLD,.019);
 ring({},1.534,1.57,1.565,.012,GILT,.006,160);
 ring({},.255,.478,1.565,.07,GOLD,.021);
 ring({},.15,.315,1.625,.062,POLISH,.024);
 bearing({},.295,1.687);
}
void pinion(int n,double mod,double z,double h){
 vector<Path> paths={teeth(n,mod)};
 int N=n==15?3:6;
 for(int i=0;i<N;i++)paths.push_back(circle(polar(i*tau/N,.917),.088,24));
 extrude(paths,z,h,STEEL,.025);
 for(int i=0;i<N;i++){
  P c=polar(i*tau/N,.917);
  disk(c,.091,z,.057,GROOVE,.012,24);
 }
}
void train(Beat b){
 double e=b.train+30*deg;
 double a=mesh(az,15,36,e),d=mesh(bz,15,30,a),c=mesh(cz,18,36,d);
 mount(E,e);disk({},.195,-.22,1.6,STEEL);extrude({teeth(15,.151)},.79,.412,STEEL,.024);ring({},.145,.496,1.2,.09,BLUED);
 escape();
 mount(A,a);disk({},.203,-.22,1.58,POLISH);
 wheel(36,.151,6,.838,.298,BRASS,.16);
 ring({},.194,.442,1.169,.085,GOLD);
 ring({},.197,.345,1.25,.105,POLISH);
 pinion(15,.20,1.36,.44);
 ring({},1.045,1.081,1.8,.014,DARK,.006);
 ring({},.196,.753,1.80,.092,SATIN,.039);
 ring({},.18,.582,1.89,.05,BLUED);bearing({},.453,1.94);
 mount(D,d);disk({},.212,-.22,2.06,STEEL);
 wheel(30,.20,6,1.415,.34,GOLD,.07);
 ring({},.187,.454,1.79,.166,COPPER);
 pinion(18,.18,1.956,.401);
 ring({},1.115,1.166,2.357,.014,DARK,.006);
 ring({},.22,.787,2.357,.054,SATIN);
 ring({},.205,.643,2.407,.058,BLUED);bearing({},.508,2.465);
 mount(C,c);disk({},.21,-.22,2.156,STEEL);
 disk({},1.494,.31,1.68,DARK,.07,164);
 extrude({teeth(36,.18)},2.005,.294,BRASS,.022);
 ring({},.621,2.878,2.299,.124,BRASS,.03,172);
 ring({},.72,2.58,2.423,.04,DIAL,.018,180);
 ring({},2.275,2.364,2.463,.023,POLISH,.009,180);
 ring({},.878,.92,2.463,.018,BRASS,.008,144);
 for(int i=0;i<12;i++){
  double ang=tau*i/12;
  extrude({capsule(polar(ang,1.054),polar(ang,2.122),.079,7)},2.463,.047,GILT,.018);
  screw(polar(ang,2.655),.111,2.423,ang+.742,STEEL);
 }
 bearing({},.628,2.423);
}
void fork(Beat b){
 mount(F,b.pallet);
 // The stones enter the lower sector of the escape wheel on alternating sides.
 for(int s:{-1,1}){
  double angle=-PI/2+s*30*deg;
  P radial=polar(angle),tangent=radial.ortho();
  P face=E-F+radial*2.118;
  P u=(face+tangent*.111).turn(polar(-s*.108));
  P v=radial.turn(polar(-s*.108));
  P end=u+v*.315;
  extrude({capsule({s*.062,-.077},end,.118)},1.70,.174,STEEL,.033);
  extrude({place(soften({{0,-.098},{.397,-.098},{.397,.098},{0,.098}},.023,3),u,v.arg())},1.277,.498,RUBY,.02);
  extrude({capsule(u+v*.284,u+v*.386,.128)},1.778,.125,BLUED,.021);
 }
 extrude({soften({{-.185,.01},{-.091,-3.529},{-.291,-3.86},{-.316,-4.266},{-.126,-4.145},{-.094,-4.026},{-.094,-3.876},{.094,-3.876},{.094,-4.026},{.126,-4.145},{.316,-4.266},{.291,-3.86},{.091,-3.529},{.185,.01}},.035)},1.676,.174,STEEL,.028);
 disk({},.155,-.22,2.024,STEEL);
 disk({},.286,1.67,.231,STEEL,.034);bearing({},.217,1.901);
}
void spring(double swing){
 // Angular displacement decreases to zero at the stud. First-order constant arc length.
 const int N=1200;
 const double lead=-.46, total=7.25*tau, r0=.619, r1=3.17;
 auto axis=[&](double u){
  double r=r0+(r1-r0)*u;
  double f=1.-u*u*(3-2*u);
  double rad=r/(1-6*swing*u*(1.-u)/total);
  return polar(lead+(u-1)*total+swing*f,rad);
 };
 const int k=8;
 V old[k];
 for(int i=0;i<=N;i++){
  double u=double(i)/N;
  P p=axis(u),rad=(axis(u-.0001)-axis(u+.0001)).unit().ortho();
  V row[k];
  for(int j=0;j<k;j++){
   double a=(j+.5)*tau/k;P v=polar(a);
   P offset=rad*(copysign(.015,v.x)+.015*v.x);
   row[j]=vertex(p+offset,2.689+copysign(.037,v.y)+.015*v.y,rad*v.x,v.y,HAIR);
  }
  if(i)for(int j=0;j<k;j++){int h=(j+1)%k;quad(old[j],old[h],row[h],row[j]);}
  copy(row,row+k,old);
 }
 P u=polar(lead,r1);ring(u,.06,.164,2.59,.217,STEEL,.02,48);disk(u,.079,2.561,.239,GOLD,.02,36);
}
void balance(Beat b){
 mount(B,b.swing);
 double R=balanceRadius;
 disk({},.18,-.22,3.065,STEEL);
 disk({},.773,1.428,.22,BLUED,.052,128);
 disk({0,.667},.088,1.633,.267,RUBY,.019,44);
 // Three swept arms and fitted timing weights.
 vector<Path> parts={circle({},R-.18,220),circle({},.238)};
 for(int i=0;i<3;i++)parts.push_back(window(.745,R-.467,.142,tau/3,i*tau/3+.122,.175));
 extrude(parts,2.047,.231,GOLD,.041);
 ring({},R-.456,R,1.94,.524,GOLD,.073,280);
 ring({},R-.373,R-.088,2.464,.022,BRASS,.01,256);
 ring({},R-.472,R-.436,2.417,.036,GILT,.014,256);
 ring({},.192,.636,2.276,.183,GILT,.047,104);
 disk({},.491,2.459,.111,BLUED);
 ring({},.158,.4,2.57,.173,GOLD);
 for(int i=0;i<12;i++){
  double a=tau*i/12+.294;
  P c=polar(a,R-.224);
  if(i%3==0)screw(c,.145,2.486,a+.6,BLUED);
  else{
   disk(c,.108,2.486,.026,COPPER,.012,36);
   disk(c,.082,2.51,.056,STEEL,.017,36);
  }
 }
 // Pin to the rotating collet.
 double ang=-.46-.25*tau;
 extrude({capsule(polar(ang,.31),polar(ang,.67),.059,8)},2.604,.135,GILT,.018);
 mount(B);spring(b.swing);
}
void frame(){
 P O={0,2.5};
 mount(O);
 disk({},10.977,-.885,.665,PLATE,.13,288);
 ring({},10.23,10.83,-.22,.196,DARK,.055,264);
 ring({},10.42,10.545,-.024,.099,GILT,.036,280);
 ring({},10.76,11.82,-.22,1.761,STEEL,.114,320);
 ring({},10.858,11.743,1.541,.159,DIAL,.065,320);
 ring({},11.114,11.169,1.7,.031,GOLD,.012,320);
 ring({},11.82,12.539,-.46,2.431,POLISH,.204,320);
 ring({},12.539,12.93,-.82,2.422,SATIN,.087,320);
 for(int i=0;i<120;i++){
  double a=i*tau/120;
  extrude({capsule(polar(a,(i%5?11.45:11.28)),polar(a,11.604),i%5?.024:.055,4)},1.70,i%5?.035:.085,i%5?STEEL:GOLD,.01);
 }
 mount(B);
 ring({},3.997,4.626,-.22,.196,DARK,.046,220);
 ring({},4.135,4.295,-.024,.117,POLISH,.046,204);
 ring({},4.336,4.382,-.024,.062,GOLD,.016,204);
 for(int j=0;j<4;j++)ring({},1.53+j*.66,1.577+j*.66,-.219,.034,DARK,.014,136);
 mount(E);
 ring({},2.19,2.437,-.22,.182,STEEL,.028,174);
 ring({},2.249,2.307,-.038,.04,GILT,.012,150);
 disk({},.461,-.22,.39,DARK,.044);
 ring({},.37,.68,.161,.103,GOLD,.045);
 mount();
 // Sculpted plate bridges flanking the lever. Their inner profiles follow the balance well.
 for(double s:{-1.,1.}){
  Path p={{s*7.55,-4.63},{s*4.59,-4.91}};
  for(int i=0;i<=38;i++){P q=B+polar(i*1.124/38,4.63);p.push_back({s*q.x,q.y});}
  p.insert(p.end(),{{s*1.587,.62},{s*1.56,.93},{s*1.668,1.37},{s*2.016,1.916},{s*2.517,2.448},{s*3.079,2.559},{s*3.787,2.507},{s*4.43,2.816},{s*5.156,3.505},{s*7.5,3.96}});
  P u={s*2.63,1.33},v={s*4.495,-.169};
  extrude({soften(p,.24,6),circle(u,.475),circle(v,.44)},-.218,1.39,DARK,.061);
  extrude({soften(p,.24,6),circle(u,.475),circle(v,.44)},1.172,.581,BRIDGE,.083);
  ring(u,.317,.578,1.682,.115,POLISH,.031);
  disk(u,.456,-.197,1.991,DARK);
  bearing(u,.435,1.797);
  disk(v,.414,.958,.807,DARK);
  screw(v,.372,1.765,s*.738,BLUED);
  P w={s*5.52,1.87};screw(w,.286,1.753,.43,STEEL);
  // Lower fixed lugs.
  P lower={s*5.329,-5.121};
  if(s>0)continue;
  disk(lower,1.07,-.217,1.881,BRIDGE,.102,124);
  screw(lower,.42,1.664,-.7,STEEL);
 }
 // Fixed, skeletonised balance cock above the spiral, with a stud on its underside.
 mount(B,-.46);
 P stud={3.17,0};
 extrude({soften({{4.38,-.57},{5.41,-1.09},{6.015,-.46},{5.718,.838},{4.382,.588}},.26)},-.217,3.093,DARK,.075);
 Path l={{-.608,-.244},{-.413,-.527},{-.095,-.661},{.43,-.593},{1.171,-.327},{2.407,-.308},{3.147,-.413},{3.966,-.618},{4.755,-.94},{5.312,-.941},{5.787,-.649},{5.941,-.014},{5.723,.613},{5.134,.905},{4.58,.835},{3.742,.579},{3.008,.382},{2.218,.292},{1.27,.286},{.799,.403},{.41,.593},{-.032,.695},{-.394,.578},{-.624,.27},{-.677,.008}};
 extrude({soften(l,.171,6),circle({},.428),capsule({1.024,0},{2.613,0},.131)},2.876,.31,BRIDGE,.058);
 disk(stud,.151,2.807,.069,STEEL,.01);
 screw(stud,.166,3.186,.59,STEEL);
 screw({5.04,.0},.43,3.186,-.322,BLUED);
 disk({},.404,2.881,.313,DARK,.023,80);
 bearing({},.583,3.194);
 // Lyre-shaped shock setting and sprung retainers.
 for(int j=0;j<3;j++){
  double a=tau*j/3+.15;
  extrude({capsule(polar(a,.345),polar(a,.557),.043,7)},3.351,.057,GILT,.018);
 }
 for(int j=-4;j<=4;j++){
  double x=3.996-.079*abs(j);
  extrude({capsule({x,j*.103},{x+(j%4?.123:.246),j*.103},.016,4)},3.186,.017,DIAL,.006);
 }
}
void scene(int i,int k=-1){
 static vector<V> still;
 if(!still.size()){vertices.reserve(1200000);frame();still=vertices;}
 vertices=still; Beat b=k<0?beats[i]:shutter[i][k];train(b);fork(b);balance(b);
}
