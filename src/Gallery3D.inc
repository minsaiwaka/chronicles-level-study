#include <d3d11.h>
#include <d3dcompiler.h>
#include <DirectXMath.h>
#include <wrl/client.h>
#include <map>
#include <string>
#pragma comment(lib,"d3d11.lib")
#pragma comment(lib,"d3dcompiler.lib")
namespace gallery {
using Microsoft::WRL::ComPtr;using namespace DirectX;
struct GV{V p,n;P uv;};
struct Part {int slot,first,count;float l,r,y;};
struct CB{XMFLOAT4X4 vp,light,inv,reflection;XMFLOAT4 eye,sun,param,view,stage;};
struct Target {ComPtr<ID3D11Texture2D> tex;ComPtr<ID3D11ShaderResourceView> srv;ComPtr<ID3D11RenderTargetView> rtv;ComPtr<ID3D11DepthStencilView> dsv;};
static ComPtr<ID3D11Device> dev;static ComPtr<ID3D11DeviceContext> ctx;
static ComPtr<ID3D11VertexShader> vs,fullVS;static ComPtr<ID3D11PixelShader> ps,sky,post,title;
static ComPtr<ID3D11Buffer> buffer,dyn,constant;static ComPtr<ID3D11InputLayout> layout;
static ComPtr<ID3D11SamplerState> sampler;static ComPtr<ID3D11RasterizerState> raster;
static ComPtr<ID3D11BlendState> alpha,opaque;static ComPtr<ID3D11DepthStencilState> depthWrite,depthRead,noDepth;
static vector<ComPtr<ID3D11ShaderResourceView>> textures;
static Target sunDepth,mainColor,mainDepth,refColor,refDepth,finalColor;static ComPtr<ID3D11Texture2D> staging;
static vector<Part> staticParts,dynamicParts;static vector<GV> dynamicVerts;static int width=0,height=0;static bool ready=false;
static CB cb;static fs::path home;
void good(HRESULT h){if(FAILED(h))throw std::runtime_error("Direct3D "+std::to_string((unsigned long)h));}
void log(const std::string& s){std::ofstream(home/"render-check.log",std::ios::app)<<s<<"\n";}
ComPtr<ID3DBlob> shader(const std::string& code,const char* name,const char* platform){
    ComPtr<ID3DBlob> compiled,msg;auto h=D3DCompile(code.data(),code.size(),"Gallery.hlsl",nullptr,nullptr,name,platform,D3DCOMPILE_OPTIMIZATION_LEVEL3,0,&compiled,&msg);
    if(FAILED(h)&&msg)log((char*)msg->GetBufferPointer());good(h);return compiled;
}
Target target(int w,int h,bool depth){
    Target t;D3D11_TEXTURE2D_DESC d={};d.Width=w;d.Height=h;d.MipLevels=d.ArraySize=d.SampleDesc.Count=1;
    d.Format=depth?DXGI_FORMAT_R32_TYPELESS:DXGI_FORMAT_B8G8R8A8_UNORM;d.BindFlags=D3D11_BIND_SHADER_RESOURCE|(depth?D3D11_BIND_DEPTH_STENCIL:D3D11_BIND_RENDER_TARGET);
    good(dev->CreateTexture2D(&d,nullptr,&t.tex));D3D11_SHADER_RESOURCE_VIEW_DESC sv={};sv.Format=depth?DXGI_FORMAT_R32_FLOAT:d.Format;sv.ViewDimension=D3D11_SRV_DIMENSION_TEXTURE2D;sv.Texture2D.MipLevels=1;
    good(dev->CreateShaderResourceView(t.tex.Get(),&sv,&t.srv));
    if(depth){D3D11_DEPTH_STENCIL_VIEW_DESC dv={};dv.Format=DXGI_FORMAT_D32_FLOAT;dv.ViewDimension=D3D11_DSV_DIMENSION_TEXTURE2D;good(dev->CreateDepthStencilView(t.tex.Get(),&dv,&t.dsv));}
    else good(dev->CreateRenderTargetView(t.tex.Get(),nullptr,&t.rtv));return t;
}
void resize(int w,int h){
    if(w==width&&h==height)return;width=w;height=h;
    mainColor=target(w,h,false);mainDepth=target(w,h,true);refColor=target(w/2,h/2,false);refDepth=target(w/2,h/2,true);finalColor=target(w,h,false);
    D3D11_TEXTURE2D_DESC d;finalColor.tex->GetDesc(&d);d.Usage=D3D11_USAGE_STAGING;d.BindFlags=0;d.CPUAccessFlags=D3D11_CPU_ACCESS_READ;staging.Reset();good(dev->CreateTexture2D(&d,nullptr,&staging));
}
void configure(const fs::path& dir){
    home=dir;
    try{
        D3D_FEATURE_LEVEL level;auto h=D3D11CreateDevice(nullptr,D3D_DRIVER_TYPE_HARDWARE,nullptr,D3D11_CREATE_DEVICE_BGRA_SUPPORT,nullptr,0,D3D11_SDK_VERSION,&dev,&level,&ctx);
        if(FAILED(h))good(D3D11CreateDevice(nullptr,D3D_DRIVER_TYPE_WARP,nullptr,D3D11_CREATE_DEVICE_BGRA_SUPPORT,nullptr,0,D3D11_SDK_VERSION,&dev,&level,&ctx));
        std::ifstream f(dir/"Gallery.hlsl",std::ios::binary);std::string src((std::istreambuf_iterator<char>(f)),{});
        auto vertex=shader(src,"geom","vs_4_0");auto full=shader(src,"screenVS","vs_4_0");auto surface=shader(src,"surface","ps_4_0"),bg=shader(src,"skyPS","ps_4_0"),po=shader(src,"finish","ps_4_0");
        good(dev->CreateVertexShader(vertex->GetBufferPointer(),vertex->GetBufferSize(),nullptr,&vs));good(dev->CreateVertexShader(full->GetBufferPointer(),full->GetBufferSize(),nullptr,&fullVS));
        good(dev->CreatePixelShader(surface->GetBufferPointer(),surface->GetBufferSize(),nullptr,&ps));good(dev->CreatePixelShader(bg->GetBufferPointer(),bg->GetBufferSize(),nullptr,&sky));good(dev->CreatePixelShader(po->GetBufferPointer(),po->GetBufferSize(),nullptr,&post));
        auto ft=shader(src,"titlePS","ps_4_0");good(dev->CreatePixelShader(ft->GetBufferPointer(),ft->GetBufferSize(),nullptr,&title));
        D3D11_INPUT_ELEMENT_DESC elt[]={{"POSITION",0,DXGI_FORMAT_R32G32B32_FLOAT,0,0,D3D11_INPUT_PER_VERTEX_DATA,0},{"NORMAL",0,DXGI_FORMAT_R32G32B32_FLOAT,0,12,D3D11_INPUT_PER_VERTEX_DATA,0},{"TEXCOORD",0,DXGI_FORMAT_R32G32_FLOAT,0,24,D3D11_INPUT_PER_VERTEX_DATA,0}};
        good(dev->CreateInputLayout(elt,3,vertex->GetBufferPointer(),vertex->GetBufferSize(),&layout));
        for(auto& a:art){
            D3D11_TEXTURE2D_DESC td={};td.Width=a.w;td.Height=a.h;td.MipLevels=td.ArraySize=td.SampleDesc.Count=1;td.Format=DXGI_FORMAT_B8G8R8A8_UNORM;td.BindFlags=D3D11_BIND_SHADER_RESOURCE;
            D3D11_SUBRESOURCE_DATA sub={a.pixels.data(),(UINT)a.w*4,0};ComPtr<ID3D11Texture2D> t;good(dev->CreateTexture2D(&td,&sub,&t));ComPtr<ID3D11ShaderResourceView> view;good(dev->CreateShaderResourceView(t.Get(),nullptr,&view));textures.push_back(view);
        }
        std::ifstream asset(dir/"gallery.geometry",std::ios::binary);int n=integer(asset,100000);
        std::map<std::pair<int,int>,vector<GV>> chunks;
        for(int i=0;i<n;i++){int mat=integer(asset,40),nv=integer(asset,1000000);vector<GV> v(nv);read(asset,v.data(),v.size());if(!nv)continue;
            auto& out=chunks[{mat,int(floor(v.front().p.x/480))}];out.insert(out.end(),v.begin(),v.end());}
        vector<GV> all;
        for(auto &kv:chunks){auto& a=kv.second;float l=a[0].p.x,r=l,y=0;for(auto& v:a){l=std::min(l,v.p.x);r=std::max(r,v.p.x);y+=v.p.y;}
            staticParts.push_back({kv.first.first,(int)all.size(),(int)a.size(),l,r,y/a.size()});all.insert(all.end(),a.begin(),a.end());}
        D3D11_BUFFER_DESC bd={};bd.ByteWidth=(UINT)(all.size()*sizeof(GV));bd.BindFlags=D3D11_BIND_VERTEX_BUFFER;bd.Usage=D3D11_USAGE_IMMUTABLE;D3D11_SUBRESOURCE_DATA sd={all.data(),0,0};good(dev->CreateBuffer(&bd,&sd,&buffer));
        bd.Usage=D3D11_USAGE_DYNAMIC;bd.CPUAccessFlags=D3D11_CPU_ACCESS_WRITE;bd.ByteWidth=240000*sizeof(GV);good(dev->CreateBuffer(&bd,nullptr,&dyn));
        bd.Usage=D3D11_USAGE_DEFAULT;bd.CPUAccessFlags=0;bd.BindFlags=D3D11_BIND_CONSTANT_BUFFER;bd.ByteWidth=sizeof(CB);good(dev->CreateBuffer(&bd,nullptr,&constant));
        D3D11_SAMPLER_DESC sp={};sp.Filter=D3D11_FILTER_MIN_MAG_MIP_LINEAR;sp.AddressU=sp.AddressV=sp.AddressW=D3D11_TEXTURE_ADDRESS_CLAMP;sp.MaxLOD=D3D11_FLOAT32_MAX;good(dev->CreateSamplerState(&sp,&sampler));
        D3D11_RASTERIZER_DESC rs={};rs.CullMode=D3D11_CULL_NONE;rs.FillMode=D3D11_FILL_SOLID;rs.DepthClipEnable=TRUE;good(dev->CreateRasterizerState(&rs,&raster));
        D3D11_BLEND_DESC blend={};auto& b=blend.RenderTarget[0];b.RenderTargetWriteMask=D3D11_COLOR_WRITE_ENABLE_ALL;good(dev->CreateBlendState(&blend,&opaque));b.BlendEnable=TRUE;b.SrcBlend=D3D11_BLEND_SRC_ALPHA;b.DestBlend=D3D11_BLEND_INV_SRC_ALPHA;b.BlendOp=b.BlendOpAlpha=D3D11_BLEND_OP_ADD;b.SrcBlendAlpha=D3D11_BLEND_ONE;b.DestBlendAlpha=D3D11_BLEND_INV_SRC_ALPHA;good(dev->CreateBlendState(&blend,&alpha));
        D3D11_DEPTH_STENCIL_DESC ds={};ds.DepthEnable=TRUE;ds.DepthFunc=D3D11_COMPARISON_LESS_EQUAL;ds.DepthWriteMask=D3D11_DEPTH_WRITE_MASK_ALL;good(dev->CreateDepthStencilState(&ds,&depthWrite));ds.DepthWriteMask=D3D11_DEPTH_WRITE_MASK_ZERO;good(dev->CreateDepthStencilState(&ds,&depthRead));ds.DepthEnable=FALSE;good(dev->CreateDepthStencilState(&ds,&noDepth));
        sunDepth=target(1536,1536,true);ready=true;log("3D scene ready: "+std::to_string(all.size()/3)+" triangles.");
    }catch(const std::exception& ex){log(ex.what());ready=false;}
}
V sub(V a,V b){return {a.x-b.x,a.y-b.y,a.z-b.z};}V cross(V a,V b){return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
V norm(V a){float s=1/std::max(.00001f,sqrtf(a.x*a.x+a.y*a.y+a.z*a.z));return {a.x*s,a.y*s,a.z*s};}
struct RestVertex{float x,y,z,side;};
static vector<RestVertex> stairSkins[2];
void loadStairSkins(const fs::path& dir){
    std::ifstream f(dir/"stair.skin",std::ios::binary);
    for(auto& skin:stairSkins){skin.resize(integer(f,65000));read(f,skin.data(),skin.size());}
}
void plantShoes(vector<V>& posed,int model,float co){
    const auto& rest=stairSkins[model];if(rest.size()!=posed.size())throw std::runtime_error("stair rig mismatch");
    const auto& s=stairs[g.flight];ShoeTarget feet[2]={stairFoot(s,0),stairFoot(s,1)};
    for(size_t i=0;i<rest.size();i++){
        const auto& r=rest[i];if(r.z>=69)continue;
        auto f=feet[int(r.side)];float blend=1-eased(clamp((r.z-12)/57.f,0.f,1.f));
        float knee=sinf(3.14159265f*clamp((r.z-10)/58.f,0.f,1.f))*f.lift*.62f;
        auto& p=posed[i];float x=f.x+co*(r.x+knee),y=g.y+co*r.y,z=f.z+r.z+.12f;
        p.x+=(x-p.x)*blend;p.y+=(y-p.y)*blend;p.z+=(z-p.z)*blend;
        if(r.z<12)p.z=std::max(p.z,treadZ(s,p.x)+.12f);
    }
}
void character(Model& m,int slot,int id,float time,float x,float y,float z,float yaw,float size=1,int stairModel=-1){
    auto& c=m.clips[id];if(!c.count)return;float frames=std::max(0.f,time*30);
    bool once=id==Launch||id==StillJump||id==Land||id==RestLand||id==Vault||id==PullUp;
    float f=once?std::min(frames,float(c.count-1)):fmodf(frames,float(std::max(1,c.count-1)));
    int a=int(f),b=std::min(a+1,c.count-1);float t=f-a;
    vector<V> vs0(m.nv),ns(m.nv);float co=cosf(yaw),si=sinf(yaw);
    for(int i=0;i<m.nv;i++){auto q=[&](int j){return (c.xyz[(a*m.nv+i)*3+j]*(1-t)+c.xyz[(b*m.nv+i)*3+j]*t)*size/64.f;};float X=q(0),Y=q(1);vs0[i]={x+co*X-si*Y,y+si*X+co*Y,z+q(2)};}
    if(stairModel>=0)plantShoes(vs0,stairModel,co);
    for(int i=0;i<(int)m.idx.size();i+=3){int u=m.idx[i],v=m.idx[i+1],w=m.idx[i+2];V n=cross(sub(vs0[v],vs0[u]),sub(vs0[w],vs0[u]));for(int k:{u,v,w}){ns[k].x+=n.x;ns[k].y+=n.y;ns[k].z+=n.z;}}
    for(auto& n:ns)n=norm(n);dynamicParts.push_back({slot,(int)dynamicVerts.size(),(int)m.idx.size(),x-100,x+100,y});
    for(size_t j=0;j<m.idx.size();j++)dynamicVerts.push_back({vs0[m.idx[j]],ns[m.idx[j]],m.uv[j]});
}
struct Drop{V p,v;float age,life,r,spin;};static vector<Drop> ink;static float emit=0;static unsigned rng=188;
float random01(){rng=1664525*rng+1013904223;return float(rng>>8)/16777216;}
void particles(float dt,const Game& before){
    if(g.state!=Playing||fabsf(before.x-g.x)>100||before.level!=g.level){ink.clear();emit=0;return;}
    float dist=fabsf(g.x-before.x);emit+=dist*(g.grounded?.16f:.10f);
    while(emit>=1&&ink.size()<100){emit--;bool hem=random01()>.42f;float r=random01();ink.push_back({{g.x-g.dir*(hem?13:6),g.y-7+random01()*8,g.z+(hem?20+19*r:3)},{-g.dir*(12+25*r),-2+4*r,hem?7+7*r:9+17*r},0,.36f+.26f*r,hem?3+4*r:2+2*r,random01()*6.28f});}
    for(auto& a:ink){a.age+=dt;a.p.x+=a.v.x*dt;a.p.y+=a.v.y*dt;a.p.z+=a.v.z*dt;a.v.z-=13*dt;}
    ink.erase(std::remove_if(ink.begin(),ink.end(),[](auto p){return p.age>=p.life;}),ink.end());
}
void dynQuad(int slot,GV a,GV b,GV c,GV d){int z=(int)dynamicVerts.size();dynamicVerts.insert(dynamicVerts.end(),{a,b,c,a,c,d});if(!dynamicParts.empty()&&dynamicParts.back().slot==slot&&dynamicParts.back().first+dynamicParts.back().count==z)dynamicParts.back().count+=6;else dynamicParts.push_back({slot,z,6,g.x-700,g.x+700,635});}
static Model visitor,prologue;static std::array<Model,7> people;
#include "NpcTextures.inc"
void loadPeople(const fs::path& dir){
    prologue=readModel(dir/"prologue.mesh");
    const char* names[]={"student","reader","docent","photographer","conservator","supervisor","technician"};
    for(size_t i=0;i<people.size();i++)people[i]=readModel(dir/(std::string(names[i])+".mesh"));
}
void gateBox(float x,float y,float z,float sx,float sy,float sz){
    V v[]={{x,y,z},{x+sx,y,z},{x+sx,y+sy,z},{x,y+sy,z},{x,y,z+sz},{x+sx,y,z+sz},{x+sx,y+sy,z+sz},{x,y+sy,z+sz}};
    int faces[][4]={{0,3,2,1},{0,1,5,4},{1,2,6,5},{2,3,7,6},{3,0,4,7},{4,5,6,7}};
    for(auto& f:faces){V n=norm(cross(sub(v[f[1]],v[f[0]]),sub(v[f[2]],v[f[0]])));
        dynQuad(3,{v[f[0]],n,{0,0}},{v[f[1]],n,{1,0}},{v[f[2]],n,{1,1}},{v[f[3]],n,{0,1}});
    }
}
struct SceneCamera {XMVECTOR eye,target,up;XMMATRIX projection,vp;};
#include "OpeningGallery.inc"
void dynamic(){
    dynamicVerts.clear();dynamicParts.clear();
    if(g.state==Opening)openingActor();else{
    float yaw=g.route==Crossing?atan2f(g.dockY-g.crossY,g.dockX-g.crossX):g.travel>0?(g.toY>g.fromY?1.5708f:-1.5708f):(g.dir==1?0:3.14159f)-(g.route==OnFlight?0.f:.10f);
    character(g.disguised?visitor:hero,g.disguised?33:30,g.motion,stride(g.motion).intervals?strideTime(g.motion,g.gaitCycle):g.phase,g.x,g.y,g.z,yaw,1,g.route==OnFlight?int(g.disguised):-1);
    if(g.level==2){for(int j=0;j<10;j++){float z=g.gateLift+j*16; if(z<164)gateBox(4335,882,z,13,116,std::min(14.f,164-z));}}
    float gx=npcPos();if(fabsf(gx-g.camX)<850){
        Model& patrol=g.level?people[g.level+4]:guide;
        character(patrol,g.level?44+g.level:29,g.guardMotion,g.guardMoving?strideTime(g.guardMotion,g.guardCycle):g.t,gx,664,g.level?0:-384,npcDir()==1?-.1f:3.2f,g.level==1?1.045f:g.level==2?1.025f:1.f);
    }
    struct VisitorPath {int model;V p;float length,travel,stop,scale;};
    constexpr VisitorPath paths[]={{0,{-460,816,-385},136,2.5f,4.1f,.955f},{1,{-385,698,-548},86,3.6f,6.5f,.93f},
        {2,{5030,697,0},95,2.5f,6.2f,1.02f},{3,{1880,890,0},158,3.2f,3.8f,1.06f},{4,{1467,697,-548},92,3.f,5.4f,.97f}};
    for(auto v:paths){
        auto p=v.p;if(fabsf(p.x-g.camX)>745||fabsf(g.camZ-70-p.z)>334)continue;
        float travel=v.travel,stop=v.stop,clock=fmodf(g.t+fabsf(p.x)*.019f,2*(travel+stop));bool reverse=clock>=travel+stop;
        float leg=reverse?clock-travel-stop:clock,u=clamp(leg/travel,0.f,1.f);
        float dist=v.length*eased(u),x=p.x+(reverse?v.length*.5f-dist:dist-v.length*.5f);
        float yaw=reverse?3.14159f:0;bool moving=leg<travel;
        if(!moving){float gaze=std::min(clamp((leg-travel)/.65f,0.f,1.f),clamp((travel+stop-leg)/.65f,0.f,1.f));yaw+=(reverse?1:-1)*1.25f*gaze;}
        float time=moving?strideTime(Walk,dist/(v.scale*strideLength(Walk))):leg-travel;
        character(people[v.model],40+v.model,moving?Walk:Idle,time,x,p.y,p.z,yaw,v.scale);
    }
    if(g.state==Playing&&g.interference<=0&&fabsf(gx-g.x)<640){
        float z=g.level?0:-384;float x=gx+npcDir()*260;V tint={float(g.guardAI),0,1};
        dynQuad(32,{{gx,654,z+100},tint,{0,1}},{{x,654,z+113},tint,{1,1}},{{x,654,z+5},tint,{1,0}},{{gx,654,z+100},tint,{0,1}});
    }
    for(auto p:ink){float a=1-p.age/p.life;float r=p.r*(1+p.age*.42f);float sl=sinf(p.spin)*r*.35f;V n={0,0,a*.64f};
        dynQuad(31,{{p.p.x-r,p.p.y,p.p.z+r*.55f+sl},n,{0,0}},{{p.p.x+r,p.p.y,p.p.z+r*.55f-sl},n,{1,0}},{{p.p.x+r,p.p.y,p.p.z-r*.55f-sl},n,{1,1}},{{p.p.x-r,p.p.y,p.p.z-r*.55f+sl},n,{0,1}});}
    }
    if(dynamicVerts.size()>240000)throw std::runtime_error("dynamic vertex budget");D3D11_MAPPED_SUBRESOURCE map;good(ctx->Map(dyn.Get(),0,D3D11_MAP_WRITE_DISCARD,0,&map));memcpy(map.pData,dynamicVerts.data(),dynamicVerts.size()*sizeof(GV));ctx->Unmap(dyn.Get(),0);
}
int texFor(int s){if(s==48)return castTextureBase+14;if(s==49)return 1;if(s>=40&&s<=46)return castTextureBase+2*(s-40);if(s<16)return 3;switch(s){case 18:return 8;case 19:return 17;case 20:return 20;case 21:return 4;case 22:return 5;case 23:return 6;case 24:return 7;case 25:return 18;case 28:return 21;case 29:return 2;case 30:return 1;case 33:return 19;case 34:return 33;case 35:return 36;default:return 0;}}
bool transparent(int s){return s==16||s==26||s==31||s==32||(s>=21&&s<=24);}
void sizeVP(int w,int h){D3D11_VIEWPORT vp={0,0,(float)w,(float)h,0,1};ctx->RSSetViewports(1,&vp);}
void clearSlots(){ID3D11ShaderResourceView* nil[6]={};ctx->PSSetShaderResources(0,6,nil);}
void constants(){ctx->UpdateSubresource(constant.Get(),0,nullptr,&cb,0,0);ID3D11Buffer* c=constant.Get();ctx->VSSetConstantBuffers(0,1,&c);ctx->PSSetConstantBuffers(0,1,&c);}
void drawParts(bool shadowOnly,int pass){
    struct Call{const Part* p;bool dyn;};vector<Call> forward;
    int detailTexture=-1;
    ctx->IASetInputLayout(layout.Get());ctx->VSSetShader(vs.Get(),nullptr,0);ctx->PSSetShader(shadowOnly?nullptr:ps.Get(),nullptr,0);
    auto draw=[&](const Part& p,bool dynamic){
        UINT stride=sizeof(GV),offset=0;ID3D11Buffer* vb=dynamic?dyn.Get():buffer.Get();ctx->IASetVertexBuffers(0,1,&vb,&stride,&offset);
        if(!shadowOnly){
            cb.param.x=(float)p.slot;constants();
            ID3D11ShaderResourceView* s=textures[texFor(p.slot)].Get();ctx->PSSetShaderResources(0,1,&s);
            int detail=p.slot==48?castTextureBase+15:p.slot==49?16:p.slot>=40?castTextureBase+2*(p.slot-40)+1:p.slot==29?34:p.slot==33?35:16;
            if(detail!=detailTexture){s=textures[detail].Get();ctx->PSSetShaderResources(1,1,&s);detailTexture=detail;}
        }
        ctx->Draw(p.count,p.first);
    };
    ctx->OMSetBlendState(opaque.Get(),nullptr,~0u);ctx->OMSetDepthStencilState(depthWrite.Get(),0);
    for(int which=0;which<2;which++)for(auto& p:(which?dynamicParts:staticParts)){
        float w=p.slot>=21&&p.slot<=24?3800:1460;
        if(p.r<g.camX-w||p.l>g.camX+w)continue;
        if(transparent(p.slot)){if(!shadowOnly && !(pass==1&&(p.slot==16||p.slot==26||p.slot==31)))forward.push_back({&p,which!=0});continue;}
        draw(p,which!=0);
    }
    std::stable_sort(forward.begin(),forward.end(),[](auto a,auto b){return a.p->y>b.p->y;});
    ctx->OMSetDepthStencilState(depthRead.Get(),0);ctx->OMSetBlendState(alpha.Get(),nullptr,~0u);for(auto x:forward)draw(*x.p,x.dyn);
}
void screenPass(ID3D11PixelShader* pixel){
    ctx->IASetInputLayout(nullptr);ctx->VSSetShader(fullVS.Get(),nullptr,0);ctx->PSSetShader(pixel,nullptr,0);ctx->OMSetBlendState(opaque.Get(),nullptr,~0u);ctx->OMSetDepthStencilState(noDepth.Get(),0);ctx->Draw(3,0);
}

SceneCamera sceneCamera(int w,int h){
    float depth=g.camY-640,cz=g.camZ+24;
    SceneCamera c;if(g.state==Opening){cinematicCamera(c,w,h);return c;}
    c.eye=XMVectorSet(g.camX-98-depth*.28f,-246+depth*.65f+260*g.lowerView,cz+164+depth*.12f-163*g.lowerView,1);
    c.target=XMVectorSet(g.camX,g.camY,cz-31*g.lowerView,1);c.up=XMVectorSet(0,0,1,0);
    c.projection=XMMatrixPerspectiveFovRH(.59f,float(w)/h,10,8000);
    c.vp=XMMatrixLookAtRH(c.eye,c.target,c.up)*c.projection;
    return c;
}
P overlay(V p){
    using namespace DirectX;
    auto cam=sceneCamera(width?width:1920,height?height:1080);
    auto q=XMVector3TransformCoord(XMVectorSet(p.x,p.y,p.z,1),cam.vp);
    return {(1+XMVectorGetX(q))*640,(1-XMVectorGetY(q))*360};
}
bool frame(int w,int h,unsigned char* output,int count){
    if(!ready||(output && count!=w*h*4))return false;
    try{
        resize(w,h);ctx->RSSetState(raster.Get());ctx->IASetPrimitiveTopology(D3D11_PRIMITIVE_TOPOLOGY_TRIANGLELIST);
        ID3D11SamplerState* sm=sampler.Get();ctx->PSSetSamplers(0,1,&sm);
        if(g.state==Title){
            clearSlots();sizeVP(w,h);cb.view={(float)w,(float)h,1.f/w,1.f/h};cb.stage.z=g.t;constants();
            ID3D11RenderTargetView* r=finalColor.rtv.Get();ctx->OMSetRenderTargets(1,&r,nullptr);
            ID3D11ShaderResourceView* apps[]={textures[7].Get(),textures[9].Get(),textures[4].Get(),textures[6].Get(),textures[5].Get(),textures[22].Get()};ctx->PSSetShaderResources(0,6,apps);
            screenPass(title.Get());clearSlots();ctx->OMSetRenderTargets(0,nullptr,nullptr);
        }else{
        dynamic();
        float floorZ=g.route==LowerHall||g.route==OnFlight||g.route==Crossing?hallZ:g.z<-120?-384.f:0.f,cz=g.camZ+24;
        auto camera=sceneCamera(w,h);auto e=camera.eye,t=camera.target,up=camera.up;
        auto projection=camera.projection,real=camera.vp;
        XMVECTOR refl=XMVectorSet(1,1,-1,1),offset=XMVectorSet(0,0,2*floorZ,0);
        XMVECTOR re=e*refl+offset,rt=t*refl+offset;auto mirror=XMMatrixLookAtRH(re,rt,-up)*projection;
        XMVECTOR from=XMVector3Normalize(XMVectorSet(-.52,.76,1.22,0)),center=XMVectorSet(g.camX,760,cz-40,1);
        auto light=XMMatrixLookAtRH(center+from*2100,center,up)*XMMatrixOrthographicRH(1970,1760,100,5200);
        XMStoreFloat4x4(&cb.light,light);XMStoreFloat4x4(&cb.reflection,mirror);XMStoreFloat4x4(&cb.inv,XMMatrixInverse(nullptr,real));XMStoreFloat4(&cb.sun,from);
        cb.view={(float)w,(float)h,1.f/w,1.f/h};cb.stage={XMVectorGetX(XMVector3Length(e-t)),floorZ,g.t,g.state==Opening?1.f:0.f};
        clearSlots();ctx->OMSetRenderTargets(0,nullptr,sunDepth.dsv.Get());ctx->ClearDepthStencilView(sunDepth.dsv.Get(),D3D11_CLEAR_DEPTH,1,0);sizeVP(1536,1536);
        XMStoreFloat4x4(&cb.vp,light);constants();drawParts(true,0);
        for(int pass=1;pass>=0;pass--){
            auto &target=pass?refColor:mainColor;auto &depth=pass?refDepth:mainDepth;clearSlots();
            ID3D11RenderTargetView* r=target.rtv.Get();ctx->OMSetRenderTargets(1,&r,depth.dsv.Get());ctx->ClearDepthStencilView(depth.dsv.Get(),D3D11_CLEAR_DEPTH,1,0);sizeVP(pass?w/2:w,pass?h/2:h);
            XMStoreFloat4x4(&cb.vp,pass?mirror:real);XMStoreFloat4(&cb.eye,pass?re:e);cb.param.y=(float)pass;constants();
            screenPass(sky.Get());ID3D11ShaderResourceView* maps[]={textures[16].Get(),sunDepth.srv.Get(),pass?nullptr:refColor.srv.Get()};ctx->PSSetShaderResources(1,3,maps);drawParts(false,pass);
        }
        clearSlots();ID3D11RenderTargetView* r=finalColor.rtv.Get();ctx->OMSetRenderTargets(1,&r,nullptr);ID3D11ShaderResourceView* views[]={mainColor.srv.Get(),nullptr,sunDepth.srv.Get(),nullptr,mainDepth.srv.Get()};ctx->PSSetShaderResources(0,5,views);screenPass(post.Get());clearSlots();ctx->OMSetRenderTargets(0,nullptr,nullptr);
        }
        if(output){ctx->CopyResource(staging.Get(),finalColor.tex.Get());D3D11_MAPPED_SUBRESOURCE m;good(ctx->Map(staging.Get(),0,D3D11_MAP_READ,0,&m));for(int y=0;y<h;y++)memcpy(output+w*y*4,(char*)m.pData+y*m.RowPitch,w*4);ctx->Unmap(staging.Get(),0);}
        return true;
    }catch(const std::exception& ex){log(ex.what());ready=false;return false;}
}
void shutdown(){
    ready=false;
    if(ctx){ctx->ClearState();ctx->Flush();}
    mainColor={};mainDepth={};refColor={};refDepth={};finalColor={};sunDepth={};
    textures.clear();staging.Reset();buffer.Reset();dyn.Reset();constant.Reset();layout.Reset();
    sampler.Reset();raster.Reset();alpha.Reset();opaque.Reset();depthWrite.Reset();depthRead.Reset();noDepth.Reset();
    vs.Reset();fullVS.Reset();sky.Reset();ps.Reset();post.Reset();title.Reset();ctx.Reset();dev.Reset();
}
}
