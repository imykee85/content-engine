#include <metal_stdlib>
using namespace metal;
struct Uniform {float4 X,Y,Z,aim,jitter;};
struct Point {packed_float3 p,n,uvm;};
struct Surface {float4 coord [[position]]; float3 p;float3 normal;float2 uv;float m [[flat]];};
constant float3 volumeOrigin=float3(-8.4,-12.,-.95);
constant float3 extent=float3(16.8,25.2,4.80);
constant float3 invExtent=1.0/extent;
constant float PI=3.14159265359;
enum {GOLD=1,BRASS,STEEL,BLUED,RUBY,PLATE,DARK,BRIDGE,POLISH,GILT,HAIR,GROOVE,DIAL,EDGE,COPPER,JEWEL,SATIN};
vertex Surface view(uint i [[vertex_id]],device const Point *v [[buffer(0)]],constant Uniform &c [[buffer(1)]]){
 Point a=v[i];
 float3 p=float3(a.p)-c.aim.xyz;
 float z=1.-dot(p,c.Z.xyz)/c.Z.w;
 return {float4(dot(p,c.X.xyz)*c.X.w+c.jitter.x*z,dot(p,c.Y.xyz)*c.Y.w+c.jitter.y*z,z-.49,z),a.p,a.n,a.uvm.xy,a.uvm.z};
}
vertex Surface ortho(uint i [[vertex_id]],device const Point *v [[buffer(0)]]){
 Point a=v[i];
 float3 q=(float3(a.p)-volumeOrigin)*invExtent;
 return {float4(q.x*2-1,1-2*q.y,q.z,1),a.p,a.n,a.uvm.xy,a.uvm.z};
}
float3 metalColor(int m){
 switch(m){
  case GOLD: return assetGold.rgb*float3(1.084,.936,1.04);
  case GILT:return float3(.99,.642,.257);
  case BRASS:return assetBrass.rgb*float3(1.26,1.08,1.27);
  case COPPER:return float3(.59,.227,.059);
  case STEEL:case SATIN:case POLISH:return assetSteel_Polish.rgb*float3(.91,.98,1.04);
  case RUBY:case JEWEL:return assetRuby.rgb*float3(1.78,.049,.83);
  case BLUED:return assetBlue_Steel.rgb*float3(.60,.77,.493);
  case BRIDGE:return float3(.266,.329,.418);
  case HAIR:return float3(.249,.413,.625);
  case PLATE:return assetSteel_Dark.rgb*float3(1.02,1.24,1.47);
  case DARK:return float3(.115,.165,.231);
  case GROOVE:return float3(.005,.007,.013);
  default:return float3(.016,.025,.049);
 }
}
kernel void clearGrid(texture3d<half,access::write> grid [[texture(0)]],uint3 id [[thread_position_in_grid]]){
 grid.write(half4(0),id);
}
// Write paired upper and lower surfaces to a volume, then close the solids down each column.
fragment void voxel(Surface in [[stage_in]],texture3d<half,access::write> grid [[texture(0)]]){
 int m=int(in.m);
 float3 f=metalColor(m);
 float nz=in.normal.z;
 uint3 id=uint3(float3(in.coord.xy,in.coord.z*128));
 grid.write(half4(half3(sqrt(f)),nz>0?1.h:.333h),id);
}
kernel void fillGrid(texture3d<half,access::read_write> grid [[texture(0)]],uint2 xy [[thread_position_in_grid]]){
 half4 last=0;
 for(int i=127;i>=0;i--){
  uint3 q=uint3(xy,i);
  half4 v=grid.read(q);
  if(v.w>.7h){
   last=half4(v.xyz*.66h,1);
  }else if(v.w>.1h){
   grid.write(half4(v.xyz*.57h,1),q);
   last=0;
  }else if(last.w>0.h){
   grid.write(last,q);
  }
 }
}
constexpr sampler linearFilter(coord::normalized,filter::linear,mip_filter::linear,address::clamp_to_zero);
half4 cone(texture3d<half> vox,float3 p,float3 d,float angle,int steps,float radius){
 float travel=radius;
 half4 acc=0;
 for(int i=0;i<steps;i++){
  float w=0.034+angle*travel;
  half4 v=vox.sample(linearFilter,(p+d*travel-volumeOrigin)*invExtent,level(fast::log2(w*26.667)));
  acc+=v*(1.h-acc.w);
  travel+=w*.91;
 }
 return acc;
}
float hash(float a){
 float h=fract(a*.1031);
 h*=h+33.33;
 return fract(h*(h+h));
}
float hash2(float2 p){
 float3 p3=fract(float3(p.xyx)*float3(.1031,.1030,.0973));
 p3+=dot(p3,p3.yzx+33.33);
 return fract((p3.x+p3.y)*p3.z);
}
float value(float x){
 float i=floor(x),f=fract(x);return mix(hash(i),hash(i+1),f*f*(3-2*f));
}
float noise(float2 p){
 float2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f);
 return mix(mix(hash2(i),hash2(i+float2(1,0)),f.x),mix(hash2(i+float2(0,1)),hash2(i+1),f.x),f.y);
}
float band(float x,float width,float blur){
 return smoothstep(-width-blur,-width+blur,x)*(1.-smoothstep(width-blur,width+blur,x));
}
// Distant flags and luminous diffusion panels. Broadening combines the polished
// microfacet lobe and directional satin finish with the emitter's angular size.
float3 studio(float3 d,float3 p,float rough,float3 tangent,float grain){
 float r=rough*rough;
 float2 q=d.xy+float2(.109,.091)*p.xy;
 float x=q.x+.29*q.y,y=q.y-.21*q.x;
 float ax=r*1.84+grain*abs(tangent.y);
 float ay=r*1.84+grain*abs(tangent.x);
 float u=smoothstep(-.27,.18,d.z);
 float3 c=float3(.031,.04,.06);
 float3 cool=float3(.774,.883,1.094), warm=float3(1.13,.968,.769);
 c+=cool*.083*smoothstep(-1.0,.63,d.y);
 c+=warm*band(x+.398,.146,.145+ax)*band(y-.08,.96,.24+ay)*2.03/(1+ax*1.84);
 c+=warm*band(x+.721,.021,.038+ax)*3.86/(1+ax*8.);
 c+=cool*band(x-.813,.117,.064+ax)*4.49/(1+ax*2.98);
 c+=cool*band(x-.542,.017,.017+ax)*3.25/(1+ax*9.);
 c+=float3(1.07,1.,.93)*band(y-.985,.145,.107+ay)*1.984/(1+ay*2.);
 c+=float3(1,.99,1)*band(y+.72,.117,.037+ay)*band(x+.11,.64,.164+ax)*2.61/(1+ay*2.);
 c+=cool*band(y-.164,.039,.125+ay)*.196;
 c*=.78+.22*u;
 float3 low=float3(.037,.052,.093)+warm*band(d.z+.56,.122,.062+r)*1.54;
 return mix(low,c,smoothstep(-.32-r,.08+r,d.z));
}
float3 fresnel(float3 f0,float cosTheta,float rough){
 return f0+(max(float3(1.-rough),f0)-f0)*powr(saturate(1-cosTheta),5.f);
}
float ggx(float3 n,float3 v,float3 l,float r){
 float3 h=normalize(v+l);
 float nh=saturate(dot(n,h)),nv=saturate(dot(n,v)),nl=saturate(dot(n,l));
 float a=r*r,b=a*a;
 float den=nh*nh*(b-1)+1;
 float k=(r+1)*(r+1)*.125;
 return b*nl/(4*PI*den*den*(nv*(1-k)+k)*(nl*(1-k)+k));
}
fragment half4 shade(Surface in [[stage_in]],constant Uniform &c [[buffer(1)]],texture3d<half> vox [[texture(0)]]){
 float3 p=in.p,n=normalize(in.normal),base=n;
 float3 v=normalize(c.aim.xyz+c.Z.xyz*c.Z.w-p);
 float2 uv=in.uv;
 int m=int(in.m);
 bool jewel=m==JEWEL||m==RUBY;
 bool flat=m==BRIDGE||m==SATIN||m==BLUED||m==DARK||m==HAIR;
 float3 f=metalColor(m);
 float r=.23;
 switch(m){
  case POLISH:case GILT:case RUBY:case JEWEL:r=.126;break;
  case GOLD:r=assetGold.w;break;
  case STEEL:r=.254;break;
  case BLUED:r=.168;break;
  case BRIDGE:r=.345;break;
  case DARK:r=.306;break;
  case PLATE:r=.398;break;
  case HAIR:r=.222;break;
 }
 float2 dir=flat?normalize(float2(.86,.51)):normalize(uv+1e-7);
 float dist=flat?dot(uv,dir):length(uv);
 if(m==PLATE){
  // Overlapping circular graining on the recessed mainplate.
  float2 q=uv/float2(1.06,.62);
  float j=floor(q.y);
  q.x+=j*.452;
  q=float2(fract(q.x)-.5,fract(q.y)-.43)*float2(1.06,.62);
  if(length(q)>.494)q=float2(fract(q.x+.5-.452)-.5,q.y+.62);
  dir=normalize(q);dist=length(q);
  f*=.66+.24*cos(atan2(dir.y,dir.x)*2.0+1.)+.09*sin(174.*dist);
 }
 if(m==DIAL){
  float w=atan2(uv.y,uv.x);
  float etch=sin(132*w+10*length(uv)+1.5*sin(length(uv)*25));
  f*=1.35+.635*etch;
 }
 if(m==BRIDGE){
  float k=fract((uv.x+.244*uv.y)*1.53);
  f*=.846+.154*cos(4.66*k-1.1);
 }
 float tooth=noise(float2(dist*116,dot(uv,float2(.75,-.66))*4))-.5;
 float grain=(value(dist*207)-.5)*.57+(value(dist*86)-.5)*.63+tooth*.74;
 float grain2=noise(uv*97)-.5;
 float scratch=powr(max(.0f,noise(uv*float2(1.85,224))-.731)*3.71,3.f);
 float3 t=normalize(float3(-dir.y,dir.x,0)+.00001);
 float str=jewel?.0:r*.253;
 f*=1.+(grain*.44+grain2*.39+scratch*.53)*str*6.;
 n=normalize(n+float3(dir,0)*(str*(grain+scratch*.37))+str*.39*grain2*t);
 float3 refl=reflect(-v,n);
 float3 S=normalize(cross(base,abs(base.z)>.72?float3(0,1,0):float3(0,0,1)));
 float3 T=cross(S,base);
 float3 o=p+base*.039;
 half4 gather=0;
 for(int k=0;k<6;k++){
  float a=k*PI/3+.43;
  float3 d=(cos(a)*S+sin(a)*T)*.76+base*.65;
  gather+=cone(vox,o,d,.645,11,.043);
 }
 gather*=.1666667h;
 float occ=clamp(1.-float(gather.a),.0,1.);
 float3 ambientTint=float3(gather.rgb);
 float3 key=normalize(float3(-.55,.64,1));
 float3 rim=normalize(float3(.77,-.43,.65));
 float ks=1.-cone(vox,o,key,.235,19,.063).a;
 float rs=1.-cone(vox,o,rim,.36,14,.069).a;
 float vis=ks*.51+rs*.18+occ*.31;
 float3 sky=studio(refl,p,r,t,str*2.33);
 float3 F=fresnel(f,saturate(dot(n,v)),r);
 half4 mirror=cone(vox,o,refl,.115+r*.47,17,.048);
 float bounceOcclusion=1.-mirror.a;
 float3 indirect=float3(mirror.rgb)*(.103+.48*vis);
 float3 radiance=sky*bounceOcclusion+indirect;
 float3 light=ks*float3(1.08,.953,.786)*(.157*saturate(dot(n,key))+.068*ggx(n,v,key,r+.113));
 light+=rs*float3(.515,.695,.88)*(.117*saturate(dot(n,rim))+.059*ggx(n,v,rim,r+.117));
 float3 color=F*(radiance*(.147+.853*vis)+light+.044*ambientTint+.039*occ);
 color*=.23+.77*occ;
 if(m==BRASS||m==GOLD||m==STEEL||m==SATIN||m==COPPER){
  float3 H=normalize(key+v);
  float s=dot(t,H);
  color*=.805+.84*exp(-20*s*s);
 }
 if(m==GOLD||m==BRASS)color+=f*.062*occ;
 if(m==HAIR)color+=f*.113;
 if(m==BLUED)color+=f*.15;
 if(m==GILT||m==POLISH)color*=1.43;
 if(jewel){
  float3 glint=(radiance+light)*(.021+.70*powr(1.-saturate(dot(v,n)),4.f));
  float fire=powr(saturate(dot(reflect(v,n),key)*.5+.5),2.f);
  float3 inside=refract(-v,n,.566);
  float energy=saturate(dot(normalize(float3(.38,-.62,-1.)),inside));
  float core=.244+1.36*powr(energy,10.f)+.82*powr(saturate(dot(n,key)),9.f);
  if(m==RUBY)core+=.314;
  float spec=powr(saturate(dot(normalize(key+v),n)),88.f);
  color=glint+f*core*(.52+vis*.55)+float3(.8,.66,.63)*spec;
 }
 // Plane of best focus follows the regulator; a mild lens tilt holds the lever in focus.
 float z=(p.z-1.88)*.755+dot(p-c.aim.xyz,c.Z.xyz)*.245;
 float blur=abs(z)*.55+.422*powr(max(0.f,abs(p.y-c.aim.y)-3.86),1.27);
 return half4(half3(min(color,12.f)),half(blur));
}
constexpr sampler screen(coord::pixel,filter::linear,address::clamp_to_edge);
kernel void resolve(texture2d<half> film [[texture(0)]],texture2d<half,access::read_write> out [[texture(1)]],constant Uniform &c [[buffer(1)]],uint2 id [[thread_position_in_grid]]){
 float sc=float(film.get_width())/out.get_width();
 half4 v=film.sample(screen,(float2(id)+.5)*sc);
 if(c.jitter.z>0.)v=mix(out.read(id),v,half(1.f/(c.jitter.z+1)));
 out.write(v,id);
}
kernel void lens(texture2d<half> film [[texture(0)]],device uchar4 *dst [[buffer(0)]],uint2 id [[thread_position_in_grid]]){
 int w=film.get_width(),h=film.get_height();
 float2 uv=(float2(id)+.5),st=uv/float2(w,h)-.5;
 float4 center=float4(film.read(id));
 float coc=center.w*w/1080.;
 float3 rgb=center.rgb;
 if(coc>.43){
  float3 sum=rgb;
  float weight=1.;
  float2 q=float2(0,1);
  int count=coc<1.6?9:28;
  for(int i=0;i<count;i++){
   q=float2(-.737369*q.x-.67549*q.y,.67549*q.x-.737369*q.y);
   float2 off=q*(sqrt((i+.5)/count)*min(coc,8.5));
   float4 v=float4(film.sample(screen,uv+off));
   float l=.18+.82*smoothstep(0.,.56*center.a,v.a);
   weight+=l;sum+=l*v.rgb;
  }
  rgb=sum/weight;
 }
 float3 bloom=0;
 for(int i=0;i<16;i++){
  float a=i*2.4;
  float2 d=float2(cos(a),sin(a))*(1+i*.99)*w/1080.;
  float3 col=float3(film.sample(screen,uv+d).rgb);
  bloom+=max(col-1.42,0.);
 }
 rgb=(rgb+bloom*.0026)*(.731-.84*dot(st,st));
 // Filmic shoulder, subtle cool shadows, sRGB output.
 rgb=rgb*(rgb*2.51+.03)/(rgb*(rgb*2.43+.59)+.14);
 rgb=powr(saturate(rgb),float3(.485));
 rgb+=float3(.004,.006,.011);
 rgb+=(hash2(float2(id))-.5)/255.;
 dst[id.y*w+id.x]=uchar4(uchar3(saturate(rgb)*255),255);
}
