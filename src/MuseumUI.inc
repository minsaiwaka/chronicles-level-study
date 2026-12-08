#include "MuseumUIAtlas.inc"
namespace interfaceUI {
using namespace uiart;
struct Target {float x,y,w,h;int action;};
static vector<Target> controls;
static P cursor{640,632};
static bool showingCursor=false,rotating=false;
static int armed=0,pendingKey=0,queuedRow=-1;
static const UiSprite chapters[]={s_chapter0,s_chapter1,s_chapter2};
static const UiSprite statuses[]={s_state0,s_state1,s_state2,s_state3,s_state4,s_state5,s_state6,s_state7,s_state8,s_state9,s_state10};
static const UiSprite rowArt[][2]={{s_row00,s_row01},{s_row10,s_row11},{s_row20,s_row21},{s_row30,s_row31},{s_row40,s_row41}};
static const UiSprite cards[]={s_carried0,s_carried1,s_carried2,s_carried3,s_carried4};
static float width(UiSprite s){return s.w/1.5f;}
static float height(UiSprite s){return s.h/1.5f;}
void draw(UiSprite s,float x,float y,int tint=0xffffff,int alpha=255){
    const Texture& t=art[s.texture];const float w=float(t.w),h=float(t.h);
    rect(s.texture,x,y,width(s),height(s),tint,alpha,s.x/w,s.y/h,(s.x+s.w)/w,(s.y+s.h)/h);
}
bool inside(const Target& t){return cursor.x>=t.x&&cursor.y>=t.y&&cursor.x<t.x+t.w&&cursor.y<t.y+t.h;}
int hover(){for(auto it=controls.rbegin();it!=controls.rend();++it)if(inside(*it))return it->action;return 0;}
void button(UiSprite s,float x,float y,int action){
    controls.push_back({x,y,width(s),height(s),action});
    bool hot=showingCursor&&inside(controls.back());
    draw(s,x,y,hot&&armed==action?0xc8c5ad:0xffffff);
    if(hot)rect(0,x+4,y+height(s)-2,width(s)-8,1.6f,0xc49e5b);
}
void resetPointer(){
    rotating=false;armed=0;queuedRow=-1;pendingKey=0;
}
void cancelPointer(){rotating=false;armed=0;}
void pointAt(P p){
    if(rotating)rotateObject((p.x-cursor.x)*.012f,(cursor.y-p.y)*.012f);
    cursor=p;showingCursor=true;
}
void pressPointer(){armed=hover();rotating=armed==400;}
void releasePointer(){
    const int action=hover();
    if(action && armed==action){
        if(action>=100&&action<104)queuedRow=action-100;
        else if(action!=400)pendingKey=action;
    }
    cancelPointer();
}
void mouse(int event,float dx,float dy){
    if(event==3){cancelPointer();return;}
    if(event==0){pointAt({cursor.x+dx,cursor.y-dy});return;}
    if(event==1)pressPointer();
    if(event==2)releasePointer();
}
void applyMouse(int& pressed){
    pressed|=pendingKey;pendingKey=0;
    if(queuedRow>=0 && g.state==Inventory){g.entry=queuedRow;inspectionPose();}
    queuedRow=-1;
}
UiSprite relicCard(int id){switch(id){case 0:return s_dossier0;case 1:return s_dossier1;case 5:return s_dossier5;case 6:return s_dossier6;case 7:return s_dossier7;case 8:return s_dossier8;case 9:return s_dossier9;case 10:return s_dossier10;case 11:return s_dossier11;case 12:return s_dossier12;case 13:return s_dossier13;default:return s_dossier0;}}
UiSprite caseTag(int id){switch(id){case 0:return s_case0;case 1:return s_case1;case 5:return s_case5;case 6:return s_case6;case 7:return s_case7;case 8:return s_case8;case 9:return s_case9;case 10:return s_case10;case 11:return s_case11;case 12:return s_case12;case 13:return s_case13;default:return s_case0;}}
void fade(float a){rect(0,0,0,1280,720,0x15211f,int(a));}
void collection(){
    fade(172);
    if(g.state==Inventory){
        draw(s_bag,44,44);const float rows[]={182,248,394,460};
        for(int i=0;i<4;i++){
            int id=i<2&&i>=g.artifacts?4:i;
            button(rowArt[id][i==g.entry],76,rows[i],100+i);
        }
        int id=g.entry<2&&g.entry>=g.artifacts?4:g.entry;draw(cards[id],472,131);
        if(id!=4)controls.push_back({472,131,720,239,400});
        if(g.entry>=2){auto b=g.entry-2==g.selectedTool?s_equipped:s_equip;button(b,1186-width(b)-width(s_return)-17,619,32);}
        button(s_return,1186-width(s_return),619,128);
        return;
    }
    draw(s_exhibit,44,44);int id=g.state==Found?g.level:g.exhibitId;
    draw(relicCard(id),705,128);controls.push_back({74,130,612,461,400});
    float right=1186;
    if(g.state==Found){right-=width(s_continue);button(s_continue,right,619,32);right-=12;}
    button(s_return,right-width(s_return),619,128);
}
void worldTag(UiSprite s,V anchor,float yOffset=0,int action=32){
    P p=gallery::ready?gallery::overlay(anchor):P{640,490};
    float x=clamp(p.x-width(s)*.5f,19.f,1261-width(s));float y=clamp(p.y-height(s)-13+yOffset,119.f,588.f);
    if(action==32)controls.push_back({p.x-45,p.y-4,90,86,action});
    if(action)button(s,x,y,action);else draw(s,x,y);
    if(yOffset==0){float cx=clamp(p.x,x+9,x+width(s)-9);rect(0,cx,y+height(s)-2,1,8,0xe7dfc9,230);}
}
void equipment(){
    const float x=987,y=618;
    draw(g.selectedTool?s_kit1:s_kit0,x,y);
    for(int i=0;i<2;i++)controls.push_back({x+7+i*40,y+6,40,61,i?8192:4096});
    if(!g.selectedTool && g.phoneCooldown>0){
        static const UiSprite seconds[]={s_seconds0,s_seconds1,s_seconds2,s_seconds3,s_seconds4,s_seconds5,s_seconds6,s_seconds7,s_seconds8,s_seconds9,s_seconds10,s_seconds11,s_seconds12};
        bool active=g.interference>0;
        float t=active?g.interference:g.phoneCooldown;
        draw(active?s_hintactive:s_hintcooling,x+108,y+39);
        draw(seconds[clamp(int(ceilf(t)),0,12)],x+215,y+38);
        rect(0,x+108,y+63,133,2.3f,0x57625a);
        rect(0,x+108,y+63,133*(active?t/5:1-t/12),2.3f,active?0xbcccaf:0xc7a377);
    }else{
        UiSprite use=g.selectedTool?(g.disguised?s_useundress:s_usedress):s_usejam;
        button(use,x+108,y+32,16384);
        if(g.selectedTool)draw(g.disguised?s_hintsprint:s_hintwalk,x+108,y+55);
        else if(!phoneInRange())draw(s_hintrange,x+108,y+55);
    }
    if(g.toolMessageTime>0||g.disguised){
        int id=g.toolMessageTime>0?3+g.toolMessage:10;auto status=statuses[id];
        draw(status,1245-width(status),579);
    }
}
void playing(){
    draw(chapters[g.level],31,25);equipment();
    if(audio::mute)button(s_soundOff,1160,28,1024);
    if(!g.level&&g.x<-985)draw(s_travel,31,650);else draw(s_baghint,31,650);
    int suspicious=g.hidden?0:g.seen?(g.guardAI==2?2:1):g.level==2&&g.gateTimer>0?3:-1;
    if(suspicious>=0){auto s=statuses[suspicious];draw(s,640-width(s)*.5f,27);}
    bool chestNear=g.level<2&&g.y<715&&fabsf(g.x-chest())<86&&fabsf(g.z)<18;
    bool isGate=g.level==2&&fabsf(g.x-4088)<75&&g.y>850;
    bool exitNear=g.route==MainHall&&g.level==2&&fabsf(g.x-5254)<82&&g.y<720;
    int id=caseNear();
    if(chestNear)worldTag(s_chest,{chest(),670,96});
    else if(isGate)worldTag(s_gate,{4088,g.y,112});
    else if(exitNear)worldTag(s_exit,{5254,680,142});
    else if(id>=0){
        const Case* nearestCase=nullptr;float distance=135;
        for(const auto& c:cases){float d=fabsf(g.x-c.x-65);if(int(c.id)==id&&fabsf(g.z-c.z)<38&&d<distance){nearestCase=&c;distance=d;}}
        if(nearestCase)worldTag(caseTag(id),{nearestCase->x+65,718,nearestCase->z+112});
    }
    bool climb=g.route==MainHall&&g.level<2&&g.y<700&&g.z<0&&fabsf(g.x-ladder())<47;
    int access=nearbyFlight();
    if(access>=0){auto s=stairs[access];worldTag(s_stairin,{g.route==LowerHall?toe(s):head(s),g.y,g.z+140},id>=0?-38.f:0.f,16);}
    else if(g.route==OnFlight){
        auto s=stairs[g.flight];bool upper=g.x>=head(s)-13,lower=g.x<=toe(s)+13;
        worldTag(upper?s_stairmain:lower?s_stairhall:s_stairwalk,{g.x,g.y,g.z+149},0,(upper||lower)?8:0);
    }
    else if(climb)worldTag(s_climb,{ladder(),647,g.z+154},id>=0? -39.f:0.f,8);
    else if(atPortal()&&!g.travel)worldTag(g.y<750?s_back:s_front,{g.x,g.y,g.z+151},id>=0?-40.f:0.f,g.y<750?8:16);
    else if(g.nearShade&&!g.hidden&&!g.travel)worldTag(s_cover,{g.x,g.y,g.z+132},0,0);
    if(g.alarm>.02f){
        P p=gallery::ready?gallery::overlay({npcPos(),664,(g.level?0.f:-384.f)+141}):P{640,300};
        int c=g.guardAI==2?0xc75943:0xd2b16c;
        quad(group(0,0x333b34),screen(p.x,p.y-15),screen(p.x+11,p.y-3),screen(p.x,p.y+9),screen(p.x-11,p.y-3));
        rect(0,p.x-1.4f,p.y-9,2.8f,7,c);rect(0,p.x-1.3f,p.y+1,2.6f,2.6f,c);
        rect(0,p.x-17,p.y+12,34,2,0x524f43);rect(0,p.x-17,p.y+12,34*g.alarm,2,c);
    }
}
void menus(){
    fade(163);UiSprite p=g.state==Paused?s_pause:g.state==Caught?s_caught:s_end;draw(p,390,239);
    if(g.state==Paused){button(s_resume,422,425,128);button(s_retry,561,425,256);button(audio::mute?s_soundOff:s_soundOn,708,425,1024);}
    else if(g.state==Caught)button(s_retry,422,425,256);
    else button(s_again,422,425,64);
}
}
void render(){
    using namespace interfaceUI;
    batches.clear();controls.clear();sc=std::min(sw/1280.f,sh/720.f);ox=(sw-1280*sc)*.5f;oy=(sh-720*sc)*.5f;
    if(g.state==Title){controls.push_back({560,609,160,46,64});return;}
    if(g.state==Opening){
        static const UiSprite subtitles[]={s_film0,s_film1,s_film2,s_film3,s_film4,s_film5};
        static constexpr float cues[][2]={{.85f,5.75f},{6.15f,10.75f},{11.2f,15.65f},{16.05f,19.85f},{20.1f,23.98f},{24.05f,27.6f}};
        for(int i=0;i<6;i++){float a=clamp(std::min((g.t-cues[i][0])*3.5f,(cues[i][1]-g.t)*3.5f),0.f,1.f);if(a>0)draw(subtitles[i],640-width(subtitles[i])*.5f,666,0xffffff,int(a*255));}
        draw(s_filmskip,1243-width(s_filmskip),26,0xe4ddca,203);
        controls.push_back({1235-width(s_filmskip),18,width(s_filmskip)+18,37,64});return;
    }
    if(g.state==Inventory||g.state==Found||g.state==Exhibit){collection();return;}
    if(g.state==Playing){playing();return;}
    menus();
}
