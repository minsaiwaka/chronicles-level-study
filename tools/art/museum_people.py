"""Independent patterns and rigged meshes for visitors and museum staff."""
import math
import numpy as np
from npc_model import Part,pipe,shell,ell,bones,mixture,torso_bone,sewn,trousers,shoe,hands,portrait,orient_closed_parts,tau
# file, display name, height scale, cloth / trim / trousers / hair pigments
people=[
 ('student','背包学生',.955,('#416e69','#314e4b','#5e6269','#272c2a')),
 ('reader','银发读者',.93,('#846357','#715145','#4e5254','#a39f91')),
 ('docent','长马甲讲解员',1.02,('#526076','#b4a892','#495365','#302724')),
 ('photographer','摄影访客',1.06,('#596e79','#4a514c','#655a49','#40352c')),
 ('conservator','展品修复师',.97,('#b6ab8c','#596759','#595e58','#463a32')),
 ('supervisor','展厅领班',1.045,('#3c4a5b','#323a49','#424855','#3e3631')),
 ('technician','设备巡检员',1.025,('#697366','#424d44','#635f50','#49453c'))]
patterns=[
 [(62,13.6,8.8),(65,14.7,9.35),(72,13.2,8.9),(85,14.1,9.65),(94,14.8,8.9),(99,6.3,5.9)],
 [(58,14,9),(60,14.5,9.9),(68,15.2,10.4),(79,15.3,11),(88,14.7,10),(94,13.2,8.9),(98,5.1,5.1)],
 [(48,15.2,9.4),(51,15,9.4),(63,13.5,8.8),(74,10.6,7.4),(85,12.5,8.7),(94,12.9,8.3),(99,5.1,5)],
 [(62,14.9,8.9),(65,15.2,9),(73,14.7,9.5),(87,15.6,10.4),(94,16.1,9.2),(99,5.9,5.6)],
 [(61,12.6,8.8),(69,12.1,8.1),(76,10.6,7.6),(86,12.2,8.1),(94,13.6,8.1),(98.5,5.2,5.1)],
 [(56,15.1,9.7),(62,14.4,9.7),(73,13.2,8.8),(84,15.3,9.4),(94,16.3,9.5),(99,5.7,5.3)],
 [(60,16.1,10.3),(65,16.6,10.6),(73,15.2,10.4),(85,16.0,10.6),(94,15.5,9.5),(99,5.8,5.4)]]
def garment(p,i):
    points=patterns[i];rows=[]
    for a,b in zip(points,points[1:]):rows.extend((a,tuple((u+v)/2 for u,v in zip(a,b))))
    rows.append(points[-1])
    def panel(k,u):
        z,rx,ry=rows[k];t=tau*u
        ripple=.027*math.sin((7+i%3)*t+z*.08)+.016*math.sin(3*t-z*.13)
        x=rx*(1+ripple)*math.sin(t);y=-ry*(1+ripple)*math.cos(t)
        weight=torso_bone(z)
        if z<61:weight=mixture('Hips',('l_' if x>0 else 'r_')+'upLeg',min(.5,(61-z)/25))
        if z>88 and abs(x)>7:weight=mixture('Spine4',('l_' if x>0 else 'r_')+'up_arm',min(.45,(abs(x)-7)/16))
        return (x,y,z+.36*math.sin(3*t)*(1-k/len(rows))),weight
    p.grid(40+i%3*2,len(rows),0,panel,caps=True)
    for s,tag in [(1,'l_'),(-1,'r_')]:
        u,e,w=[bones[tag+n] for n in ('up_arm','forearm','wrist')]
        limit=[.96,.94,.98,.52,.70,.995,.93][i]
        line=[u-[s*4.3,0,.45],u-[s*1.5,0,0],u,u*.68+e*.32,u*.36+e*.64,u*.09+e*.91,e*.90+w*.10,e*(1-limit*.64)+w*limit*.64,e*(1-limit)+w*limit]
        rad=[2.5,4.7,5.45,5.45,5.1,4.8,4.55,4.0,3.4]
        factor=[1.10,1.02,.92,1.03,.99,1.08,1.14][i]
        weights=['Spine4',mixture('Spine4',tag+'up_arm',.55),tag+'up_arm',tag+'up_arm',tag+'up_arm',mixture(tag+'up_arm',tag+'forearm',.36),mixture(tag+'up_arm',tag+'forearm',.76),tag+'forearm',tag+'forearm']
        pipe(p,line,[(r*factor,r*factor*.91) for r in rad],14 if i==2 else 0,weights,22)
        cuff=line[-1]
        pipe(p,[cuff-[s*1.8,0,0],cuff,cuff+[s*.7,0,0]],[(3.95,3.8),(3.92,3.79),(3.48,3.42)],1,tag+'forearm',22)
        if limit<.84:pipe(p,[cuff,cuff*.5+w*.5,w,w+[s*2,0,0]],[(3.18,3.12),(2.8,2.7),(2.12,2.01),(2.03,1.95)],6,[tag+'forearm',tag+'forearm',tag+'wrist',tag+'wrist'],20)
        else:pipe(p,[cuff+(e-cuff)*.15,w,w+[s*2,0,0]],[(1.74,1.68),(2.12,2.04),(2.04,1.94)],6,[tag+'forearm',tag+'wrist',tag+'wrist'],18)
    shell(p,[(0,0,z,rx,ry,'neck') for z,rx,ry in [(97.7,4.1,4.3),(99.7,4.0,4.2),(102,3.7,3.8)]],6,28)
def head(p,i):
    first=len(p.v);portrait(p,i in (0,2,4),hair=False)
    for k in range(first,len(p.v)):
        x,y,z=p.v[k];h=z-109
        jaw=math.exp(-((h+5)/3)**2);cheek=math.exp(-((h+1)/2.2)**2)
        x*=([.90,1.03,.94,1.06,.99,.99,1.10][i]+[.01,-.09,-.06,.07,-.05,.08,.06][i]*jaw+.035*cheek)
        y+=(.21*(i-3)*math.exp(-(x/1.8)**2-((h+1.2)/1.4)**2)+(.64 if i==1 else 0)*jaw)
        p.v[k]=np.asarray([x,y,109+h*[1.04,.99,1.04,.98,1.07,1.0,.97][i]])
    def cut(k,u):
        t=u*tau;v=k/11;back=.5+.5*math.cos(t)
        bottom=[110.4,111.9,112.1,110.7,110.9,111.5,111.8][i]-back*[3.4,5.1,5.8,5,6.4,4.9,4.3][i]+.8*math.sin(t*2)
        angle=.09+v*1.53
        return ((7.1+.12*math.sin(14*t+.4*k))*math.sin(t)*math.sin(angle),.80-7.65*math.cos(t)*math.sin(angle),119.6-(119.6-bottom)*(1-math.cos(v*math.pi/2))), 'Head'
    p.grid(40,12,10,cut,caps=True)
    if i==0:
        shell(p,[(0,.55,z,rx,ry,'Head') for z,rx,ry in [(112.3,7.23,7.7),(113,7.6,8.2),(115,7.55,8.1),(117.5,7.2,7.65),(120,5.8,6.8),(121.8,3.5,4),(122.1,.65,.8)]],1,40,.018)
    if i in (2,4):
        if i==2:ell(p,(.2,-6.5,115),(3.4,3.2,3.0),10,'Head',26)
        else:pipe(p,[(0,-5.7,115),(.14,-7.5,112),(.43,-8.55,108),(.1,-8.8,103),(-.62,-8.5,99)],[(2.4,2.1),(2.55,2.5),(2.34,2.1),(1.8,1.74),(.65,.63)],10,'Head',20)
    if i==3:
        shell(p,[(0,.8,z,rx,ry,'Head') for z,rx,ry in [(111.8,9.8,10.5),(112.3,10.0,10.8),(114.6,7.7,8.3),(117,7.4,7.9),(119.5,6.7,6.9),(120.1,5.9,6.3)]],1,42,.014)
    if i in (1,5):
        for side in (-1,1):
            angles=np.linspace(0,tau,21);pipe(p,[(side*2.65+2.2*math.cos(t),7.64+.20*math.cos(t)*side,109.8+1.35*math.sin(t)) for t in angles],[.16]*len(angles),3,'Head',7)
            pipe(p,[(side*4.72,7.3,109.8),(side*5.72,4,110.4),(side*5.9,.20,110.1)],[.14,.16,.14],3,'Head',7)
        pipe(p,[(-.6,7.8,110.2),(0,8,110.35),(.6,7.8,110.2)],[.15]*3,3,'Head',6)
def strip(p,rows,tile,bone=torso_bone):
    sewn(p,rows,tile,bone)
def props(p,i):
    if i==0:
        shell(p,[(0,-8.2,z,w,d,torso_bone(z)) for z,w,d in [(62,6.4,3),(64,8.5,4.4),(72,10.0,5.9),(84,9.6,5.2),(89,7.1,4.3),(91,4.25,3.1)]],4,32,.023)
        for s in (-1,1):
            strip(p,[((s*6,-10,90),(s*8,-9.8,88)),((s*6.9,-3,97.6),(s*9.2,-2.8,97.3)),((s*6.3,6.7,93),(s*8.4,6,92)),((s*6.9,8.4,83),(s*9,7.9,82)),((s*9.4,6.5,69),(s*11.2,5.7,70))],1)
        shell(p,[(0,-1,z,x,y,'Spine4') for z,x,y in [(94,7.3,7.5),(96,7.8,7.7),(99.8,6.65,7.2),(101.1,5.1,6.6)]],0,38,.038)
    elif i==1:
        shell(p,[(0,.1,z,w,h,'Spine4') for z,w,h in [(91.5,7.5,8.9),(94,7.7,7.6),(96.7,6.7,6.8),(99.6,5.6,5.6),(100.5,4.9,5.1)]],7,36,.043)
        strip(p,[((-4.3,7,94),(-.5,8.6,94)),((-1.6,10,86),(2.2,10,86.4)),((-.6,11.2,75),(3.4,11.1,75)),((-1.2,11,66),(2.4,11,67))],7)
    elif i==2:
        for s in (-1,1):
            strip(p,[((s*3.8,3.1,99.1),(s*6.6,2.9,98.7)),((s*.7,7.5,93.2),(s*6.8,7.4,93.2)),((s*.15,8.05,86.2),(s*2.9,8.11,89.9))],1)
        for z in (60,69,77,84):ell(p,(.25,8.1,z),(.42,.32,.44),11,torso_bone(z),9)
        strip(p,[((4.5,8.0,89.5),(8.25,7.35,89.5)),((4.6,8.2,87.1),(8.35,7.5,87.1))],8)
    elif i==3:
        pipe(p,[(-5,4.2,97),(-4.2,8.7,92),(-3.1,10.6,82),(0,11,80),(3.5,10.6,82),(5,8.6,92),(5.8,3.2,97)],[.46]*7,4,[torso_bone(z) for z in (97,92,82,80,82,92,97)],10)
        strip(p,[((-4.3,11,82.9),(4.6,11.1,82.9)),((-4.5,11.5,78),(4.6,11.5,78))],3)
        pipe(p,[(0,11.2,80.4),(0,12.7,80.4),(0,14.3,80.4),(0,14.55,80.4)],[(1.85,1.85),(2.0,2.0),(1.86,1.86),(1.57,1.57)],3,torso_bone(80),20)
    elif i==4:
        strip(p,[((-4.7,7.2,94),(4.7,7.2,94)),((-6.8,8.1,83),(6.8,8.1,83)),((-10.4,6.3,73),(10.4,6.3,73)),((-12.0,7.05,62),(12.0,7.05,62)),((-12.5,7.85,53.2),(12.5,7.85,53.2))],1)
        strip(p,[((-6.2,8.1,68),(6.2,8.1,68)),((-5.75,8.2,61),(5.75,8.2,61))],7)
    else:
        for s in (-1,1):
            for z in (70,86):
                strip(p,[((s*3,9.1,z+2.8),(s*9.1,7.8,z+2.6)),((s*3,9.2,z-.8),(s*9.15,7.85,z-.8)),((s*3.6,9.1,z-2.2),(s*8.6,7.9,z-2.2))],1)
            if i==6:
                strip(p,[((s*4.1,6.9,96.5),(s*6.7,6.9,96)),((s*5.1,9.6,88),(s*7.6,9.1,88)),((s*6.5,8.9,76),(s*9.0,8.1,76))],14)
        if i==5:strip(p,[((-1.6,7.75,96),(1.55,7.75,96)),((-1,9.25,91),(1,9.25,91)),((-1.3,9.7,80),(1.5,9.7,80)),((.05,9.7,78),(.22,9.7,78.2))],7)
def build_person(i):
    p=Part();p.surface_tiles={};garment(p,i);head(p,i);props(p,i)
    for side,tag in ((1,'l_'),(-1,'r_')):
        begin=len(p.v);trousers(p,side,tag,i%2==0)
        for j in range(begin,len(p.v)):
            x,y,z=p.v[j];center=side*7.5
            factor=[1.09,1.2,.89,1.06,1.10,.98,1.22][i]
            p.v[j][0]=center+(x-center)*factor;p.v[j][1]*=factor
        shoe(p,side,tag,i in (0,3,4,6))
        if i in (3,6):
            c=bones[tag+'foot']
            shell(p,[(c[0],-.8,z,rx,ry,tag+'foot') for z,rx,ry in [(5.7,3.9,4.6),(7.9,4.0,4.3),(11.5,3.95,4.4),(12.3,3.8,4.2)]],12,22,.012)
    hands(p)
    pos=np.asarray(p.v)[:,[1,0,2]];p.f=orient_closed_parts(pos,np.asarray(p.f)[:,[0,2,1]].copy())
    return p,pos
