// Check moving subassemblies in world space against a per-part triangle hierarchy.
#include "shot.h"
#include <array>
#include <set>
using Tri=array<F3,3>;
struct Box{
 F3 lo={1e6,1e6,1e6},hi=-lo;
 void add(F3 v){lo=simd_min(lo,v);hi=simd_max(hi,v);}
 bool overlap(Box b)const{return simd_all(simd_min(hi,b.hi)-simd_max(lo,b.lo)>-0.0001f);}
 float closest(F3 eye)const{return simd_length(eye-simd_clamp(eye,lo,hi));}
};
struct Node{
 Box box;int start=0,stop=0,l=0,r=0;
};
struct Part{
 vector<Tri> raw,posed;
 vector<Node> tree;
 int init(int a,int b){
  Node q;q.start=a;q.stop=b;
  for(int j=a;j<b;j++)for(auto v:raw[j])q.box.add(v);
  int h=tree.size();tree.push_back(q);
  if(b-a>6){
   auto d=q.box.hi-q.box.lo;int k=d.x>d.y?0:1;if(d.z>d[k])k=2;
   int m=(a+b)/2;
   nth_element(raw.begin()+a,raw.begin()+m,raw.begin()+b,[k](const Tri &x,const Tri &y){return x[0][k]+x[1][k]+x[2][k]<y[0][k]+y[1][k]+y[2][k];});
   int l=init(a,m),r=init(m,b);tree[h].l=l;tree[h].r=r;
  }
  return h;
 }
 void pose(F4 p,F4 o){
  posed.resize(raw.size());
  for(int j=0;j<raw.size();j++)for(int i=0;i<3;i++){
   F3 a=raw[j][i];float x=a.x-p.x,y=a.y-p.y;
   posed[j][i]=F3{p.x+o.x+x*p.z-y*p.w,p.y+o.y+x*p.w+y*p.z,a.z+o.z};
  }
  for(int j=int(tree.size())-1;j>=0;j--){
   Node &q=tree[j];Box b;
   if(q.l){b=tree[q.l].box;b.add(tree[q.r].box.lo);b.add(tree[q.r].box.hi);}
   else for(int a=q.start;a<q.stop;a++)for(auto v:posed[a])b.add(v);
   q.box=b;
  }
 }
 float distance(F3 eye,int id,float best)const{
  auto &q=tree[id];if(q.box.closest(eye)>=best)return best;
  if(q.l)return distance(eye,q.l,distance(eye,q.r,best));
  for(int i=q.start;i<q.stop;i++){
   auto &t=posed[i];
   F3 n=simd_cross(t[1]-t[0],t[2]-t[0]);bool in=true;
   for(int j=0;j<3;j++){
    F3 p=eye-t[j],e=t[(j+1)%3]-t[j];
    if(simd_dot(n,simd_cross(e,p))<0)in=false;
    best=min(best,simd_length(p-e*clamp(simd_dot(p,e)/max(1.e-22f,simd_length_squared(e)),0.f,1.f)));
   }
   if(in&&simd_length_squared(n)>1.e-18f)best=min(best,abs(simd_dot(simd_normalize(n),eye-t[0])));
  }
  return best;
 }
};
F3 where;
bool hit(const Tri &t,const Tri &b){
 auto x=b[1]-b[0],y=b[2]-b[0],n=simd_cross(x,y);
 if(simd_length_squared(n)<1.e-14f)return false;
 for(int i=0;i<3;i++){
  F3 s=t[i]-b[0],d=t[(i+1)%3]-t[i];float det=simd_dot(d,n);
  if(abs(det)<1.e-11f)continue;
  float r=-simd_dot(s,n)/det;if(r<=.0001||r>=.9999)continue;
  F3 w=simd_cross(s,d);float a=-simd_dot(w,y)/det,c=simd_dot(w,x)/det;
  if(a>.00001&&c>.00001&&a+c<.99999){where=t[i]+r*d;return true;}
 }
 return false;
}
bool check(const Part &x,const Part &y,int i=0,int j=0){
 const Node &a=x.tree[i],&b=y.tree[j];
 if(!a.box.overlap(b.box))return false;
 if(a.l&&(!b.l||a.stop-a.start>b.stop-b.start))return check(x,y,a.l,j)||check(x,y,a.r,j);
 if(b.l)return check(x,y,i,b.l)||check(x,y,i,b.r);
 for(int u=a.start;u<a.stop;u++)for(int v=b.start;v<b.stop;v++)
  if(hit(x.posed[u],y.posed[v])||hit(y.posed[v],x.posed[u]))return true;
 return false;
}
Part parts[COUNT];vector<int> clashes[COUNT][COUNT];
int main(int argc,char**argv){
 makeModel();int size=vertices.size();group=COIL;mount(B);spring(0);
 auto emit=[&](int begin){
 for(int i=begin;i<vertices.size();i+=3){
  Tri t;int g=int(vertices[i].m)/32;
  for(int j=0;j<3;j++){V v=vertices[i+j];t[j]={v.x,v.y,v.z};}
  parts[g].raw.push_back(t);
 }};
 emit(0);
 for(auto &x:parts)x.init(0,x.raw.size());
 float best=1e6;int frame=-1,g=-1;
 int stride=argc>1?atoi(argv[1]):4;
 for(int k=0;k<=420;k+=stride){
  Uniform u=shot(k/30.);
  F3 eye=u.aim.xyz+u.Z.xyz*u.Z.w;
  for(int i=0;i<COUNT;i++){
   if(i==COIL){
    vertices.clear();group=COIL;mount(B);spring(motion(k/30.).swing);
    parts[i].raw.clear();emit(0);
   }
   parts[i].pose(u.pose[i],u.offset[i]);
   float q=parts[i].distance(eye,0,best);if(q<best){best=q;frame=k;g=i;}
   for(int j=0;j<i;j++){
    if(k>3&&k<417&&simd_all(u.offset[i]==u.offset[j])&&i!=ESC&&j!=ESC&&i!=BAL&&j!=BAL)continue;
    if(check(parts[i],parts[j])){if(clashes[i][j].empty()||clashes[i][j].back()+stride!=k)printf("hit %2d %2d @ %3d (%.3f,%.3f,%.3f)\n",i,j,k,where.x,where.y,where.z);clashes[i][j].push_back(k);}
   }
  }
 }
 for(int i=0;i<COUNT;i++)for(int j=0;j<i;j++){
  auto &v=clashes[i][j];if(v.empty())continue;
  printf("groups %2d / %2d  ",i,j);int last=-100;
  for(int k:v){if(k!=last+stride){if(last!=-100)printf("-%d ",last);printf("%d",k);}last=k;}printf("-%d\n",last);
 }
 printf("Closest lens clearance %.5f mm at frame %d / group %d\n",best,frame,g);
}
