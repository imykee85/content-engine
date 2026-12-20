#pragma once
#include <simd/simd.h>
#include "calibre.h"
using F3=simd_float3;
using F4=simd_float4;
struct Uniform {F4 X,Y,Z,aim,jitter;};
Uniform camera(int i){
 double a=(i%frames)*tau/frames,t=(1-cos(a))*.5,sw=sin(a);
 float width=8.6+1.72*sw*sw-.73*t+.25*sw;
 float height=width*16/9;
 float lens=width*3.37;
 float roll=(10.-19*t+3.9*sw)*deg;
 F3 z=simd_normalize(F3{float(.288*sw+.138-.25*t),float(-.682+.39*t+.105*sw),1.f});
 F3 x=simd_normalize(simd_cross(F3{float(-sin(roll)),float(cos(roll)),0},z));
 F3 y=simd_cross(z,x);
 return {simd_make_float4(x,2/width),simd_make_float4(y,2/height),simd_make_float4(z,lens),
 {float(-.17+.27*sw),float(-1.61+3.5*t-.49*sw),1.79f,0.f}};
}
