class MoGame extends GameInfo;
static event class<GameInfo> SetGameType(string MapName,string Options,string Portal)
{
    return class'MoGame';
}
defaultproperties
{
    PlayerControllerClass=class'MoPC'
    HUDType=class'MoHUD'
    bDelayedStart=false
    bRestartLevel=false
}
