class MoViewport extends GameViewportClient;

event bool Init(out string OutError)
{
    if(!Super.Init(OutError)) return false;
    bDisplayHardwareMouseCursor=true;
    bShowSystemMouseCursor=true;
    ForceUpdateMouseCursor(true);
    HandleInputKey=OnMuseumKey;
    HandleInputAxis=OnMuseumAxis;
    `log("Museum keyboard viewport ready");
    return true;
}

static function int ActionBit(name Key)
{
    switch(Key){
    case 'A': case 'Left': return 1;
    case 'D': case 'Right': return 2;
    case 'SpaceBar': return 4;
    case 'W': case 'Up': return 8;
    case 'S': case 'Down': return 16;
    case 'E': return 32;
    case 'Enter': return 64;
    case 'Escape': return 128;
    case 'R': return 256;
    case 'LeftShift': case 'RightShift': return 512;
    case 'M': return 1024;
    case 'Tab': case 'I': return 2048;
    case 'One': case 'NumPadOne': return 4096;
    case 'Two': case 'NumPadTwo': return 8192;
    case 'Q': return 16384;
    }
    return 0;
}

function bool OnMuseumKey(int ControllerId,name Key,EInputEvent EventType,float AmountDepressed,optional bool bGamepad)
{
    local LocalPlayer LP;
    local MoPC PC;
    local int bit;
    if(bGamepad)return false;
    bit=ActionBit(Key);
    LP=FindPlayerByControllerId(ControllerId);
    if(LP==None) return false;
    PC=MoPC(LP.Actor);
    if(PC==None) return false;
    if(Key=='LeftMouseButton'){
        if(PC.MyHUD!=None && (EventType==IE_Pressed||EventType==IE_Released)) MoHUD(PC.MyHUD).Pointer(EventType==IE_Released?2:1,0.0,0.0);
        return true;
    }
    if(EventType!=IE_Released && (Key=='J'||Key=='L'||Key=='U'||Key=='O')){
        if(PC.MyHUD!=None) MoHUD(PC.MyHUD).TurnItem((Key=='J'?-0.18:(Key=='L'?0.18:0.0)),(Key=='U'?-0.18:(Key=='O'?0.18:0.0)));return true;
    }
    if(bit==0)return false;
    if(EventType==IE_Pressed || EventType==IE_Released) PC.KeyChanged(Key,bit,EventType==IE_Pressed);
    return true;
}

function bool OnMuseumAxis(int ControllerId,name Key,float Delta,float DeltaTime,bool bGamepad)
{
    local LocalPlayer LP;local MoPC PC;
    if(bGamepad || (Key!='MouseX' && Key!='MouseY'))return false;
    LP=FindPlayerByControllerId(ControllerId);if(LP==None)return false;PC=MoPC(LP.Actor);
    if(PC==None || PC.MyHUD==None)return false;
    MoHUD(PC.MyHUD).Pointer(0,Key=='MouseX'?Delta:0.0,Key=='MouseY'?Delta:0.0);return true;
}
