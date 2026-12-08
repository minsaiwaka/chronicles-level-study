// Input owned by this viewport. Bind physical keys separately so releasing an alias
// or receiving Win32 auto-repeat cannot synthesize a second game action.
static HWND inputChild=nullptr;
static bool windowInputReady=false;
struct KeyPress {int held,action;};
// Only read bound controls while our viewport owns foreground focus. A physical
// sample covers raw-only/IME delivery and never releases a message-only hold.
static std::array<unsigned char,256> downSources{};
static bool pollInitialized=false;
static std::array<bool,256> suppressOnFocus{};
static vector<KeyPress> keyPresses;
static int heldKeys=0;
bool ownsFocus(){
    HWND foreground=GetForegroundWindow();
    return parent && foreground && GetAncestor(foreground,GA_ROOT)==parent;
}
int binding(UINT vk){
    switch(vk){
    case 'A':case VK_LEFT:return 1;
    case 'D':case VK_RIGHT:return 2;
    case VK_SPACE:return 4;
    case 'W':case VK_UP:return 8;
    case 'S':case VK_DOWN:return 16;
    case 'E':return 32;
    case VK_RETURN:return 64;
    case VK_ESCAPE:return 128;
    case 'R':return 256;
    case VK_LSHIFT:case VK_RSHIFT:case VK_SHIFT:return 512;
    case 'M':return 1024;
    case VK_TAB:case 'I':return 2048;
    case '1':case VK_NUMPAD1:return 4096;
    case '2':case VK_NUMPAD2:return 8192;
    case 'Q':return 16384;
    case 'J':return 1<<15;case 'L':return 1<<16;
    case 'U':return 1<<17;case 'O':return 1<<18;
    default:return 0;
    }
}
void resetInput(){
    downSources.fill(0);keyPresses.clear();heldKeys=0;pollInitialized=false;
    interfaceUI::pendingKey=0;interfaceUI::queuedRow=-1;
    interfaceUI::cancelPointer();
}
void setSource(UINT vk,bool down,unsigned char source){
    const auto old=downSources[vk];
    downSources[vk]=down?old|source:old&~source;
    if(bool(old)==bool(downSources[vk]))return;
    int bit=binding(vk);
    if(downSources[vk]){
        bool first=(heldKeys&bit)==0;heldKeys|=bit;
        if(first)keyPresses.push_back({heldKeys,bit});
    }else{
        for(UINT k=0;k<downSources.size();++k)if(downSources[k]&&binding(k)==bit)return;
        heldKeys&=~bit;
    }
}
bool keyEvent(UINT vk,UINT scan,bool up,bool repeat){
    if(vk==VK_SHIFT||vk==VK_PROCESSKEY){
        UINT mapped=MapVirtualKeyW(scan,MAPVK_VSC_TO_VK_EX);
        if(mapped)vk=mapped;
    }
    if(vk>=downSources.size()||!binding(vk))return false;
    if(up){setSource(vk,false,1);suppressOnFocus[vk]=false;}
    else if(!repeat&&ownsFocus()&&!suppressOnFocus[vk])setSource(vk,true,1);
    return true;
}
P uiPosition(HWND window,LPARAM coordinates){
    POINT pt={short(LOWORD(coordinates)),short(HIWORD(coordinates))};
    if(window!=parent)MapWindowPoints(window,parent,&pt,1);
    RECT client={};GetClientRect(parent,&client);
    float scale=std::max(.01f,std::min(client.right/1280.f,client.bottom/720.f));
    return {(pt.x-(client.right-1280*scale)*.5f)/scale,(pt.y-(client.bottom-720*scale)*.5f)/scale};
}
LRESULT CALLBACK inputProc(HWND window,UINT message,WPARAM w,LPARAM l,UINT_PTR id,DWORD_PTR){
    switch(message){
    case WM_KEYDOWN:case WM_KEYUP:case WM_IME_KEYDOWN:case WM_IME_KEYUP:{
        UINT scan=UINT(l>>16)&255;if(l&(1u<<24))scan|=0xe000;
        bool release=message==WM_KEYUP||message==WM_IME_KEYUP;
        if(keyEvent(UINT(w),scan,release,(UINT(l)&(1u<<30))!=0))return 0;
        break;
    }
    case WM_INPUT:{
        RAWINPUT raw{};UINT size=sizeof(raw);
        if(GET_RAWINPUT_CODE_WPARAM(w)==RIM_INPUT&&GetRawInputData(reinterpret_cast<HRAWINPUT>(l),RID_INPUT,&raw,&size,sizeof(RAWINPUTHEADER))!=UINT(-1)&&raw.header.dwType==RIM_TYPEKEYBOARD){
            const RAWKEYBOARD& k=raw.data.keyboard;
            UINT scan=k.MakeCode|((k.Flags&RI_KEY_E0)?0xe000:0);
            keyEvent(k.VKey,scan,(k.Flags&RI_KEY_BREAK)!=0,false);
        }
        break;
    }
    case WM_MOUSEMOVE:case WM_LBUTTONDOWN:case WM_LBUTTONDBLCLK:case WM_LBUTTONUP:
        if(ownsFocus()){
            const bool down=message==WM_LBUTTONDOWN||message==WM_LBUTTONDBLCLK;
            interfaceUI::pointAt(uiPosition(window,l));
            if(down){
                interfaceUI::pressPointer();
                if(interfaceUI::rotating)SetCapture(window);
            }else if(message==WM_LBUTTONUP){
                interfaceUI::releasePointer();
                if(GetCapture()==window)ReleaseCapture();
            }
            return 0;
        }
        break;
    case WM_MOUSEACTIVATE:if(!ownsFocus())return MA_ACTIVATEANDEAT;break;
    case WM_CAPTURECHANGED:case WM_CANCELMODE:interfaceUI::cancelPointer();break;
    case WM_ACTIVATEAPP:if(!w)resetInput();break;
    // The viewport and IME may temporarily release child focus while the game
    // remains foreground. WM_ACTIVATEAPP and the per-frame owner check handle
    // actual app switches; child focus alone must not cancel a held direction.
    case WM_KILLFOCUS:if(!ownsFocus())resetInput();break;
    case WM_NCDESTROY:RemoveWindowSubclass(window,inputProc,id);if(window==inputChild)inputChild=nullptr;break;
    }
    return DefSubclassProc(window,message,w,l);
}
void prepareInput(){
    if(!ownsFocus()){resetInput();return;}
    for(UINT vk=0;vk<256;vk++){
        if(vk==VK_SHIFT||!binding(vk))continue;
        bool down=(GetAsyncKeyState(vk)&0x8000)!=0;
        if(!pollInitialized){
            int repeatable=1|2|8|16|512;
            bool resumeMovement=g.state==Playing&&(binding(vk)&repeatable);
            suppressOnFocus[vk]=down&&!downSources[vk]&&!resumeMovement;
        }
        if(!down)suppressOnFocus[vk]=false;
        if(!suppressOnFocus[vk])setSource(vk,down,2);
    }
    pollInitialized=true;
    HWND focused=GetFocus();
    HWND child=focused&&IsChild(parent,focused)?focused:nullptr;
    if(child==inputChild)return;
    if(inputChild)RemoveWindowSubclass(inputChild,inputProc,1);
    inputChild=child;if(child)SetWindowSubclass(child,inputProc,1,0);
}
