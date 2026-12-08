class MoPC extends PlayerController;
var bool Dragging;
var int Buttons;
var int PressedButtons;
var array<name> DownKeys;
function KeyChanged(name Key,int BitValue,bool Down)
{
    local int index,mask;
    local name k;
    index=DownKeys.Find(Key);
    if(Down){
        if(index!=INDEX_NONE) return;
        DownKeys.AddItem(Key);
        MoKey(BitValue,1);
    }else{
        if(index==INDEX_NONE) return;
        DownKeys.Remove(index,1);
        foreach DownKeys(k) mask=mask | class'MoViewport'.static.ActionBit(k);
        Buttons=mask;
    }
}
function ClearButtons()
{
    Dragging=false;DownKeys.Length=0;Buttons=0;PressedButtons=0;
}
exec function MoKey(int BitValue,int IsDown)
{
    if(IsDown!=0){
        if((Buttons & BitValue)==0) PressedButtons=PressedButtons | BitValue;
        Buttons=Buttons | BitValue;
    }
    else Buttons=Buttons & (~BitValue);
}
function int ConsumeButtons()
{
    local int result;
    result=Buttons | (PressedButtons << 16);
    PressedButtons=0;
    return result;
}
defaultproperties
{
    bShortConnectTimeOut=false
}
