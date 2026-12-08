from pathlib import Path
import numpy as np
from scipy import signal
from scipy.io import wavfile
R=24000
from paths import OUT
out=OUT/'Sound';out.mkdir(parents=True,exist_ok=True)
r=np.random.default_rng(817)
def band(t,lo,hi):
    a=signal.sosfilt(signal.butter(3,[lo,hi],fs=R,btype='bandpass',output='sos'),r.normal(size=len(t)))
    return a/max(.1,np.std(a))
def save(name,x,level=1):
    if np.ndim(x)==1:x=np.column_stack((x,x))
    x=np.asarray(x,float);x*=min(1.,.91/max(.001,np.max(abs(x))))*level
    wavfile.write(out/(name+'.wav'),R,np.int16(np.clip(x,-1,1)*32767))
def space(x):
    a=x.copy();b=x.copy()
    for s,k in [(.024,.19),(.061,.14),(.105,.07),(.163,.035)]:
        i=round(R*s);j=i+round(R*.004)
        a[i:]+=x[:-i]*k;b[j:]+=x[:-j]*k
    return np.stack([a,b],1)
for mat in ('stone','wood'):
    for i in range(3):
        t=np.arange(int(.52*R))/R
        heel=(np.sin(2*np.pi*(79+5*i)*t)*.64+band(t,75,410)*.30)*np.exp(-t*(39+i))
        tap=band(t,900,4900)*np.exp(-t*95)*.32
        scuff=band(t,550,3400)*np.exp(-((t-.069)/.030)**2)*.11
        toe=np.where(t>.075,np.exp(-np.maximum(t-.075,0)*57),0)*band(t,250,1700)*.23
        if mat=='wood':
            heel*=.65
            for f,a in [(127,.4),(246,.18),(470,.085)]:heel+=a*np.sin(2*np.pi*(f+i*4)*t)*np.exp(-t*(23+f/19))
        save(mat+str(i),space((heel+tap+toe+scuff)*np.minimum(1,t/.0025)),.72)
t=np.arange(int(.72*R))/R
save('leap',space(band(t,700,5200)*np.exp(-((t-.077)/.065)**2)*.22+band(t,90,490)*np.exp(-t*36)*.40))
save('land',space((.75*np.sin(2*np.pi*(66*t+6*(1-np.exp(-t*36))))+band(t,90,900)*.78)*np.exp(-t*26)+band(t,600,4400)*np.exp(-((t-.06)/.041)**2)*.18))
save('rung',space((np.sin(2*np.pi*360*t)*.4+np.sin(2*np.pi*946*t)*.12+band(t,1250,5500)*.31)*np.exp(-t*39)))
t=np.arange(int(1.55*R))/R
h=band(t,700,6000)*np.exp(-((t-.045)/.012)**2)*.65+band(t,130,780)*np.exp(-((t-.16)/.032)**2)*.43
h+=np.sin(2*np.pi*(264*t+22*t*t))*np.exp(-((t-.39)/.11)**2)*.10
save('latch',space(h));save('radio',space((np.sin(2*np.pi*1110*t)*.23+band(t,1200,4200)*.17)*(np.exp(-((t-.085)/.034)**2)+.66*np.exp(-((t-.21)/.021)**2))))
t=np.arange(int(3.2*R))/R
bell=sum(a*np.sin(2*np.pi*f*t)*np.exp(-t/dec) for f,a,dec in [(480,.33,1.35),(956,.21,.98),(1318,.11,1.65),(1805,.07,.75),(2550,.045,.41)])
save('relic',space(bell*np.minimum(1,t/.005)),.77)
t=np.arange(R*8)/R
left=.065*band(t,45,390)+.021*np.sin(2*np.pi*87*t)+.012*np.sin(2*np.pi*174*t)
right=.8*left+.028*band(t,55,480)
fade=np.minimum(1,np.minimum(t/.16,(8-t)/.16))
save('room',np.stack([left*fade,right*fade],1),.70)
