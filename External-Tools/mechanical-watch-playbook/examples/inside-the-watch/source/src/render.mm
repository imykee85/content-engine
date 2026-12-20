#import <Metal/Metal.h>
#include <simd/simd.h>
#include <chrono>
#include "calibre.h"
#include "camera.h"
void check(NSError *err){if(err){fprintf(stderr,"%s\n",err.localizedDescription.UTF8String);exit(2);}}
NSString *source(NSString *path){
 NSError* e=nil;auto s=[NSString stringWithContentsOfFile:path encoding:NSUTF8StringEncoding error:&e];check(e);return s;
}
typedef id<MTLTexture> Tex;
int main(int argc,char **argv){@autoreleasepool{
 if(argc<6){fprintf(stderr,"Usage: renderer width scale start stop step (RGBA to stdout)\n");return 1;}
 int w=atoi(argv[1]),h=w*16/9,sc=atoi(argv[2]),first=atoi(argv[3]),last=atoi(argv[4]),step=atoi(argv[5]);
 int spp=argc>6?atoi(argv[6]):1;
 if(spp!=1&&spp!=4&&spp!=8)return 3;
 if(w<9||w>2160||w%9||sc<1||sc>2||first<0||last>289||step<1)return 3;
 auto dev=MTLCreateSystemDefaultDevice();
 if(!dev){fprintf(stderr,"Metal GPU unavailable\n");return 1;}
 auto queue=[dev newCommandQueue];
 NSError *err=nil;
 auto code=[@"#include <metal_stdlib>\nusing namespace metal;\n" stringByAppendingString:source(@"build/palette.metal")];
 auto lib=[dev newLibraryWithSource:[code stringByAppendingString:source(@"src/studio.metal")] options:nil error:&err];
 if(!lib)check(err);
 const auto hdr=MTLPixelFormatRGBA16Float,depth=MTLPixelFormatDepth32Float;
 auto pass=[&](NSString* vs,NSString* fs,bool z){
  auto d=[MTLRenderPipelineDescriptor new];d.vertexFunction=[lib newFunctionWithName:vs];d.fragmentFunction=[lib newFunctionWithName:fs];
  if(z){d.depthAttachmentPixelFormat=depth;d.colorAttachments[0].pixelFormat=hdr;}else d.rasterSampleCount=1;
  NSError *e=nil;
  auto r=[dev newRenderPipelineStateWithDescriptor:d error:&e];if(!r)check(e);return r;
 };
 auto compute=[&](NSString *name){
  NSError *e=nil;auto p=[dev newComputePipelineStateWithFunction:[lib newFunctionWithName:name] error:&e];if(!p)check(e);return p;
 };
 auto voxel=pass(@"ortho",@"voxel",false),shade=pass(@"view",@"shade",true);
 auto clearGrid=compute(@"clearGrid"),fillGrid=compute(@"fillGrid"),resolve=compute(@"resolve"),lens=compute(@"lens");
 MTLDepthStencilDescriptor *desc=[MTLDepthStencilDescriptor new];desc.depthCompareFunction=MTLCompareFunctionLess;desc.depthWriteEnabled=YES;
 auto ztest=[dev newDepthStencilStateWithDescriptor:desc];
 auto tex=[&](int w,int h,MTLPixelFormat fmt,MTLTextureUsage use){
  auto td=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:fmt width:w height:h mipmapped:NO];
  td.usage=use;td.storageMode=MTLStorageModePrivate;return [dev newTextureWithDescriptor:td];
 };
 auto gridDesc=[MTLTextureDescriptor new];
 gridDesc.textureType=MTLTextureType3D;gridDesc.pixelFormat=MTLPixelFormatRGBA8Unorm;
 gridDesc.width=448;gridDesc.height=672;gridDesc.depth=128;gridDesc.mipmapLevelCount=8;
 gridDesc.storageMode=MTLStorageModePrivate;
 gridDesc.usage=MTLTextureUsageShaderRead|MTLTextureUsageShaderWrite;
 Tex grid=[dev newTextureWithDescriptor:gridDesc];
 Tex target=tex(w*sc,h*sc,hdr,MTLTextureUsageRenderTarget|MTLTextureUsageShaderRead);
 Tex zbuf=tex(w*sc,h*sc,depth,MTLTextureUsageRenderTarget);
 Tex film=tex(w,h,hdr,MTLTextureUsageShaderRead|MTLTextureUsageShaderWrite);
 auto bytes=w*h*4;
 auto buf=[dev newBufferWithLength:bytes options:MTLResourceStorageModeShared];
 auto solid=[MTLRenderPassDescriptor new];solid.renderTargetWidth=448;solid.renderTargetHeight=672;solid.defaultRasterSampleCount=1;
 auto beauty=[MTLRenderPassDescriptor new];auto att=beauty.colorAttachments[0];att.texture=target;
 att.loadAction=MTLLoadActionClear;att.storeAction=MTLStoreActionStore;att.clearColor=MTLClearColorMake(.001,.002,.006,7.);
 beauty.depthAttachment.texture=zbuf;beauty.depthAttachment.loadAction=MTLLoadActionClear;beauty.depthAttachment.storeAction=MTLStoreActionDontCare;beauty.depthAttachment.clearDepth=1.;
 const auto start=chrono::steady_clock::now();
 int count=0;
 for(int i=first;i<last;i+=step){@autoreleasepool{
  auto cm=[queue commandBuffer];
  for(int j=0;j<spp;j++){
  int k=spp==1?-1:(spp==4?j*2+(j%2):j);
  scene(i,k); Uniform u=camera(i);
  float jx=(j+.5f)/spp-.5f,jy=((j*3)%spp+.5f)/spp-.5f;
  u.jitter={2*jx/w,2*jy/h,float(j),0};

  auto geometry=[dev newBufferWithBytes:vertices.data() length:vertices.size()*sizeof(V) options:MTLResourceStorageModeShared];
  auto run=[&](id<MTLComputePipelineState> kernel,Tex a,Tex b,int x,int y,int z=1){
   auto en=[cm computeCommandEncoder];[en setComputePipelineState:kernel];[en setTexture:a atIndex:0];
   if(b)[en setTexture:b atIndex:1];
   if(kernel==resolve)[en setBytes:&u length:sizeof(u) atIndex:1];
   if(kernel==lens)[en setBuffer:buf offset:0 atIndex:0];
   [en dispatchThreads:MTLSizeMake(x,y,z) threadsPerThreadgroup:MTLSizeMake(16,8,1)];
   [en endEncoding];
  };
  auto draw=[&](MTLRenderPassDescriptor *pass,id<MTLRenderPipelineState> pipe){
   auto en=[cm renderCommandEncoderWithDescriptor:pass];
   [en setRenderPipelineState:pipe];
   [en setVertexBuffer:geometry offset:0 atIndex:0];
   if(pipe==shade){
    [en setDepthStencilState:ztest];[en setVertexBytes:&u length:sizeof(u) atIndex:1];[en setFragmentBytes:&u length:sizeof(u) atIndex:1];
   }
   [en setFragmentTexture:grid atIndex:0];
   [en drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:vertices.size()];
   [en endEncoding];
  };
  run(clearGrid,grid,nil,448,672,128);
  draw(solid,voxel);
  run(fillGrid,grid,nil,448,672);
  auto blit=[cm blitCommandEncoder];[blit generateMipmapsForTexture:grid];[blit endEncoding];
  draw(beauty,shade);
  run(resolve,target,film,w,h);
  if(j==spp-1)run(lens,film,nil,w,h);
  }
  [cm commit];[cm waitUntilCompleted];check(cm.error);
  if(fwrite(buf.contents,1,bytes,stdout)!=bytes)return 4;
  count++;double elapsed=chrono::duration<double>(chrono::steady_clock::now()-start).count();
  if(count<5||count%12==0||i+step>=last)fprintf(stderr,"frame %d (%d) %.2f s total %.3f s/frame, %.3f s GPU\n",i,count,elapsed,elapsed/count,cm.GPUEndTime-cm.GPUStartTime);
 }}
}}
