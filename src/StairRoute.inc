constexpr float hallZ=-548, hallY=677;
float head(const Stair& s){return s.first+s.tread*s.count+26;}
float toe(const Stair& s){return s.first-24;}
float riser(const Stair& s){return (s.top-hallZ)/s.count;}
float treadZ(const Stair& s,float x){return hallZ+clamp(floorf((x-s.first)/s.tread)+1,0.f,s.count)*riser(s);}
float eased(float t){return t*t*(3-2*t);}
int nearbyFlight(){
    if(!g.grounded||g.travel||g.onLadder||g.pullTime||g.vaultTime)return -1;
    for(int i=0;i<int(std::size(stairs));i++){
        const auto &s=stairs[i];if(int(s.chapter)!=g.level)continue;
        if(g.route==MainHall&&fabsf(g.y-640)<2&&fabsf(g.z-s.top)<2&&fabsf(g.x-head(s))<=29)return i;
        if(g.route==LowerHall&&fabsf(g.x-toe(s))<=34)return i;
    }return -1;
}
void crossLanding(int id,Route dest,float x,float y){
    g.flight=id;g.route=Crossing;g.destination=dest;g.crossT=0;
    g.crossX=g.x;g.crossY=g.y;g.dockX=x;g.dockY=y;
    g.vz=g.speedX=g.land=g.jumpBuffer=g.edgeGrace=0;g.grounded=true;
}
bool walkMuseumStairs(float dt,int dx,int keys,int pressed){
    if(g.route==MainHall||g.route==LowerHall){
        int id=nearbyFlight();
        if(id>=0&&(pressed&16)){
            const auto& s=stairs[id];crossLanding(id,OnFlight,g.route==MainHall?head(s):toe(s),s.y);
        }else if(g.route==MainHall)return false;
    }
    const auto &s=stairs[g.flight];
    if(g.route==OnFlight&&(pressed&8)){
        if(g.x>=head(s)-13)crossLanding(g.flight,MainHall,head(s),640);
        else if(g.x<=toe(s)+13)crossLanding(g.flight,LowerHall,toe(s),hallY);
    }
    if(g.route==Crossing){
        float oldY=g.y;g.crossT=std::min(1.f,g.crossT+dt*130/std::max(55.f,hypotf(g.dockX-g.crossX,g.dockY-g.crossY)));
        float u=eased(g.crossT);g.x=g.crossX+u*(g.dockX-g.crossX);g.y=g.crossY+u*(g.dockY-g.crossY);
        g.gaitCycle+=fabsf(g.y-oldY)/strideLength(Walk);action(Walk);
        if(g.crossT>=1){g.route=g.destination;action(Idle);}return true;
    }
    if(g.route==LowerHall){
        bool sprint=dx&&(keys&512);
        if(sprint&&g.disguised){g.disguised=false;g.toolMessage=6;g.toolMessageTime=2;}
        float speed=sprint?365.f:g.disguised?94.f:189.f;
        auto bounds=lowerBounds[g.level];g.x=clamp(g.x+dx*dt*speed,bounds.left,bounds.right);
        if(dx)g.dir=dx;g.speedX=dx*speed;action(!dx?Idle:sprint?Sprint:speed>130?Run:Walk);
        return true;
    }
    // Finish the current half-stride when movement is released, so both feet settle on stone.
    float target=dx>0?head(s):dx<0?toe(s):clamp(s.first+roundf((g.x-s.first)/s.tread)*s.tread,toe(s),head(s));
    if(!dx&&(g.x==head(s)||g.x==toe(s)))target=g.x;
    float delta=clamp(target-g.x,-dt*76.f,dt*76.f);g.x+=delta;
    if(dx)g.dir=dx;g.speedX=dt>0?delta/dt:0;
    float phase=(g.x-s.first)/s.tread;
    g.z=hallZ+clamp(phase+.5f,0.f,s.count)*riser(s);
    action(fabsf(delta)>.0001f?Walk:Idle);g.jumpBuffer=g.edgeGrace=0;
    return true;
}
struct ShoeTarget{float x,z,lift;};
ShoeTarget stairFoot(const Stair& s,int side){
    float pos=(g.x-s.first)/s.tread;int slot=int(floorf(pos));float u=pos-slot;
    bool planted=(slot%2+2)%2==side;
    auto center=[&](int i){return s.first+(i+.5f)*s.tread;};
    float a=center(slot-1),b=center(slot+1),u2=eased(u);
    if(planted){float x=center(slot);return {x,treadZ(s,x),0};}
    float lift=15.f*sinf(3.14159265f*u);
    return {a+(b-a)*u2,treadZ(s,a)+(treadZ(s,b)-treadZ(s,a))*u2+lift,lift};
}
