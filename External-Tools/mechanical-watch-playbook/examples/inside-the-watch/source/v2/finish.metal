 float radius=length(p.xy-float2(0,2.5));
 if(radius>11.75 && (m==3||m==17||m==9)){
  float h=abs(n.z);
  float side=.33+.62*powr(abs(n.x*.824+n.y*.566),14.f);
  color*=mix(side,.596+.36*abs(n.x),h);
  color+=float3(.023,.035,.064)*(.5+.5*n.x);
 }
 if(m==18){
  float3 q=p*float3(12,11,11);
  float grain=noise(q.xy+q.z*.8);
  color=.34*color+f*(1.10+1.19*grain)*(.48+.6*saturate(dot(n,key)))+.013*sky;
 }
 if(m==19)color=f*.62;
 if(m==20){
  float a=atan2(uv.y,uv.x);
  color*=(.91+.13*sin(a*316+sin(27*length(uv))))*(.64+.91*powr(abs(cos(a+.43)),7.f));
 }
 if(m==21)color+=float3(.37,.008,.002);
 if(m==22)color+=.53*f;
 float z=dot(p-c.aim.xyz,c.Z.xyz);
 float blur=min(10.f,abs(z)*c.extra.z);
 return half4(half3(min(color,12.f)),half(blur));
}
fragment half4 glass(Surface in [[stage_in]],constant Uniform &c [[buffer(1)]]){
 float3 v=normalize(c.aim.xyz+c.Z.xyz*c.Z.w-in.p);
 float3 n=normalize(in.normal);
 float3 d=reflect(-v,n);
 float ref=d.x+.33*d.y+.066*in.p.x-.34;
 float glint=band(ref,.139,.224);
 float strip=band(ref-.289,.023,.035);
 float air=smoothstep(5.95,12.,in.p.z);
 float f=.023+.215*powr(1.-saturate(abs(dot(n,v))),3.f)+(.08+.095*air)*glint+(.077+.129*air)*strip;
 float3 col=float3(.085,.188,.29)+float3(.765,.845,1.0)*(glint+strip)*.65;
 return half4(half3(col),half(f));
}
