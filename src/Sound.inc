#include <xaudio2.h>
#include <atomic>
#pragma comment(lib,"xaudio2.lib")
namespace audio {
struct Sound {WAVEFORMATEX format{};vector<BYTE> pcm;IXAudio2SourceVoice* voice=nullptr;};
static std::array<Sound,14> sounds;
static const char* ids[]={"stone0","stone1","stone2","wood0","wood1","wood2","leap","land","rung","latch","radio","relic","room","title"};
static IXAudio2* engine=nullptr;
static IXAudio2MasteringVoice* master=nullptr;
static std::atomic<bool> invalid{false};
struct DeviceEvents:IXAudio2EngineCallback{
    void STDMETHODCALLTYPE OnProcessingPassStart() override{}
    void STDMETHODCALLTYPE OnProcessingPassEnd() override{}
    void STDMETHODCALLTYPE OnCriticalError(HRESULT) override{invalid.store(true);}
};
static DeviceEvents events;
static bool mute=false,registered=false;
static int stepIndex=0;
static float roomMix=0,retry=0;
bool loadWave(fs::path path,Sound& s){
    std::ifstream f(path,std::ios::binary);char tag[4];UINT32 size;
    if(!f.read(tag,4)||memcmp(tag,"RIFF",4)||!f.read((char*)&size,4)||!f.read(tag,4)||memcmp(tag,"WAVE",4))return false;
    while(f.read(tag,4)&&f.read((char*)&size,4)){
        auto next=f.tellg()+std::streamoff(size+(size&1));
        if(!memcmp(tag,"fmt ",4)&&size>=16){if(!f.read((char*)&s.format,16))return false;}
        if(!memcmp(tag,"data",4)){
            if(!size||size>32*1024*1024)return false;
            s.pcm.resize(size);if(!f.read((char*)s.pcm.data(),size)){s.pcm.clear();return false;}
        }
        f.seekg(next);
    }
    return s.format.wFormatTag==WAVE_FORMAT_PCM&&s.format.nChannels==2&&s.format.wBitsPerSample==16&&!s.pcm.empty();
}
float roomGain(){return 1.3f*sinf(roomMix*1.5707963f);}
float scoreGain(){return .27f+.65f*cosf(roomMix*1.5707963f);}
void shutdown(){
    if(engine){engine->StopEngine();if(registered)engine->UnregisterForCallbacks(&events);}
    registered=false;
    for(auto& s:sounds)if(s.voice){s.voice->DestroyVoice();s.voice=nullptr;}
    if(master){master->DestroyVoice();master=nullptr;}
    if(engine){engine->Release();engine=nullptr;}
}
void submit(int id,float volume,float pan=0,bool loop=false){
    auto& s=sounds[id];if(!s.voice)return;
    auto v=s.voice;v->Stop();v->FlushSourceBuffers();v->SetVolume(volume);
    float channels[]={1-std::max(0.f,pan),1+std::min(0.f,pan)};v->SetChannelVolumes(2,channels);
    XAUDIO2_BUFFER b{};b.Flags=XAUDIO2_END_OF_STREAM;b.pAudioData=s.pcm.data();b.AudioBytes=UINT32(s.pcm.size());b.LoopCount=loop?XAUDIO2_LOOP_INFINITE:0;
    if(SUCCEEDED(v->SubmitSourceBuffer(&b)))v->Start();
}
bool openDevice(){
    invalid=false;
    HRESULT hr=XAudio2Create(&engine,0);
    if(SUCCEEDED(hr)){hr=engine->RegisterForCallbacks(&events);registered=SUCCEEDED(hr);}
    if(SUCCEEDED(hr))hr=engine->CreateMasteringVoice(&master,XAUDIO2_DEFAULT_CHANNELS,XAUDIO2_DEFAULT_SAMPLERATE,0,nullptr,nullptr,AudioCategory_GameMedia);
    if(SUCCEEDED(hr))for(auto& s:sounds){
        if(s.pcm.empty())continue;
        hr=engine->CreateSourceVoice(&s.voice,&s.format);if(FAILED(hr))break;
    }
    if(FAILED(hr)){gallery::log("Audio device open failed "+std::to_string(long(hr)));shutdown();return false;}
    master->SetVolume(mute?0.f:1.f);submit(12,roomGain(),0,true);submit(13,scoreGain(),0,true);
    gallery::log("XAudio2 default output ready, voices "+std::to_string(std::count_if(sounds.begin(),sounds.end(),[](const Sound& s){return s.voice!=nullptr;})));
    return true;
}
void init(fs::path dir){
    for(size_t i=0;i<sounds.size();i++)if(!loadWave(dir/(std::string(ids[i])+".wav"),sounds[i]))gallery::log(std::string("Missing audio: ")+ids[i]);
    roomMix=0;retry=2;mute=false;openDevice();
}
bool audible(int id){
    if(mute||!sounds[id].voice)return false;
    XAUDIO2_VOICE_STATE state{};sounds[id].voice->GetState(&state);float v=0;sounds[id].voice->GetVolume(&v);
    return state.BuffersQueued&&v>.015f;
}
void play(int id,int level,int pan=0){submit(id,powf(10.f,level/2000.f),clamp(pan/1500.f,-.8f,.8f));}
void update(const Game& before,int edges,float dt){
    if(edges&1024){mute=!mute;if(master)master->SetVolume(mute?0.f:1.f);}
    if(invalid.exchange(false)){shutdown();retry=0;}
    if(!engine){retry-=dt;if(retry<=0){retry=2;openDevice();}return;}
    State view=g.state==Inventory?g.inventoryReturn:g.state;
    float next=clamp(roomMix+(view==Title||view==Ending?-dt:dt)/1.4f,0.f,1.f);
    if(next!=roomMix){roomMix=next;if(sounds[12].voice)sounds[12].voice->SetVolume(roomGain());if(sounds[13].voice)sounds[13].voice->SetVolume(scoreGain());}
    if(before.state!=Exhibit&&g.state==Exhibit)play(9,-650);
    if(before.state!=Found&&g.state==Found){play(9,-120);play(11,-230);}
    if(before.state!=Ending&&g.state==Ending)play(11,-160);
    if(g.state==Opening&&before.state==Opening){
        if(g.t<5.7f&&int(g.t*1.8f)!=int(before.t*1.8f))play(stepIndex++%3,-650);
        if(before.t<11.55f&&g.t>=11.55f)play(11,-620);
        if(before.t<15.3f&&g.t>=15.3f)play(6,-460);
        if(before.t<20.3f&&g.t>=20.3f)play(7,-550);
    }
    if(g.state!=Playing)return;
    if(g.interference>before.interference||before.disguised!=g.disguised)play(10,-450);
    if(!before.seen&&g.seen)play(10,-570,clamp(int((npcPos()-g.x)*2),-900,900));
    if((g.motion==Launch||g.motion==StillJump)&&g.motion!=before.motion)play(6,-160);
    if(!before.grounded&&g.grounded&&!before.onLadder)play(7,-150);
    if((g.onLadder||g.pullTime>0)&&int((g.z+400)/36)!=int((before.z+400)/36))play(8,-470);
    bool stairContact=g.route==OnFlight&&before.route==OnFlight&&floorf((g.x-stairs[g.flight].first)/stairs[g.flight].tread)!=floorf((before.x-stairs[g.flight].first)/stairs[g.flight].tread);
    if(stairContact)play(stepIndex++%3,-380);
    if(g.route!=OnFlight&&g.grounded&&stride(g.motion).intervals&&int(g.gaitCycle*2)!=int(before.gaitCycle*2))
        play((g.z>=-.1f?3:0)+(stepIndex++%3),g.motion==Sneak?-1080:g.motion==Walk?-420:-210);
    if(g.guardMoving&&int(g.guardCycle*2)!=int(before.guardCycle*2)&&fabsf(npcPos()-g.x)<420){
        int pan=int((npcPos()-g.x)*3);play((g.level?3:0)+((stepIndex+2)%3),-1400-int(fabsf(npcPos()-g.x)*3),pan);
    }
}
}
