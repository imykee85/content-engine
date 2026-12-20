#pragma once
#include <simd/simd.h>
#include "build/calibre.h"
#include <fstream>
using F3=simd_float3;
using F4=simd_float4;
const P O={0,2.5};
int opaqueCount,glassCount;
enum {LEATHER=18,STITCH,NAVY,RED,LUME};
void fittings(){
 std::ifstream f("v2/build/fittings.bin",std::ios::binary);
 for(int part=0;part<6;part++){
  group=(int[]){BAND,BAND,CROWN,HOUR,MINUTE,SECOND}[part];
  int m=(int[]){LEATHER,STITCH,POLISH,GOLD,GOLD,RED}[part];
  int n;f.read((char*)&n,4);
  for(int j=0;j<n;j++){
   float v[6];f.read((char*)v,sizeof(v));
   if(!f)abort();
   double scale=part<2?.636:part==2?.618:.662;
   double x=v[0]*scale,y=v[1]*scale,z=v[2]*scale;
   if(part<2){z+=1.24;mount(O);}
   if(part==2){z+=1.12;mount(O+P{13.949,0});}
   if(part>2){
    mount(O); z=v[2]*.455+(double[]){0,0,0,4.526,4.781,5.045}[part];
   }
   vertices.push_back(vertex({x,y},z,{v[3],v[4]},v[5],m));
  }
 }
 group=BAND;mount(O);
 for(double s:{-1.,1.})for(double a:{-1.,1.}){
  Path pts={{5.912,10.955},{7.39,9.94},{8.188,10.75},{7.68,15.81},{6.495,16.035},{6.495,12.48}};
  for(P &p:pts){p.x*=a;p.y*=s;}
  extrude({soften(pts,.33)},-1.783,3.302,SATIN,.186);
 }
 group=CROWN;
 mount(O+P{15.943,0});
 auto start=vertices.size();
 disk({},1.405,0,.119,BLUED,.035);
 ring({},1.381,1.745,-.064,.225,GOLD,.065);
 disk({},.952,.119,.194,NAVY,.085);
 for(auto i=start;i<vertices.size();i++){
  auto &v=vertices[i];float x=v.x-origin.x;v.x=origin.x+v.z;v.z=1.12-x;
  swap(v.nx,v.nz);v.nz=-v.nz;
 }
}
void exterior(){
 mount(O);group=SHELL;
 ring({},11.91,12.928,1.61,2.102,STEEL,.121,256);
 ring({},12.927,13.08,.41,.251,GILT,.076,256);
 ring({},11.02,12.823,-1.43,.61,POLISH,.13,256);
 group=BASE;
 disk({},10.748,-1.144,.259,DARK,.095,216);
 group=SHELL;ring({},12.913,13.009,2.901,.134,GILT,.039,278);
 group=BEZEL;
 ring({},11.079,12.974,3.712,.32,POLISH,.093,264);
 lathe({},SATIN,{{11.185,4.032,180},{12.969,4.032,180},{13.092,4.24,90,POLISH},{12.953,4.568,56},{12.147,5.344,38,POLISH},{11.959,5.48,10},{11.287,5.48,0,GILT},{11.087,5.386,-48},{11.087,4.24,-90},{11.185,4.032,180}},328);
 ring({},11.47,11.776,5.481,.041,GOLD,.017,296);
 group=FACE;
 ring({},8.19,11.025,3.735,.346,NAVY,.069,248,POLISH);
 ring({},8.146,8.348,4.081,.081,GILT,.025,240);
 ring({},10.843,11.028,4.081,.183,POLISH,.043,240);
 ring({},10.24,10.281,4.081,.028,GOLD,.009,240);
 for(int j=0;j<60;j++){
  double a=tau*j/60;
  extrude({capsule(polar(a,10.403),polar(a,10.713),j%5?.041:.078,5)},4.081,.062,j%5?STEEL:GOLD,.021);
  if(j%5==0){
   int N=j%15==0?2:1;
   for(int q=0;q<N;q++){
    P d=polar(a).ortho()*((q-.5*(N-1))*.398);
    Path baton=place({{8.552,-.131},{10.079,-.205},{10.079,.205},{8.552,.131}},d,a);
    extrude({baton},4.082,.259,GOLD,.065);
    extrude({capsule(polar(a,8.843)+d,polar(a,9.852)+d,.069,6)},4.341,.019,LUME,.006);
   }
  }
 }
 // A coaxial tube and shoulder terminate above the movement's skeleton opening.
 // Two fretworked arms carry the hands over the open face.
 for(double s:{-1.,1.}){
  Path rail={{.248,-.124},{1.081,-.171},{2.324,-.088},{4.586,.462},{6.68,1.348},{7.959,2.181},{7.626,2.94},{6.66,1.978},{4.556,.839},{2.094,.226},{.69,.238},{.24,.259}};
  for(auto &p:rail)p.x*=s;
  extrude({soften(rail,.094)},3.738,.243,NAVY,.046,GILT);
 }
 group=SPINDLE;
 ring({},.225,.692,3.612,.901,BLUED,.061);
 ring({},.426,.675,4.433,.073,GILT,.021);
 for(int i=0;i<2;i++){
  group=HOUR+i;
  double z=4.526+.255*i+.168;
  extrude({capsule({0,1.08},{0,i?8.56:5.456},i?.143:.199,9)},z,.04,BLUED,.018);
  extrude({capsule({0,1.298},{0,i?8.26:5.171},i?.075:.087,6)},z+.04,.019,LUME,.008);
 }
 group=SECOND;
 disk({},.446,5.312,.099,GILT,.032);
 disk({},.232,5.411,.063,BLUED,.02);
 group=GLASS;
 ring({},11.118,11.401,5.48,.409,POLISH,.066,316);
 ring({},11.028,11.135,5.611,.292,NAVY,.032,310);
 ring({},11.407,11.465,5.491,.111,GILT,.022,296);
 opaqueCount=(int)vertices.size();
 lathe({},POLISH,{{0,6.315,0},{3,6.293,1},{7.1,6.191,2.12},{10.883,5.997,3.23},{11.092,5.891,67},{11.092,5.663,90}},260);
 glassCount=int(vertices.size())-opaqueCount;
}
void makeModel(){
 vertices.reserve(1800000);frame();train({0,0,0});fork({0,0,0});balance({0,0,0});
 fittings();exterior();
}
