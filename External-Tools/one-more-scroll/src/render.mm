#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#include <simd/simd.h>
#include <vector>
#include <fstream>
#include <random>
#include <chrono>
#include <cmath>
#include <algorithm>
using namespace std;
using V=simd_float3;using F=simd_float4;
using Tex=id<MTLTexture>;using Buf=id<MTLBuffer>;using PS=id<MTLRenderPipelineState>;
id<MTLDevice> gpu;
id<MTLCommandQueue> commandQ;
id<MTLLibrary> lib;
id<MTLDepthStencilState> depth;
int W,H;
struct Mesh { Buf v,indices; int n; };
struct Params {
 F eye,right,up,fwd,beat,fx,lens,phase,plane;
};
#include "direction.h"
id<MTLFunction> fn(const char *name){auto f=[lib newFunctionWithName:@(name)];if(!f){fprintf(stderr,"missing shader %s\n",name);exit(1);}return f;}
PS make(const char *vert,const char *frag,int geom){
 auto desc=[MTLRenderPipelineDescriptor new];desc.vertexFunction=fn(vert);desc.fragmentFunction=fn(frag);
 if(geom==2)desc.depthAttachmentPixelFormat=MTLPixelFormatDepth32Float;
 else if(geom==3){
 auto c=desc.colorAttachments[0];c.pixelFormat=MTLPixelFormatRGBA16Float;c.blendingEnabled=YES;
 c.sourceRGBBlendFactor=MTLBlendFactorOne;c.destinationRGBBlendFactor=MTLBlendFactorOne;
 c.sourceAlphaBlendFactor=MTLBlendFactorZero;c.destinationAlphaBlendFactor=MTLBlendFactorOne;
 }
 else if(geom){desc.colorAttachments[0].pixelFormat=MTLPixelFormatRGBA32Float;desc.colorAttachments[1].pixelFormat=MTLPixelFormatRGBA16Float;desc.depthAttachmentPixelFormat=MTLPixelFormatDepth32Float;}
 else desc.colorAttachments[0].pixelFormat=MTLPixelFormatRGBA16Float;
 NSError *err=nil;auto p=[gpu newRenderPipelineStateWithDescriptor:desc error:&err];if(!p){NSLog(@"%@",err);exit(1);}return p;
}
Tex texture(MTLPixelFormat fmt,bool host=false){
 auto d=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:fmt width:W height:H mipmapped:NO];
 d.storageMode=host?MTLStorageModeShared:MTLStorageModePrivate;d.usage=MTLTextureUsageShaderRead|MTLTextureUsageRenderTarget|MTLTextureUsageShaderWrite;
 if(fmt==MTLPixelFormatDepth32Float)d.usage=MTLTextureUsageShaderRead|MTLTextureUsageRenderTarget;
 return [gpu newTextureWithDescriptor:d];
}
Tex noise(){
 auto d=[MTLTextureDescriptor new]; d.textureType=MTLTextureType3D;d.pixelFormat=MTLPixelFormatRGBA8Unorm;d.width=d.height=d.depth=128;d.storageMode=MTLStorageModeShared;d.usage=MTLTextureUsageShaderRead;
 Tex t=[gpu newTextureWithDescriptor:d];vector<unsigned> n(128*128*128);mt19937 rng(2051);for(auto& a:n)a=rng();
 [t replaceRegion:MTLRegionMake3D(0,0,0,128,128,128) mipmapLevel:0 slice:0 withBytes:n.data() bytesPerRow:512 bytesPerImage:65536];return t;
}
Mesh mesh(string path){
 ifstream f("work/"+path+".bin",ios::binary);int nv=0,ni=0;
 f.read((char*)&nv,4);f.read((char*)&ni,4);
 if(!nv){fprintf(stderr,"missing %s\n",path.c_str());exit(2);}
 Buf v=[gpu newBufferWithLength:nv*32 options:MTLResourceStorageModeShared],i=[gpu newBufferWithLength:ni*4 options:MTLResourceStorageModeShared];
 f.read((char*)v.contents,nv*32);f.read((char*)i.contents,ni*4);if(!f)exit(3);
 fprintf(stderr,"%s %d vertices %d triangles\n",path.c_str(),nv,ni/3);
 return {v,i,ni};
}
auto pipeline(const char* name){NSError *err=nil;auto p=[gpu newComputePipelineStateWithFunction:fn(name) error:&err];if(!p){NSLog(@"%@",err);exit(1);}return p;}
auto pass(Tex a,Tex b=nil,Tex z=nil){
 auto d=[MTLRenderPassDescriptor renderPassDescriptor];
 for(int j=0;j<(b?2:1);j++){auto c=d.colorAttachments[j];c.texture=j?b:a;c.loadAction=b?MTLLoadActionClear:MTLLoadActionDontCare;c.storeAction=MTLStoreActionStore;c.clearColor=MTLClearColorMake(0,0,0,0);}
 if(z){d.depthAttachment.texture=z;d.depthAttachment.loadAction=MTLLoadActionClear;d.depthAttachment.clearDepth=1;d.depthAttachment.storeAction=MTLStoreActionStore;}
 return d;
}
int main(int argc,char**argv){@autoreleasepool{
 if(argc<6){fprintf(stderr,"usage: render width samples first end stride [preview directory]\n");return 1;}
 W=atoi(argv[1]);H=W*16/9;int samples=atoi(argv[2]),first=atoi(argv[3]),end=atoi(argv[4]),stride=atoi(argv[5]);
 gpu=MTLCreateSystemDefaultDevice(); if(!gpu){fprintf(stderr,"No Metal device\n");return 2;}
 commandQ=[gpu newCommandQueue]; NSError *err=nil;
 NSString* code=[NSString stringWithContentsOfFile:@"src/studio.metal" encoding:NSUTF8StringEncoding error:&err];
 NSString* feeds=[NSString stringWithContentsOfFile:@"src/feed.metal" encoding:NSUTF8StringEncoding error:&err];
 code=[code stringByReplacingOccurrencesOfString:@"// FEED" withString:feeds]; lib=[gpu newLibraryWithSource:code options:nil error:&err]; if(!lib){NSLog(@"%@",err);return 3;}
 auto dd=[MTLDepthStencilDescriptor new];dd.depthCompareFunction=MTLCompareFunctionLess;dd.depthWriteEnabled=YES; depth=[gpu newDepthStencilStateWithDescriptor:dd];
 PS shadow=make("deform","shadowMask",2); PS geom=make("deform","gbuffer",true),lit=make("screen","lighting",false);auto post=pipeline("lens"),resolve=pipeline("finish");
 Tex A=texture(MTLPixelFormatRGBA32Float),B=texture(MTLPixelFormatRGBA16Float),Z=texture(MTLPixelFormatDepth32Float),light=texture(MTLPixelFormatRGBA16Float),acc=texture(MTLPixelFormatRGBA16Float),dst=texture(MTLPixelFormatRGBA8Unorm,true),N=noise();
 auto sd=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:MTLPixelFormatDepth32Float width:2048 height:2048 mipmapped:NO];
 sd.usage=MTLTextureUsageShaderRead|MTLTextureUsageRenderTarget;sd.storageMode=MTLStorageModePrivate;
 Tex sun=[gpu newTextureWithDescriptor:sd],layers=texture(MTLPixelFormatRGBA16Float);
 Mesh meshes[8]={};
 string files[]={"human","phone","brain","optic","deep","reward","neurons","synapse"};
 auto skinDesc=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:MTLPixelFormatRGBA8Unorm width:1024 height:1024 mipmapped:NO];
 Tex skin=[gpu newTextureWithDescriptor:skinDesc];
 vector<unsigned> data(1024*1024);ifstream("work/skin.bin",ios::binary).read((char*)data.data(),4194304);
 [skin replaceRegion:MTLRegionMake2D(0,0,1024,1024) mipmapLevel:0 withBytes:data.data() bytesPerRow:4096];
 Buf uv=[gpu newBufferWithLength:8*2000000 options:MTLResourceStorageModeShared];
 ifstream("work/headUV.bin",ios::binary).read((char*)uv.contents,uv.length);
 FILE* ann=fopen("work/projected.tsv","w");
 vector<unsigned> out(W*H);
 auto clock0=chrono::steady_clock::now();int count=0;
 for(int frame=first; frame<end; frame+=stride){@autoreleasepool{
 auto cb=[commandQ commandBuffer];
 int rays=(samples==6&&shots(float(frame)/30.f).a==6)?12:samples;
 for(int s=0;s<rays;s++){
 Cut cut=shots(float(frame)/30.f);
 Params u;
 for(int layer=cut.mix>=1?1:0;layer<=(cut.mix>0?1:0);layer++){
 u=direct(frame,s,rays,layer);int mode=u.fx.x;
 vector<int> use;
 switch(mode){case 0:use={0,1};break;case 1:use={2};break;case 2:use={3};break;case 3:use={4,5};break;case 4:use={6};break;case 5:use={7};break;case 6:use={1};break;}
 if(mode==3&&s==0){
 fprintf(ann,"%d",frame);
 for(V P:{V{5,-49,3.8},V{10,-46,38}}){
 V v=P-u.eye.xyz;float w=simd_dot(v,u.fwd.xyz)*u.right.w;
 fprintf(ann," %.5f %.5f",.5+simd_dot(v,u.right.xyz)/w,.5-.5625*simd_dot(v,u.up.xyz)/w);}
 fprintf(ann,"\n");}
 auto draw=[&](id<MTLRenderCommandEncoder> r){
 [r setVertexBytes:&u length:sizeof(u) atIndex:1];[r setFragmentBytes:&u length:sizeof(u) atIndex:1];
 [r setVertexBuffer:uv offset:0 atIndex:2];
 for(int index:use){
 auto& m=meshes[index];if(!m.n)m=mesh(files[index]);
 [r setVertexBuffer:m.v offset:0 atIndex:0];
 [r drawIndexedPrimitives:MTLPrimitiveTypeTriangle indexCount:m.n indexType:MTLIndexTypeUInt32 indexBuffer:m.indices indexBufferOffset:0];}
 [r endEncoding];};
 auto spd=[MTLRenderPassDescriptor renderPassDescriptor];spd.depthAttachment.texture=sun;
 spd.depthAttachment.loadAction=MTLLoadActionClear;spd.depthAttachment.clearDepth=1;spd.depthAttachment.storeAction=MTLStoreActionStore;
 auto sh=[cb renderCommandEncoderWithDescriptor:spd];[sh setRenderPipelineState:shadow];[sh setDepthStencilState:depth];
 u.plane.w=1;
 draw(sh);u.plane.w=0;
 auto r=[cb renderCommandEncoderWithDescriptor:pass(A,B,Z)];
 [r setRenderPipelineState:geom];[r setDepthStencilState:depth];draw(r);
 auto q=[cb renderCommandEncoderWithDescriptor:pass(layer==0&&cut.mix>0?layers:light)];
 [q setFragmentTexture:skin atIndex:5];
 [q setRenderPipelineState:lit];[q setFragmentBytes:&u length:sizeof(u) atIndex:1];
 [q setFragmentTexture:sun atIndex:4];[q setFragmentTexture:A atIndex:0];[q setFragmentTexture:B atIndex:1];[q setFragmentTexture:Z atIndex:2];[q setFragmentTexture:N atIndex:3];
 [q drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:3];
 [q endEncoding];
 }
 for(int k=0;k<(s==rays-1?2:1);k++){
 auto c=[cb computeCommandEncoder];[c setComputePipelineState:k?resolve:post];[c setBytes:&u length:sizeof(u) atIndex:1];[c setTexture:light atIndex:0];[c setTexture:acc atIndex:1];[c setTexture:dst atIndex:2];[c setTexture:layers atIndex:3];[c dispatchThreads:MTLSizeMake(W,H,1) threadsPerThreadgroup:MTLSizeMake(16,8,1)];[c endEncoding];}
 }
 [cb commit];[cb waitUntilCompleted]; if(cb.error){NSLog(@"%@",cb.error);return 4;}
 [dst getBytes:out.data() bytesPerRow:W*4 fromRegion:MTLRegionMake2D(0,0,W,H) mipmapLevel:0];
 if(argc>6){char path[1024];snprintf(path,sizeof(path),"%s/%04d.rgba",argv[6],frame);ofstream fs(path,ios::binary);fs.write((char*)out.data(),W*H*4);}
 else if(fwrite(out.data(),4,out.size(),stdout)!=out.size())return 5;
 ++count; if(count==1||count%30==0||frame+stride>=end)fprintf(stderr,"frame %d / %d, %.3f s elapsed\n",frame,end,chrono::duration<double>(chrono::steady_clock::now()-clock0).count());
 }}
}}
