class MoHUD extends HUD;
var MoBridge Bridge;
var bool TestMode, LongTest, RecordPreview, MovementTest;
var float PreviousTime;
var int TestCount,Failures,StartX,StopX;
var float FocusWait;
const WorldWidth=1920;
const WorldHeight=1080;

function Boot()
{
    local int initialized,route,patrol;
    Bridge=new class'MoBridge';
    initialized=Bridge.MoInit();
    `log("HuiMo runtime textures:"@initialized);
    PreviousTime=WorldInfo.RealTimeSeconds;
    TestMode=InStr(Caps(WorldInfo.GetLocalURL()),"MOTEST")!=-1;
    LongTest=InStr(Caps(WorldInfo.GetLocalURL()),"MOLONG")!=-1;
    RecordPreview=InStr(Caps(WorldInfo.GetLocalURL()),"MOSPIN")!=-1;
    MovementTest=InStr(Caps(WorldInfo.GetLocalURL()),"MOMOVE")!=-1;
    if(TestMode){
        route=Bridge.MoTest(1);patrol=Bridge.MoTest(5);
        Check("complete gallery route, depth crossings, gate and exit",route==1);
        Check("gate collision and rear bridge",Bridge.MoTest(16)==1);
        Check("patrol interception and cover",patrol==1);
        Check("escape from alert through depth and actual counter cover",Bridge.MoTest(18)==1);
        Check("interference expiry cooldown range and disguise detection",Bridge.MoTest(10)==1);
    }
}

function Check(string Description,bool Passed)
{
    if(!Passed) Failures++;
    `log("Museum check"@Description@Passed);
}
function Pointer(int eventID,float X,float Y){if(Bridge!=None)Bridge.MoPointer(eventID,X,Y);}
function TurnItem(float X,float Y){if(Bridge!=None)Bridge.MoRotate(X,Y);}
function Feed(name Key,bool Down)
{
    local int vk;
    switch(Key){
    case 'LeftMouseButton':vk=1;break;
    case 'Enter':vk=13;break;case 'Escape':vk=27;break;case 'Tab':vk=9;break;
    case 'SpaceBar':vk=32;break;case 'LeftShift':vk=160;break;case 'RightShift':vk=161;break;
    case 'One':vk=49;break;case 'Two':vk=50;break;
    default:vk=Asc(Caps(string(Key)));break;
    }
    Bridge.MoWindowEvent(vk,Down?1:2,Bridge.MoInspect(20),Bridge.MoInspect(21));
}
function Aim(float X,float Y){Bridge.MoWindowEvent(1,0,int(X),int(Y));}
function Drag(float X,float Y){Aim(Bridge.MoInspect(20)+X,Bridge.MoInspect(21)-Y);}
function Tap(name Key){Feed(Key,true);Feed(Key,false);}
function VerifyFrame()
{
    switch(TestCount){
    case 4: Bridge.MoSnapshot();break;
    case 19: Check("title music playing",Bridge.MoInspect(9)==1);Tap('Enter');break;
    case 32: Check("Enter opens ink prologue",Bridge.MoInspect(0)==8);Tap('SpaceBar');break;
    case 33: Check("enter tapped between frames",Bridge.MoInspect(0)==1);Tap('Tab');break;
    case 34: Check("open inventory",Bridge.MoInspect(0)==6);Tap('Two');break;
    case 35: Check("equip projector",Bridge.MoInspect(3)==1);Bridge.MoSnapshot();Tap('Tab');break;
    case 36: Bridge.MoTest(17);Tap('Q');break;
    case 37: Check("visitor disguise",Bridge.MoInspect(4)==1);StartX=Bridge.MoInspect(1);Feed('LeftShift',true);break;
    case 38: Check("standing shift keeps disguise",Bridge.MoInspect(4)==1);Feed('LeftShift',false);Feed('D',true);break;
    case 46: Check("walking disguise moves",Bridge.MoInspect(4)==1 && Bridge.MoInspect(1)>StartX);Bridge.MoSnapshot();Feed('LeftShift',true);break;
    case 65: Check("sprint breaks disguise",Bridge.MoInspect(4)==0 && Bridge.MoInspect(2)==3);Tap('SpaceBar');break;
    case 66: Check("jump input",Bridge.MoInspect(7)==0);Feed('D',false);Feed('LeftShift',false);Tap('Escape');break;
    case 67: Check("pause",Bridge.MoInspect(0)==2);Tap('Escape');break;
    case 68: Check("unpause",Bridge.MoInspect(0)==1);Bridge.MoTest(7);Tap('One');Tap('Q');break;
    case 69: Check("phone jams staff",Bridge.MoInspect(5)==1);Bridge.MoSnapshot();break;
    case 72: Bridge.MoTest(9);Tap('E');break;
    case 73: Check("relic recovered",Bridge.MoInspect(0)==3 && Bridge.MoInspect(6)==1);Tap('I');break;
    case 74: Check("owned artifact detail",Bridge.MoInspect(0)==6 && Bridge.MoInspect(8)==0);Bridge.MoSnapshot();Tap('Escape');break;
    case 75: Check("return to collection",Bridge.MoInspect(0)==3);Tap('Enter');break;
    case 76: Check("collection retained in next hall",Bridge.MoInspect(0)==1 && Bridge.MoInspect(6)==1);Bridge.MoTest(2);break;
    case 94: Bridge.MoSnapshot();break;
    case 97: Bridge.MoTest(3);break;
    case 121: Bridge.MoSnapshot();break;
    case 125: Bridge.MoTest(6);break;
    case 149: Bridge.MoSnapshot();break;
    case 151: Bridge.MoTest(14);Tap('E');break;
    case 152: Check("case opens inspection",Bridge.MoInspect(0)==7&&Bridge.MoInspect(15)==5);Bridge.MoSnapshot();Aim(367,342);Feed('LeftMouseButton',true);
        Drag(100.0,0.0);Feed('LeftMouseButton',false);break;
    case 153: Check("mouse drag rotates item",Bridge.MoInspect(13)>50);Bridge.MoSnapshot();Tap('Escape');break;
    case 154: Check("return from exhibit",Bridge.MoInspect(0)==1);Bridge.MoTest(15);Tap('E');break;
    case 155: Check("last chest opens bronze inspection",Bridge.MoInspect(0)==3 && Bridge.MoInspect(15)==1);Bridge.MoSnapshot();Tap('Enter');break;
    case 156: Bridge.MoTest(12);Feed('S',true);break;
    case 157: Bridge.MoSnapshot();Feed('S',false);Bridge.MoTest(13);break;
    case 158: Bridge.MoSnapshot();break;
    case 159: Bridge.MoTest(19);Tap('E');break;
    case 160: Check("blue and white gourd exhibit",Bridge.MoInspect(0)==7 && Bridge.MoInspect(15)==6);Bridge.MoSnapshot();Tap('Escape');break;
    case 161: Tap('I');break;
    case 162: Tap('One');break;
    case 163: Check("inspect phone model",Bridge.MoInspect(15)==2);Tap('Escape');break;
    case 164: Bridge.MoTest(15);Tap('E');break;
    case 165: Aim(367,342);Feed('LeftMouseButton',true);
        Drag(97.0,0.0);
        Drag(0.0,40.0);Feed('LeftMouseButton',false);break;
    case 166: Check("drag chest relic",Bridge.MoInspect(13)>50);Bridge.MoSnapshot();Tap('Escape');break;
    case 167: Check("chest escape retains collection",Bridge.MoInspect(0)==1 && Bridge.MoInspect(6)==2);Tap('E');break;
    case 168: Check("reopen chest",Bridge.MoInspect(0)==3);Tap('E');break;
    case 169: Check("proceed after chest",Bridge.MoInspect(0)==1 && Bridge.MoInspect(6)==2);break;
    case 170: Bridge.MoTest(14);break;
    case 171: Bridge.MoTest(72);Tap('LeftMouseButton');break;
    case 172: Check("mouse opens case",Bridge.MoInspect(0)==7);break;
    case 173: Aim(1140,638);Tap('LeftMouseButton');break;
    case 174: Check("click close on exhibit card",Bridge.MoInspect(0)==1);Tap('I');break;
    case 175: Aim(180,488);Tap('LeftMouseButton');break;
    case 176: Check("click inventory rows",Bridge.MoInspect(8)==3);
        Aim(1038,638);Tap('LeftMouseButton');break;
    case 177: Check("click equip gadget",Bridge.MoInspect(3)==1);Tap('Escape');break;
    case 178: Tap('Escape');break;
    case 179: Bridge.MoSnapshot();Tap('Escape');break;
    case 182: Check("museum ambience playing",Bridge.MoInspect(10)==1 && Bridge.MoInspect(9)==1);
        Check("compositor presents",Bridge.MoInspect(11)>=155);
        `log("Museum input and display verification failures"@Failures);
        if(LongTest) Bridge.MoTest(2);
        else if(RecordPreview) Bridge.MoTest(20);
        else {Bridge.MoShutdown();PlayerOwner.ConsoleCommand("quit");}
        break;
    }
    if(RecordPreview && TestCount>182){
        if(TestCount==202)Tap('E');
        if(TestCount==217||TestCount==309){Aim(367,342);Feed('LeftMouseButton',true);}
        if((TestCount>=218 && TestCount<267)||(TestCount>=310 && TestCount<378)){
            Drag(3.6,0.0);
            Drag(0.0,0.48);
        }
        if(TestCount==268||TestCount==378)Feed('LeftMouseButton',false);
        if(TestCount==281)Tap('Escape');
        if(TestCount==285){Bridge.MoTest(15);}
        if(TestCount==300)Tap('E');
        if(TestCount>=185 && TestCount<=389 && TestCount%3==0)Bridge.MoSnapshot();
        if(TestCount==393){Bridge.MoShutdown();PlayerOwner.ConsoleCommand("quit");}
    }
    if(LongTest && TestCount>182){
        if(TestCount%360==0) Bridge.MoTest(3);
        if(TestCount%360==180) Bridge.MoTest(2);
        if(TestCount%600==0) `log("Museum sustained presents"@Bridge.MoInspect(11));
        if(TestCount==4200){Bridge.MoShutdown();PlayerOwner.ConsoleCommand("quit");}
    }
}

// Drive the foreground game window through its normal key-message path from the real spawn.
function VerifyMovementFrame()
{
    local int X,extended;
    X=Bridge.MoInspect(1);
    switch(TestCount){
    case 16: Bridge.MoSnapshot();break;
    case 26: Bridge.MoTest(30);break;
    case 28: Bridge.MoTest(31);break;
    case 30: Check("window enters water-ink opening",Bridge.MoInspect(0)==8);Tap('Escape');break;
    case 33: Check("window Enter starts game",Bridge.MoInspect(0)==1);
        StartX=X;Bridge.MoTest(32);break;
    case 44: Bridge.MoTest(33);break;
    case 47: Check("spawn A moves left",X<StartX-4);StopX=X;break;
    case 51: Check("A release stops",Abs(X-StopX)<=1);StartX=X;Bridge.MoTest(34);break;
    case 76: Bridge.MoTest(35);break;
    case 80: Check("spawn D moves right",X>StartX+18);StopX=X;break;
    case 84: Check("D release stops",Abs(X-StopX)<=1);Bridge.MoTest(36);break;
    case 85: Bridge.MoTest(37);break;
    case 90: Check("window opens inventory",Bridge.MoInspect(0)==6);Bridge.MoTest(36);break;
    case 92: Bridge.MoTest(37);break;
    case 96: Check("window returns from inventory",Bridge.MoInspect(0)==1);
        StartX=X;Bridge.MoTest(32);break;
    case 108: Bridge.MoTest(33);break;
    case 112: Check("A moves after inventory",X<StartX-4);StartX=X;Bridge.MoTest(34);break;
    case 129: Bridge.MoTest(35);break;
    case 133: Check("D moves after inventory",X>StartX+9);
        break;
    }
    if(TestCount>=135){
        extended=Bridge.MoTest(70);
        if(extended!=0){
            Check("window action keys, mouse and return to spawn",extended==1);
            `log("Museum window movement verification failures"@Failures);
            Bridge.MoShutdown();PlayerOwner.ConsoleCommand("quit");
        }
    }
    if(TestCount<135 && TestCount%6==0)`log("Museum movement sample"@TestCount@X@Bridge.MoInspect(12)@Bridge.MoInspect(0));
}

event PostRender()
{
    local float now,dt;
    if(Bridge==None) Boot();
    now=WorldInfo.RealTimeSeconds;
    dt=FClamp(now-PreviousTime,0,0.06);
    PreviousTime=now;
    if(!TestMode && Bridge.MoInspect(12)==1){MoPC(PlayerOwner).ClearButtons();Pointer(3,0.0,0.0);}
    Bridge.MoFrame(dt,MoPC(PlayerOwner).ConsumeButtons(),WorldWidth,WorldHeight);
    if(Bridge.MoPresent(Canvas.SizeX,Canvas.SizeY)==0){
        Canvas.SetPos(32,32);
        Canvas.DrawText("Waiting for game display...");
        return;
    }
    if((TestMode||MovementTest) && Bridge.MoInspect(12)==1){
        FocusWait+=dt;
        if(FocusWait>15){`log("Museum window check needs foreground");Bridge.MoShutdown();PlayerOwner.ConsoleCommand("quit");}
        return;
    }
    FocusWait=0;
    if(TestMode){
        TestCount++;
        VerifyFrame();
    }else if(MovementTest){TestCount++;VerifyMovementFrame();}
}

simulated event Destroyed()
{
    if(Bridge!=None) Bridge.MoShutdown();
    Super.Destroyed();
}
