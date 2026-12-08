"""Synthesize the looping title score."""
import numpy as np
from scipy import signal
from scipy.io import wavfile
from paths import OUT as ART
OUT=ART/'Sound'
R=24000;beat=60/58;bars=16;length=round(bars*4*beat*R)
rng=np.random.default_rng(2057)
mix=np.zeros((length,2))
def note(instrument,midi,start,beats,gain,pan=.0,slide=0):
    span=beats*beat;t=np.arange(round((span+(1.65 if instrument=='qin' else .48))*R))/R
    freq=440*2**((midi-69)/12);breath=min(.23,span*.23)
    if instrument=='qin':
        phase=2*np.pi*freq*t+.10*np.sin(2*np.pi*3.9*t)*np.minimum(1,t/.5)
        body=np.zeros_like(t);pluck=.19+.075*rng.random()
        for k in range(1,14):
            body+=np.sin(k*phase*(1+.00009*k*k))*np.sin(k*np.pi*pluck)/(k**1.22)*np.exp(-t*(1.12+.31*k))
        body*=np.minimum(1,t/.008)*np.exp(-np.maximum(t-span,0)*1.8)
    else:
        vib=.0038 if instrument=='bow' else .0015
        bend=slide*2**(-t/.10)
        f=freq*2**(bend/12)*(1+vib*np.minimum(1,t/.52)*np.sin(2*np.pi*(4.7 if instrument=='bow' else 4.0)*t))
        ph=2*np.pi*np.cumsum(f)/R
        if instrument=='xiao':
            air=signal.sosfilt(signal.butter(2,[650,2250],fs=R,btype='bandpass',output='sos'),rng.normal(size=len(t)))
            body=np.sin(ph)+.135*np.sin(2*ph+.24)+.135*np.sin(3*ph)+.036*np.sin(5*ph)+air*(.07+.13*np.exp(-t*14))
        elif instrument=='bow':
            body=sum(np.sin(k*ph+.12*k)*(.88 if k==2 else 1)/(k**1.54) for k in range(1,10))
            body*=.88+.12*np.cos(t*3.1)
        else:
            body=np.sin(ph)+.23*np.sin(2*ph)+.12*np.sin(3*ph)+.055*np.sin(4*ph)
        body*=np.sin(np.pi/2*np.minimum(1,t/breath))**2*np.exp(-np.maximum(t-span,0)*10)
    st=round(start*beat*R);idx=(st+np.arange(len(t)))%length
    mix[idx,0]+=body*gain*np.sqrt((1-pan)*.5);mix[idx,1]+=body*gain*np.sqrt((1+pan)*.5)
# Two breathing melodic phrases, answered an octave lower by bowed strings.
phrases=[
 [(0,69,1.3),(1.6,71,.6),(2.45,74,1.3)],[(.15,76,.7),(1.08,74,2.0)],
 [(.0,71,1.38),(1.65,69,.63),(2.72,66,1.0)],[(.04,64,1.3),(1.8,62,1.7)],
 [(.28,66,1.0),(1.65,69,.72),(2.53,71,1.02)],[(.0,74,1.75),(2.23,71,1.2)],
 [(.2,69,1.16),(1.74,66,1.3)],[(.2,64,.82),(1.46,62,1.98)],
 [(.38,74,1.2),(2.0,76,.78),(2.95,78,.76)],[(.12,81,1.65),(2.16,78,1.13)],
 [(.0,76,.72),(.95,74,1.2),(2.52,71,1.13)],[(.0,69,2.58)],
 [(.23,66,.8),(1.33,69,1.24),(2.93,71,.76)],[(.08,74,1.7),(2.41,69,1.2)],
 [(.10,66,1.0),(1.66,64,1.42)],[(.05,62,2.9)]]
basses=[50,47,43,50,47,43,45,50,50,47,43,45,47,43,45,50]
for bar,line in enumerate(phrases):
    b=bar*4;base=basses[bar]
    for i,(delay,pitch,dur) in enumerate(line):
        lead='bow' if 4<=bar<8 or bar>=14 else 'xiao'
        note(lead,pitch-(12 if lead=='bow' else 0),b+delay,dur,.205 if lead=='xiao' else .185,-.18 if lead=='xiao' else .17,-.33 if i==0 else -.08)
    for off,p,g in [(0,base,.24),(1.48,base+7,.13),(2.27,base+12,.18),(3.53,base+19,.085)]:
        if bar%4==3 and off>2:continue
        note('qin',p,b+off,1.75,g,-.30+.08*(off>1))
    note('sheng',base-12,b+.12,3.56,.076,.06)
    note('sheng',base+7,b+.43,3.05,.043,.30)
    if bar%4==1 or bar%4==3:
        note('bow',base+12,b+.60,2.65,.084,.42,-.18)
# Circular early reflections and late tail preserve the musical decay across the loop point.
dry=mix.copy()
for ms,lg,rg in [(31,.12,.06),(49,.055,.12),(78,.075,.04),(119,.031,.063),(182,.039,.025),(276,.018,.025),(399,.012,.014)]:
    mix[:,0]+=np.roll(dry[:,1],round(ms*R/1000))*lg;mix[:,1]+=np.roll(dry[:,0],round(ms*R/1000))*rg
mix*=min(.80/max(abs(mix).max(),1.e-9),.14/np.sqrt(np.mean(mix**2)))
wavfile.write(OUT/'title.wav',R,np.int16(mix*32767))
