"""Traveling coat and hat in a T-pose. Coordinates in UE units, +Y front, +Z up."""
import math
import numpy as np
from rig import bones

from collections import defaultdict
pi=math.pi
class Part:
    def __init__(self):
        self.v=[];self.uv=[];self.w=[];self.f=[]
    def point(self,p,uv,tile,w):
        self.v.append(np.array(p,dtype=float))
        self.uv.append(((tile%4+.012+uv[0]*.976)/4,(tile//4+.012+uv[1]*.976)/4))
        self.w.append({w:1.} if isinstance(w,str) else w)
        return len(self.v)-1
    def fan(self,ring,reverse=False):
        # End grain / end caps require a planar UV island of their own.
        u,v=np.mean([self.uv[idx] for idx in ring],axis=0)
        new=[]
        for j,idx in enumerate(ring):
            a=j*2*pi/len(ring);new.append(len(self.v))
            self.v.append(self.v[idx].copy());self.w.append(self.w[idx].copy())
            self.uv.append((float(np.clip(u+.008*math.cos(a),.001,.999)),float(np.clip(v+.008*math.sin(a),.001,.999))))
        ring=new
        for j in range(1,len(ring)-1):
            tri=(ring[0],ring[j],ring[j+1]); self.f.append(tri[::-1] if reverse else tri)
    def grid(self,n,rows,tile,point,wrap=True,caps=False):
        base=len(self.v)
        for i in range(rows):
            for j in range(n+1):
                v,w=point(i,j/n)
                self.point(v,(j/n,1-i/(rows-1)),tile,w)
        for i in range(rows-1):
            for j in range(n):
                a=base+i*(n+1)+j;b=a+1;c=a+n+1;d=c+1
                self.f.extend(((a,b,d),(a,d,c)))
        if caps:
            self.fan(list(range(base,base+n)),True)
            base+=(rows-1)*(n+1);self.fan(list(range(base,base+n)))
def shell(o,rings,tile,n=24,fold=0,arc=(0,2*pi),weight=None):
    def get(i,u):
        x,y,z,rx,ry,b=rings[i];t=arc[0]+(arc[1]-arc[0])*u
        f=1+fold*(.7*math.cos(8*t+.12*i)+.3*math.sin(13*t))
        v=(x+rx*math.sin(t)*f,y-ry*math.cos(t)*f,z)
        return v,weight(i,t,v) if weight else b
    o.grid(n,len(rings),tile,get,caps=arc==(0,2*pi))
def pipe(o,path,radii,tile,weights,n=12):
    pp=np.array(path,dtype=float)
    def get(i,u):
        axis=pp[min(i+1,len(pp)-1)]-pp[max(0,i-1)];axis/=np.linalg.norm(axis)
        ref=np.array([0.,1.,0.]) if abs(axis[1])<.85 else np.array([1.,0.,0.])
        e=np.cross(ref,axis);e/=np.linalg.norm(e);f=np.cross(axis,e)
        a,b=radii[i] if isinstance(radii[i],tuple) else (radii[i],radii[i])
        return pp[i]+a*math.cos(u*2*pi)*e+b*math.sin(u*2*pi)*f,weights if isinstance(weights,str) else weights[i]
    o.grid(n,len(pp),tile,get,caps=True)
def ell(o,cen,r,tile,b,n=14):
    x,y,z=cen;rx,ry,rz=r
    shell(o,[(x,y,z+rz*math.sin(t),rx*math.cos(t),ry*math.cos(t),b) for t in np.linspace(-1.53,1.53,9)],tile,n)
def make():
    body,detail,hat,robe=[Part() for _ in range(4)]
    # A slightly padded cross-collar coat and a woven belt.
    shell(body,[(0,-.4,z,rx,ry,b) for z,rx,ry,b in [(57,11.7,8,'Hips'),(64,11,7.7,'Hips'),(70,10,6.5,'Spine1'),(77,9,6.7,'spine2'),(86,11.4,7.4,'spine3'),(94,13,7.8,'Spine4'),(97,10.5,5.8,'Spine4'),(100,4.7,4.2,'neck')]],0,32,.035)
    shell(body,[(0,-.4,z,rx,ry,'spine2') for z,rx,ry in [(74,10.1,7.5),(75,10.6,7.75),(78,10,7.45),(79,9.8,7.3)]],3,32)
    for s,p in [(1,'l_'),(-1,'r_')]:
        U,F,W=[bones[p+k] for k in ('up_arm','forearm','wrist')]
        pipe(body,[U,(U+F)/2,F,F*.6+W*.4,F*.12+W*.88],
            [(6,6),(6.1,5.6),(5.1,4.8),(5.5,5.2),(6,5.4)],0,[p+'up_arm',p+'up_arm',{p+'up_arm':.4,p+'forearm':.6},p+'forearm',p+'forearm'],20)
        pipe(body,[F*.2+W*.8,F*.13+W*.87,F*.03+W*.97,W],[(6.0,5.5),(5.8,5.4),(3,3.1),(2.9,3)],1,p+'forearm',20)
        th,kn,ft=[bones[p+k] for k in ('upLeg','leg','foot')]
        pipe(body,[ft,ft*.74+kn*.26,ft*.2+kn*.8,kn,kn*.55+th*.45,th],[(3.1,3.2),(3.6,4.2),(4.9,4.8),(5.5,5.4),(6.2,6.2),(6.9,6.7)],1,[p+'leg',p+'leg',p+'leg',{p+'leg':.5,p+'upLeg':.5},p+'upLeg',p+'upLeg'],18)
        shell(body,[(ft[0],oy,z,rx,ry,p+'foot') for z,oy,rx,ry in [(.35,.7,3.8,8.3),(1.35,.7,4,8.5),(2.9,1.1,3.9,8.1),(4.5,-1.3,3.65,6.0),(7,-4.35,3.45,3.95),(12,-4,3.4,3.65)]],7,22)
        for zz in (10,13,16):
            yy=-4.9+(zz-5)*.09
            shell(body,[(ft[0],yy,zz+dz,3.65,4.15,p+'leg') for dz in (0,1)],4,16)
        # Raised diagonal lapels follow the body and overlap at the sternum.
        path=[(s*4.1,2.4,100),(s*5.2,5.4,97),(s*3.2,7.35,93),(-s*.6,7.55,88),(-s*6.5,6.1,78.8)]
        pipe(body,path,[(1.05,.5),(.95,.65),(.95,.5),(1,.55),(1,.45)],4,['neck','Spine4','Spine4','spine3','spine2'],8)
    # Long split skirt. Front opening gives each leg room on the climb and jump poses.
    def hemweight(i,t,v):
        side='l_' if v[0]>0 else 'r_'
        f=[.88,.78,.45,.13,0][i]
        return {'Hips':1-f,side+'upLeg':f} if f else 'Hips'
    for sign in (1,-1):
        arc=(-.13,pi-.51) if sign==1 else (pi+.51,2*pi+.13)
        shell(robe,[(0,dy,z,rx,ry,'Hips') for z,dy,rx,ry in [(19,-1.8,16.4,12.8),(30,-1.6,16.1,12),(48,-.9,14.2,10),(64,-.6,12,8.4),(75,-.55,10.7,8)]],0,26,.085,arc,hemweight)
    pipe(robe,[(8,3.9,76),(10,4.8,69),(12,5.7,55),(14,4.9,45)],[(1.6,.6),(2,.6),(1.6,.5),(.9,.3)],3,['Hips','Hips','l_upLeg','l_upLeg'],8)
    ell(detail,(0,1,109),(6.15,6.70,10),5,'Head',30)
    for s in (-1,1):
        ell(detail,(s*2.48,8.05,109.68),(1.54,1.19,.69),4,'Head',12)
        ell(detail,(s*2.48,9.12,109.69),(.56,.23,.54),14,'Head',10)
        pipe(detail,[(s*1.1,8.85,110.86),(s*2.15,9.11,111.08),(s*3.5,8.47,111.03)], [.16,.26,.11],14,'Head',8)
    # Low gathered hair and black bun, pinned behind the brim.
    def hair(i,u):
        a=2*pi*u;lo=108-3.5*math.cos(a);z=lo+(118.6-lo)*i/6
        q=max(.08,math.sqrt(max(.004,1-((z-110.1)/8.7)**2)))
        return (-6.4*q*math.sin(a),.1+6.6*q*math.cos(a),z),'Head'
    detail.grid(26,7,14,hair,caps=True)
    ell(detail,(0,-6.1,113.9),(3.15,2.4,3.05),14,'Head',12)
    # Tubular brush case with brass fittings and a shoulder sling.
    a=np.array([-6,-8.4,66.]);b=np.array([7,-9.3,95.])
    pipe(detail,[a,b],[2.5,2.5],2,'Spine4',16)
    for q in (0,.06,.92,.98):
        pipe(detail,[a*(1-q)+b*q,a*(.98-q)+b*(q+.02)],[2.8,2.8],15,'Spine4',16)
    # Broad doubled woven hat, fine rim and crown. Tilt is built into the rings.
    rings=[(.28,122.8),(3.5,121.8),(7.8,119.65),(13.3,117),(18.8,113.85),(19.3,113.35),(19.15,113.05),(12.4,116.2),(6.1,118.9),(2.0,120.5),(.28,120.7)]
    def cone(i,u):
        r,z=rings[i];a=2*pi*u;x=r*math.cos(a);y=r*math.sin(a)
        return (x,y-.5,z+y*.053+.23*math.sin(a*3)*(r/19)**2),'Head'
    hat.grid(24,len(rings),2,cone,caps=True)
    # Cone is built crown to brim, so current winding faces inward on the upper face.
    # radial x angular tangent = positive vertical for the crown-to-brim ordering.
    hat.f=[t[::-1] for t in hat.f]
    return [body,detail,hat,robe]
