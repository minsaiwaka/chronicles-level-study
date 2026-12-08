constexpr float filmLength=28.f;
int filmShot(float t){return t<6?0:t<11?1:t<16?2:t<20?3:4;}
void advanceOpening(float dt,int pressed){
    g.t+=dt;
    if(g.t>=filmLength||((pressed&(4|32|64|128))&&g.t>.001f)){int held=g.prev;start(0);g.prev=held;return;}
    int shot=filmShot(g.t);
    g.camX=shot<3?7410.f:shot==3?7460.f:-1312.f;g.camZ=shot<4?85.f:-133.f;
}
