void openingActor(){
    float t=g.t;int shot=filmShot(t);
    if(shot==4){character(hero,49,Idle,t-20,-1312,640,-208,.10f);return;}
    if(shot==3)return;
    float u=clamp(t/5.65f,0.f,1.f),d=210*u;
    float x=7190+d,y=727;
    if(shot>=1){float v=clamp((t-6)/2.6f,0.f,1.f);x=7400+19*eased(v);y+=28*eased(v);}
    float yaw=.05f+1.23f*eased(clamp((t-4.8f)/2.7f,0.f,1.f));
    if(shot==2){float v=eased(clamp((t-12.3f)/3.6f,0.f,1.f));x+=18*v;y+=124*v;}
    float pull=shot==2?eased(clamp((t-12.1f)/3.7f,0.f,1.f)):0;
    bool walking=t<5.7f;character(prologue,48,walking?Walk:Idle,walking?strideTime(Walk,d/strideLength(Walk)):t,x,y,61*pull,yaw+.62f*pull,1-.65f*pull);
}
void cinematicCamera(SceneCamera& c,int w,int h){
    float t=g.t,fr=.60f;int shot=filmShot(t);
    if(shot==0){float v=clamp(t/6.f,0.f,1.f);c.eye=XMVectorSet(7130+v*169,279+v*55,124-v*9,1);c.target=XMVectorSet(7315+v*116,795,77+v*7,1);}
    if(shot==0){if(t>=3.72f&&t<5.32f){
        float x=7190+210*t/5.65f;c.eye=XMVectorSet(x-17,607,17,1);c.target=XMVectorSet(x+9,727,14,1);fr=.48f;
    }}
    else if(shot==1&&t<8.85f){
        float u=eased(clamp((t-6)/2.6f,0.f,1.f));c.eye=XMVectorSet(7477+15*u,809+17*u,114+3*u,1);
        c.target=XMVectorSet(7400+19*u,727+28*u,96,1);fr=.59f;
    }
    else if(shot==1){float v=eased((t-6)/5);c.eye=XMVectorSet(7358+v*14,609+v*20,128+v*3,1);c.target=XMVectorSet(7445+v*10,869,111,1);fr=.67f;}
    else if(shot==2){float v=eased((t-11)/5);c.eye=XMVectorSet(7301+v*136,600+v*234,111+v*10,1);c.target=XMVectorSet(7432+v*22,852+v*37,115,1);fr=.68f-v*.15f;}
    else if(shot==3){float v=(t-16)/4;c.eye=XMVectorSet(7370+v*55,947+v*135,78+v*20,1);c.target=XMVectorSet(7510,1660,132,1);fr=.60f;}
    else{float v=eased(clamp((t-20)/8,0.f,1.f));c.eye=XMVectorSet(-1370-70*v,390-470*v,-119+148*v,1);c.target=XMVectorSet(-1300+32*v,644,-139+21*v,1);fr=.58f;}
    c.up=XMVectorSet(0,0,1,0);c.projection=XMMatrixPerspectiveFovRH(fr,float(w)/h,4,8000);c.vp=XMMatrixLookAtRH(c.eye,c.target,c.up)*c.projection;
}
