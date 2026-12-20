// Short procedural clips sampled in the display's own perspective.
float pnoise(float2 x){
 float2 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);
 return mix(mix(hash(i),hash(i+float2(1,0)),f.x),mix(hash(i+float2(0,1)),hash(i+1),f.x),f.y);
}
float turbulence(float2 p){
 float v=0.,s=.53;
 for(int k=0;k<6;k++){v+=s*pnoise(p);p=spin(p,1.19)*2.12+32.;s*=.5;}return v;
}
float lineS(float2 p,float2 a,float2 b){
 float2 d=b-a;return length(p-a-d*clamp(dot(p-a,d)/dot(d,d),0.,1.));
}
float3 cosmos(float2 p,float t){
 p=spin(p,.44);p.y-=.12*sin(t);
 float haze=turbulence(p*6+t*.2);
 float3 c=float3(.016,.021,.076)+float3(.17,.31,.59)*powr(haze,3.);
 c+=smoothstep(.992,1.,hash(floor(p*170)))*2.;
 float rad=.32+.04*sin(t*2.);
 float r=length(p);
 float ring=length(p*float2(1.,4.7));
 float3 L=normalize(float3(.66,.7,.29));float3 N=normalize(float3(p,sqrt(max(0.,rad*rad-r*r))));
 if(r<=rad){
    float f=turbulence(float2(4.*p.x+t*.4,35.*p.y)+haze*.84);
    float3 base=mix(float3(.33,.03,.021),float3(1.6,.67,.21),smoothstep(.2,.78,f));
    c=base*(.06+1.32*saturate(dot(N,L)))+float3(.48,.56,.51)*powr(1.-N.z,3.);
 }
 c+=float3(.28,.63,1.5)*exp(-abs(r-rad)*76.)*saturate(.3+dot(N,L));
 if((p.y<0.||r>rad)&&ring>.38&&ring<.67){
 float s=.4+.42*pnoise(float2(ring*180.,.1))+.14*sin(ring*110.);if(abs(ring-.48)<.008)s*=.08;
 c=mix(c,float3(.92,.64,.36)*s*2.,s);
 }
 return c;
}
float3 mountain(float2 p,float t,float cold){
 float2 v=p;float across=sin(t*.7)*.14;v.x+=across;
 v.y+=.14;
 float mist=turbulence(v*float2(3.,8.)+t*.18);
 float sun=length(v-float2(.05,.34));
 float3 c=mix(float3(1.38,.26,.055),float3(.024,.047,.20),smoothstep(.0,.85,v.y+.25*mist));
 c+=float3(1.25,.4,.12)*(exp(-sun*6.)+3.*(1.-smoothstep(.132,.14,sun)));
 for(int i=0;i<6;i++){
   float j=float(i);float height=.26-.091*j+.5*(turbulence(float2(v.x*2.3+t*.048*j,j*19.5+8.))-.5)+.16*abs(v.x);
   if(v.y<height)c=mix(float3(.58,.15,.092),float3(.006,.013,.041),j*.19)*(.5+.62*mist);
 }
 if(v.y<-.12){
    float shine=exp(-abs(v.x-.03+.25*(mist-.5))*7.);
    float rip=turbulence(v*float2(8,120)+float2(0,t*3.));
    c=float3(.01,.045,.09)*rip+float3(1.42,.29,.037)*shine*powr(rip,2.)*1.82;
 }
 return mix(c,c.bgr*float3(.63,.81,1.16),cold);
}
float3 city(float2 p,float t,int id){
 float gray=float(id%3)*.25;
 float3 c=mix(float3(.17,.23,.29),float3(.23,.194,.192),p.y+.55);
 for(int k=0;k<4;k++){
   float2 uv=float2(p.x*(6.-k*.7)+t*(.12+k*.08),p.y);
   float i=floor(uv.x);float2 f=fract(uv);
   float h=hash(float2(i+id,k+1))*.81-.19*k;
   h-=.035*floor(3.*abs(f.x-.5))+.023*step(.8,abs(f.x-.5)*2.);
   float side=step(.22,f.x);
   if(p.y<h){
     float lit=step(.83,hash(floor(float2(uv.x*6.,uv.y*48.))+k));
     float grid=step(.31,fract(f.x*6.))*step(.4,fract(uv.y*48.));
     c=float3(.047,.066,.082)*(1.-k*.21)*(.28+.98*side+.58*f.x+.23*grid)+float3(.64,.38,.11)*grid*lit;
     c*=.78+.34*turbulence(uv*float2(1.,5.)); c+=.024*max(0.,p.y+.56);
     c+=float3(.44,.057,.024)*pulse(p.y,h-.015,.014)*pulse(f.x,.78,.035);

   }
 }
 return mix(c,c.bgr,gray);
}
float3 night(float2 p,float t){
    float3 c=float3(.007,.013,.039)+float3(.022,.085,.15)*(.68-p.y);
    for(int i=0;i<12;i++){
       float z=.055*i;float w = p.y-.24-.16*sin(4.*p.x+z*3.+t*.85)-.15*z;
       float cloud=powr(turbulence(float2(p.x*11.+t*.4,z*1.3)),2.);
       c+=mix(float3(.007,.39,.23),float3(.095,.022,.21),z)*cloud*exp(-abs(w-.42*z)*(w>0.?4.8:38.));
    }
    c+=smoothstep(.992,1.,hash(floor(p*233.)))*.58;
    if(p.y<-.37+.38*turbulence(float2(p.x*3.+t*.05,20.)))c=float3(.007,.014,.03);
    return c;
}
float3 haze(float2 q,float t){
    float3 c=float3(.29,.341,.37)*(.98+.29*q.y);
    for(int i=0;i<7;i++){
        float j=i*.16;
        float x=q.x*(4.+4.*j)-t*.19*j;
        float line=.24-j+.12*sin(x)+.23*turbulence(float2(x,j*30.));
        c=mix(c,float3(.14,.17,.177)*powr(1.-j,1.32),smoothstep(-.007,.055,line-q.y));
    }
    return c;
}
float3 commute(float2 p,float t){
    float2 q=p+float2(t*.66,.11*sin(t));
    float3 c=float3(.169,.213,.221);
    float x=fract(q.x*2.2);
    float w=max(abs(x-.5)-.38,abs(q.y-.05)-.28);
    c=mix(c,float3(.021,.034,.06)+float3(.5,.44,.27)*pulse(q.y,.25,.016),1.-smoothstep(.0,.03,w));
    c*=.84+.26*sin(45.*p.x+5.*t);
    c+=float3(.183,.085,.035)*pulse(q.y,-.36,.06);
    c*=1.-.76*smoothstep(.5,.52,abs(q.y));
    float2 cell=floor(p*float2(22.,27.));
    float drop=length(fract(p*float2(22.,27.)+hash(cell)*.53)-.48);
    return c*(1.+.39*pulse(drop,.056,.04));
}
float3 feed(float2 xy,float scroll,float t){
 float2 p=xy/float2(71.,148.);
 float clip=scroll+.5-p.y;
 int id=int(floor(clip))%12;float2 q=float2(p.x,(.5-fract(clip))*2.08);
 float3 c;
 if(id==11)c=cosmos(q,t);
 else if(id==3)c=night(q,t);
 else if(id==7)c=haze(q,t);
 else if(id==8)c=commute(q,t);
 else if(id==9)c=mountain(q*1.6+float2(.22,.08),t,1.)*float3(.55,.49,.42);
 else if(id==10)c=haze(q*float2(-.84,1.36)+float2(.3,-.43),t)*float3(.48,.74,.85);
 else if(id==0||id==1||id==5)c=mountain(q,t,id==1||id==2||id==5?1.:0.);
 else c=city(q,t,id);
 if(fract(clip)<.008)c*=.015;
 // Small player controls anchored in glass space.
 float2 g=xy-float2(28,-13);
 float icon=0.;
 for(int j=0;j<3;j++){
    float2 x=g+float2(0,12.5*j);
    if(j==0){x.y-=.78*sqrt(abs(x.x));icon=max(icon,1.-smoothstep(2.35,2.7,length(x)));}
    if(j==1)icon=max(icon,1.-smoothstep(.23,.55,abs(length(x)-2.49)));
    if(j==2)icon=max(icon,1.-smoothstep(.2,.48,min(lineS(x,{-2.,-1.4},{2.,2.}),min(lineS(x,{2.,2.},{1.,-1.7}),lineS(x,{2.,2.},{-1.6,1.9})))));
 }
 if(abs(xy.y+65.)<.22&&abs(xy.x)<27.)icon=xy.x<-24.+fract(.33*t+.422)*43.?1.:.33;
 if(length(xy-float2(28,2.))<3.2)icon=.76;
 return mix(c,float3(1.2),icon);
}
