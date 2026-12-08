cbuffer Object:register(b0){row_major float4x4 VP,Model;};
Texture2D atlas:register(t0);SamplerState linearClamp:register(s0);
struct Vertex{float3 p:POSITION;float3 n:NORMAL;float2 uv:TEXCOORD;};
struct ToPixel{float4 p:SV_POSITION;float3 n:NORMAL;float3 wp:TEXCOORD0;float2 uv:TEXCOORD1;};
ToPixel itemVS(Vertex v){ToPixel o;o.p=mul(float4(v.p,1),VP);o.n=mul(float4(v.n,0),Model).xyz;o.wp=mul(float4(v.p,1),Model).xyz;o.uv=v.uv;return o;}
float4 itemPS(ToPixel p,bool front:SV_IsFrontFace):SV_TARGET{
 float3 n=normalize(p.n),v=normalize(float3(0,-4.5,.85)-p.wp);if(dot(n,v)<0)n=-n;
 int tile=int(p.uv.x*4)+4*int(p.uv.y*4);
 float3 base=atlas.Sample(linearClamp,p.uv).rgb;float metal=tile==0||tile==1||tile==6||tile==12?.64:tile==3?.38:.04;
 float gloss=tile==0||tile==6?28:tile==3?52:104;
 float3 l=normalize(float3(-.54,-.70,.85)),rim=normalize(float3(.62,.21,.63));
 float3 refl=reflect(-v,n);
 float strip=pow(saturate(dot(refl,normalize(float3(-.7,-.36,.46)))),18)+.66*pow(saturate(dot(refl,normalize(float3(.68,-.28,.51)))),28);
 float3 H=normalize(l+v);float spec=pow(saturate(dot(n,H)),gloss);
 float finish=tile==13?.24:tile==10||tile==11?.4:1;
 float3 color=base*(.46+.61*saturate(dot(n,l))+.21*saturate(dot(n,rim)))+lerp(float3(.73,.78,.74),base,metal)*finish*(.53*spec+strip*(.14+.48*metal));
 return float4(saturate(color),1);
}
