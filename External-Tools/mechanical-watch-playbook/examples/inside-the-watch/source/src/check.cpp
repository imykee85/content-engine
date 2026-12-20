// A sweep of one tooth period for the three drive pairs, plus loop and axis checks.
#include "calibre.h"
#include <cassert>
bool inside(Path const &p,P q){
 bool odd=false;
 for(int i=0,n=p.size();i<n;i++){
  P a=p[i],b=p[(i+1)%n];
  if((a.y>q.y)!=(b.y>q.y) && (q.x < (b.x-a.x)*(q.y-a.y)/(b.y-a.y)+a.x))odd=!odd;
 }return odd;
}
void pairCheck(int n,int k,double m){
 Path p=teeth(n,m),q=teeth(k,m);
 double gap=100;
 for(int i=0;i<=360;i++){
  double t=i*tau/(360*n);
  P a=polar(t),b=polar(-mesh(0,n,k,t)),d={(n+k)*m*.5,0};
  for(P v:p){
   P pt=(v.turn(a)-d).turn(b);
   if(pt.len()>m*(k*.5+1))continue;
   assert(!inside(q,pt));
   for(int j=0,r=q.size();j<r;j++){
    P diff=pt-q[j],edge=q[(j+1)%r]-q[j];
    double u=clamp(diff.dot(edge)/edge.dot(edge),0.,1.);
    gap=min(gap,(diff-edge*u).len());
   }
  }
 }
 printf("%d:%d min sampled flank gap %.5f mm\n",n,k,gap);
}
int main(){
 pairCheck(15,36,.151);pairCheck(15,30,.20);pairCheck(18,36,.18);
 printf("Envelope gaps from escape wheel to D and C: %.4f and %.4f mm\n",(D-E).len()-3.184-2.19,(C-E).len()-3.406-2.19);
 for(int i=0;i<=frames;i++){
  scene(i);
  for(auto v:vertices)assert(isfinite(v.nx+v.ny+v.nz+v.x+v.y+v.z));
  if(i==0)printf("%lu triangles\n",vertices.size()/3);
  if(i)assert(beats[i].train>=beats[i-1].train-1e-10);
 }
 double step=(beats[frames].train-beats[0].train)/tau;
 assert(abs(step-.8)<1e-10);
 assert(abs(beats[frames].swing-beats[0].swing)<1e-10);
 assert(abs(beats[frames].pallet-beats[0].pallet)<1e-10);
 for(double v:{step*5,step*15/36*3,step*15/36*15/30*6,step*15/36*15/30*18/36*12})assert(abs(v-round(v))<1e-10);
 puts("Mesh coordinates, drive direction and cyclic symmetry passed");
}
