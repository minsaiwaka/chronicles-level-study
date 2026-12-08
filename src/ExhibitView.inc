namespace exhibit {
using namespace gallery;
using namespace DirectX;
struct Parameters{XMFLOAT4X4 vp,model;};
static ComPtr<ID3D11VertexShader> vsItem;
static ComPtr<ID3D11PixelShader> psItem;
static ComPtr<ID3D11Buffer> buf,cbItem;
static std::array<Part,14> objects{};
int item(){
    if(g.state==Inventory)return g.entry<2&&g.entry>=g.artifacts?4:g.entry;
    if(g.state==Found)return g.level;
    return g.state==Exhibit?g.exhibitId:-1;
}
void init(){
    std::ifstream f(home/"collection.mesh",std::ios::binary);
    int count=integer(f,14);vector<GV> data;
    for(int j=0;j<count;j++){int id=integer(f,13),n=integer(f,200000);size_t base=data.size();
        objects[id]={0,int(base),n,0,0,0};data.resize(base+n);read(f,data.data()+base,n);}
    D3D11_BUFFER_DESC bd={};bd.ByteWidth=UINT(data.size()*sizeof(GV));bd.Usage=D3D11_USAGE_IMMUTABLE;bd.BindFlags=D3D11_BIND_VERTEX_BUFFER;
    D3D11_SUBRESOURCE_DATA sd={data.data(),0,0};good(dev->CreateBuffer(&bd,&sd,&buf));
    bd.ByteWidth=sizeof(Parameters);bd.Usage=D3D11_USAGE_DEFAULT;bd.BindFlags=D3D11_BIND_CONSTANT_BUFFER;good(dev->CreateBuffer(&bd,nullptr,&cbItem));
    std::ifstream h(home/"Cabinet.hlsl",std::ios::binary);std::string src((std::istreambuf_iterator<char>(h)),{});
    auto vert=shader(src,"itemVS","vs_4_0"),pixel=shader(src,"itemPS","ps_4_0");
    good(dev->CreateVertexShader(vert->GetBufferPointer(),vert->GetBufferSize(),nullptr,&vsItem));
    good(dev->CreatePixelShader(pixel->GetBufferPointer(),pixel->GetBufferSize(),nullptr,&psItem));
}
void draw(){
    int id=item();if(id<0||id==4)return;
    if(!buf)init();
    auto &part=objects[id];float yaw=g.turn,pitch=g.tilt;
    auto model=XMMatrixRotationZ(yaw)*XMMatrixRotationX(pitch);
    auto cam=XMMatrixLookAtRH(XMVectorSet(0,-4.5f,.85f,1),XMVectorZero(),XMVectorSet(0,0,1,0));
    bool full=g.state!=Inventory;
    D3D11_VIEWPORT vp=full?D3D11_VIEWPORT{82*1.5f,155*1.5f,596*1.5f,408*1.5f,0,1}:D3D11_VIEWPORT{474*1.5f,132*1.5f,716*1.5f,237*1.5f,0,1};
    auto proj=XMMatrixPerspectiveFovRH(id==1||id==3?.44f:.54f,vp.Width/vp.Height,1,12);
    Parameters data;XMStoreFloat4x4(&data.vp,model*cam*proj);XMStoreFloat4x4(&data.model,model);
    ctx->UpdateSubresource(cbItem.Get(),0,nullptr,&data,0,0);
    ID3D11RenderTargetView* rt=finalColor.rtv.Get();ctx->OMSetRenderTargets(1,&rt,mainDepth.dsv.Get());ctx->ClearDepthStencilView(mainDepth.dsv.Get(),D3D11_CLEAR_DEPTH,1,0);
    ctx->RSSetViewports(1,&vp);
    ctx->OMSetDepthStencilState(depthWrite.Get(),0);ctx->OMSetBlendState(opaque.Get(),nullptr,~0u);
    ID3D11Buffer* vb=buf.Get();UINT stride=sizeof(GV),off=0;ctx->IASetVertexBuffers(0,1,&vb,&stride,&off);ctx->IASetInputLayout(layout.Get());
    auto c=cbItem.Get();ctx->VSSetConstantBuffers(0,1,&c);ctx->VSSetShader(vsItem.Get(),nullptr,0);ctx->PSSetShader(psItem.Get(),nullptr,0);
    auto tx=textures[33].Get();ctx->PSSetShaderResources(0,1,&tx);ctx->Draw(part.count,part.first);
    clearSlots();ctx->OMSetRenderTargets(0,nullptr,nullptr);
}
void shutdown(){buf.Reset();cbItem.Reset();vsItem.Reset();psItem.Reset();}
}
