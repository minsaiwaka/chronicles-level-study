"""Modern museum uniforms, cut in the animation skeleton's reference pose."""
from pathlib import Path

import math
import numpy as np
from traveler import Part,pipe,shell,ell,bones


W=Path(__file__).resolve().parent
tau=math.tau

def mixture(a,b,t):
    if t<=0:return a
    if t>=1:return b
    return {a:1-t,b:t}

def torso_bone(z):
    names=['Hips','Spine1','spine2','spine3','Spine4']
    if z<=66:return names[0]
    if z>=94:return names[-1]
    t=(z-66)/7;i=int(t)
    return mixture(names[i],names[i+1],t-i)

def sewn(p,sections,tile,weight):
    """A solid, shaped pattern piece bounded by left and right seam lines."""
    rings=[]
    for i,(left,right) in enumerate(sections):
        pair=[]
        for k,(point,u,depth) in enumerate(((left,0,0),(right,1,0),(right,1,-.36),(left,0,-.36))):
            x,y,z=point
            pair.append(p.point((x,y+depth,z),(u,.02+.96*i/(len(sections)-1)),tile,weight(z) if callable(weight) else weight))
        rings.append(pair)
    p.f.extend([(rings[0][0],rings[0][1],rings[0][2]),(rings[0][0],rings[0][2],rings[0][3])])
    for a,b in zip(rings,rings[1:]):
        for i in range(4):
            j=(i+1)%4;p.f.extend([(a[i],b[i],b[j]),(a[i],b[j],a[j])])
    a=rings[-1];p.f.extend([(a[0],a[2],a[1]),(a[0],a[3],a[2])])

def jacket(p,guest):
    dims=[(58,14.1,9.1),(60,14.25,9.15),(65,13.75,8.75),(69,12.5,8.1),(74,11.5,7.6),(81,12.2,8),(87,13.3,8.6),(92,14.2,8.4),(95.5,13.3,7.3),(98.2,9.8,6),(100.2,4.45,4.5)]
    def surface(i,u):
        z,rx,ry=dims[i];t=tau*u
        lower=np.clip((83-z)/24,0,1)
        fold=lower*(.043*math.cos(9*t+.18*i)+.034*math.sin(5*t-.26*i))+.025*math.sin(3*t+.4*i)
        drop=(2.9 if guest else .8)*lower*(.5+.5*math.cos(t))
        x=rx*(1+fold)*math.sin(t);w=torso_bone(z)
        shoulder=.43*float(np.clip((abs(x)-7)/5,0,1)*np.clip((z-87)/7,0,1))
        if shoulder:w=mixture('Spine4',('l_' if x>0 else 'r_')+'up_arm',shoulder)
        return ((x,-.45-ry*(1+fold)*math.cos(t),z-drop+.55*lower*math.cos(5*t)),w)
    p.grid(44,len(dims),0,surface,caps=True)
    for side,tag in ((1,'l_'),(-1,'r_')):
        # Folded collar and peaked lapel; visitor's field jacket has a spread collar.
        def row(a,b):return ((side*a[0],a[1],a[2]),(side*b[0],b[1],b[2]))
        sewn(p,[row((2.5,3.8,100.5),(5.1,2.8,100.9)),row((.6,7.1,96),(7.3,6.15,97.3)),row((1.3,8,94.3),(5.0,7.95,92.4))],1,'Spine4')
        if not guest:
            sewn(p,[row((5.0,7.6,94.0),(6.7,7,93)),row((2.1,8.55,90),(6.0,8.1,91)),row((.15,8.45,84.3),(2.0,8.5,86.8))],0,torso_bone)
        # Bellows or welt pockets modeled as pattern pieces.
        z=83.2 if guest else 87.5
        sewn(p,[row((3.5,8.05,z),(9.7,6.1,z+.65)),row((3.6,8.48,z-1.5),(9.7,6.5,z-.9)),row((4.2,8.17,z-5.3),(8.8,6.75,z-5.6))],0,torso_bone)
        pipe(p,[(side*3.4,8.3,z+.4),(side*6.8,7.8,z+.8),(side*9.6,6.7,z+.9)],[.22,.28,.2],1,[torso_bone(z)]*3,8)
        u,e,w=[bones[tag+n] for n in ('up_arm','forearm','wrist')]
        coords=[u-[side*4.9,0,.7],u-[side*2.7,0,.15],u,u*.82+e*.18,u*.59+e*.41,u*.32+e*.68,u*.08+e*.92,e*.91+w*.09,e*.73+w*.27,e*.47+w*.53,e*.20+w*.80,e*.070+w*.930,e*.018+w*.982]
        radii=[2.2,4.1,5.05,5.62,5.6,5.12,4.75,4.58,4.55,4.23,3.78,3.44,3.12]
        def sleeve(i,u):
            c=coords[i];a=tau*u
            compression=math.exp(-((i-6)/2.4)**2)
            r=radii[i]*(1+.04*math.cos(3*a+i*.45)+compression*.065*math.sin(2*a+i*1.5))
            skin=mixture(tag+'up_arm',tag+'forearm',float(np.clip((i-4)/4,0,1)))
            if i<3:skin=mixture('Spine4',tag+'up_arm',(.2,.45,.77)[i])
            if i>=11:skin=mixture(tag+'forearm',tag+'wrist',(.18,.40)[i-11])
            return c+[side*(compression*.6*math.sin(a+i)),r*.92*math.cos(a),side*r*math.sin(a)],skin
        p.grid(22,len(coords),0,sleeve,caps=True)
        pipe(p,[e*.14+w*.86,e*.09+w*.91,e*.008+w*.992],[(3.72,3.56),(3.64,3.53),(3.18,3.12)],1,[tag+'forearm',mixture(tag+'forearm',tag+'wrist',.17),mixture(tag+'forearm',tag+'wrist',.48)],18)
        pipe(p,[e*.10+w*.90,w,w+[side*2.4,.05,0]],[(2.08,2.13),(2.12,2.21),(2,2.12)],6,[tag+'forearm',tag+'wrist',tag+'wrist'],16)
        if not guest:
            pipe(p,[u+[side*.2,0,4],u+[side*2.9,-.1,4.9],u+[side*5,-.3,4.35]],[(1.15,.55),(1.05,.58),(.9,.42)],1,tag+'up_arm',10)
    for z in (70,77,84,91):
        ell(p,(.25,7.85 if z<80 else 8.42,z),(.35,.28,.38),11,torso_bone(z),8)

def trousers(p,side,tag,guest):
    hip,knee,ankle=[bones[tag+n] for n in ('upLeg','leg','foot')]
    # From cuff to seat, including compression folds above the shoe and behind the knee.
    line=[(7,3.52,3.72),(8.4,3.93,4.1),(10.5,3.78,4),(12.6,4.12,4.12),(15.1,4.28,4.48),(20,4.05,4.32),(27.5,4.55,4.77),(31.3,4.76,4.65),(33.7,4.79,4.67),(35.9,4.48,4.58),(38.5,5.12,5.32),(43,5.48,5.78),(50,5.92,6.4),(58,6.24,6.7),(64.3,6.35,6.68)]
    def point(i,u):
        z,rx,ry=line[i];a=u*tau
        if z<knee[2]:center=ankle+(knee-ankle)*((z-ankle[2])/(knee[2]-ankle[2]))
        else:center=knee+(hip-knee)*((z-knee[2])/(hip[2]-knee[2]))
        ripple=math.exp(-((z-33)/6.7)**2)+.83*math.exp(-((z-12)/4.5)**2)
        v=.055*math.cos(a*4+.33*i)+.09*ripple*math.sin(a*3+.96*i)
        return (center[0]+rx*math.sin(a)*(1+v),center[1]-ry*math.cos(a)*(1+v),z+ripple*1.05*math.cos(a*2+.65*i)),mixture(tag+'leg',tag+'upLeg',float(np.clip((z-30)/9,0,1)))
    p.grid(26,len(line),2,point,caps=True)

def shoe(p,side,tag,guest):
    # Transverse sections of an asymmetric shoe last. y is heel-to-toe;
    # the medial arch lifts the sole separately from the flex at the ball.
    ankle=bones[tag+'foot'];cx=ankle[0]
    rows=[(-9.0,1.65,5.25),(-8.4,2.85,6.65),(-7.2,3.22,7.65),(-5.15,3.38,8.35),(-3.1,3.22,8.0),(-1.1,3.14,6.8),(1.0,3.69,5.45),(3.25,4.12,4.22),(5.55,4.10,3.55),(7.25,3.62,3.12),(8.65,2.80,2.74),(9.42,1.55,2.42),(9.63,.5,2.31)]
    frac=[-1,-.95,-.74,-.42,0,.42,.74,.95,1]
    heights=[0,.26,.64,.89,1,.89,.64,.26,0]
    def weight(y):return mixture(tag+'foot',tag+'ball',float(np.clip((y-1)/6,0,.92)))
    def values(y,r,h,k):
        u=frac[k];arch=math.exp(-((y+1.9)/2.6)**2)
        skew=-side*.63*max(0,(y+.3)/10)
        width=r*(1-(.16 if side*u<0 else .03)*arch)
        heel_lift=0 if guest else 1.38*float(np.clip((-y+1)/3.6,0,1))
        bottom=.34+heel_lift+(.56 if guest else .89)*arch+.68*max(0,(y-5)/4.63)**2
        base=bottom+(1.34 if guest else .80)
        return cx+skew+u*width,y,base+(h-base)*heights[k],bottom
    # One continuous cross-section for upper, sole edge and tread. Separate
    # material UVs below the welt without superimposing two closed volumes.
    rings=[];upper=12 if guest else 3
    for i,(y,r,h) in enumerate(rows):
        crown=[values(y,r,h,k) for k in range(len(frac))]
        section=[(x,yy,z) for x,yy,z,_ in crown]
        section.extend((x+(.09 if k==8 else -.09 if k==0 else 0),yy,bottom) for k,(x,yy,_,bottom) in reversed(list(enumerate(crown))))
        rings.append([p.point(q,(j/(len(section)-1),i/(len(rows)-1)),upper,weight(y)) for j,q in enumerate(section)])
    for a,b in zip(rings,rings[1:]):
        for j in range(len(a)):
            k=(j+1)%len(a)
            if j>=8:p.surface_tiles[len(p.f)]=13;p.surface_tiles[len(p.f)+1]=13
            p.f.extend([(a[j],a[k],b[k]),(a[j],b[k],b[j])])
    # The small front and heel end walls are split at the welt to preserve its colour.
    for ring,rev in ((rings[0],True),(rings[-1],False)):
        for k in range(8):
            ids=(ring[k],ring[k+1],ring[16-k],ring[17-k]);tris=[(ids[0],ids[1],ids[2]),(ids[0],ids[2],ids[3])]
            for tri in tris:p.f.append(tri[::-1] if rev else tri)
    # Eyestays, laces and contrasting vamp/quarter seams follow the last.
    def on(y,k):
        v=[np.interp(y,[r[0] for r in rows],[r[n] for r in rows]) for n in (1,2)]
        x,_,z,_=values(y,*v,k);return np.array((x,y,z+.12))
    if not guest:
        # Separate stacked heel with a flat breast under the arch.
        heel=[(-1.7,-8.8),(-2.75,-8),(-3.05,-6.7),(-2.99,-3.65),
              (2.93,-3.65),(3.02,-6.7),(2.69,-8),(1.66,-8.8)]
        rings=[]
        for z,factor in ((.26,.94),(.53,1),(1.92,1)):
            rings.append([p.point((cx+u*factor,v,z),(i/8,z/2),13,tag+'foot') for i,(u,v) in enumerate(heel)])
        for low,high in zip(rings,rings[1:]):
            for i in range(8):
                j=(i+1)%8;p.f.extend([(low[i],low[j],high[j]),(low[i],high[j],high[i])])
        for ring,rev in ((rings[0],True),(rings[-1],False)):
            for i in range(1,7):
                tri=(ring[0],ring[i],ring[i+1]);p.f.append(tri[::-1] if rev else tri)
    # A curved toe overlay and two separately cut quarters are stitched onto the upper.
    for yrows,cols,tile in [((5.0,5.55,7.25,8.65,9.42),range(1,8),3 if guest else 12),
                             ((-7.2,-5.15,-3.1,-1.1,1.0),range(1,4),14 if guest else 12),
                             ((-7.2,-5.15,-3.1,-1.1,1.0),range(5,8),14 if guest else 12)]:
        patch=[]
        for i,y in enumerate(yrows):
            row=[]
            for j,k in enumerate(cols):
                q=on(y,k);q[0]+=.075*frac[k];q[2]+=.055
                row.append(p.point(q,(j/(len(cols)-1),i/(len(yrows)-1)),tile,weight(y)))
            patch.append(row)
        for a,b in zip(patch,patch[1:]):
            for j in range(len(cols)-1):p.f.extend([(a[j],a[j+1],b[j+1]),(a[j],b[j+1],b[j])])
    for k in (2,6):
        pipe(p,[on(y,k) for y in (-5,-2,.2,2.5,4.0)],[.19,.24,.22,.18,.12],14 if guest else 3,tag+'foot',8)
    for y in (-2.9,-1.5,-.1,1.3):
        for a,b in ((3,5),(5,3)):
            pipe(p,[on(y,a),on(y+.42,4),on(y+.85,b)],[.12,.14,.12],14 if guest else 1,tag+'foot',6)
    pipe(p,[on(5.1,k) for k in range(1,8)],[.11]*7,14 if guest else 3,[weight(5.1)]*7,6)

def hands(p):
    for sign,tag in ((1,'l_'),(-1,'r_')):
        wrist=bones[tag+'wrist']
        palm=wrist+np.array([sign*2.3,0,0])
        ell(p,palm,(3.3,2.15,1.40),6,tag+'wrist',14)
        for j,length in enumerate((3.0,3.55,3.35,2.72)):
            y=(j-1.5)*.97
            start=palm+np.array([sign*2,y,-.23])
            end=start+np.array([sign*length,.16*y,-.58])
            pipe(p,[start,.5*(start+end)+[0,0,.15],end],
                 [.55,.50,.28],6,tag+'wrist',8)
        ell(p,palm+[sign*.3,2.,-.52],(1.62,1.26,.90),6,tag+'wrist',10)

def portrait(p,guest,hair=True):
    width=6.2 if guest else 6.65
    shell(p,[(0,1,z,width*wx,7.2*dy,'Head') for z,wx,dy in
             [(99.5,.36,.42),(101,.58,.69),(105,.86,.86),(110,1,1),
              (114,.97,.99),(117,.72,.78),(119,.28,.32)]],5,36)
    for side in (-1,1):
        ell(p,(side*2.28,7.65,110),(.92,.32,.36),10,'Head',12)
    if not hair:return
    if guest:
        # Swept sculpted bob. Hairline dives behind the ears; no sphere cap.
        def hair(i,u):
            t=tau*u;v=i/10;back=.5+.5*math.cos(t)
            lower=113.8-11.5*back-1.0*math.sin(t*2);ang=(.14+1.58*v)
            x=(7.15+.17*math.cos(15*t-.9*v))*math.sin(t)*math.sin(ang)
            y=.85-(7.4+.25*math.sin(13*t+v))*math.cos(t)*math.sin(ang)
            return (x-.65*(1-v),y,119.4-(119.4-lower)*(1-math.cos(v*math.pi*.5))), 'Head'
        p.grid(48,11,10,hair,caps=True)
        for side in (-1,1):
            pipe(p,[(side*5.1,3.2,116.1),(side*6.45,3.8,113.4),(side*6.25,4.48,110),(side*6.0,4.55,107.5)],[(.64,.73),(.88,.77),(.70,.57),(.18,.25)],10,'Head',10)
    else:
        shell(p,[(0,1.25,z,rx,ry,'Head') for z,rx,ry in [(111.8,6.55,7.75),(112.4,7.05,7.85),(113.15,7.35,7.95),(115.6,7.52,7.65),(117.7,6.52,6.4),(119.1,4.18,4.38),(119.5,.48,.51)]],0,34,.013)
        # A curved peak, broad at the band and tapered at its tip.
        sewn(p,[((-5.95,4.0,112.7),(5.95,4.0,112.7)),((-6.2,7.85,112.55),(6.2,7.85,112.55)),((-4.35,10.68,112.1),(4.35,10.68,112.1)),((-1.4,11.3,112.05),(1.4,11.3,112.05))],1,'Head')

def accessories(p,guest):
    if guest:
        sewn(p,[((-7.7,4.9,98.8),(-6.3,5.5,99)),((-4.1,8.7,92),(-2.55,8.9,92.2)),((1.0,8.95,84.7),(2.6,8.9,84.9)),((6.55,7.6,76.2),(8.15,7.2,76.5)),((10.2,5.0,69),(11.8,4.7,69.1))],4,torso_bone)
        # Folded messenger satchel, gusset, flap and brass clasp.
        sewn(p,[((8.1,7.2,72),(15.7,3.8,72.4)),((7.8,7.75,68.6),(16.8,4.55,69)),((8.8,6.55,61.6),(15.7,3.6,62))],4,'Hips')
        sewn(p,[((7.65,7.85,72.4),(15.9,4.55,72.8)),((8.35,8.05,68.8),(16,4.95,69.2)),((9.25,7.72,67.6),(15.65,5.25,67.8))],14,'Hips')
        ell(p,(12.15,6.85,67.8),(.65,.32,.8),11,'Hips',12)
    else:
        for s in (-1,1):
            pipe(p,[(s*3.35,4.9,100.05),(s*3.2,7.45,95),(s*1.8,8.8,90),(0,8.9,85.8)],[.30,.35,.31,.25],7,'Spine4',8)
        sewn(p,[((-2.05,9.04,85.6),(2.05,9.04,85.6)),((-2.05,8.97,80.1),(2.05,8.97,80.1))],8,torso_bone)
        pipe(p,[(0,8.56,86.6),(0,8.95,86.0),(0,8.97,85.4)],[.29,.34,.28],11,[torso_bone(86.6)]*3,8)
        sewn(p,[((7.4,6.2,72.2),(11.45,5,72.3)),((7.45,6.4,65.9),(11.5,5.1,66))],3,'Hips')
        pipe(p,[(10.45,5.1,72.35),(10.52,5.2,75.5),(10.7,5.2,77)],[.35,.33,.2],3,'Hips',8)
        for z in (70,69,68):pipe(p,[(8.4,6.3,z),(10.4,5.75,z+.1)],[.12,.12],11,'Hips',6)

def orient_closed_parts(positions,faces):
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    edges=faces[:,[0,1,1,2,2,0]].reshape(-1,2)
    graph=coo_matrix((np.ones(len(edges)),edges.T),shape=(len(positions),len(positions)))
    _,groups=connected_components(graph,directed=False)
    labels=groups[faces[:,0]]
    for label in np.unique(labels):
        subset=faces[labels==label]
        edges=np.sort(subset[:,[0,1,1,2,2,0]].reshape(-1,2),axis=1)
        if not np.all(np.unique(edges,axis=0,return_counts=True)[1]==2):continue
        verts=positions[subset];verts=verts-verts.reshape(-1,3).mean(axis=0)
        if np.sum(np.einsum('ij,ij->i',verts[:,0],np.cross(verts[:,1],verts[:,2])))<0:
            faces[labels==label]=subset[:,::-1]
    return faces

def pattern_uv(p,faces,positions):
    uv=np.asarray(p.uv)[faces].copy()
    for i,tile in p.surface_tiles.items():
        uv[i]=((uv[i]*4)%1+np.array([tile%4,tile//4]))*.25
    delta=uv[:,1:]-uv[:,:1]
    area=abs(delta[:,0,0]*delta[:,1,1]-delta[:,0,1]*delta[:,1,0])
    # Give cut edges, end grain and narrow gussets their own planar islands.
    for i in np.where(area<1e-8)[0]:
        tri=positions[faces[i]];n=np.cross(tri[1]-tri[0],tri[2]-tri[0])
        flat=np.delete(tri,np.argmax(abs(n)),axis=1)
        span=np.ptp(flat,axis=0).max()
        if span>0:uv[i]=np.floor(uv[i,0]*4)/4+.12+(flat-flat.mean(axis=0))*(.12/span)
    return uv

def build(visitor=False):
    p=Part();p.surface_tiles={}
    jacket(p,visitor)
    shell(p,[(0,-.2,z,rx,ry,'neck') for z,rx,ry in [(98.4,4.2,4.2),(99.6,4.6,4.2),(101.2,4.1,3.8)]],14,28)
    for s,tag in ((1,'l_'),(-1,'r_')):
        trousers(p,s,tag,visitor);shoe(p,s,tag,visitor)
    hands(p);portrait(p,visitor);accessories(p,visitor)
    # The UE animation bake uses forward, across, up. Preserve facing after the reflection.
    positions=np.asarray(p.v)[:,[1,0,2]]
    p.f=orient_closed_parts(positions,np.asarray(p.f)[:,[0,2,1]].copy())
    return p,positions
