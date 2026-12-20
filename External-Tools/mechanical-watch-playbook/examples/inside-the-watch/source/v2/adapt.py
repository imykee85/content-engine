"""Derive the shot-specific draw lists and shader from the unmodified first film."""
from pathlib import Path
def old(name):return Path('src/'+name).read_text()
def emit(name,s):Path('v2/build/'+name).write_text(s)
def sub(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b)
s=old('shape.h')
s=sub(s,'#include "../build/motion.h"','#include "../../build/motion.h"\n#include "../groups.h"')
s=sub(s,'float(m)}','float(m+32*group)}')
emit('shape.h',s)
s=old('calibre.h').split('void scene(int i')[0]
for prefix,group in [
 (' mount(E,e);','ESC'),(' mount(A,a);','FOURTH'),(' mount(D,d);','THIRD'),(' mount(C,c);','BARREL'),
 (' mount(F,b.pallet);','LEVER'),(' mount(B,b.swing);','BAL'),(' mount(B);spring(b.swing);','COIL'),
 (' P u=polar(lead,r1);','STUD'),(' mount(O);','BASE'),(' ring({},10.76','SHELL'),
 (' ring({},10.858','REHAUT'),(' ring({},11.82','SHELL'),(' for(int i=0;i<120','REHAUT'),
 (' mount(B);\n ring','BASE'),('  Path p={{s*7.55','s>0?RIGHT:LEFT'),('  screw(v,.372','s>0?BOLT2:BOLT1'),
 ('  P w={s*5.52','s>0?BOLT4:BOLT3'),('  disk(lower','LEFT'),('  screw(lower','BOLT5'),
 (' mount(B,-.46);','COCK'),(' screw(stud,.166','BOLT6'),(' screw({5.04','BOLT7'),(' disk({},.404','COCK')]:
    s=sub(s,prefix,' group='+group+';\n'+prefix)
s=sub(s,'mount(B);spring(b.swing);','mount(B); // spring streamed separately')

# A loose screw includes the stem that was hidden in its bridge.
s=sub(s,'void screw(P c,double r,double z,double a,int m=BLUED){','''void screw(P c,double r,double z,double a,int m=BLUED){
 if(group>=BOLT1 && group<=BOLT7){
  disk(c,r*.55,z-.91,.919,STEEL,.019,36);
  for(int j=0;j<7;j++)ring(c,r*.52,r*.68,z-.87+j*.091,.053,POLISH,.018,32);
 }''')
# Nested diameters leave a gap for the sliding chapter ring and mainplate.
s=s.replace('10.977,-.885','10.741,-.885').replace('10.23,10.83','10.23,10.711').replace('10.76,11.82','11.773,11.82').replace('1.761,STEEL,.114','1.761,STEEL,.019')
# Through-bores for the released fasteners. Preserve the old bridge surface.
s=s.replace('if(group>=BOLT1 && group<=BOLT7){','if(group==BOLT7)disk(c,r*.56,z-.285,.29,STEEL,.016,32);\n else if(group==BOLT6)disk(c,r*.51,z-.201,.207,STEEL,.009,32);\n else if(group>=BOLT1 && group<=BOLT7){')
s=s.replace('circle(v,.44)}','circle(v,.44),circle({s*5.52,1.87},.222,48)}')
s=s.replace('disk(v,.414','ring(v,.274,.414').replace('disk(lower,1.07','ring(lower,.315,1.07')
s=s.replace('circle({},.428),capsule','circle({},.428),circle({5.04,0},.317,48),circle(stud,.099,36),capsule')
s=s.replace('disk(stud,.151','ring(stud,.102,.151')
s=s.replace('disk({},.461,-.22','ring({},.201,.461,-.22')
s=s.replace('disk({},.155,-.22,2.024','disk({},.155,.12,1.684')
s=s.replace('ring({},10.23,10.711,-.22,.196','ring({},10.23,10.711,-.416,.196')
s=s.replace('ring({},10.42,10.545,-.024,.099','ring({},10.42,10.545,-.219,.083')
s=s.replace('ring({},3.997,4.626','ring({},3.997,4.267').replace('4.135,4.295','4.069,4.172').replace('4.336,4.382','4.2,4.245')
s=s.replace('7.55,-4.63','7.26,-4.42').replace('4.59,-4.91','4.61,-4.485')
s=s.replace('1.587,.62','1.748,.62').replace('1.56,.93','1.734,.93').replace('1.668,1.37','1.765,1.37')
s=s.replace('2.517,2.448','2.517,2.351').replace('3.079,2.559','3.079,2.438').replace('3.787,2.507','3.787,2.419').replace('4.43,2.816','4.43,2.371').replace('5.156,3.505','5.156,2.371').replace('7.5,3.96','7.5,2.482')
s=s.replace('tip=r+mod*.92','tip=r+mod*((n==15 && mod==.20)?.667:.92)').replace('disk({},.773,1.428','disk({0,.568},.169,1.481,.155,BLUED,.02,48);\n extrude({capsule({0,0},{0,.53},.163)},1.446,.175,BLUED,.03);\n disk({},.329,1.428')
s=s.replace('-.217,3.093,DARK,.075);','.113,2.763,DARK,.075);\n disk({5.01,0},.304,-.219,.332,STEEL,.037,60);')
emit('calibre.h',s)
s=old('render.mm').replace('#include "camera.h"','#include "../shot.h"').replace('last>289','last>421').replace('@"src/studio.metal"','@"v2/build/studio.metal"')
s=s.replace('  scene(i,k); Uniform u=camera(i);','''  double t=(i+(k<0?0:((k+.5)/8.-.5)*.082))/30.;
  Uniform u=shot(t);
  auto dat=[dev newBufferWithBytes:&u length:sizeof(u) options:MTLResourceStorageModeShared];''')
s=s.replace(' const auto start=', ''' makeModel();
 auto geometry=[dev newBufferWithBytes:vertices.data() length:vertices.size()*sizeof(V) options:MTLResourceStorageModeShared];
 vertices.clear();
 const auto start=''')
s=sub(s,'  auto geometry=[dev newBufferWithBytes:vertices.data() length:vertices.size()*sizeof(V) options:MTLResourceStorageModeShared];','''  memcpy(dat.contents,&u,sizeof(u));
  vertices.clear();mount(B);group=COIL;spring(motion(t).swing);
  auto springMesh=[dev newBufferWithBytes:vertices.data() length:vertices.size()*sizeof(V) options:MTLResourceStorageModeShared];''')
s=s.replace('if(z){d.depthAttachment','''if([fs isEqualToString:@"glass"]){
   auto b=d.colorAttachments[0];b.blendingEnabled=YES;b.sourceRGBBlendFactor=MTLBlendFactorSourceAlpha;b.destinationRGBBlendFactor=MTLBlendFactorOneMinusSourceAlpha;b.sourceAlphaBlendFactor=MTLBlendFactorZero;b.destinationAlphaBlendFactor=MTLBlendFactorOne;
  }
  if(z){d.depthAttachment''')
s=s.replace('auto clearGrid=', 'auto sapphire=pass(@"view",@"glass",true);\n auto clearGrid=')
s=s.replace('[en setBytes:&u length:sizeof(u) atIndex:1]','[en setBuffer:dat offset:0 atIndex:1]')
s=s.replace('   if(pipe==shade){','   [en setVertexBuffer:dat offset:0 atIndex:1];\n   if(pipe==shade){')
s=s.replace('[en setVertexBytes:&u length:sizeof(u) atIndex:1];[en setFragmentBytes:&u length:sizeof(u) atIndex:1];','[en setFragmentBuffer:dat offset:0 atIndex:1];')
s=s.replace('   [en drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:vertices.size()];','''   [en drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:opaqueCount];
   [en setVertexBuffer:springMesh offset:0 atIndex:0];
   [en drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:vertices.size()];
   if(pipe==shade){
    [en setVertexBuffer:geometry offset:0 atIndex:0];[en setRenderPipelineState:sapphire];
    [en drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:opaqueCount vertexCount:glassCount];
   }''')
s=s.replace('MTLClearColorMake(.001,.002,.006,7.)','MTLClearColorMake(0,0,0,-1.)')
emit('render.mm',s)
s=old('studio.metal')
s=s.replace('float4 X,Y,Z,aim,jitter;','float4 X,Y,Z,aim,jitter,extra;float4 pose[64];float4 offset[64];')
s=s.replace('vertex Surface view','''Point movePoint(Point a,constant Uniform &c){
 int g=int(a.uvm.z)/32;
 float4 q=c.pose[g], b=c.offset[g];
 float2 p=a.p.xy-q.xy;
 float2 n=a.n.xy;
 a.p.xy=q.xy+b.xy+q.z*p+q.w*float2(-p.y,p.x);
 a.p.z+=b.z;a.n.xy=q.z*n+q.w*float2(-n.y,n.x);
 a.uvm.z-=32*g;
 return a;
}
vertex Surface view''')
s=s.replace('vertex Surface ortho(uint i [[vertex_id]],device const Point *v [[buffer(0)]])','vertex Surface ortho(uint i [[vertex_id]],device const Point *v [[buffer(0)]],constant Uniform &c [[buffer(1)]])')
s=s.replace('Point a=v[i];','Point a=movePoint(v[i],c);').replace('z-.49,z','z-.035/c.Z.w,z')
s=s.replace(' float3 f=metalColor(m);\n float r=.23;', ''' float3 f=metalColor(m);
 float r=.23;
 if(m==18){f=float3(.014,.023,.039);r=.49;}
 if(m==19){f=float3(.32,.253,.156);r=.51;}
 if(m==20){f=float3(.012,.052,.118);r=.322;}
 if(m==21){f=float3(.64,.018,.014);r=.24;}
 if(m==22){f=float3(.63,.765,.86);r=.16;}''')
s=s.replace(' float vis=ks', ''' float contact=c.extra.x;
 ks=mix(1.f,ks,contact);rs=mix(1.f,rs,contact);
 occ=mix(.925f,occ,contact);ambientTint*=contact;
 float vis=ks''').replace(' float bounceOcclusion=',' mirror*=half(contact);\n float bounceOcclusion=')
s=s.replace('float3 sky=studio(refl,p,r','float3 sky=studio(refl,float3(p.xy*(1.-.39*c.extra.y),p.z),r')
s=s[:s.index(' // Plane of best focus')]+Path('v2/finish.metal').read_text()+s[s.index('constexpr sampler screen'):]
s=s.replace(' float coc=center.w*w/1080.;',''' float3 backdrop=mix(float3(.0013,.002,.0046),float3(.021,.037,.062),exp(-5.7*dot(st+float2(.165,-.136),st+float2(.165,-.136))));
 if(center.w<0)center=float4(backdrop+center.rgb,0);
 float coc=center.w*w/1080.;''').replace('   float l=.18','   if(v.a<0)v=float4(backdrop,0);\n   float l=.18')
emit('studio.metal',s)
