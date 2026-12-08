#include <dcomp.h>
#include <commctrl.h>
#pragma comment(lib,"user32.lib")
#pragma comment(lib,"comctl32.lib")
#include <dxgi1_2.h>
#pragma comment(lib,"dcomp.lib")
// The compositor holds the last complete frame above the host's normal back buffer.
namespace presentation {
using namespace gallery;
constexpr int worldWidth=1920,worldHeight=1080;
static HWND parent=nullptr;
static ComPtr<IDXGISwapChain1> swap;
static ComPtr<IDCompositionDevice> compositor;
static ComPtr<IDCompositionTarget> target;
static ComPtr<IDCompositionVisual> visual;
static ComPtr<ID3D11Texture2D> back;
static ComPtr<ID3D11VertexShader> uiVS;
static ComPtr<ID3D11PixelShader> uiPS;
static ComPtr<ID3D11InputLayout> uiLayout;
static ComPtr<ID3D11Buffer> uiVerts;
static bool failed=false;
static int clientWidth=0,clientHeight=0;
#include "WindowInput.inc"
struct HostQuery {int w,h;HWND found;};
BOOL CALLBACK findHost(HWND h,LPARAM data){
    DWORD pid=0;GetWindowThreadProcessId(h,&pid);
    if(pid!=GetCurrentProcessId() || !IsWindowVisible(h) || GetWindow(h,GW_OWNER))return TRUE;
    RECT r={};GetClientRect(h,&r);auto& q=*reinterpret_cast<HostQuery*>(data);
    if(abs(r.right-q.w)>3||abs(r.bottom-q.h)>3)return TRUE;
    q.found=h;return FALSE;
}
void createHud(){
    const std::string source=
        "struct V{float4 p:SV_POSITION;float2 uv:TEXCOORD;float4 c:COLOR;};"
        "V vert(float2 p:POSITION,float2 uv:TEXCOORD,float4 c:COLOR){V v;"
        "v.p=float4(p*float2(2.0/1920,-2.0/1080)+float2(-1,1),0,1);v.uv=uv;v.c=c;return v;}"
        "Texture2D tex:register(t0);SamplerState samp:register(s0);"
        "float4 pixel(V v):SV_TARGET{return tex.Sample(samp,v.uv)*v.c;}";
    auto vert=shader(source,"vert","vs_4_0"),pixel=shader(source,"pixel","ps_4_0");
    good(dev->CreateVertexShader(vert->GetBufferPointer(),vert->GetBufferSize(),nullptr,&uiVS));
    good(dev->CreatePixelShader(pixel->GetBufferPointer(),pixel->GetBufferSize(),nullptr,&uiPS));
    D3D11_INPUT_ELEMENT_DESC el[]={{"POSITION",0,DXGI_FORMAT_R32G32_FLOAT,0,0,D3D11_INPUT_PER_VERTEX_DATA,0},
        {"TEXCOORD",0,DXGI_FORMAT_R32G32_FLOAT,0,8,D3D11_INPUT_PER_VERTEX_DATA,0},
        {"COLOR",0,DXGI_FORMAT_R8G8B8A8_UNORM,0,16,D3D11_INPUT_PER_VERTEX_DATA,0}};
    good(dev->CreateInputLayout(el,3,vert->GetBufferPointer(),vert->GetBufferSize(),&uiLayout));
    D3D11_BUFFER_DESC buf={};buf.ByteWidth=4096*20;buf.Usage=D3D11_USAGE_DYNAMIC;buf.CPUAccessFlags=D3D11_CPU_ACCESS_WRITE;buf.BindFlags=D3D11_BIND_VERTEX_BUFFER;
    good(dev->CreateBuffer(&buf,nullptr,&uiVerts));
}
bool attach(int w,int h){
    HostQuery q{w,h,nullptr};EnumWindows(findHost,reinterpret_cast<LPARAM>(&q));if(!q.found)return false;
    parent=q.found;windowInputReady=SetWindowSubclass(parent,inputProc,1,0)!=FALSE;
    ComPtr<IDXGIDevice> dx;good(dev.As(&dx));ComPtr<IDXGIAdapter> adapter;good(dx->GetAdapter(&adapter));
    ComPtr<IDXGIFactory2> factory;good(adapter->GetParent(IID_PPV_ARGS(&factory)));
    DXGI_SWAP_CHAIN_DESC1 desc={};desc.Width=worldWidth;desc.Height=worldHeight;
    desc.Format=DXGI_FORMAT_B8G8R8A8_UNORM;desc.SampleDesc.Count=1;desc.BufferCount=2;
    desc.BufferUsage=DXGI_USAGE_RENDER_TARGET_OUTPUT;desc.SwapEffect=DXGI_SWAP_EFFECT_FLIP_SEQUENTIAL;desc.AlphaMode=DXGI_ALPHA_MODE_IGNORE;
    good(factory->CreateSwapChainForComposition(dev.Get(),&desc,nullptr,&swap));good(swap->GetBuffer(0,IID_PPV_ARGS(&back)));
    good(DCompositionCreateDevice(dx.Get(),IID_PPV_ARGS(&compositor)));
    good(compositor->CreateTargetForHwnd(parent,TRUE,&target));good(compositor->CreateVisual(&visual));
    good(visual->SetContent(swap.Get()));good(target->SetRoot(visual.Get()));
    createHud();SetWindowTextW(parent,L"Chronicles Level Design Study");log("Composited game display ready");return true;
}
void hud(){
    if(batches.empty())return;
    struct UI {Vertex v;unsigned rgba;};static_assert(sizeof(UI)==20);
    unsigned count=0;for(const auto& b:batches)count+=unsigned(b.tris.size())*3;
    if(!count)return;if(count>4096)throw std::runtime_error("HUD vertex count exceeds buffer");
    D3D11_MAPPED_SUBRESOURCE m;good(ctx->Map(uiVerts.Get(),0,D3D11_MAP_WRITE_DISCARD,0,&m));
    auto p=static_cast<UI*>(m.pData);
    for(const auto& b:batches){unsigned c=unsigned(b.alpha)<<24|(b.rgb&255)<<16|(b.rgb&0xff00)|((b.rgb>>16)&255);
        for(const auto& tri:b.tris)for(const auto& v:tri.v)*p++={v,c};}
    ctx->Unmap(uiVerts.Get(),0);
    ID3D11RenderTargetView* rt=finalColor.rtv.Get();ctx->OMSetRenderTargets(1,&rt,nullptr);sizeVP(worldWidth,worldHeight);
    UINT stride=sizeof(UI),offset=0;ID3D11Buffer* vb=uiVerts.Get();ctx->IASetVertexBuffers(0,1,&vb,&stride,&offset);
    ctx->IASetInputLayout(uiLayout.Get());ctx->VSSetShader(uiVS.Get(),nullptr,0);ctx->PSSetShader(uiPS.Get(),nullptr,0);
    ctx->OMSetBlendState(alpha.Get(),nullptr,~0u);ctx->OMSetDepthStencilState(noDepth.Get(),0);
    unsigned start=0;for(const auto& b:batches){ID3D11ShaderResourceView* tex=textures[b.tex].Get();
        ctx->PSSetShaderResources(0,1,&tex);unsigned n=unsigned(b.tris.size())*3;ctx->Draw(n,start);start+=n;}
    clearSlots();ctx->OMSetRenderTargets(0,nullptr,nullptr);
}
bool show(int w,int h){
    if(failed||!ready||w<=0||h<=0)return false;
    try{
        if(!swap&&!attach(w,h))return false;
        bool resized=w!=clientWidth||h!=clientHeight;
        if(resized){float s=std::min(w/1920.f,h/1080.f);D2D_MATRIX_3X2_F matrix={s,0,0,s,(w-1920*s)*.5f,(h-1080*s)*.5f};good(visual->SetTransform(matrix));}
        if(!frame(worldWidth,worldHeight,nullptr,0))return false;
        hud();exhibit::draw();
        if(!ownsFocus()){
            vector<Batch> saved;saved.swap(batches);interfaceUI::draw(uiart::s_focusHint,525,662);hud();saved.swap(batches);
        }
        if(!windowInputReady && interfaceUI::showingCursor && !interfaceUI::rotating && g.state!=Playing){
            vector<Batch> previous;previous.swap(batches);interfaceUI::draw(uiart::s_cursor,interfaceUI::cursor.x,interfaceUI::cursor.y);
            hud();previous.swap(batches);
        }
        ctx->CopyResource(back.Get(),finalColor.tex.Get());good(swap->Present(1,0));
        if(resized){good(compositor->Commit());clientWidth=w;clientHeight=h;}return true;
    }catch(const std::exception& ex){log(ex.what());failed=true;return false;}
}
bool snapshot(){
    if(!back||failed)return false;
    auto out=home.parent_path()/"Screenshots";
    try{
        fs::create_directories(out);wchar_t name[50];fs::path dest;
        for(unsigned i=0;i<100000;i++){swprintf_s(name,L"ScreenShot%05u.bmp",i);dest=out/name;if(!fs::exists(dest))break;}
        std::ofstream f(dest,std::ios::binary);if(!f)return false;
        BITMAPINFOHEADER hdr={};hdr.biSize=sizeof(hdr);hdr.biWidth=worldWidth;hdr.biHeight=-worldHeight;hdr.biPlanes=1;hdr.biBitCount=32;
        BITMAPFILEHEADER fh={};fh.bfType=0x4d42;fh.bfOffBits=sizeof(fh)+sizeof(hdr);fh.bfSize=fh.bfOffBits+worldWidth*worldHeight*4;
        f.write((char*)&fh,sizeof(fh));f.write((char*)&hdr,sizeof(hdr));
        ctx->CopyResource(staging.Get(),finalColor.tex.Get());D3D11_MAPPED_SUBRESOURCE pix;
        good(ctx->Map(staging.Get(),0,D3D11_MAP_READ,0,&pix));
        for(int y=0;y<worldHeight;y++)f.write((char*)pix.pData+size_t(y)*pix.RowPitch,worldWidth*4);
        ctx->Unmap(staging.Get(),0);return bool(f);
    }catch(const std::exception& ex){log(ex.what());return false;}
}
void shutdown(){
    if(target){target->SetRoot(nullptr);compositor->Commit();}
    visual.Reset();target.Reset();compositor.Reset();uiVerts.Reset();uiLayout.Reset();uiVS.Reset();uiPS.Reset();back.Reset();swap.Reset();
    if(inputChild)RemoveWindowSubclass(inputChild,inputProc,1);
    if(parent)RemoveWindowSubclass(parent,inputProc,1);
    inputChild=nullptr;windowInputReady=false;resetInput();
    parent=nullptr;clientWidth=clientHeight=0;failed=false;
}
}
