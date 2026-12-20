// Millimetre-scale mesh workshop. All profiles are built in local arbor coordinates.
#pragma once
#define GL_SILENCE_DEPRECATION
#include <OpenGL/glu.h>
#include <vector>
#include <cmath>
#include <algorithm>
#include <cstdio>
#include <deque>
#include "../build/motion.h"
using namespace std;
constexpr double PI=M_PI, tau=2*PI, deg=PI/180;
struct P {
 double x=0,y=0;
 P operator+(P q)const{return{x+q.x,y+q.y};}
 P operator-(P q)const{return{x-q.x,y-q.y};}
 P operator*(double u)const{return{x*u,y*u};}
 P ortho()const{return{-y,x};}
 P unit()const{return *this*(1/hypot(x,y));}
 double dot(P b)const{return x*b.x+y*b.y;}
 P turn(P q)const{return *this*q.x+ortho()*q.y;}
 double len()const{return hypot(x,y);}
 double arg()const{return atan2(y,x);}
};
P polar(double a,double r=1){return {r*cos(a),r*sin(a)};}
using Path=vector<P>;
struct V {float x,y,z,nx,ny,nz,u,v,m;};
vector<V> vertices;
P origin, rotation={1,0};
void mount(P o={},double a=0){origin=o;rotation=polar(a);}
enum {GOLD=1,BRASS,STEEL,BLUED,RUBY,PLATE,DARK,BRIDGE,POLISH,GILT,HAIR,GROOVE,DIAL,EDGE,COPPER,JEWEL,SATIN};
V vertex(P p,double z,P n,double nz,int m){
 P q=origin+p.turn(rotation);n=n.turn(rotation);
 return V{float(q.x),float(q.y),float(z),float(n.x),float(n.y),float(nz),float(q.x-origin.x),float(q.y-origin.y),float(m)};
}
void tri(V a,V b,V c){vertices.push_back(a);vertices.push_back(b);vertices.push_back(c);}
void quad(V a,V b,V c,V d){tri(a,b,c);tri(a,c,d);}
Path circle(P c,double r,int n=80,double a=0) {
 Path p;for(int i=0;i<n;i++)p.push_back(c+polar(a+tau*i/n,r));return p;
}
Path place(Path p,P c,double a=0){P r=polar(a);for(auto &v:p)v=c+v.turn(r);return p;}
Path capsule(P a,P b,double r,int n=16){
 Path p;double u=(b-a).arg()-PI/2;
 for(int i=0;i<=n;i++)p.push_back(b+polar(u+PI*i/n,r));
 for(int i=0;i<=n;i++)p.push_back(a+polar(u+PI+PI*i/n,r));
 return p;
}
Path soften(Path p,double radius,int samples=5){
 Path r;
 for(int i=0,N=(int)p.size();i<N;i++){
  P c=p[i],a=p[(i+N-1)%N]-c,b=p[(i+1)%N]-c;
  double d=min({radius,a.len()*.46,b.len()*.46});a=a.unit()*d;b=b.unit()*d;
  for(int j=0;j<=samples;j++){double t=double(j)/samples;r.push_back(c+a*((1-t)*(1-t))+b*(t*t));}
 }return r;
}
// Sweep a radial section on the lathe. Curved profiles have individually specified normals.
struct L{double r,z,angle;int m=0;};
void lathe(P c,int mat,initializer_list<L> profile,int N=96,double phase=0,bool facets=false){
 auto first=profile.begin(),end=profile.end();
 for(int i=0;i<N;i++){
  P a=polar(phase+tau*i/N),b=polar(phase+tau*(i+1)/N),h=(a+b).unit();
  for(auto k=first;k+1<end;k++){
   auto w=[&](P e,L v){return vertex(c+e*v.r,v.z,(facets?h:e)*sin(v.angle*deg),cos(v.angle*deg),k->m?k->m:mat);};
   V r=w(a,*k),s=w(b,*k),t=w(b,k[1]),u=w(a,k[1]);
   if(k->r>0)tri(r,s,u);
   if(k[1].r>0)tri(s,t,u);
  }
 }
}
void ring(P c,double inner,double r,double z,double h,int m,double b=.025,int N=96,int edge=0) {
 b=min({b,h*.46,(r-inner)*.38});
 if(edge==0)edge=m==BRASS||m==GOLD||m==COPPER?GILT:m==BRIDGE||m==STEEL||m==DARK||m==SATIN?POLISH:m;
 double t=z+h;
 if(inner<1e-6){
 lathe(c,m,{{0,z,180},{r-b,z,180,edge},{r,z+b,91},{r,t-b,89,edge},{r-b*.8,t-.1*b,18,edge},{r-b,t,0},{0,t,0}},N);return;}
 lathe(c,m,{{inner+b,z,180},{r-b,z,180,edge},{r,z+b,91},{r,t-b,89,edge},{r-.74*b,t-.08*b,23,edge},{r-b,t,0},{inner+b,t,0,edge},{inner+.7*b,t-b*.09,-23,edge},{inner,t-b,-89},{inner,z+b,-94,edge},{inner+b,z,180}},N);
}
void disk(P c,double r,double z,double h,int m,double b=.025,int N=80){ring(c,0,r,z,h,m,b,N);}
struct Point3 {double p[3];};
struct Tess {
 deque<Point3> data;
 vector<P> bucket;
 int type,mat; double z,bot;
 Point3* add(P p){data.push_back({{p.x,p.y,0}});return &data.back();}
 static void begin(GLenum t,Tess* s){s->type=t;s->bucket.clear();}
 static void combine(GLdouble p[3],void **,GLfloat *,void **out,Tess* s){*out=s->add({p[0],p[1]});}
 static void emit(Point3* v,Tess* s){
  auto &b=s->bucket;b.push_back({v->p[0],v->p[1]});int n=b.size();
  if(n<3||(s->type==GL_TRIANGLES&&n%3))return;
  P a=b[s->type==GL_TRIANGLE_FAN?0:n-3],q=b[n-2],c=b[n-1];
  tri(vertex(a,s->z,{},1,s->mat),vertex(q,s->z,{},1,s->mat),vertex(c,s->z,{},1,s->mat));
  tri(vertex(a,s->bot,{},-1,s->mat),vertex(q,s->bot,{},-1,s->mat),vertex(c,s->bot,{},-1,s->mat));
 }
};
void extrude(vector<Path> loops,double z,double h,int m,double b=.025,int edge=0){
 if(!edge)edge=m==BRASS||m==GOLD||m==COPPER?GILT:m==BRIDGE||m==STEEL||m==DARK||m==SATIN?POLISH:m;
 b=min(b,h*.4);
 Tess s;s.mat=m;s.bot=z;s.z=z+h;
 static auto t=[](){
  auto t=gluNewTess();
  gluTessCallback(t,GLU_TESS_BEGIN_DATA,(void(*)())Tess::begin);gluTessCallback(t,GLU_TESS_VERTEX_DATA,(void(*)())Tess::emit);gluTessCallback(t,GLU_TESS_COMBINE_DATA,(void(*)())Tess::combine);gluTessNormal(t,0,0,1);return t;}();
 gluTessBeginPolygon(t,&s);
 bool hole=false;
 for(Path &p:loops){
  int n=p.size();double area=0;
  for(int j=0;j<n;j++)area+=p[j].ortho().dot(p[(j+1)%n]);
  if((area<0)!=hole)reverse(p.begin(),p.end());hole=true;
  vector<P> o(n),q(n);
  gluTessBeginContour(t);
  for(int i=0;i<n;i++){
   P left=(p[(i+n-1)%n]-p[i]).unit().ortho(),right=(p[i]-p[(i+1)%n]).unit().ortho();
   o[i]=(left+right).unit();q[i]=p[i]-o[i]*(b/max(.42,o[i].dot(left)));
   auto v=s.add(q[i]);gluTessVertex(t,v->p,v);
  }
  gluTessEndContour(t);
  for(int i=0;i<n;i++){
   int j=(i+1)%n;P n0=(p[i]-p[j]).unit().ortho();
   auto normal=[&](int k){return o[k].dot(n0)>.94?o[k]:n0;};
   P a=normal(i),c=normal(j);double top=z+h;
   quad(vertex(p[i],z+b,a,0,m),vertex(p[j],z+b,c,0,m),vertex(p[j],top-b,c,0,m),vertex(p[i],top-b,a,0,m));
   quad(vertex(p[i],top-b,a*.94,.34,edge),vertex(p[j],top-b,c*.94,.34,edge),vertex(q[j],top,c*.28,.96,edge),vertex(q[i],top,a*.28,.96,edge));
   quad(vertex(p[i],z+b,a*.88,-.48,edge),vertex(p[j],z+b,c*.88,-.48,edge),vertex(q[j],z,c*.58,-.82,edge),vertex(q[i],z,a*.58,-.82,edge));
  }
 }
 gluTessEndPolygon(t);
}
