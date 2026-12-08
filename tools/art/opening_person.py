"""The prologue visitor. Pattern coordinates are across, forward, up in reference-pose units."""
import math
import numpy as np

from npc_model import Part,bones,pipe,ell,shell,sewn,hands,mixture,torso_bone,tau,orient_closed_parts
from PIL import Image,ImageDraw
def shirt(p):
    profile=[(61.5,11.8,7.8),(63.2,12.25,8.05),(65,13.05,8.6),(68,13.2,8.65),(71,12.45,8.14),(76,11.77,7.91),(82,12.15,8.10),(87,13.15,8.7),(91,13.5,8.67),(94,13.1,7.95),(96.2,11.4,7.1),(98.4,7.0,5.34),(99.5,4.5,4.57)]
    def point(i,u):
        z,rx,ry=profile[i];a=tau*u
        rip=(.049*math.cos(8*a+z*.075)+.023*math.sin(13*a-z*.055))*math.exp(-((z-68)/12)**2)+.013*math.cos(5*a+.1*i)
        x=rx*math.sin(a)*(1+rip);y=-ry*math.cos(a)*(1+rip)
        bone=torso_bone(z)
        if z>89 and abs(x)>7:bone=mixture('Spine4',('l_' if x>0 else 'r_')+'up_arm',min(.46,(abs(x)-7)/14))
        return (x,y,z+.6*math.cos(6*a)*math.exp(-((z-65)/7)**2)),bone
    p.grid(80,len(profile),0,point,caps=True)
    sewn(p,[((-.84,ry+.10,z),(.84,ry+.11,z)) for z,x,ry in profile[1:-1]],1,torso_bone)
    for sign in (-1,1):
        q=lambda s,x,y,z:(s*x,y,z)
        sewn(p,[(q(sign,1.25,4.5,99.8),q(sign,4.52,2.1,100.5)),(q(sign,.70,6.5,96.6),q(sign,6.93,5.92,97.2)),(q(sign,2.05,7.45,94.5),q(sign,5.15,8.00,92.4))],1,'Spine4')
        tag='l_' if sign==1 else 'r_';u,e,w=[bones[tag+n] for n in ('up_arm','forearm','wrist')]
        arm=[u-[sign*4.05,0,.36],u-[sign*2.01,0,.05],u,u*.75+e*.25,u*.47+e*.53,u*.16+e*.84,e,e*.83+w*.17,e*.63+w*.37,e*.39+w*.61,e*.21+w*.79,e*.105+w*.895]
        widths=[2.2,4.32,5.21,5.36,5.02,4.88,4.82,4.78,4.71,4.52,4.20,3.65]
        def sleeve(j,t):
            a=t*tau;c=arm[j];z=widths[j]
            f=1+.044*math.sin(3*a+.61*j)+.074*math.sin(4*a+j)*math.exp(-((j-6.1)/2.4)**2)
            weight=mixture(tag+'up_arm',tag+'forearm',float(np.clip((j-4)/4,0,1)))
            if j<3:weight=mixture('Spine4',tag+'up_arm',(.22,.47,.78)[j])
            return c+[sign*.54*math.cos(3*a+j*.8),z*f*.96*math.cos(a),sign*z*f*math.sin(a)],weight
        p.grid(36,len(arm),0,sleeve,caps=True)
        low=e*.13+w*.87;end=e*.017+w*.983
        pipe(p,[low,low*.8+end*.2,end],[(3.61,3.68),(3.63,3.68),(3.34,3.45)],1,[tag+'forearm',tag+'forearm',mixture(tag+'forearm',tag+'wrist',.42)],30)
        pipe(p,[low+(e-low)*.10,w,w+[sign*2,0,0]],[(1.69,1.62),(2.02,2.01),(1.99,1.93)],6,[tag+'forearm',tag+'wrist',tag+'wrist'],18)
    for side,tag in ((1,'l_'),(-1,'r_')):
        wrist=bones[tag+'wrist'];elbow=bones[tag+'forearm'];c=elbow*.054+wrist*.946
        ell(p,(c[0],c[1]+3.57,c[2]),(.46,.19,.43),11,tag+'forearm',14)
        xs=np.linspace(1.0,10.6,14)
        pipe(p,[(side*x,-(8.08*(1-(x/14.5)**2)**.5)-.08,93.4+.65*x/12) for x in xs],[.082]*len(xs),1,'Spine4',7)
    for z in (65.6,70.6,75.6,80.6,85.6,90.6,95.3):
        y=np.interp(z,[r[0] for r in profile],[r[2] for r in profile])
        ell(p,(0,y+.18,z),(.40,.22,.40),11,torso_bone(z),14)
    sewn(p,[((3.45,8.45,89.8),(8.4,6.99,89.7)),((3.49,8.54,88.8),(8.43,7.11,88.8)),((3.8,8.14,84.1),(8.0,6.65,84.1)),((5.8,7.72,83.2),(6.1,7.64,83.2))],0,torso_bone)
    shell(p,[(0,-.1,z,rx,ry,'neck') for z,rx,ry in [(97.4,3.90,3.98),(99.8,4.0,4.0),(102,3.67,3.55)]],6,38)
def wide_trousers(p,side,tag):
    profile=[(8.6,5.95,6.28),(9.4,6.24,6.56),(11,6.13,6.47),(14,6.30,6.52),(18,6.09,6.36),(24,6.02,6.14),(30,5.86,5.98),(34,5.98,6.10),(37,6.05,6.35),(42,6.14,6.47),(47,6.32,6.71),(51,6.54,6.83),(56,6.50,6.77),(60.1,6.36,6.68),(63.3,6.25,6.54),(65,6.12,6.40)]
    hip,knee,ankle=[bones[tag+n] for n in ('upLeg','leg','foot')]
    def cut(j,u):
        z,rx,ry=profile[j];a=u*tau
        c=ankle+(knee-ankle)*((z-ankle[2])/(knee[2]-ankle[2])) if z<knee[2] else knee+(hip-knee)*((z-knee[2])/(hip[2]-knee[2]))
        folded=(.045*math.cos(6*a+.18*math.sin(z*.11))+.035*math.cos(9*a-.23))*min(1,(70-z)/15)
        crease=.048*math.cos(2*a)*math.exp(-((z-43)/22)**2)
        return (c[0]+rx*math.sin(a)*(1+folded),c[1]-ry*math.cos(a)*(1+folded+crease),z+.55*math.cos(3*a)*math.exp(-((z-11)/4)**2)),mixture(tag+'leg',tag+'upLeg',float(np.clip((z-29)/12,0,1)))
    p.grid(48,len(profile),2,cut,caps=True)
def sock(p,side,tag):
    ankle,knee=bones[tag+'foot'],bones[tag+'leg']
    def ring(z,rx,ry):
        c=ankle+(knee-ankle)*float(np.clip((z-ankle[2])/(knee[2]-ankle[2]),0,1))
        return (c[0],c[1]+.55,z,rx,ry,mixture(tag+'foot',tag+'leg',float(np.clip((z-4.5)/7.5,0,1))))
    # The stocking enters the shoe counter and runs well inside the trouser hem.
    shell(p,[ring(z,x,y) for z,x,y in ((3.3,2.31,2.29),(4.7,2.50,2.45),(6.1,2.57,2.56),(7.9,2.53,2.68),(9.4,2.66,2.78),(12.4,2.84,2.98),(16,3.03,3.18),(19.4,3.13,3.21))],7,40,.008)
def loafer(p,side,tag):
    cx=bones[tag+'foot'][0];mark=len(p.f)
    # A plan-view last with a narrow heel seat, medial waist and asymmetric forefoot.
    ys=[-8.8,-8.1,-6.7,-4.7,-2.0,.5,3.1,5.6,7.6,9.0,9.7,10.0]
    xs=[.52,2.37,3.03,3.09,2.81,3.26,3.83,3.88,3.41,2.60,1.37,.42]
    upper=[4.3,5.6,6.4,6.2,5.7,5.2,4.7,4.0,3.28,2.83,2.52,2.42]
    cross=[-1,-.97,-.82,-.55,-.25,0,.25,.55,.82,.97,1]
    rows=[]
    for j,(yf,wide,high) in enumerate(zip(ys,xs,upper)):
        ring=[];pivot=mixture(tag+'foot',tag+'ball',float(np.clip((yf-1)/6,0,.9)))
        for k,u in enumerate(cross):
            arch=math.exp(-((yf+1.4)/2.5)**2);skew=-side*.54*max(0,(yf+.3)/10)
            x=cx+skew+u*wide*(1-(.14 if side*u<0 else .025)*arch)
            under=.28+(1.12 if yf< -3.8 else .76*arch)+.5*max(0,(yf-6)/4)**2
            welt=under+.83;z=welt+(high-welt)*max(0,1-abs(u)**2.3)**.62
            ring.append((x,yf,z,under))
        section=[q[:3] for q in ring]+[(x,y,v) for x,y,_,v in reversed(ring)]
        rows.append([p.point(q,(k/(len(section)-1),j/(len(ys)-1)),3,pivot) for k,q in enumerate(section)])
    for a,b in zip(rows,rows[1:]):
        for j in range(len(a)):
            k=(j+1)%len(a)
            if j>=10:p.surface_tiles[len(p.f)]=13;p.surface_tiles[len(p.f)+1]=13
            p.f.extend(((a[j],a[k],b[k]),(a[j],b[k],b[j])))
    for row,reverse in ((rows[0],True),(rows[-1],False)):
        for j in range(10):
            u,v,r,s=row[j],row[j+1],row[20-j],row[21-j]
            p.f.extend(((r,v,u),(s,r,u)) if reverse else ((u,v,r),(u,r,s)))
    shell(p,[(cx,-6.47,z,rx,ry,tag+'foot') for z,rx,ry in [(.24,2.76,2.40),(.48,2.95,2.52),(1.67,2.92,2.48)]],13,28)
    # The upper is stitched across the vamp; the saddle strap lies over it.
    def top(y,u):
        h=np.interp(y,ys,upper);r=np.interp(y,ys,xs);floor=.28+.83+.5*max(0,(y-6)/4)**2
        return (cx-side*.54*max(0,(y+.3)/10)+u*r,y,floor+(h-floor)*max(0,1-abs(u)**2.3)**.62+.04)
    line=[top(y,-.73) for y in (2.5,3.9,5.4,6.4,7.1)]+[top(7.7+.45*math.cos(u*math.pi),u) for u in (-.67,-.42,-.18,.05,.30,.52,.67)]+[top(y,.73) for y in (7.1,6.4,5.4,3.9,2.5)]
    pipe(p,line,[.086]*len(line),12,tag+'ball',7)
    strap=[(top(.7,u),top(2.4,u)) for u in np.linspace(-.88,.88,13)]
    sewn(p,strap,12,tag+'foot')
def face_and_hair(p):
    # A continuous blank porcelain-paper facial plane with shaped temples, cheeks and jaw.
    outline=[(99.4,2.05,3.3,1.53),(100.5,3.26,4.66,1.52),(102.1,4.23,5.55,1.39),(104.2,5.27,6.15,1.15),(106.9,6.03,6.64,1.01),(109.4,6.30,6.73,.90),(112.0,6.46,6.95,.78),(114.5,6.32,6.82,.60),(116.4,5.54,6.24,.54),(118.0,4.56,5.39,.46),(119.15,1.5,2.05,.41)]
    from scipy.interpolate import PchipInterpolator
    profile=np.asarray(outline);height=np.linspace(outline[0][0],outline[-1][0],37)
    section=PchipInterpolator(profile[:,0],profile[:,1:],axis=0)(height)
    def mask(i,u):
        z=height[i];width,depth,offset=section[i];a=u*tau;sy=-math.cos(a)
        cheek=.12*math.cos(2*a)*math.exp(-((z-106)/2.9)**2)
        return (width*math.sin(a),offset+depth*sy+cheek,z),mixture('neck','Head',float(np.clip((z-99.4)/3,0,1)))
    p.grid(72,len(height),5,mask,caps=True)
    def scalp(i,u):
        t=tau*u;v=i/16;back=.5+.5*math.cos(t);lower=114.4-11.5*back-1.2*math.sin(2*t)
        rad=math.sin(.09+v*1.58)*(1+.012*math.cos(20*t+v))
        z=120.25-(120.25-lower)*(1-math.cos(v*math.pi/2))
        taper=math.sqrt(max(0,1-((z-119.15)/1.10)**2)) if z>119.15 else 1
        width=np.interp(z,height,section[:,0]);depth=np.interp(z,height,section[:,1])
        offset=np.interp(z,height,section[:,2])
        rx=max(7.1*rad,(width+.39)*taper);ry=max(7.6*rad,(depth+.52)*taper)
        return (rx*math.sin(t),offset-ry*math.cos(t),z),'Head'
    p.grid(72,17,10,scalp,caps=True)
    # Shoulder-blade length hair. Each section turns from a full crown toward a waved hem.
    def hairweight(z):return mixture('Spine4','Head',float(np.clip((z-82)/24,.14,1)))
    rings=[(0,-2.4,118,3.7,3.1),(.04,-3.7,115.4,6.2,3.8),(.10,-4.9,112.2,7.12,3.7),(.18,-5.65,108,7.48,3.53),(.1,-6.2,104,7.82,3.15),(-.2,-6.9,100,8.0,3.02),(-.53,-7.6,96,8.25,2.94),(-.72,-8.2,92,8.1,2.83),(-.55,-8.88,88,7.42,2.49),(-.1,-9.22,84,6.2,2.12),(.44,-9.55,81,4.5,1.7),(.95,-9.61,79.6,2.2,.76)]
    stations=np.linspace(0,len(rings)-1,34)
    shapes=PchipInterpolator(np.arange(len(rings)),np.asarray(rings),axis=0)(stations)
    def cascade(i,u):
        x,y,z,rx,ry=shapes[i];a=tau*u;s=stations[i]
        guide=a+.057*math.sin(s*.37+2*a)+.04*math.cos(s*.23-3*a)
        # Sculpt the locks into a single surface so their highlights stay stable in motion.
        wave=(.5+.5*math.cos(17*guide))**1.65
        r=1+.074*wave+.023*math.cos(7*a+s*.17)
        tips=max(0,(s-6)/5)
        return (x+rx*math.sin(a)*r,y-ry*math.cos(a)*r,z+tips*(1.35*math.sin(7*a+.3*s)-.55*wave)),hairweight(z)
    p.grid(170,len(stations),10,cascade,caps=True)
    for side in (-1,1):
        path=[(side*4.6,3.0,116.5),(side*6.15,4.3,113.5),(side*6.28,4.4,109.3),(side*6.31,3.95,104.8),(side*6.61,4.95,100),(side*6.82,6.28,96.5),(side*6.16,6.79,93.4)]
        pipe(p,path,[(1.01,.78),(1.28,.84),(1.08,.74),(.90,.64),(.70,.55),(.52,.36),(.16,.12)],10,[hairweight(z) for x,y,z in path],18)
def build():
    p=Part();p.surface_tiles={};p.shoe_ranges=[];shirt(p);face_and_hair(p);hands(p)
    shell(p,[(0,.05,z,x,y,'Hips') for z,x,y in [(60.8,12.45,8.3),(61.6,12.64,8.45),(64.2,12.47,8.36),(64.7,12.08,8.08)]],2,55,.016)
    for side,tag in ((1,'l_'),(-1,'r_')):
        wide_trousers(p,side,tag);sock(p,side,tag);start=len(p.f);loafer(p,side,tag);p.shoe_ranges.append((start,len(p.f)))
    pos=np.asarray(p.v)[:,[1,0,2]];p.f=orient_closed_parts(pos,np.asarray(p.f)[:,[0,2,1]].copy())
    return p,pos
def fabric():
    from npc_fabrics import outfit
    base,norm=outfit(True);arr=np.asarray(base).astype(float).copy();n=256
    targets={0:(230,229,222),1:(220,221,215),2:(37,40,43),7:(43,45,46),3:(41,38,35),10:(41,35,33),11:(213,208,187),12:(58,51,46),13:(42,42,39)}
    Y,X=np.mgrid[:n,:n]
    for slot,color in targets.items():
        x=slot%4*n;y=slot//4*n;tile=arr[y:y+n,x:x+n]
        l=tile.mean(2);delta=l-l.mean()
        if slot in (0,1):delta=.63*delta+1.05*np.sin(X*1.7)*np.sin(Y*1.52)
        if slot==2:delta=.68*delta+1.2*np.sin((X+Y*.63)*1.32)
        if slot==10:delta+=4*np.cos(X*.35+.7*np.sin(Y*.023))
        tile[:]=np.asarray(color)+delta[:,:,None]
    y,x=np.mgrid[:n,:n]
    neutral=191+1.8*np.cos(x*.08)*np.sin(y*.067)
    arr[n:2*n,n:2*n]=np.stack((neutral+15,neutral+2,neutral-13),axis=-1)
    return Image.fromarray(arr.clip(0,255).astype('uint8')),norm
