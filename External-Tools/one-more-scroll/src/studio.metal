#include <metal_stdlib>
using namespace metal;
struct Params {float4 eye,right,up,fwd,beat,fx,lens,phase,plane;};
struct In {float4 p,n;};
struct Row {float4 screen [[position]]; float4 p,n;};
struct G {float4 a [[color(0)]];half4 b [[color(1)]];};
constant float PI=3.14159265;
float2 spin(float2 p,float a){float c=cos(a),s=sin(a);return float2(c*p.x-s*p.y,s*p.x+c*p.y);}
float pulse(float v,float center,float width){float t=(v-center)/width;return exp(-t*t);}
float3 keyLight(int mode){
 if(mode==0)return normalize(float3(.42,-.32,.89));
 if(mode==6)return normalize(float3(-.56,.61,.63));
 if(mode>=4)return normalize(float3(.42,.79,.53));
 return normalize(float3(.71,.82,.32));
}
float4 projectKey(float3 p,constant Params& u){
 int mode=int(u.fx.x);
 float3 l=keyLight(mode),x=normalize(cross(float3(0,1,0),l)),y=cross(l,x);
 float size=mode==0?365.:mode==6?108.:mode==4?91.:mode==5?45.:164.;
 if(mode==0)p-=float3(0,-118.,86.);
 return float4(dot(p,x)/size,dot(p,y)/size,.5-dot(p,l)/(3.*size),1.);
}
vertex Row deform(uint id [[vertex_id]],const device In* vs [[buffer(0)]],constant Params& u [[buffer(1)]],const device float2* uv [[buffer(2)]]){
 In v=vs[id];float3 p=v.p.xyz,n=v.n.xyz,rest=p;float t=u.eye.w;
 int m=int(v.p.w),mode=int(u.fx.x);
 if(m==20)rest=float3(uv[id].x,1.-uv[id].y,0);
 if(m>=23&&m<30){
    if(m==27||m==28){
       // Collapse the last ring onto a rounded pole in close views.
       if(mode==6&&m==27&&v.n.w>.935){
          float tip=smoothstep(.935,1.,v.n.w);
          float3 axis=normalize(float3(.69,.69,.216));
          float3 center=float3(-1,-1,14.3);
          p=mix(p,center,step(.999,v.n.w));
          n=normalize(mix(n,axis,tip*.95));
       }
       float w=(m==28?1.:smoothstep(.11,.68,v.n.w));
       float angle=(u.beat.y*.79-.37)*w;
       p.xy=spin(p.xy-float2(-51,-44),angle)+float2(-51,-44);
       n.xy=spin(n.xy,angle);
       p.x+=w*(10.*u.beat.y-3.);p.y+=w*(12.*u.beat.y-2.);
       p.z+=w*(7.*u.beat.z+.45);
    }
    if(mode==0){
       float3 z=normalize(float3(.52,.54,-.64)),x=normalize(cross(float3(0,1,0),z)),y=cross(z,x);
       float3x3 R=float3x3(x,y,z);p=R*p+float3(10,-213,228);n=R*n;
    }
 }
 if(m>=30){
    float3 offset=float3(sin(rest.y*.23+t*1.5),cos(rest.z*.26+t*1.3),sin(rest.x*.24+t*.92))*.18;
    p+=offset;
    if(m==43&&v.n.w<.01){
        float a=t-(t<18.?14.53:23.09);
        float dock=smoothstep(-.47,-.03,a);
        float fusion=smoothstep(.06,.56,a);
        p.y=mix(p.y+.56-1.14*dock,2.39+.06*(p.y-4.86),fusion);
        p.xz+=fusion*.19*(p.xz-float2(.2,1.4));
    }
    if(m==45){
       float a=clamp((t-(t<18.?14.53:23.09)-v.n.w*.18)/.46,0.,1.);
       p.y-=4.36*smoothstep(0.,1.,a);p.xz+=smoothstep(0.,1.,a)*float2(sin(v.n.w*78.),cos(v.n.w*56.))*2.5;
    }
 }
 if(u.plane.w>.5)return{projectKey(p,u),float4(rest,v.p.w),float4(n,v.n.w)};
 float3 d=p-u.eye.xyz;float z=dot(d,u.fwd.xyz);
 float2 xy=float2(dot(d,u.right.xyz),dot(d,u.up.xyz))*2./u.right.w*float2(1.,.5625);
 xy+=2.*u.lens.zw/u.lens.xy*z;
 float depth=z-1.;
 if(m>=9&&m<=11&&mode==3)depth-=z*.03;
 if(mode==2&&(m==15||m==16))depth-=z*.000065;
 return{float4(xy,depth,z),float4(rest,v.p.w),float4(n,v.n.w)};
}
fragment void shadowMask(Row r [[stage_in]],constant Params& u [[buffer(1)]]){
 if(r.p.w==8.||r.p.w==6.)discard_fragment();
}
fragment G gbuffer(Row r [[stage_in]], constant Params& u [[buffer(1)]]){
 if(u.fx.x==3.&&r.p.w==3.&&r.p.x>4.2&&r.p.y>-56.&&r.p.z>-3.)discard_fragment();
 if(u.fx.x==3.&&r.p.w==8.&&r.p.x>0.)discard_fragment();
 if(r.p.w==43.&&r.n.w<.01){
    float a=u.eye.w-(u.eye.w<18.?14.53:23.09);
    if(r.p.y<2.48+1.17*smoothstep(-.1,.05,a)+3.65*smoothstep(.07,.58,a))discard_fragment();
 }
 if(r.p.w==45.){
 float local=u.eye.w-(u.eye.w<18.?14.53:23.09)-r.n.w*.18;
 if(local<0.||local>.47)discard_fragment();
 }
 return {r.p,half4(r.n)};
}
vertex float4 screen(uint id [[vertex_id]]){
 return float4(id==1?3.:-1.,id==2?3.:-1.,0.,1.);
}
constexpr sampler noiseSampler(coord::normalized,address::repeat,filter::linear);
float4 cloud(texture3d<float> tex,float3 p){
 float3 i=floor(p),f=fract(p);return tex.sample(noiseSampler,(i+f*f*(3.-2.*f)+.5)/128.,level(0))-.5;
}
float hash(float2 p){return fract(52.982f*fract(dot(p,float2(.06711056,.00583715))));}
float3 slope(float3 p,float3 n,float h){
 float3 a=dfdx(p),b=dfdy(p),r1=cross(b,n),r2=cross(n,a);
 float d=dot(a,r1);float2 g=float2(dfdx(h),dfdy(h));
 float3 tilt=(g.x*r1+g.y*r2)*sign(d)/max(1.e-7f,abs(d));
 return normalize(n-tilt*min(1.f,.44f/(length(tilt)+.0001)));
}
float lobe(float3 n,float3 eye,float3 l,float rough){
 float nh=saturate(dot(n,normalize(eye+l)));float a=rough*rough;
 float v=1.-nh*nh*(1.-a);return a*a/(v*v);
}
float3 tone(float3 x){float3 a=x*(2.51*x+.03)/(x*(2.43*x+.59)+.14);return saturate(a);}
// FEED
float3 back(float2 st,float t,int mode){
 float3 col=float3(.002,.006,.015)+float3(.012,.051,.088)*exp(-length(st-float2(.24,-.19))*3.2);
 col+=float3(.048,.012,.012)*exp(-length(st+float2(.39,.37))*4.2);
 if(mode==0||mode==6){
    for(int j=0;j<26;j++){
        float2 uv=float2(hash(float2(j,22.)),hash(float2(j,31.)))*2.-1.;
        float r=length(st-uv-float2(.02*sin(t),.014*cos(t)));
        float s=.01+.04*hash(uv);
        col+=mix(float3(.41,.145,.041),float3(.044,.153,.27),step(.58,hash(uv*4.)))*(.31*exp(-r*32.)+.29*(1.-smoothstep(s*.8,s*1.15,r)));
    }
 }
 return col;
}
fragment half4 lighting(float4 coords [[position]],constant Params& u [[buffer(1)]],
 texture2d<float> positions [[texture(0)]],texture2d<half> normals [[texture(1)]],depth2d<float> depth [[texture(2)]],texture3d<float> tex [[texture(3)]],depth2d<float> sun [[texture(4)]],texture2d<float> portrait [[texture(5)]]){
 uint2 gid=uint2(coords.xy);float2 st=(coords.xy-.5*u.lens.xy)/u.lens.x;
 float4 pos=positions.read(gid),attr=float4(normals.read(gid));int m=int(round(pos.w)),mode=int(u.fx.x);
 float t=u.eye.w;
 float3 rd=u.fwd.xyz+u.right.w*(st.x*u.right.xyz-st.y*u.up.xyz);
 float dist=1./max(1.e-6f,1.-depth.read(gid));
 float3 P=u.eye.xyz+rd*dist,E=normalize(-rd),n=normalize(attr.xyz+1.e-9f);n*=dot(n,E)<0?-1.:1.;
 bool micro=mode==4||mode==5;
 float tc=t>26.?t-29.:t;
 if(m==0)return half4(half3(back(st,tc,mode)),half(3000));
 if(m==24){
    float2 q=pos.xy-float2(10.*u.beat.y-3.,12.*u.beat.y-2.)-float2(-51,-44);
    q=spin(q,-u.beat.y*.79+.37)+float2(-51,-44);
    float r=lineS(q,float2(-50,-41),float2(-9,-7));
    float sh=(1.-smoothstep(7.,17.+u.beat.z*10.,r))*(.91-.45*u.beat.z);
    float3 c=feed(pos.xy,u.beat.x,tc)*(1.-sh);
    c+=float3(.014,.021,.027)*powr(1.-abs(dot(n,E)),2.);
    return half4(half3(c),half(dist));
 }
 if(m>=9&&m<=11){P=pos.xyz;dist=dot(P-u.eye.xyz,u.fwd.xyz);}
 float3 p=m==20?P:pos.xyz;
 float3 q=p*(micro?3.1:1.);
 float4 coarse=cloud(tex,q*.075); q+=coarse.xyz*1.85;
 float4 skin=cloud(tex,q*.31),fold=cloud(tex,q*.78+skin.xyz*.53);
 float4 fine=cloud(tex,q*2.67),pore=cloud(tex,q*7.5);
 float vein=1.-smoothstep(.006,.046,abs(coarse.w+.15*skin.y+.055*fold.z));
 float small=1.-smoothstep(0.,.051,abs(skin.w+.1*fold.w+.055*fine.z));
 float mottled=coarse.x*.55+skin.x*.32+fold.w*.22+fine.x*.13+pore.y*.09;
 float3 albedo=float3(.48,.19,.11);float wet=.89,rough=.17;
 float bump=.065*skin.x+.041*fold.x+.016*fine.x+.005*pore.x;
 float3 emission=0.;float3 warm=float3(1.,.83,.65),ice=float3(.34,.75,1.32),gold=float3(1.4,.42,.065);
 float aoV=1.;float strength=1.;
 if(m==1||m==2||m==3){
    aoV=m==1?.18+.82*attr.w:.96;
    albedo=mix(float3(.292,.073,.059),float3(.769,.346,.24),saturate(.18+.47*aoV+.45*mottled));
    albedo*=1.-float3(.36,.75,.83)*(vein*.49+small*.28)*(.78+coarse.y);
    bump+=vein*.048+small*.024+fold.w*.035;
    if(m==2){float bands=sin(.47*p.z+4.*p.y+coarse.z*4.8+2.*skin.y+2.*sin(.13*p.x+.093*p.z));albedo*=.72+.19*bands;bump+=bands*.112;}
    if(m==3)albedo=float3(.67,.384,.263);
    if(m==1&&t>4.5&&t<8.25){
        float j=smoothstep(5.25,5.98,t)+smoothstep(6.24,6.9,t)+smoothstep(7.,7.5,t);
        float activity=smoothstep(.02,.4,cloud(tex,p*.09+float3(j,0,0)).r+.16);
        float area=smoothstep(22.,64.,-p.z)*smoothstep(-75.,-52.,p.y)*(1.-smoothstep(-25.,13.,p.y));
        emission+=area*activity*float3(.066,.91,1.45)*(1.1+1.35*cos(6.28*(t-.01*p.x))+.26);
    }
 }else if(m==4||m==5){
    albedo=m==4?float3(.42,.032,.021):float3(.132,.033,.055);bump*=.27;rough=.154;
 }else if(m==6||m==7||m==8){
    albedo=m==6?float3(.312,.19,.156):float3(.475,.118,.065);
    if(m==8)albedo=float3(.23,.13,.094);
 }else if(m>=9&&m<=11){
    float act=t<15.?t-9.:t-19.52;
    float prop=pulse(attr.w,(act-.36)*1.25,.19);
    float sparkle=m==11?.19+prop*1.84:m==10?.44+1.13*pulse(act,.52,.35):.31+.88*pulse(act,1.31,.45);
    albedo=float3(.66,.216,.034);
    emission=gold*sparkle*(.36+.58*saturate(dot(n,E))+.54*skin.g+.21*fold.x);
    bump*=.32;
 }else if(m==12){
    float3 eyeP=p-float3(p.x>0?29.:-29.,-72.,86.);
    float rad=eyeP.z>0.?length(eyeP.xy+float2(.4,1.6)):12.;
    albedo=mix(float3(.34,.31,.27),float3(.036,.105,.168),1.-smoothstep(5.6,6.2,rad));
    albedo*=smoothstep(1.7,2.3,rad);bump*=.2;rough=.102;
 }else if(m>=13&&m<=16){
    float s=m==15||m==16?attr.w:m==14?.5:saturate((75.-p.z)/125.);
    float phase=fract((t-4.56)*1.09);
    float k=pulse(s,phase*1.52-.23,.086);
    albedo=float3(.167,.204,.242);
    emission=float3(.063,.53,.99)*(.032+2.42*k)*(m==16?.52+.59*abs(sin(p.z*.47+p.x*.15)):1.);
    bump*=.43;
 }else if(m==20){
    constexpr sampler faceMap(coord::normalized,address::clamp_to_edge,filter::linear);
    float4 color=portrait.sample(faceMap,pos.xy);albedo=powr(max(color.rgb,0.),float3(2.18));bump=bump*.34+.094*(color.w-.5);
    wet=.34;rough=.24;
    float ex=abs(p.x)-31.,ey=p.y+74.-ex*.085;
    float edge=powr(abs(ex/14.5),1.8)+powr(abs(ey/3.28),1.45);
    if(p.z>82.&&edge<1.21){
       float iris=length(float2(ex-.6,ey+2.53));
       float3 sclera=mix(float3(.096,.073,.056),float3(.022,.05,.043),1.-smoothstep(5.1,5.8,iris));
       sclera*=smoothstep(2.5,3.1,iris);
       albedo=mix(sclera,float3(.041,.017,.012),smoothstep(.88,1.17,edge));rough=.073;wet=1.2;
       emission+=float3(.51,.91,1.7)*pulse(ex,1.05,.77)*pulse(ey,-1.44,.63);
    }
    if(p.z>82.&&edge<2.2){
        float lid=pulse(edge,1.2,.31)*smoothstep(-1.,1.,ey);
        albedo*=1.-.84*lid;bump+=.24*lid;
    }
 }else if(m==21){albedo=float3(.031,.018,.014)*attr.w;wet=.14;rough=.29;bump*=.1;}
 else if(m==22||m==29){albedo=float3(.013,.026,.045);wet=.05;rough=.4;}
 else if(m==23){albedo=float3(.061,.077,.096);wet=1.35;rough=.095;bump*=.04;}
 else if(m==25){albedo=float3(.003,.004,.007);wet=.23;rough=.12;bump*=.025;}
 else if(m==26||m==27||m==28){
    albedo=m==28?float3(.617,.23,.188):float3(.513,.195,.113);
    wet=m==28?.58:.22;rough=m==28?.17:.31;bump*=m==28?.19:.72;
    float crease=pulse(attr.w,.458,.009)+pulse(attr.w,.51,.011)+pulse(attr.w,.699,.009)+pulse(attr.w,.72,.006);
    if(m==28){
        float2 uv=spin(p.xy+float2(11,6.1),-.56)/float2(9.7,7.6);
        float rim=smoothstep(.69,.96,length(uv));
        albedo*=1.-.23*rim;albedo+=smoothstep(.55,.86,uv.x)*float3(.184,.263,.228);
        emission+=float3(.19,.126,.085)*pulse(uv.x,-.54,.17)*pulse(uv.y,.03,.45);
        emission+=float3(.55,.49,.43)*pulse(uv.y,.56,.072)*pulse(uv.x,-.18,.34);
        wet=.83;
    }
    if(m==27){albedo*=1.-.13*crease;bump-=.074*crease;}
 }
 if(m==17){albedo=float3(.187,.052,.037);wet=.35;}
 if(m>=30&&m<=34){
   float a=(t<16.?t-11.71:t<19.?t-18.41:t<23.?t-21.66:t-24.23);
   float propagation=m==32?pulse(attr.w,(a-.92)*53.,4.):pulse(attr.w,36.-a*44.,5.);
   float fire=pulse(a,.86,.26)+pulse(a,1.04,.16);
   if(t>16.&&t<20.){propagation*=.1;fire*=.1;}
   if(t>21.&&t<23.){propagation+=pulse(attr.w,19.-a*46.,3.);fire+=pulse(a,.48,.19);}
   float main=m<=32?1.:0.;
   if(!main){fire*=.12;propagation*=.065;}
   float wave=m==30?fire:propagation;
   albedo=mix(float3(.061,.148,.202),float3(.481,.186,.105),main);
   float ridge=1.-smoothstep(0.,.184,abs(skin.z+fold.x*.38));
   albedo*=.65+.46*ridge+.5*coarse.x+.34*fine.x;
   emission=gold*(wave*(.46+.58*ridge+.82*skin.x)+main*.056)+ice*(1.-main)*.061;
   if(m==30){bump+=.18*ridge+.13*fold.x;emission+=float3(.41,.081,.018)*(.38+coarse.y);}
   wet=.87;rough=.153;
 }
 if(m>=40){
    float a=t-(t<18.?14.53:23.09);
    float flash=pulse(a,.07,.22);
    albedo=m==41?float3(.051,.236,.304):float3(.58,.189,.093);
    if(m==42)albedo=float3(.84,.331,.113);
    if(m==43){
       albedo=mix(float3(.19,.054,.024),float3(.63,.283,.119),saturate(.37+.76*skin.y+.68*fine.y));
       albedo*=.31+.67*smoothstep(-10.,5.,p.z);
       float scatter=smoothstep(.062,.22,abs(fine.x+.26*skin.x));
       emission=gold*(.021+scatter*.072+flash*(1.-attr.w)*.64)*(.54+.46*smoothstep(-9.,5.,p.z));
       wet=1.4;rough=.115;
    }
    if(m==44){albedo=float3(.129,.385,.44);emission=ice*(.083+.61*pulse(a,.52+.004*attr.w,.19))*exp(-abs(p.x)*.084);}
    if(m==45){albedo=float3(.94,.53,.12);emission=gold*1.67;}
    if(m==40)emission=gold*flash*.15;
    if(m==41||m==40){
       float ridge=pulse(skin.x+fine.y*.18,.06,.124);
       albedo*=.66+.24*ridge+.47*fold.y+.37*coarse.z+.14*pore.x;
       bump+=.21*ridge+.32*skin.x;
       rough=.23;wet=.61;
    }
    if(m==46){albedo=float3(.259,.075,.051);wet=.56;}
    if(m==47){albedo=float3(.071,.215,.26);wet=.72;}
    bump+=fold.y*.086+fine.x*.061;
 }
 // MICRO
 albedo*=1.+mottled*(m==20?.12:.32);
 float3 N=slope(P,n,bump/(micro?3.:1.));
 float dNE=saturate(dot(E,N));
 float rad=micro?4.:10.;float px=dist*u.right.w/u.lens.x;
 float2 dr=spin(float2(1,0),hash(coords.xy)*6.28);float ao=0.;
 for(int i=0;i<28;i++){
    dr=spin(dr,2.399963);float step=(float(i)+.5)/28.;float2 uv=round(dr*rad*step*step/px);
    uint2 j=uint2(clamp(coords.xy+uv,float2(0),u.lens.xy-1.));
    float dz=1./max(1.e-6,1.-depth.read(j));
    float3 dv=rd*(dz-dist)+(u.right.xyz*uv.x-u.up.xyz*uv.y)*px*(dz/dist);
    float r=length(dv);
    ao+=saturate(dot(dv,n)/(r+.001)-.055)*(1.-smoothstep(.13*rad,rad*1.6,r));
 }
 ao=exp(-ao*.14);
 float occlusion=ao*aoV;
 float3 key=keyLight(mode),rim=normalize(float3(-.64,.43,-.76)),fill=normalize(float3(.49,-.16,-.72));
 if(mode==0){key=normalize(float3(30,-220,255)-P);warm=mix(float3(.44,.73,1.36),float3(.98,.53,.34),.60*(1.-smoothstep(.15,.48,u.beat.x))+smoothstep(11.04,11.79,u.beat.x)*.6);ice=float3(1.31,.44,.17);rim=normalize(float3(-.91,.6,-.24));fill=normalize(float3(.6,.62,-.81));}
 if(mode==6){fill=normalize(float3(0,0,-1));warm=float3(1.1,.86,.73);}
 if(micro){warm=float3(1.,.66,.34);rim=normalize(float3(-.53,.33,-.7));}
 float k=saturate((dot(N,key)+.20)/1.2),f=saturate((dot(N,fill)+.29)/1.29),r=saturate((dot(N,rim)+.12)/1.12);
 float fres=powr(1.-dNE,3.);
 float3 C=albedo*(warm*(1.12*k+.053)+ice*(.85*r+.23*f)+float3(.023,.035,.048))*occlusion;
 C+=albedo*float3(.25,.046,.023)*(.22+fres+k)*sqrt(occlusion)*(1.-k*.6);
 rough*=1.+fine.y*.18+skin.w*.25;
 float highlight=1.16*lobe(N,E,key,rough)+.156*lobe(N,E,key,rough*2.25);
 float edge=1.28*lobe(N,E,rim,rough*1.29)+.4*lobe(N,E,fill,rough*1.23);
 C+=(warm*highlight+ice*(edge+.31*fres*(r+f+.12)))*wet*occlusion*(.63+2.3*fres);
 if(mode==0){
    C*=.73;
    if(m==20||m==21)C+=float3(.048,.102,.17)*fres*saturate(N.y+.4);
 }
 if(mode==6&&m>=26)C+=float3(.03,.064,.086)*saturate(1.-N.z)*saturate(1.-abs(p.x)*.016);
 float3 sh=projectKey(P+n*(micro?.035:.19),u).xyz;
 float2 shUV=sh.xy*float2(.5,-.5)+.5;
 float visibility=0.;
 constexpr sampler shadowS(coord::normalized,address::clamp_to_edge,filter::linear,compare_func::less_equal);
 float shadowSize=micro?.0029:.0043;
 float avgDepth=0.;
 for(int j=0;j<8;j++){
    dr=spin(dr,2.39996);
    avgDepth+=saturate((sh.z-sun.sample(shadowS,shUV+dr*shadowSize*.6))*32.);
 }
 shadowSize*=.36+avgDepth*.34;
 for(int j=0;j<27;j++){
    dr=spin(dr,2.39996);
    float h=sqrt((j+.5)/27.);
    visibility+=sun.sample_compare(shadowS,shUV+dr*h*shadowSize,sh.z-.00027-h*.00041);
 }
 visibility/=27.;
 C*=mix(float3(.38,.289,.34),float3(1.),visibility);
 if(mode==3&&(m<9||m>11))C*=float3(.51,.62,.72);
 if(mode==1||mode==2||mode==3){
    C*=1.-.92*smoothstep(74.,98.,-p.y);
    C=mix(C,float3(.012,.029,.046),.41*smoothstep(u.up.w+22.,u.up.w+112.,dist));
 }
 C+=emission*(.4+.6*ao);
 if(micro){
    float mist=smoothstep(-15.,52.,dist-u.up.w);C=mix(C,back(st,t,mode)*1.65,mist*.958);
 }
 return half4(half3(max(C*u.fx.w,0.)),half(dist));
}
constexpr sampler bilinear(coord::pixel,filter::linear,address::clamp_to_edge);
kernel void lens(texture2d<half,access::sample> img [[texture(0)]],texture2d<half,access::read> layers [[texture(3)]],texture2d<half,access::read_write> acc [[texture(1)]],constant Params& u [[buffer(1)]],uint2 gid [[thread_position_in_grid]]){
 float2 xy=float2(gid)+.5; float4 c=float4(img.read(gid));float3 col=c.xyz;
 float focus=u.up.w;float scale=u.fwd.w*u.lens.x*.032;
 float blur=min(.031*u.lens.x,abs(1.-focus/max(c.w,1.))*scale);
 if(u.fx.x<1.5) blur+=.009*u.lens.x*(1.-smoothstep(0.,.19,xy.y/u.lens.y));
 float2 dir=spin(float2(1,0),6.28*hash(xy+u.phase.x*37.));
 float3 sum=col;float total=1;
 int taps=blur>3.?36:12;
 if(blur>.38) for(int i=0;i<taps;i++){
    dir=spin(dir,2.39996);float rad=sqrt((float(i)+.5)/float(taps))*blur;
    float4 sample=float4(img.sample(bilinear,xy+dir*rad));
    float weight=smoothstep(.45,1.,abs(1.-focus/max(1.,sample.w))*scale/max(.2,rad));
    if(u.fx.x<1.5)weight=max(weight,1.-smoothstep(0.,.19,xy.y/u.lens.y));
    weight=mix(weight,1.,smoothstep(.05,.19,(sample.w-c.w)/c.w));
    sum+=sample.rgb*weight;total+=weight;
 }
 col=sum/total;
 // Warm red-biased diffusion and a broad halation lobe
 float3 soft=0,glow=0;float w=0.;
 for(int i=0;i<16;i++){
    dir=spin(dir,2.39996);float h=(i+.6)/16.;
    float4 v=float4(img.sample(bilinear,xy+dir*h*u.lens.x*.009));
    float f=1.-smoothstep(.025,.10,abs(v.w-c.w)/c.w);
    soft+=min(v.rgb,1.)*f;w+=f;
    glow+=min(float3(img.sample(bilinear,xy+dir*h*u.lens.x*.042).rgb),2.);
 }
 col=max(col,0.)+float3(.24,.115,.073)*(soft/max(1.,w)-min(c.xyz,.92))*saturate(1.-blur*.44);
 col+=glow*.0051;
 if(u.fx.y>0.&&u.fx.y<1.){
    float3 prev=float3(layers.read(gid).rgb);float alpha=u.fx.y;
    float2 st=(xy-.5*u.lens.xy)/u.lens.x;
    if(u.phase.w==0.){
       float d=length(st-float2(.14,-.19));float v=alpha*1.14-d-.085;
       alpha=mix(smoothstep(-.22,.27,v),1.,smoothstep(.81,1.,alpha));
       float3 xray=prev*float3(.16,.52,.88)+col*float3(.49,.66,.98);
       col=mix(prev,col,alpha)+xray*pulse(v,.035,.109)*.68*(1.-smoothstep(.75,.99,u.fx.y))+float3(.003,.014,.021)*pulse(v,.049,.07);
    }else if(u.phase.w==1.){
       if(u.fx.x==2.)col=col*.96+prev*float3(.182,.298,.376);
       if(u.fx.x==3.)col=col+prev*float3(.048,.125,.15);
       col=mix(prev,col,alpha);
    }else{
       float r=length(st);float a=smoothstep(-.16,.18,alpha*1.65-r-.19);
       col=mix(prev,col,a)+float3(.22,.063,.009)*a*(1.-a);
    }
 }
 float scaleShift=pulse(u.eye.w,11.69,.123)*.54+pulse(u.eye.w,14.,.101)*.16+pulse(u.eye.w,25.45,.178)*.18;
 if(scaleShift>.003){
   float3 rush=float3(0.);
   for(int j=0;j<23;j++){
      float2 uv=xy-(xy-.5*u.lens.xy)*scaleShift*(float(j)+hash(xy))*.043;
      rush+=float3(img.sample(bilinear,uv).rgb);
   }
   col=mix(col,rush*(1./23.),min(1.,scaleShift*2.3));
 }
 if(u.phase.x>0.) col+=float3(acc.read(gid).rgb);
 acc.write(half4(half3(col),1),gid);
}
kernel void finish(texture2d<half,access::read> acc [[texture(1)]],texture2d<float,access::write> out [[texture(2)]],constant Params& u [[buffer(1)]],uint2 gid [[thread_position_in_grid]]){
 float2 uv=(float2(gid)+.5)/u.lens.xy-.5;
 float3 rgb=float3(acc.read(gid).rgb)/u.phase.y;
 rgb*=1.-.71*smoothstep(.23,.76,length(uv*float2(.87,1.16)));
 rgb=tone(rgb*.72);rgb=powr(rgb,float3(.455));
 float grain=(hash(float2(gid)+u.phase.z*11.7)-.5)*.014;
 rgb+=float3(.008,.013,.023)*(1.-rgb)+grain;
 out.write(float4(rgb,1.),gid);
}
