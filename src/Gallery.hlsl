cbuffer Scene:register(b0){
 row_major float4x4 VP, LightVP, InvVP, ReflectVP;
 float4 eye, sun, param, viewport, stage;
};
Texture2D Albedo:register(t0);Texture2D NormRough:register(t1);Texture2D Shadow:register(t2);Texture2D Mirror:register(t3);Texture2D DepthTex:register(t4);
Texture2D Spray:register(t5);
SamplerState linearClamp:register(s0);
struct InV {float3 p:POSITION;float3 n:NORMAL;float2 uv:TEXCOORD;};
struct Vo {float4 pos:SV_POSITION;float3 wp:TEXCOORD0;float3 normal:TEXCOORD1;float2 uv:TEXCOORD2;};
Vo geom(InV v){Vo o;o.pos=mul(float4(v.p,1),VP);o.wp=v.p;o.normal=v.n;o.uv=v.uv;return o;}
float hash21(float2 p){return frac(sin(dot(p,float2(127.1,311.7)))*43758.5453);}
float shadow(float3 p,float spread){
 float4 v=mul(float4(p,1),LightVP);float3 a=v.xyz/v.w;float2 uv=a.xy*float2(.5,-.5)+.5;
 if(any(uv<.004)||any(uv>.996)||a.z<0||a.z>1)return 1;
 float sum=0;[unroll]for(int x=-1;x<=1;x++)[unroll]for(int y=-1;y<=1;y++){
 float z=Shadow.SampleLevel(linearClamp,uv+float2(x,y)*spread/1536,0).r;
 sum+=(a.z-.0011<=z)?1:0;}
 return sum/9;
}
float2 tiled(float2 uv,int id){return (float2(id%4,id/4)+.008+frac(uv)*.984)*.25;}
float3 skyColor(float h){return lerp(float3(.91,.875,.77),float3(.66,.77,.79),saturate(h*.8));}
float4 surface(Vo p,bool front:SV_IsFrontFace):SV_Target{
 int id=(int)param.x;float3 pos=p.wp,n=normalize(p.normal),V=normalize(eye.xyz-pos);
 if(param.y==1 && pos.z<stage.y-2)discard;
 if(id==48||id==49){
     float3 pigment=Albedo.Sample(linearClamp,p.uv).rgb;
     float tone=dot(pigment,float3(.29,.57,.14)),nl=saturate(dot(n,normalize(float3(-.5,-.7,1))));
     float rim=pow(1-saturate(abs(dot(n,V))),3);
     int swatch=int(p.uv.x*4)+4*int(p.uv.y*4);
     float paperGrain=(hash21(floor(p.pos.xy))-.5)*.018;
     float shadowBand=smoothstep(.18,.52,nl);
     float3 ink;
     if(id==48&&(swatch==0||swatch==1||swatch==11)){
         float crease=.06*(1-shadowBand)+.10*rim;
         float reflected=.028*saturate(-n.z);
         float value=.59+.25*nl-crease+reflected+.28*(tone-.86);
         value+=(swatch==1?-.095:(swatch==11?-.22:0));
         ink=float3(1,.99,.96)*(value+paperGrain);
     }else if(id==48&&(swatch==5||swatch==6)){
         float value=.63+.20*nl-.105*rim;ink=value*float3(1,.92,.81)+paperGrain*.45;
     }else if(id==48&&swatch==10){
         float fiber=.5+.5*sin(p.uv.x*1150+6*sin(p.uv.y*23));
         float sheen=pow(saturate(dot(n,normalize(float3(-.38,-.50,.78)))),3);
         ink=float3(.085,.078,.068)+(.065+.13*fiber)*sheen+paperGrain*.23;
     }else if(id==48){
         float shine=(swatch==3||swatch==12)?pow(saturate(dot(reflect(-V,n),normalize(float3(-.3,-.6,.74)))),11):0;
         ink=float3(.115,.12,.125)+.15*nl+.22*shine-.045*rim+paperGrain*.35;
     }else{
         float value=.13+.42*tone+.17*nl-.08*rim;
         ink=lerp(value*float3(.89,.85,.76),float3(.45,.15,.09),smoothstep(.08,.28,pigment.r-pigment.g)*.68);
     }
     return float4(ink,1);
 }
 if(id==31){float2 o=p.uv*2-1;float noise=hash21(floor(p.uv*36));float length2=dot(o,o);float alpha=saturate((1-length2)*1.5+noise*.4-.24)*p.normal.z;
 return float4(.10,.16,.16,alpha*.64);}
 if(id==32){float edge=1-smoothstep(.0,.027,min(p.uv.y,1-p.uv.y));float3 color=lerp(float3(.95,.93,.79),float3(.91,.31,.17),saturate(p.normal.x*.5));return float4(color,(.07+.10*p.uv.x+.15*edge)*saturate(3*p.uv.x));}
 if(id>=21&&id<=24){float4 a=Albedo.Sample(linearClamp,p.uv);clip(a.a-.025);return float4(lerp(a.rgb,skyColor(.2),id==24?.14:.18),a.a);}
 if(!front&&id!=16)n=faceforward(n,-V,n);
 float2 uv=p.uv;float3 b;float rough=.6,metal=0;
 if(id<16){
     float3 axis=abs(n);float2 local=axis.z>axis.x&&axis.z>axis.y?pos.xy:axis.x>axis.y?pos.yz:pos.xz;
     if(id==1||id==13||id==15)local+=float2(pos.z*.33,pos.x*.14);
     uv=tiled(local/((id==3||id==6||id==7)?86:146),id);
     b=Albedo.Sample(linearClamp,uv).rgb;float4 nr=NormRough.Sample(linearClamp,uv);rough=nr.a;
     float3 T=normalize(abs(n.z)>.78?float3(1,0,0)-n*n.x:cross(float3(0,0,1),n));float3 B=normalize(cross(n,T));
     n=normalize(n+(.19+.17*(id==1||id==15))*((nr.x*2-1)*T+(nr.y*2-1)*B));
     metal=(id==6||id==11)?.74:(id==3||id==7||id==9)?.48:0;
 }else if(id==16||id==26){b=id==16?float3(.74,.85,.81):float3(.40,.58,.55);rough=.09;metal=.23;}
 else if(id==17){return float4(1,.92,.70,1);}
 else if(id==20||id==27){b=id==20?Albedo.Sample(linearClamp,uv).rgb:float3(.13,.30,.39);rough=.19;}
 else if(id==34){b=Albedo.Sample(linearClamp,uv).rgb;int mat=int(uv.x*4)+4*int(uv.y*4);rough=(mat==5||mat==8)?.23:mat==13?.79:mat==10?.64:.44;metal=(mat==0||mat==1||mat==6||mat==12)?.62:0;}
 else if(id==28){b=Albedo.Sample(linearClamp,uv).rgb;rough=.54;metal=.64;}
 else if(id==29||id==33||(id>=40&&id<=46)){
     b=Albedo.Sample(linearClamp,uv).rgb;float4 detail=NormRough.Sample(linearClamp,uv);
     float3 dx=ddx(pos),dy=ddy(pos);float2 ax=ddx(uv),ay=ddy(uv);
     float3 a=cross(dy,n),c=cross(n,dx);
     float3 t=a*ax.x+c*ay.x,bit=a*ax.y+c*ay.y;
     float scale=rsqrt(max(1e-8,max(dot(t,t),dot(bit,bit))));
     n=normalize(n+.35*scale*(t*(detail.x*2-1)+bit*(detail.y*2-1)));rough=detail.a;
     int part=(int)(uv.x*4)+4*(int)(uv.y*4);metal=part==11?.56:0;
 }
 else {b=Albedo.Sample(linearClamp,uv).rgb;rough=id==30?.78:.69;}
 float nl=saturate(dot(n,sun.xyz));float visibility=shadow(pos+n*1.8,2.0);float hemi=.5+.5*n.z;
 float3 ambient=lerp(float3(.45,.47,.43),float3(.81,.85,.88),hemi);
 float3 light=ambient+float3(1,.91,.76)*nl*(.15+.45*visibility);
 // Warm track lights focus on the exhibited objects beneath the rails.
 float nearest=round((pos.x-160)/992)*992+160;
 float3 lum=float3(nearest,842,289)-pos;float dist=length(lum);float3 L=lum/max(1,dist);
 float cone=smoothstep(.86,.986,dot(L,normalize(float3(20,118,590))));
 light+=float3(.31,.22,.115)*cone*saturate(1-dist/900)*saturate(dot(n,L));
 float bay=(pos.z<-150?smoothstep(385,420,pos.x)*(1-smoothstep(680,716,pos.x)):max(smoothstep(1896,1935,pos.x)*(1-smoothstep(2140,2180,pos.x)),smoothstep(3902,3942,pos.x)*(1-smoothstep(4110,4150,pos.x))));
 float shade=bay*smoothstep(770,842,pos.y)*(1-smoothstep(960,1008,pos.y));
 light*=lerp(float3(1,1,1),float3(.38,.49,.49),shade);
 float NoV=saturate(abs(dot(n,V))),spec=pow(saturate(dot(n,normalize(V+sun.xyz))),lerp(108,9,rough))*(1-rough)*visibility;
 float3 reflectDir=reflect(-V,n);float3 env=skyColor(reflectDir.z);
 if(pos.z< -405 && pos.y>590){float3 fill=float3(round((pos.x-72)/215)*215+72,746,-417)-pos;light+=float3(.26,.18,.095)*saturate(dot(n,normalize(fill)))/(1+dot(fill,fill)*.000056);}
 float3 col=b*light+(.04+metal*.40)*env*(.27+.73*pow(1-NoV,4))+(.09+metal*.38)*spec;
 if(id==16){
     float fres=.08+.55*pow(1-NoV,3);
     float glazing=.5+.5*sin((reflectDir.x*.9+reflectDir.z)*36);
     return float4(lerp(b,env,.62)+.10*pow(glazing,16)+.07*spec,.075+fres*.55);
 }
 if((id==5||id==26||id==2)&&param.y==0&&n.z>.72){
     float4 r=mul(float4(pos,1),ReflectVP);float2 uvR=r.xy/r.w*float2(.5,-.5)+.5;
     float refAmt=(id==26?.54:id==5?.20:.065)*(.4+.6*pow(1-NoV,2));
     if(all(uvR>=0)&&all(uvR<=1))col=lerp(col,Mirror.Sample(linearClamp,uvR).rgb,refAmt);
 }
 float haze=saturate((length(pos-eye.xyz)-1120)/2650)*.30;
 return float4(lerp(col,skyColor(.15),haze),1);
}
struct Full {float4 pos:SV_POSITION;float2 uv:TEXCOORD0;};
Full screenVS(uint i:SV_VertexID){Full o;float2 a=float2((i<<1)&2,i&2);o.uv=a;o.pos=float4(a*float2(2,-2)+float2(-1,1),0,1);return o;}
float4 skyPS(Full p):SV_Target{return float4(lerp(float3(.79,.85,.85),float3(.97,.925,.82),saturate(p.uv.y*1.25)),1);}
float4 inkLayer(Texture2D layer,float2 uv,float2 corner,float2 span,float t,float drift){
 float2 q=(uv-corner-float2(drift*sin(t*.14),drift*.27*cos(t*.11)))/span;
 float4 v=layer.SampleLevel(linearClamp,saturate(q),0);
 float bounds=smoothstep(0,.12,q.x)*(1-smoothstep(.88,1,q.x))*smoothstep(0,.04,q.y);
 v.a*=bounds;return v;
}
float4 titlePS(Full p):SV_Target{
 float2 uv=p.uv;float t=stage.z;float grain=(hash21(floor(p.pos.xy))-.5)*.012;
 float3 paper=float3(.965,.956,.922)+grain;
 float4 f=inkLayer(Shadow,uv,float2(-.30,.23),float2(1.66,.62),t,.0017);
 float4 l=inkLayer(Mirror,uv,float2(-.39,.16),float2(.91,.97),t,.005);
 float4 r=inkLayer(DepthTex,uv,float2(.53,.28),float2(.89,.87),t,-.007);
 float4 trees=inkLayer(Albedo,uv,float2(-.3,.78),float2(.85,.46),t,.009);
 float4 grove=inkLayer(Albedo,uv,float2(1.21,.82),float2(-.68,.45),t,.012);
 float3 col=lerp(paper,f.rgb,.41*f.a);
 col=lerp(col,l.rgb,l.a*.88);col=lerp(col,r.rgb,r.a*.93);
 float mist=.16*exp(-pow((uv.y-.72-.045*sin(uv.x*9+t*.13))*10,2));
 col=lerp(col,paper,mist);
 col=lerp(col,trees.rgb*.71,trees.a*.8);col=lerp(col,grove.rgb*.76,grove.a*.78);
 float4 water=Spray.SampleLevel(linearClamp,saturate(uv+float2(.004*sin(t*.22),.002*cos(t*.19))),0);
 float veil=saturate(water.r*.33+water.g*.26+water.b*.15+water.a*.15);
 col=lerp(col,float3(.985,.98,.96),veil);
 float4 letters=NormRough.SampleLevel(linearClamp,uv,0);return float4(lerp(col,letters.rgb,letters.a),1);
}
float3 worldAt(float2 uv,float depth){float4 w=mul(float4(uv*float2(2,-2)+float2(-1,1),depth,1),InvVP);return w.xyz/w.w;}
float inkNoise(float2 p){
    float2 i=floor(p),u=frac(p);u=u*u*(3-2*u);
    return lerp(lerp(hash21(i),hash21(i+float2(1,0)),u.x),lerp(hash21(i+float2(0,1)),hash21(i+1),u.x),u.y);
}
float inkWash(float2 uv){return .53*inkNoise(uv*6)+.29*inkNoise(uv*17)+.13*inkNoise(uv*49)+.05*inkNoise(uv*151);}
float3 filmGrade(float3 color,float2 uv,float t){
    float wash=inkWash(uv*float2(1.75,1)+.028*sin(t*.4));
    float grain=hash21(floor(uv*viewport.xy))-.5;
    float l=dot(color,float3(.28,.58,.14));
    float ink=smoothstep(.075,.79,l+wash*.13-.068);
    float3 paper=lerp(float3(.65,.56,.425),float3(.94,.86,.69),wash+.12);
    float3 c=lerp(float3(.049,.044,.042),paper,ink)+grain*.027;
    float red=smoothstep(.07,.27,color.r-max(color.g,color.b))*smoothstep(.14,.44,l);
    c=lerp(c,float3(.48,.14,.09)*(.6+.5*l),red*.85);
    float veil=1-smoothstep(.21,.61,length((uv-.5)*float2(.93,1.03))+.14*(wash-.5));
    c*=.71+.29*veil;
    float spill=0;
    if(t>11 && t<17.7){
        float spread=t<16?pow(smoothstep(11.9,16,t),2.5):1-smoothstep(16,17.7,t);
        spill=1-smoothstep(-.07,.04,length((uv-float2(.57,.46))*float2(1.35,.88))+(wash-.5)*.62-spread*1.25);
        c=lerp(c,float3(.056,.05,.046)+grain*.011,spill*.99);
    }
    float iris=min(smoothstep(0,.7,t),1-smoothstep(27.25,28,t));
    float cut=min(saturate(abs(t-6)*2.7),saturate(abs(t-20)*1.75));
    c*=.22+.78*saturate(iris*cut);
    float bar=smoothstep(.084,.087,min(uv.y,1-uv.y));
    return lerp(float3(.058,.052,.047)+grain*.008,c,bar);
}
float4 finish(Full p):SV_Target{
 float2 uv=p.uv;float z=DepthTex.SampleLevel(linearClamp,uv,0).r;float3 hit=worldAt(uv,z);float dist=length(hit-eye.xyz);
 float blur=clamp((abs(dist-stage.x)-370)/1000,0,1)*.88;
 float2 d=viewport.zw*blur;
 float3 col=Albedo.SampleLevel(linearClamp,uv,0).rgb*.38;
 col+=(Albedo.SampleLevel(linearClamp,uv+d,0).rgb+Albedo.SampleLevel(linearClamp,uv-d,0).rgb+Albedo.SampleLevel(linearClamp,uv+float2(d.x,-d.y),0).rgb+Albedo.SampleLevel(linearClamp,uv+float2(-d.x,d.y),0).rgb)*.155;
 // Integrate a little sunlit air through the window mullions in the actual shadow field.
 float3 ray=normalize(hit-eye.xyz);float reach=min(dist,1700);float fog=0;
 [unroll]for(int j=0;j<6;j++){
 float t=reach*(j+.5)/6;float3 q=eye.xyz+ray*t;float4 sh=mul(float4(q,1),LightVP);float3 a=sh.xyz/sh.w;float2 u=a.xy*float2(.5,-.5)+.5;
 float lit=all(u>0)&&all(u<1)?step(a.z-.001,Shadow.SampleLevel(linearClamp,u,0).r):1;
 fog+=lit*saturate((q.y-350)/520)*saturate((640-q.z)/600);}
 fog*=reach/72000;col=lerp(col,float3(1,.947,.80),saturate(fog));
 float grain=(hash21(floor(p.pos.xy))-.5)*.007;
 float vignette=1-.063*pow(saturate(length((uv-.5)*1.40)),2);
 return float4(stage.w>.5?filmGrade(col,uv,stage.z):saturate((col+grain)*vignette),1);
}
