#define NOMINMAX
#include <windows.h>
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <filesystem>
#include <fstream>
#include <stdexcept>
#include <vector>
using std::vector;
using std::clamp;
namespace fs=std::filesystem;
struct P {float x,y;};
struct V {float x,y,z;};
struct Vertex {P p,uv;};
struct Tri {Vertex v[3];};
struct Batch {int tex,rgb,alpha;vector<Tri> tris;bool tile=false;};
struct Texture {int w,h;vector<unsigned char> pixels;};
struct Clip {int count=0;vector<short> xyz;};
struct Model {int nv;vector<int> idx;vector<P> uv;std::array<Clip,16> clips;};
template<class T> struct UArray {T* data;int count,capacity;};
static vector<Texture> art;
static Model hero,guide;
static vector<Batch> batches;
static HMODULE module;
static bool loaded=false;
BOOL WINAPI DllMain(HINSTANCE h,DWORD why,LPVOID){if(why==DLL_PROCESS_ATTACH)module=h;return TRUE;}
template<class T> void read(std::ifstream& f,T* p,size_t n){if(!f.read((char*)p,n*sizeof(T)))throw std::runtime_error("asset read");}
int integer(std::ifstream& f,int max){int v;read(f,&v,1);if(v<0||v>max)throw std::runtime_error("asset size");return v;}
Model readModel(const fs::path& path){
    std::ifstream f(path,std::ios::binary);Model m;m.nv=integer(f,65000);int nf=integer(f,65000),nc=integer(f,16);
    m.idx.resize(nf*3);m.uv.resize(nf*3);read(f,m.idx.data(),m.idx.size());read(f,m.uv.data(),m.uv.size());
    for(int v:m.idx)if(v<0||v>=m.nv)throw std::runtime_error("mesh index");
    for(int i=0;i<nc;i++){int id=integer(f,15);auto& c=m.clips[id];c.count=integer(f,1200);c.xyz.resize((size_t)c.count*m.nv*3);read(f,c.xyz.data(),c.xyz.size());}return m;
}
enum State {Title,Playing,Paused,Found,Caught,Ending,Inventory,Exhibit,Opening};
enum Motion {Idle,Run,Walk,Sprint,Crouch,Sneak,Launch,StillJump,Float,Land,RestLand,Slide,Cling,Climb,Vault,PullUp};
#include "LedgeRoot.inc"
#include "Stride.inc"
struct Stride {const float* distance;int intervals;};
Stride stride(int motion){
    switch(motion){
    case Walk:return {WalkDistance,int(std::size(WalkDistance)-1)};
    case Run:return {RunDistance,int(std::size(RunDistance)-1)};
    case Sprint:return {SprintDistance,int(std::size(SprintDistance)-1)};
    case Sneak:return {SneakDistance,int(std::size(SneakDistance)-1)};
    default:return {nullptr,0};}
}
float strideLength(int motion){auto s=stride(motion);return s.intervals?s.distance[s.intervals]:1.f;}
float strideTime(int motion,float cycle){
    auto s=stride(motion);float dist=(cycle-floorf(cycle))*s.distance[s.intervals];
    int i=clamp(int(std::upper_bound(s.distance,s.distance+s.intervals+1,dist)-s.distance)-1,0,s.intervals-1);
    return (i+(dist-s.distance[i])/(s.distance[i+1]-s.distance[i]))/30.f;
}
enum Route {MainHall,OnFlight,LowerHall,Crossing};
struct Game {
    Route route=MainHall,destination=MainHall;int flight=0;
    float lowerView=0;float crossX=0,crossY=0,dockX=0,dockY=0,crossT=0;
    State state=Title;int level=0,prev=0,dir=1,motion=Idle,artifacts=0;
    float x=-1312,z=-208,vz=0,t=0,phase=0,camX=-1240,camZ=-135,alarm=0,grace=0,cpX=-1312,cpZ=-208,land=0,jumpAge=0;
    int guardAI=0,guardDir=1;
    float guardX=640.f,guardWait=0,guardMemory=0,lastSeen=0,vaultTime=0,vaultFrom=0,vaultTo=0;
    bool guardMoving=true;
    float gaitCycle=0,guardCycle=0,speedX=0;int guardMotion=Walk;
    State inventoryReturn=Playing;
    int selectedTool=0,entry=2,toolMessage=0;
    float interference=0,phoneCooldown=0,toolMessageTime=0;
    bool disguised=false;
    float pullDuration=0,pullFirst=0,pullTime=0,pullX=0,pullZ=0,ledgeX=0,ledgeZ=0;
    float jumpBuffer=0,edgeGrace=0;
    float y=640,camY=640,travel=0,fromY=640,toY=640,gateTimer=0,gateLift=0;
    float turn=-.21f,tilt=.12f;int exhibitId=0;
    bool nearShade=false;
    bool grounded=true,onLadder=false,hidden=false,seen=false,launching=false;
}g;
struct Deck {float left,right,z;};
struct Lane {float left,right,z,first,last,back;};
struct Stair {float chapter,first,tread,count,top,y;};
struct Bounds {float left,right;};
struct Case {float x,z,id;};
struct Shade {float left,right,z;};
#include "MuseumLayout.inc"
const Lane& lane(){return lanes[g.level];}
float ground(float x,float highest){
    const auto& l=lane();
    if(g.y>770 && x>=l.left-6 && x<=l.right+6 && l.z<=highest+.8f)return l.z;
    float z=-10000;for(auto d:decks)if(x>=d.left-8.5f&&x<=d.right+8.5f&&d.z<=highest+.8f)z=std::max(z,d.z);return z;
}
bool atPortal(){if(g.route!=MainHall)return false;auto l=lane();return g.grounded&&fabsf(g.z-l.z)<8&&(fabsf(g.x-l.first)<39||fabsf(g.x-l.last)<39);}
int caseNear(){
    if(g.route==Crossing||g.route==OnFlight)return -1;
    float best=135;int id=-1;
    for(auto c:cases){
        float delta=fabsf(g.x-c.x-65);
        if(delta<best&&fabsf(g.y-719)<123&&fabsf(g.z-c.z)<38){best=delta;id=int(c.id);}
    }return id;
}
bool coverSight(float gx,float gz,bool low){
    if(!low||!g.grounded||g.y<800)return false;
    auto sh=shades[g.level];float back=lane().back;if(g.x<sh.left||g.x>sh.right||fabsf(g.z-sh.z)>12)return false;
    // Segment from the guard's eye to the crouched player's shoulders, against the opaque counter.
    float y=back-73,t=(y-664)/(g.y-664),x=gx+(g.x-gx)*t,z=gz+100+(g.z+40-gz-100)*t;
    return t>=0&&t<=1&&x>sh.left+8&&x<sh.right-8&&z<sh.z+81;
}
float guardStart(){return g.level==2?4810.f:g.level==1?2208.f:640.f;}
bool phoneInRange(){return fabsf(g.guardX-g.x)<=420 && fabsf((g.level?0.f:-384.f)-g.z)<=130;}
void rotateObject(float dx,float dy){if(g.state==Found||g.state==Inventory||g.state==Exhibit){
    g.turn=remainderf(g.turn+dx,6.2831853f);g.tilt=remainderf(g.tilt+dy,6.2831853f);}}
void inspectionPose(){g.turn=-.21f;g.tilt=.12f;}
float blockedX(float oldX,float x,float lo,float hi){
    constexpr float radius=10.f;
    if(x>oldX&&oldX<=lo-radius+.01f&&x>lo-radius)return lo-radius;
    if(x<oldX&&oldX>=hi+radius-.01f&&x<hi+radius)return hi+radius;
    return x;
}
float ladder(){return serviceLadders[std::min(g.level,1)];}
float chest(){return g.level?3152.f:877.f;}
float npcPos(){return g.guardX;}
int npcDir(){return g.guardDir;}
void action(Motion m){if(g.motion!=m){g.motion=m;g.phase=0;}}
void start(int level){
    int equipped=level?g.selectedTool:0;g=Game();g.level=level;g.artifacts=std::min(level,2);g.selectedTool=equipped;g.state=Playing;
    if(level){g.x=level==2?3200:905;g.z=0;g.guardX=guardStart();}g.cpX=g.x;g.cpZ=g.z;g.camX=g.x+70;g.camZ=g.z+75;g.grace=1.2f;
}
void respawn(){
    g.route=MainHall;g.lowerView=0;g.x=g.cpX;g.z=g.cpZ;g.vz=g.speedX=g.alarm=g.land=0;g.grace=1.4f;
    g.pullTime=g.jumpBuffer=g.edgeGrace=0;
    g.onLadder=g.seen=g.hidden=g.launching=g.disguised=false;g.y=g.camY=640;g.travel=g.gateTimer=g.gateLift=0;g.grounded=true;
    g.interference=g.phoneCooldown=g.toolMessageTime=0;g.state=Playing;g.camX=g.x+70;g.camZ=g.z+75;
    g.guardAI=0;g.guardX=guardStart();g.guardDir=1;g.guardMotion=Walk;
    g.guardWait=g.guardMemory=g.vaultTime=0;action(Idle);
}
P rootAt(float frame){
    frame=clamp(frame,0.f,float(std::size(ledgeRoot)-1));int i=int(frame),j=std::min(i+1,int(std::size(ledgeRoot))-1);
    return {ledgeRoot[i].x+(ledgeRoot[j].x-ledgeRoot[i].x)*(frame-i),ledgeRoot[i].y+(ledgeRoot[j].y-ledgeRoot[i].y)*(frame-i)};
}
void beginPull(float endX,float endZ,float first,float duration){
    g.pullX=g.x;g.pullZ=g.z;g.ledgeX=endX;g.ledgeZ=endZ;g.pullFirst=first;g.pullTime=g.pullDuration=duration;
    g.vz=g.speedX=g.jumpBuffer=0;g.onLadder=g.grounded=g.launching=false;action(PullUp);g.phase=first/30.f;
}
bool catchLedge(int direction){
    if(!direction||g.y>=770||!g.launching||g.jumpAge<.08f||g.vz< -95)return false;
    for(const Deck& deck:decks){
        const float lip=direction>0?deck.left:deck.right;
        const float ahead=(lip-g.x)*direction,rise=deck.z-g.z;
        if(ahead<0||ahead>19||rise<8||rise>85||deck.right-deck.left<44)continue;
        g.dir=direction;beginPull(lip+direction*18,deck.z,clamp(14.f-rise*.10f,5.f,14.f),.70f);return true;
    }
    return false;
}
void pullOntoDeck(float dt){
    g.pullTime=std::max(0.f,g.pullTime-dt);float u=1-g.pullTime/g.pullDuration;
    float last=float(std::size(ledgeRoot)-1),frame=g.pullFirst+(last-g.pullFirst)*u;
    P a=rootAt(g.pullFirst),r=rootAt(frame),b=rootAt(last);
    g.x=g.pullX+(g.ledgeX-g.pullX)*(r.x-a.x)/(b.x-a.x);
    g.z=g.pullZ+(g.ledgeZ-g.pullZ)*(r.y-a.y)/(b.y-a.y);g.phase=frame/30;
    if(!g.pullTime){g.x=g.ledgeX;g.z=g.ledgeZ;g.grounded=true;g.land=0;g.grace=.65f;action(Idle);}
}
#include "StairRoute.inc"
#include "Opening.inc"
void step(float dt,int keys,int edges=-1){
    int pressed=edges<0?(keys&~g.prev):edges;g.prev=keys;
    if(g.state==Opening){advanceOpening(dt,pressed);return;}
    if(g.state==Exhibit){if(pressed&(32|64|128|2048))g.state=Playing;return;}
    if(g.state==Inventory){
        if(pressed&(128|2048)){g.state=g.inventoryReturn;return;}
        if(pressed&(1|8))g.entry=(g.entry+3)%4;
        if(pressed&(2|16))g.entry=(g.entry+1)%4;
        if(pressed&4096)g.entry=2;if(pressed&8192)g.entry=3;
        if(g.entry>=2&&(pressed&(32|64|4096|8192)))g.selectedTool=g.entry-2;
        return;
    }
    if((pressed&2048)&&(g.state==Playing||g.state==Paused||g.state==Found||g.state==Ending)){
        g.inventoryReturn=g.state;g.entry=g.state==Found?g.level:2+g.selectedTool;g.state=Inventory;inspectionPose();return;
    }
    if(g.state==Title||g.state==Ending){g.t+=dt;if(pressed&(64|32)){g=Game();g.state=Opening;g.camX=7410;g.camZ=85;g.prev=keys;}return;}
    if(g.state==Found){
        if(pressed&128)g.state=Playing;
        else if(pressed&(32|64)){start(g.level+1);g.prev=keys;}
        return;
    }
    if(g.state==Caught){g.t+=dt;if((pressed&(256|64|32))||g.t>2.4f)respawn();return;}
    if(pressed&128){g.state=g.state==Paused?Playing:Paused;return;}
    if(pressed&256){respawn();return;}if(g.state!=Playing)return;
    int dx=!!(keys&2)-!!(keys&1);bool low=keys&16;float oldX=g.x,oldGuard=g.guardX;
    g.phoneCooldown=std::max(0.f,g.phoneCooldown-dt);g.interference=std::max(0.f,g.interference-dt);
    g.toolMessageTime=std::max(0.f,g.toolMessageTime-dt);
    if(pressed&4096)g.selectedTool=0;if(pressed&8192)g.selectedTool=1;
    if(pressed&16384){
        if(g.selectedTool==1){g.disguised=!g.disguised;g.toolMessage=g.disguised?2:3;}
        else if(g.phoneCooldown>0)g.toolMessage=4;
        else if(!phoneInRange())g.toolMessage=5;
        else{g.interference=5;g.phoneCooldown=12;g.guardAI=0;g.guardMemory=0;g.alarm=0;g.toolMessage=1;}
        g.toolMessageTime=2;
    }
    g.jumpBuffer=(pressed&4)?.13f:std::max(0.f,g.jumpBuffer-dt);
    g.edgeGrace=g.grounded?.085f:std::max(0.f,g.edgeGrace-dt);
    g.t+=dt;g.phase+=dt;g.grace=std::max(0.f,g.grace-dt);
    bool usingStairs=walkMuseumStairs(dt,dx,keys,pressed);
    if(!usingStairs){
    const Lane& ln=lane();const bool wasOnBridge=g.travel>0;
    if(!g.travel&&atPortal()&&!(g.level<2&&g.y<700&&g.z<0&&fabsf(g.x-ladder())<47)&&((g.y<750&&(pressed&8))||(g.y>800&&(pressed&16)))){
        g.travel=1;g.fromY=g.y;g.toY=g.y<750?ln.back:640;g.speedX=0;
    }
    if(g.level==2){
        if((pressed&32)&&fabsf(g.x-4088)<75&&g.y>850)g.gateTimer=5.5f;
        g.gateTimer=std::max(0.f,g.gateTimer-dt);
        bool occupied=g.gateLift>=62&&g.y>850&&fabsf(g.x-4341)<19;
        g.gateLift=clamp(g.gateLift+((g.gateTimer>0||occupied)?150.f:-91.f)*dt,0.f,148.f);
        if((pressed&32)&&fabsf(g.x-5254)<82&&g.y<720){g.state=Ending;return;}
    }
    if(g.travel>0||wasOnBridge){
        float old=g.y;g.travel=std::max(0.f,g.travel-dt*.95f);
        float f=1-g.travel;g.y=g.fromY+(g.toY-g.fromY)*(f*f*(3-2*f));
        action(Walk);g.gaitCycle+=fabsf(g.y-old)/strideLength(Walk);
    }
    if(dx&&!g.onLadder&&!g.pullTime)g.dir=dx;
    float wall=ladder();
    if(!g.pullTime&&g.level<2&&g.y<700&&(keys&8)&&fabsf(g.x-wall)<47&&g.z<-.2f&&g.z>=-385){g.onLadder=true;g.grounded=false;g.x=wall-28;g.dir=1;}
    if(g.level<2&&g.y<700&&(pressed&16)&&g.grounded&&fabsf(g.z)<1&&fabsf(g.x-wall)<47){
        g.onLadder=true;g.grounded=false;g.x=wall-15;g.z=-1;g.speedX=0;g.dir=1;
    }
    if(g.level==1 && g.y<700 && !g.vaultTime && g.jumpBuffer>0 && dx && g.z>=-.8f && g.z<65 && ((dx>0 && g.x>=1960 && g.x<=2049)||(dx<0 && g.x>=2111 && g.x<=2200))){
        g.jumpBuffer=0;g.edgeGrace=0;g.vaultTime=.56f;g.vaultFrom=g.x;g.vaultTo=dx>0?2130:2030;g.grounded=false;g.launching=false;g.vz=0;action(Vault);
    }
    if(g.travel>0||wasOnBridge){}
    else if(g.pullTime>0){pullOntoDeck(dt);}
    else if(g.vaultTime>0){g.vaultTime=std::max(0.f,g.vaultTime-dt);float u=1-g.vaultTime/.56f;g.x=g.vaultFrom+(g.vaultTo-g.vaultFrom)*u;g.z=86*sinf(3.1415926f*u);if(!g.vaultTime){g.z=0;g.grounded=true;g.land=.13f;action(Land);}}
    else if(g.onLadder){
        g.vz=0;if(keys&8)g.z+=dt*180;else if(low)g.z-=dt*180;
        action((keys&(8|16))?Climb:Cling);
        if((keys&8)&&g.z>=ledgeRoot[0].y){beginPull(wall+40,0,0,1.5f);}
        if(g.z<=-384){g.z=-384;g.onLadder=false;g.grounded=true;}
        if((pressed&4)&&g.z<0){g.onLadder=false;g.vz=245;g.x-=28;g.jumpAge=.24f;}
    }else{
        bool sprint=dx&&(keys&512)&&!low&&g.grounded;
        float speed=(!g.grounded&&g.launching)?460.f:low?96.f:sprint?459.f:g.disguised?94.f:320.f;
        float target=dx*speed;
        if(!dx)g.speedX=0;
        else if(g.grounded){if(g.speedX*dx<0)g.speedX=0;g.speedX+=clamp(target-g.speedX,-1650.f*dt,1650.f*dt);}
        else g.speedX=target;
        float x=clamp(g.x+g.speedX*dt,g.level==2?3150.f:g.level?814.f:-1380.f,g.level==2?5440.f:g.level?3405.f:950.f);
        // The exhibition rail on the vault tag is solid from the upper walkway.
        if(g.y>800)x=clamp(x,ln.left+10,ln.right-10);
        if(g.y<760&&g.z>=-.8f&&g.z<63)x=blockedX(g.x,x,2048,2112);
        if(g.level==2&&g.y<770&&g.z<175)x=blockedX(g.x,x,3731,3743);
        if(g.level==2&&g.y>850&&g.z+(low?62:115)>g.gateLift)x=blockedX(g.x,x,4332,4351);
        // Capsule sides meet the physical riser on a return toward a higher deck.
        if(g.y<770)for(auto d:decks)if(d.z>g.z+4 && g.z+(low?62:115)>d.z-17)x=blockedX(g.x,x,d.left,d.right);

        if(g.disguised&&sprint&&fabsf(x-oldX)>.001f){g.disguised=false;g.toolMessage=6;g.toolMessageTime=2;}
        g.x=x;float before=g.z;
        if(g.grounded&&ground(g.x,g.z)<g.z-2){g.grounded=false;g.launching=false;}
        if(g.jumpBuffer>0&&(g.grounded||g.edgeGrace>0)){g.jumpBuffer=g.edgeGrace=0;g.grounded=false;g.launching=true;g.vz=135;g.jumpAge=0;g.land=0;action(dx?Launch:StillJump);}
        if(!g.grounded){
            g.jumpAge+=dt;
            if(!g.launching||g.jumpAge>.20f)g.vz-=(g.vz>0?600.f:500.f)*dt;
            g.z+=g.vz*dt;
            float floor=ground(g.x,before);
            if(g.vz<=0&&g.z<=floor){g.z=floor;g.vz=0;g.grounded=true;g.launching=false;g.land=.18f;action(dx?Land:RestLand);}
            else if(!catchLedge(dx)&&(g.jumpAge>.22f||g.vz<0))action(Float);
        }else if(g.land>0){g.land-=dt;}
        else{bool moving=fabsf(g.x-oldX)>.001f;
            action(low?(moving?Sneak:Crouch):(!moving?Idle:fabsf(g.speedX)<130?Walk:(keys&512)&&fabsf(g.speedX)>335?Sprint:Run));}
    }

    if(!g.level&&g.x>-760&&g.cpX<-1000){g.cpX=-792.f;g.cpZ=-384;}
    if(g.level==1&&g.x>2500&&g.cpX<2000){g.cpX=2500;g.cpZ=0;}
    if(g.level==2&&g.x>4570&&g.y<700){g.cpX=4570;g.cpZ=0;}
    }
    if(stride(g.motion).intervals)g.gaitCycle+=fabsf(g.x-oldX)/strideLength(g.motion);
    float npcZ=g.level?0:-384;
    float delta=(g.x-npcPos())*npcDir();
    g.nearShade=g.y>800&&g.x>shades[g.level].left&&g.x<shades[g.level].right;
    g.hidden=coverSight(npcPos(),npcZ,low);
    g.seen=g.route==MainHall&&!g.hidden&&!g.disguised&&g.interference<=0&&g.grace==0&&fabsf(npcZ-g.z)<89&&delta>-25&&delta<260&&fabsf(g.y-664)<330;
    g.alarm=clamp(g.alarm+dt*(g.seen?.86f:-1.25f),0.f,1.f);
    float lo=guardStart(),hi=lo+(g.level?72.f:148.f);
    if(g.seen){g.lastSeen=g.x;g.guardMemory=1.8f;if(g.alarm>=.72f)g.guardAI=2;else if(g.alarm>=.22f && !g.guardAI)g.guardAI=1;}
    else g.guardMemory=std::max(0.f,g.guardMemory-dt);
    if(g.guardAI && !g.guardMemory){g.guardAI=0;g.guardWait=.48f;g.guardDir=g.guardX>hi?-1:1;}
    g.guardMoving=false;
    if(g.disguised){g.guardAI=0;g.guardMemory=0;g.alarm=0;}
    if(g.interference>0){g.guardAI=0;g.guardMemory=0;}
    else if(g.guardAI){float d=g.lastSeen-g.guardX;
        if(fabsf(d)>5){g.guardDir=d>0?1:-1;g.guardX+=g.guardDir*std::min(fabsf(d),(g.guardAI==2?285.f:82.f)*dt);g.guardMoving=true;}
        if(g.route==MainHall && g.guardAI==2 && fabsf(g.y-664)<48 && !g.hidden && fabsf(g.z-npcZ)<58 && fabsf(g.x-g.guardX)<33){g.state=Caught;g.t=0;return;}
    }else if(g.guardWait>0)g.guardWait-=dt;
    else{float dest=g.guardDir>0?hi:lo;float d=dest-g.guardX;if(fabsf(d)<1){g.guardWait=.64f;g.guardDir=-g.guardDir;}
        else{g.guardX+=(d>0?1:-1)*std::min(fabsf(d),57.f*dt);g.guardMoving=true;}}
    g.guardMotion=g.guardMoving?(g.guardAI==2?Run:Walk):Idle;
    if(g.guardMoving)g.guardCycle+=fabsf(g.guardX-oldGuard)/strideLength(g.guardMotion);
    if(g.z<-620){respawn();return;}
    if(!g.pullTime&&g.grounded&&g.route==MainHall&&g.level<2&&(pressed&32)&&g.y<715&&fabsf(g.x-chest())<86&&fabsf(g.z)<18){g.artifacts=g.level+1;g.state=Found;inspectionPose();return;}
    if((pressed&32)&&!g.travel){int id=caseNear();if(id>=0){g.exhibitId=id;g.state=Exhibit;inspectionPose();return;}}
    float cutaway=g.route==LowerHall||(g.route==Crossing&&g.z==hallZ)?1.f:g.route==OnFlight?.42f*clamp((-430-g.z)/118.f,0.f,1.f):0.f;
    g.lowerView+=(cutaway-g.lowerView)*(1-expf(-dt*3.5f));
    g.camY+=(g.y-g.camY)*(1-expf(-dt*5));
    g.camX+=(g.x+g.dir*85-g.camX)*(1-expf(-dt*4.4f));g.camZ+=(g.z+72-g.camZ)*(1-expf(-dt*3.7f));
}
static int sw=1280,sh=720;static float sc=1,ox=0,oy=0;
Batch& group(int tex,int rgb=0xffffff,int a=255){
    if(batches.empty()||batches.back().tile||batches.back().tex!=tex||batches.back().rgb!=rgb||batches.back().alpha!=a)batches.push_back({tex,rgb,a,{}});
    return batches.back();
}
P screen(float x,float y){return {ox+x*sc,oy+y*sc};}
void quad(Batch& b,P a,P c,P d,P e,float u0=0,float v0=0,float u1=1,float v1=1){
    Vertex p[4]={{a,{u0,v0}},{c,{u1,v0}},{d,{u1,v1}},{e,{u0,v1}}};
    if(std::abs(a.y-c.y)<.01f && std::abs(c.x-d.x)<.01f && (b.alpha<255 || b.tex==9 || b.tex==10 || (b.tex>=4&&b.tex<=7)||b.tex==12||b.tex==13)){
        if(!b.tris.empty()){int tx=b.tex,co=b.rgb,al=b.alpha;batches.push_back({tx,co,al,{}});}
        auto& tile=batches.back();tile.tile=true;tile.tris.push_back({p[0],p[1],p[2]});tile.tris.push_back({p[0],p[2],p[3]});return;
    }
    b.tris.push_back({p[0],p[1],p[2]});b.tris.push_back({p[0],p[2],p[3]});
}
void rect(int tex,float x,float y,float w,float h,int rgb=0xffffff,int alpha=255,float u0=0,float v0=0,float u1=1,float v1=1){
    quad(group(tex,rgb,alpha),screen(x,y),screen(x+w,y),screen(x+w,y+h),screen(x,y+h),u0,v0,u1,v1);
}
#include "Gallery3D.inc"
#include "Sound.inc"
#include "MuseumUI.inc"
#include "ExhibitView.inc"
#include "Presentation.inc"
#define API extern "C" __declspec(dllexport) int __stdcall
API MoInit(){
    if(loaded)return (int)art.size();try{
        wchar_t path[1024];GetModuleFileNameW(module,path,1024);auto folder=fs::path(path).parent_path()/L"Art";
        std::ifstream f(folder/"museum.art",std::ios::binary);int n=integer(f,96);art.clear();
        for(int i=0;i<n;i++){Texture t;t.w=integer(f,4096);t.h=integer(f,4096);t.pixels.resize(t.w*t.h*4);read(f,t.pixels.data(),t.pixels.size());art.push_back(std::move(t));}
        hero=readModel(folder/"traveler.mesh");guide=readModel(folder/"attendant.mesh");gallery::configure(folder);if(!gallery::ready)throw std::runtime_error("renderer initialization");if(fs::exists(folder/"visitor.mesh"))gallery::visitor=readModel(folder/"visitor.mesh");gallery::loadStairSkins(folder);gallery::loadPeople(folder);audio::init(folder/"Sound");loaded=true;return n;
    }catch(...){art.clear();return 0;}
}
API MoImageSize(int i,int a){if(i<0||i>=(int)art.size())return 0;return a?art[i].h:art[i].w;}
API MoReadImage(int i,UArray<unsigned char>* o){if(i<0||i>=(int)art.size()||!o||!o->data||o->count!=(int)art[i].pixels.size()||o->capacity<o->count)return 0;memcpy(o->data,art[i].pixels.data(),o->count);return 1;}
static int demoShot=0,shotFrame=0;
API MoFrame(float dt,int keys,int w,int h){if(!loaded)return 0;sw=w;sh=h;
    int pressed=(keys>>16)&32767;keys&=32767;
    presentation::prepareInput();
    Game before=g;
    auto tick=[](float elapsed,int held,int edges){
        Game previous=g;
        if(edges&(1<<15))rotateObject(-.18f,0);if(edges&(1<<16))rotateObject(.18f,0);
        if(edges&(1<<17))rotateObject(0,-.18f);if(edges&(1<<18))rotateObject(0,.18f);
        step(elapsed,held,edges);
        if(previous.state!=g.state){
            interfaceUI::resetPointer();
            gallery::log("Game state "+std::to_string(previous.state)+" -> "+std::to_string(g.state));
        }
        audio::update(previous,edges,elapsed);
    };
    if(presentation::windowInputReady){
        keys=presentation::heldKeys;pressed=0;
        if(!demoShot)for(auto press:presentation::keyPresses)tick(0,press.held,press.action);
        presentation::keyPresses.clear();
    }
    interfaceUI::applyMouse(pressed);
    if(demoShot){dt=1.f/60;keys=demoShot==6?0:2;if(demoShot==3&&shotFrame==7){keys|=4;pressed|=4;}shotFrame++;}
    int n=std::max(1,int(ceilf(dt*120)));
    for(int i=0;i<n;i++)tick(dt/n,keys|(i==0?pressed:0),i==0?pressed:0);
    float yaw=!!(keys&(1<<16))-!!(keys&(1<<15)),pitch=!!(keys&(1<<18))-!!(keys&(1<<17));
    if(yaw||pitch)rotateObject(yaw*dt*1.6f,pitch*dt*1.6f);
    g.prev=keys;gallery::particles(dt,before);render();
    return (int)batches.size();}
API MoPresent(int w,int h){return presentation::show(w,h);}
API MoPointer(int event,float dx,float dy){if(!presentation::windowInputReady)interfaceUI::mouse(event,dx,dy);return 1;}
API MoRotate(float x,float y){if(!presentation::windowInputReady)rotateObject(x,y);return exhibit::item()>=0;}
API MoSnapshot(){return presentation::snapshot();}
API MoInspect(int field){
    switch(field){
    case 0:return g.state;case 1:return int(g.x);case 2:return g.motion;
    case 3:return g.selectedTool;case 4:return g.disguised;case 5:return g.interference>0;
    case 6:return g.artifacts;case 7:return g.grounded;case 8:return g.entry;
    case 9:return audio::audible(13);case 10:return audio::audible(12);
    case 11:{UINT n=0;if(presentation::swap)presentation::swap->GetLastPresentCount(&n);return n;}
    case 20:return int(interfaceUI::cursor.x);case 21:return int(interfaceUI::cursor.y);
    case 16:return int(g.z);case 17:return int(g.tilt*100);case 18:return int(audio::mute);case 19:return int(g.pullTime>0);
    case 13:return int(g.turn*100);case 14:return int(g.y);case 15:return exhibit::item();
    case 12:return presentation::parent && !presentation::ownsFocus();
    }return -1;
}
API MoWorld(int w,int h,UArray<unsigned char>* out){return out && w>0 && h>0 && w<=1920 && h<=1080 && out->capacity>=out->count && gallery::frame(w,h,out->data,out->count);}
API MoShutdown(){
    if(!loaded)return 0;
    audio::shutdown();
    exhibit::shutdown();presentation::shutdown();gallery::shutdown();loaded=false;return 1;
}
API MoBatchInfo(int i,int f){if(i<0||i>=(int)batches.size())return 0;auto& b=batches[i];return f==0?(int)b.tris.size():f==1?b.tex:f==2?b.rgb:f==3?b.alpha:b.tile;}
API MoDraw(int i,UArray<Tri>* out){if(i<0||i>=(int)batches.size()||!out||!out->data||out->count!=(int)batches[i].tris.size()||out->capacity<out->count)return 0;memcpy(out->data,batches[i].tris.data(),sizeof(Tri)*out->count);return 1;}
// Diagnostics use only this instance's own Windows message target and the same client coordinates as play.
API MoWindowEvent(int vk,int event,int x,int y){
    HWND parent=presentation::parent;if(!parent)return 0;
    HWND window=GetFocus();if(!window||GetAncestor(window,GA_ROOT)!=parent)window=parent;
    if(vk==VK_LBUTTON){
        RECT r={};GetClientRect(parent,&r);float scale=std::min(r.right/1280.f,r.bottom/720.f);
        POINT p={long(lround((r.right-1280*scale)*.5+x*scale)),long(lround((r.bottom-720*scale)*.5+y*scale))};
        if(window!=parent)MapWindowPoints(parent,window,&p,1);
        UINT msg=event==1?WM_LBUTTONDOWN:event==2?WM_LBUTTONUP:WM_MOUSEMOVE;
        SendMessageW(window,msg,event==1?MK_LBUTTON:0,MAKELPARAM(p.x,p.y));
    }else{
        UINT scan=MapVirtualKeyW(vk,MAPVK_VK_TO_VSC_EX);
        LPARAM l=1|((scan&255)<<16);if(scan&0xff00)l|=1u<<24;
        if(event==3)l|=1u<<30;if(event==2)l|=0xc0000000u;
        SendMessageW(window,event==2?WM_KEYUP:WM_KEYDOWN,vk,l);
    }
    return 1;
}
#include "VerifyControls.inc"
API MoTest(int mode){
    if(mode==70)return verifyControls();
    if(mode>=30&&mode<=37){
        if(!presentation::parent)return 0;
        // Only the test copy's own viewport receives these messages.
        static const UINT vk[]={VK_RETURN,'A','D',VK_TAB};UINT key=vk[(mode-30)/2];
        HWND target=GetFocus();if(!target||GetAncestor(target,GA_ROOT)!=presentation::parent)target=presentation::parent;
        bool up=(mode&1)!=0;LPARAM data=1|(MapVirtualKeyW(key,MAPVK_VK_TO_VSC)<<16);
        if(up)data|=LPARAM(0xc0000000UL);
        return PostMessageW(target,up?WM_KEYUP:WM_KEYDOWN,key,data)!=0;
    }

    if(mode==72){
        for(auto t:interfaceUI::controls)if(t.action==32){return MoWindowEvent(1,0,int(t.x+t.w*.5f),int(t.y+t.h*.5f));}
        return 0;
    }
    if(mode==20){demoShot=0;start(0);g.x=-410;g.z=-384;g.camX=-354;g.camZ=-308;return 1;}
    if(mode==17){g.x=-930;g.z=-384;g.camX=-850;g.camZ=-310;return 1;}
    if(mode==12){demoShot=0;start(0);g.x=609;g.y=g.camY=876;g.z=-384;g.camX=670;g.camZ=-305;g.grace=0;step(.016f,16);return 1;}
    if(mode==13){demoShot=0;start(2);g.x=4110;g.y=g.camY=942;g.z=0;g.camX=4160;g.camZ=74;return 1;}
    if(mode==18){
        Game save=g;start(0);g.x=739;g.z=-384;g.grace=0;const float dt=1.f/120;
        for(int i=0;i<40;i++)step(dt,0);bool alerted=g.seen&&g.guardAI!=0;step(dt,8);
        for(int j=0;j<130;j++)step(dt,0);
        bool crossed=g.y>850;for(int j=0;j<100&&g.x>709;j++)step(dt,1);
        const float coverCenter=(shades[0].left+shades[0].right)*.5f;
        for(int j=0;j<300&&g.x>coverCenter;j++)step(dt,1|16);
        for(int j=0;j<450;j++)step(dt,16);
        bool escaped=g.hidden&&!g.seen&&g.guardAI==0&&g.state==Playing;
        step(dt,0);bool unhidden=!g.hidden;
        gallery::log("Alert cover recovery "+std::to_string(alerted)+std::to_string(crossed)+std::to_string(escaped)+std::to_string(unhidden)+" x "+std::to_string(g.x)+" y "+std::to_string(g.y)+" ai "+std::to_string(g.guardAI));
        g=save;return alerted&&crossed&&escaped&&unhidden;
    }
    if(mode==19){demoShot=0;start(1);g.x=2815;g.z=0;g.camX=g.x+65;g.camZ=72;return 1;}
    if(mode==14){demoShot=0;start(0);g.x=-410;g.z=-384;g.camX=-400;g.camZ=-305;return 1;}
    if(mode==15){demoShot=0;start(1);g.x=chest();g.z=0;return 1;}
    if(mode==16){
        Game old=g;start(2);g.x=4300;g.y=942;g.z=0;
        for(int j=0;j<180;j++)step(1.f/120,2);
        bool gate=g.x<4332&&g.x>4315;g.x=3520;g.y=640;g.z=0;g.prev=0;
        step(1.f/120,8);for(int j=0;j<150;j++)step(1.f/120,0);
        bool depth=fabsf(g.y-942)<.1f;g.x=4088;step(1.f/120,32);
        for(int j=0;j<180;j++)step(1.f/120,2);
        bool open=g.x>4352;gallery::log("Gate test "+std::to_string(gate)+std::to_string(depth)+std::to_string(open));g=old;return gate&&depth&&open;
    }
    if(mode==11){demoShot=0;start(0);g.x=-930;g.z=-384;g.camX=g.x+75;g.camZ=g.z+72;return 1;}
    if(mode==10){
        Game save=g;start(0);const float dt=1.f/120;
        step(dt,16384);bool range=g.toolMessage==5&&!g.phoneCooldown;
        g.x=g.guardX+60;g.z=-384;g.grace=0;step(dt,0);step(dt,16384);
        float stoppedAt=g.guardX;for(int i=0;i<580;i++)step(dt,0);
        bool frozen=g.guardX==stoppedAt&&!g.seen&&g.state==Playing&&g.interference>0;
        step(dt,16384);bool cooling=g.toolMessage==4;
        g.x=-400;for(int i=0;i<950;i++)step(dt,0);
        bool resumed=g.guardX!=stoppedAt&&g.interference==0&&g.phoneCooldown==0;
        g.x=g.guardX+50;step(dt,8192|16384);for(int i=0;i<320;i++)step(dt,0);
        bool passes=g.disguised&&!g.seen&&g.alarm==0&&g.state==Playing;
        step(dt,16384);bool removes=!g.disguised;g=save;
        return range&&frozen&&cooling&&resumed&&passes&&removes;
    }
    if(mode==7){demoShot=0;start(0);g.x=g.guardX+65;g.z=-384;g.camX=g.x+40;g.camZ=-307;return 1;}
    if(mode==8){demoShot=0;g=Game();return 1;}
    if(mode==9){demoShot=0;start(0);g.x=chest();g.z=0;return 1;}
    if(mode==5){
        Game save=g;start(0);g.x=g.guardX+65;g.z=-384;g.grace=0;
        bool alerted=false;for(int i=0;i<500&&g.state==Playing;i++){step(1.f/120,0);alerted|=g.guardAI!=0;}
        bool caught=g.state==Caught;step(1.f/120,256);bool retry=g.state==Playing&&g.x==g.cpX;
        start(0);g.x=657;g.z=-384;g.grace=0;g.y=876;
        for(int i=0;i<480;i++)step(1.f/120,16);
        bool hidden=g.state==Playing&&g.hidden&&!g.seen;g=save;return alerted&&caught&&retry&&hidden;
    }
    if(mode==6){demoShot=6;shotFrame=0;start(0);g.x=747;g.z=-384;g.grace=0;g.camX=756;g.camZ=-305;return 1;}
    if(mode==2){demoShot=2;shotFrame=0;start(0);g.x=-815;g.z=-384;g.camX=-730;g.camZ=-310;return 1;}
    if(mode==3){demoShot=3;shotFrame=0;start(1);g.x=1950;g.z=0;g.grounded=true;g.camX=2040;g.camZ=73;return 1;}
    Game old=g;start(0);float dt=1/120.f;bool jump=false,climb=false,entered=false,returned=false;
    step(dt,8192|16384);step(dt,0);
    for(int i=0;i<16000 && g.state==Playing;i++){int keys=2;
        if(g.x>-775&&g.x<-765&&!jump){keys|=4;jump=true;}
        if(g.x>290&&!entered&&g.grounded){keys=8;entered=true;}
        if(g.y>850&&g.x<718)keys=2|16;
        if(g.y>850&&g.x>731&&!returned&&!g.travel){keys=16;returned=true;}
        if(fabsf(g.x-ladder())<38&&g.z<0){keys=8;climb=true;}
        if(fabsf(g.x-chest())<20&&g.z>-.5)keys=32;
        step(dt,keys);
    }
    bool first=g.state==Found&&jump&&climb&&entered&&returned;
    gallery::log("Route atrium "+std::to_string(first)+" x "+std::to_string(g.x)+" y "+std::to_string(g.y)+" z "+std::to_string(g.z));
    step(dt,0);step(dt,32);step(dt,0);step(dt,8192|16384);step(dt,0);
    bool vault=false;
    for(int i=0;i<16000&&g.state==Playing;i++){
        int keys=2;if(g.x>1967&&g.x<1980&&g.grounded)keys|=4;
        if(fabsf(g.x-ladder())<39&&g.z<-.5)keys=8;
        if(fabsf(g.x-chest())<20&&g.z>-.5)keys=32;
        step(dt,keys);vault|=g.motion==Vault;
    }
    bool second=g.state==Found&&vault;
    gallery::log("Route upper "+std::to_string(second)+" x "+std::to_string(g.x)+" z "+std::to_string(g.z));
    step(dt,0);step(dt,32);step(dt,0);step(dt,8192|16384);step(dt,0);
    bool crossed=false,back=false,opened=false;
    for(int i=0;i<14000&&g.state==Playing;i++){int k=2;
        if(g.x>3499&&!crossed){k=8;crossed=true;}
        if(g.x>4060&&!opened&&g.y>900){k=32;opened=true;}
        if(g.x>4525&&g.y>900&&!back){k=16;back=true;}
        if(g.x>5220&&g.y<700)k=32;
        step(dt,k);
    }
    bool end=g.state==Ending&&g.artifacts==2&&crossed&&back&&opened;
    gallery::log("Route return "+std::to_string(end)+" x "+std::to_string(g.x)+" y "+std::to_string(g.y));
    g=old;return first&&second&&end;
}
