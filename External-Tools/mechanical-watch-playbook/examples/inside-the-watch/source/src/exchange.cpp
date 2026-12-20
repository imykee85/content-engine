// Emit local-space indexed primitives with consistent winding and animation tracks.
// The delivery file is assembled in glb.py. All distances in its buffers are metres.
#include "camera.h"
#include <array>
#include <map>
#include <cassert>
#include <cstdint>
using Key=array<float,6>;
using Mesh=map<int,vector<V>>;
template <typename T> void send(T v){fwrite(&v,sizeof(v),1,stdout);}
void append(Mesh &part,int first,int stop){
 for(int i=first;i<stop;i++)part[(int)vertices[i].m].push_back(vertices[i]);
}
Key local(V v,P center){
 F3 n=simd_normalize(F3{v.nx,v.ny,v.nz});
 return {float((v.x-center.x)*.001),float((v.y-center.y)*.001),v.z*.001f,n.x,n.y,n.z};
}
void emit(Mesh &part,P pivot,bool hair=false){
 send(float(.001*pivot.x));send(float(.001*pivot.y));send(uint32_t(part.size()));
 for(auto &[mat,vs]:part){
  vector<uint32_t> indices,ids;
  vector<Key> data;
  map<Key,uint32_t> lookup;
  for(uint32_t i=0;i<vs.size();i+=3){
   auto pt=[&](int j){auto v=vs[i+j];return F3{v.x,v.y,v.z};};
   F3 n=simd_cross(pt(1)-pt(0),pt(2)-pt(0));
   V v=vs[i];bool flip=simd_dot(n,F3{v.nx,v.ny,v.nz})<0;
   for(int j:{0,flip?2:1,flip?1:2}){
    auto q=local(vs[i+j],pivot);
    if(!lookup.count(q)){lookup[q]=uint32_t(data.size());data.push_back(q);ids.push_back(i+j);}
    indices.push_back(lookup[q]);
   }
  }
  send(uint32_t(mat));send(uint32_t(data.size()));send(uint32_t(indices.size()));
  fwrite(data.data(),sizeof(Key),data.size(),stdout);
  fwrite(indices.data(),4,indices.size(),stdout);
  if(hair)for(int sample=-6;sample<=6;sample++){
   if(!sample)continue;
   vertices.clear();mount(B);spring(108*deg*sin(sample*PI/12));
   for(int i=0;i<data.size();i++){
    Key k=local(vertices[ids[i]],pivot);
    for(int j=0;j<6;j++)k[j]-=data[i][j];send(k);
   }
  }
 }
}
int main(){
 Mesh body,parts[4],pallet,wheel,wire;
 Beat b=beats[0];frame();append(body,0,vertices.size());
 vertices.clear();train(b);
 P center[]={E,A,D,C};
 for(int i=0;i<vertices.size();i+=3){
  V v=vertices[i];P o={v.x-v.u,v.y-v.v};int group=0;
  while(group<4&&(center[group]-o).len()>.0001)group++;
  assert(group<4);append(parts[group],i,i+3);
 }
 vertices.clear();fork(b);append(pallet,0,vertices.size());
 vertices.clear();mount(B);spring(0);
 int n=vertices.size(),ribbon=1200*8*6;
 vertices.clear();balance(b);int start=vertices.size()-n;
 append(wheel,0,start);append(wire,start,start+ribbon);append(body,start+ribbon,vertices.size());
 emit(body,{});
 for(int i=0;i<4;i++)emit(parts[i],center[i]);
 emit(pallet,F);emit(wheel,B);emit(wire,B,true);
 for(int i=0;i<=frames;i++){
  auto u=camera(i);
  simd_float3x3 basis=simd_matrix(u.X.xyz,u.Y.xyz,u.Z.xyz);
  auto q=simd_quaternion(basis).vector;
  F3 eye=(u.aim.xyz+u.Z.xyz*u.Z.w)*.001f;
  send(array<float,10>{float(beats[i].train-b.train),float(beats[i].pallet),float(beats[i].swing),eye.x,eye.y,eye.z,q.x,q.y,q.z,q.w});
 }
}
