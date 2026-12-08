// A window-level regression. Layout setup is needed only for the distant ladder,
// guard and chest fixtures. The return to spawn plays from the actual entrance.
int verifyControls(){
    enum Stage {Reset,Drop,Approach,FirstWall,FirstRise,SecondRise,Keys,DepthIn,DepthOut,LadderUp,LadderDown,Devices,ToolHud,Inspect,AudioTitle,AudioRoom,AudioMuted,AudioBack,AudioEffects,StairEnter,StairDown,LowerEnter,LowerBrowse,LowerInspect,LowerReturn,StairBack,StairUp,UpperReturn,Done};
    static Stage stage=Reset;static int frames=0,failures=0,sub=0;
    static bool landedMiddle=false,sprinted=false;static float xBefore=0,yaw=0,pitch=0;
    static ULONGLONG since=GetTickCount64();
    auto key=[](int vk,int e){MoWindowEvent(vk,e,0,0);};
    auto tap=[&](int vk){key(vk,1);key(vk,2);};
    auto mouse=[](int e,int x,int y){MoWindowEvent(VK_LBUTTON,e,x,y);};
    auto check=[&](const char* name,bool ok){
        SYSTEMTIME t;GetLocalTime(&t);
        char time[32];sprintf_s(time,"%02u:%02u:%02u.%03u",t.wHour,t.wMinute,t.wSecond,t.wMilliseconds);
        gallery::log(std::string("Window QA ")+time+" "+name+" "+(ok?"PASS":"FAIL")+" x "+std::to_string(g.x)+" z "+std::to_string(g.z));
        if(!ok)failures++;
    };
    auto next=[&](Stage n){stage=n;frames=sub=0;since=GetTickCount64();};
    auto aimAt=[&](int action){
        for(const auto& t:interfaceUI::controls)if(t.action==action){int x=int(t.x+t.w/2),y=int(t.y+t.h/2);mouse(0,x,y);mouse(1,x,y);mouse(2,x,y);return true;}
        return false;
    };
    if(!presentation::ownsFocus()){check("foreground viewport",false);return -1;}
    if(GetTickCount64()-since>(stage>=StairEnter?24000:8000)){check("timeout in stage",false);gallery::log("Window QA stage "+std::to_string(int(stage)));return -1;}
    ++frames;
    switch(stage){
    case Reset:
        if(frames==1)tap('R');
        if(frames==3){check("R actual checkpoint",int(g.x)==-1312&&int(g.z)==-208);key('D',1);tap(VK_SPACE);next(Drop);}break;
    case Drop:
        if(g.x>-937){key('D',2);next(Approach);}break;
    case Approach:
        if(g.grounded&&abs(g.z+384)<1){check("jump down to atrium floor",true);key('A',1);next(FirstWall);}break;
    case FirstWall:
        if(fabsf(g.x+1042)<.6f){
            if(++sub==8){check("lower riser blocks walking",g.grounded&&g.z==-384);tap(VK_SPACE);next(FirstRise);}
        }break;
    case FirstRise:
        if(g.grounded&&g.z==-272&&!landedMiddle){landedMiddle=true;check("landed on intermediate step",true);presentation::snapshot();}
        if(landedMiddle&&g.grounded&&fabsf(g.x+1158)<.7f){tap(VK_SPACE);next(SecondRise);}break;
    case SecondRise:
        if(g.grounded&&g.z==-208&&g.x< -1210){
            key('A',2);check("two jumps return to spawn deck",true);presentation::snapshot();next(Keys);
        }break;
    case Keys:
        if(frames==1)tap('R');
        if(frames>12&&frames<=37)sprinted|=g.motion==Sprint;
        if(frames==2){key(VK_LEFT,1);key('A',1);key('A',2);check("arrow held after A keyup",(presentation::heldKeys&1)!=0);key(VK_LEFT,2);key('S',1);}
        if(frames==12){check("hold crouch",g.motion==Crouch);key('S',2);key(VK_RSHIFT,1);key(VK_RIGHT,1);}
        if(frames==37){check("hold shift and arrow sprint",sprinted);key(VK_RSHIFT,2);key(VK_RIGHT,2);tap(VK_ESCAPE);}
        if(frames==39){check("Escape pauses",g.state==Paused);key(VK_ESCAPE,1);key(VK_ESCAPE,3);}
        if(frames==42){check("repeat does not reopen pause",g.state==Playing);key(VK_ESCAPE,2);tap('I');}
        if(frames==44){check("I opens inventory",g.state==Inventory);key(VK_DOWN,1);}
        if(frames==46){xBefore=float(g.entry);key(VK_DOWN,3);}
        if(frames==50){check("inventory repeat selects only once",g.entry==int(xBefore));key(VK_DOWN,2);tap(VK_UP);}
        if(frames==52){check("arrow up selects",g.entry==(int(xBefore)+3)%4);tap(VK_NUMPAD2);}
        if(frames==54){check("numpad selects projector",g.selectedTool==1&&g.entry==3);tap(VK_TAB);}
        if(frames==56){check("Tab closes inventory",g.state==Playing);start(0);g.x=304;g.z=-384;key('W',1);next(DepthIn);}break;
    case DepthIn:
        if(g.y>875.9f&&!g.travel){key('W',2);check("W completes rear crossing",true);tap(VK_DOWN);next(DepthOut);}break;
    case DepthOut:
        if(g.y<640.1f&&!g.travel){check("down returns front",true);g.x=ladder()-15;key(VK_UP,1);next(LadderUp);}break;
    case LadderUp:
        if(g.motion==PullUp&&!sub){check("authored pull-up entered",g.pullTime>0);presentation::snapshot();sub=1;}
        if(g.grounded&&g.z==0&&++sub>14){check("hold up finishes standing",g.motion==Idle&&!g.onLadder&&!g.pullTime);key(VK_UP,2);key('S',1);next(LadderDown);}break;
    case LadderDown:
        if(g.grounded&&g.z==-384){check("hold S descends full ladder",true);key('S',2);start(0);g.x=g.guardX+65;g.z=-384;tap('2');tap('Q');next(Devices);}break;
    case Devices:
        if(frames==2){check("second tool plus Q in same frame",g.disguised);tap('Q');tap('1');tap('Q');}
        if(frames==4){check("ordered rapid taps jam guard",!g.disguised&&g.selectedTool==0&&g.interference>4);start(0);g.x=-410;g.z=-384;}
        if(frames==7){mouse(1,26,185);mouse(2,26,185);}
        if(frames==9){check("click outside exhibit ignored",g.state==Playing);tap('E');}
        if(frames==11){check("E opens exhibit",g.state==Exhibit);yaw=g.turn;pitch=g.tilt;tap('J');tap('U');}
        if(frames==13){check("J and U rotate",g.turn<yaw-.1f&&g.tilt<pitch-.1f);tap('L');tap('O');}
        if(frames==15){check("L and O rotate back",fabsf(g.turn-yaw)<.02f&&fabsf(g.tilt-pitch)<.02f);mouse(1,370,350);mouse(0,462,315);mouse(2,462,315);}
        if(frames==17){check("drag in actual client coordinates",g.turn>yaw+.8f&&g.tilt>pitch+.25f);aimAt(128);}
        if(frames==19){check("click visible return button",g.state==Playing);check("case target present",aimAt(32));}
        if(frames==21){check("click actual exhibit",g.state==Exhibit);tap(VK_ESCAPE);}
        if(frames==23){start(0);g.x=g.guardX+55;g.z=-384;next(ToolHud);}break;
    case ToolHud:
        if(frames==2)check("projector icon has an input target",aimAt(8192));
        if(frames==4){check("equipment icon selects projector",g.selectedTool==1);check("disguise action is clickable",aimAt(16384));}
        if(frames==6){check("HUD enables disguise",g.disguised);aimAt(16384);}
        if(frames==8){check("HUD removes disguise",!g.disguised);aimAt(4096);}
        if(frames==10){check("equipment icon selects phone",g.selectedTool==0);aimAt(16384);}
        if(frames==12){
            check("HUD jams guard and locks cooling action",g.interference>4&&g.phoneCooldown>11&&!aimAt(16384));
            start(1);g.x=chest();g.z=0;tap('E');next(Inspect);
        }break;
    case Inspect:
        if(frames==2){check("chest opens once and grants collection",g.state==Found&&g.artifacts==2);tap(VK_RETURN);}
        if(frames==4){check("Enter confirms chest",g.state==Playing&&g.level==2);g=Game();next(AudioTitle);}break;
    case AudioTitle:
        if(frames==2)check("title music output interval begins",audio::audible(13));
        if(GetTickCount64()-since>2400){tap(VK_RETURN);next(AudioRoom);}break;
    case AudioRoom:
        if(frames==2){check("opening has started",g.state==Opening);tap(VK_SPACE);}
        if(frames==5){key('D',1);check("gallery sound interval begins",g.state==Playing);}
        if(GetTickCount64()-since>2500){check("gallery score and room have voices",audio::audible(12)&&audio::audible(13));key('D',2);key('M',1);key('M',3);next(AudioMuted);}break;
    case AudioMuted:
        if(frames==2)check("M mutes once on repeat",audio::mute);
        if(GetTickCount64()-since>1500){key('M',2);tap('M');next(AudioBack);}break;
    case AudioBack:
        if(frames==2)check("M restores score and room",!audio::mute&&audio::audible(12)&&audio::audible(13));
        if(GetTickCount64()-since>1200){
            if(audio::sounds[12].voice)audio::sounds[12].voice->SetVolume(0);
            if(audio::sounds[13].voice)audio::sounds[13].voice->SetVolume(0);
            g.x=-650;g.z=-384;g.grounded=true;g.speedX=0;
            next(AudioEffects);
        }break;
    case AudioEffects:
        if(frames==30){check("isolated footstep jump landing interval begins",!audio::audible(12)&&!audio::audible(13));key('D',1);tap(VK_SPACE);}
        if(GetTickCount64()-since>2700){
            key('D',2);
            if(audio::sounds[12].voice)audio::sounds[12].voice->SetVolume(audio::roomGain());
            if(audio::sounds[13].voice)audio::sounds[13].voice->SetVolume(audio::scoreGain());
            check("effects interval ends",true);start(0);g.x=head(stairs[0]);g.z=stairs[0].top;tap('S');next(StairEnter);
        }break;
    case StairEnter:
        if(g.route==OnFlight){check("S enters stair plane",g.y==stairs[0].y);key('A',1);next(StairDown);}break;
    case StairDown:
        if(!sub&&g.x<stairs[0].first+stairs[0].tread*8){presentation::snapshot();sub++;}
        if(g.x<=toe(stairs[0])){key('A',2);tap('W');next(LowerEnter);}break;
    case LowerEnter:
        if(g.route==LowerHall){check("entered B1",g.z==hallZ);key('D',1);next(LowerBrowse);}break;
    case LowerBrowse:
        if(g.x>=-569){key('D',2);check("B1 cabinet reached on foot",caseNear()==7);presentation::snapshot();tap('E');next(LowerInspect);}break;
    case LowerInspect:
        if(frames==4){check("B1 exhibit opens",g.state==Exhibit&&g.exhibitId==7);yaw=g.turn;tap('L');}
        if(frames==8){check("B1 exhibit rotates",g.turn>yaw);presentation::snapshot();tap(VK_ESCAPE);key('A',1);next(LowerReturn);}break;
    case LowerReturn:
        if(fabsf(g.x-toe(stairs[0]))<18){key('A',2);tap('S');next(StairBack);}break;
    case StairBack:
        if(g.route==OnFlight){key('D',1);next(StairUp);}break;
    case StairUp:
        if(!sub&&g.x>stairs[0].first+stairs[0].tread*8){presentation::snapshot();sub++;}
        if(g.x>=head(stairs[0])){key('D',2);tap('W');next(UpperReturn);}break;
    case UpperReturn:
        if(g.route==MainHall){check("returned by same staircase",g.y==640&&g.z==stairs[0].top);next(Done);}break;
    case Done:return failures?-1:1;
    }
    return 0;
}
