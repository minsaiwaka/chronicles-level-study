"""Bake a small joint hierarchy into the renderer's 30 Hz vertex clips."""
import math
import struct
import numpy as np
from scipy.spatial.transform import Rotation
from paths import OUT, GEN
from rig import bones
from npc_model import build, hands, pattern_uv
from museum_people import people, build_person
from opening_person import build as opening_visitor
from traveler import make, Part

clips = ['Idle','Run','Walk','Sprint','Crouch','Sneak','Launch','StillJump',
         'Float','Land','RestLand','Slide','Cling','Climb','Vault','PullUp']
gaits = {'Walk':(32,94), 'Run':(24,160), 'Sprint':(20,184), 'Sneak':(38,66)}
parents = {'Hips':None,'Spine1':'Hips','spine2':'Spine1','spine3':'spine2',
           'Spine4':'spine3','neck':'Spine4','Head':'neck'}
for tag in ('l_','r_'):
    for chain,parent in [(('up_arm','forearm','wrist'),'Spine4'),
                         (('upLeg','leg','foot','ball'),'Hips')]:
        for joint in chain:
            parents[tag+joint]=parent
            parent=tag+joint

def motion_frame(name,t):
    """Angles about forward (roll) and across (pitch); neutral arms hang down."""
    a=2*math.pi*t
    low=name in ('Sneak','Crouch','Slide')
    airborne=name in ('Launch','StillJump','Float','Vault')
    climb=name in ('Cling','Climb','PullUp')
    gait={'Walk':23,'Run':42,'Sprint':52,'Sneak':19}.get(name,0)
    bend=29 if low else 18 if airborne else 0
    angles={'Spine1':(0,10 if low else 6 if gait>30 else 0)}
    for tag,sign in [('l_',1),('r_',-1)]:
        wave=math.sin(a)*sign
        reach=math.sin(math.pi*t)
        thigh=-gait*wave-bend
        knee=max(0,-wave)*gait*1.05+bend*1.65
        arm=gait*wave*.72
        if climb:
            thigh=-24-19*(wave if name=='Climb' else reach)
            knee=44+thigh*-.4
            arm=-136+17*(wave if name=='Climb' else reach)
        if name in ('Land','RestLand'):
            thigh=-24*reach;knee=43*reach
        angles[tag+'upLeg']=(0,thigh)
        angles[tag+'leg']=(0,knee)
        angles[tag+'foot']=(0,-(thigh+knee)*.83)
        angles[tag+'up_arm']=(-sign*77,arm)
        angles[tag+'forearm']=(0,-16-(22 if gait>30 else 0)-8*abs(wave))
    transforms={}
    for joint,parent in parents.items():
        pivot=bones[joint][[1,0,2]]
        roll,pitch=angles.get(joint,(0,0))
        rot=Rotation.from_euler('yx',[pitch,roll],degrees=True).as_matrix()
        mat=np.eye(4);mat[:3,:3]=rot;mat[:3,3]=pivot-rot@pivot
        if parent:mat=transforms[parent]@mat
        transforms[joint]=mat
    return transforms

def hero():
    combined=Part();combined.surface_tiles={}
    parts=make()
    hands(parts[0])
    for part in parts:
        base=len(combined.v)
        combined.v.extend(part.v);combined.w.extend(part.w);combined.uv.extend(part.uv)
        combined.f.extend(tuple(base+i for i in tri[::-1]) for tri in part.f)
    return combined,np.asarray(combined.v)[:,[1,0,2]]

def bake(stem,model,actions):
    part,positions=model
    faces=np.asarray(part.f,dtype='<i4')
    uv=pattern_uv(part,faces,positions).astype('<f4')
    joints={name:[] for name in parents}
    for vertex,mix in enumerate(part.w):
        for joint,weight in mix.items():joints[joint].append((vertex,weight))
    influences=[]
    for name,rows in joints.items():
        if rows:
            ids,weights=np.asarray(rows).T;ids=ids.astype(int)
            influences.append((name,ids,weights[:,None],positions[ids]))
    with (OUT/(stem+'.mesh')).open('wb') as f:
        f.write(struct.pack('<3i',len(positions),len(faces),len(actions)))
        f.write(faces.tobytes());f.write(uv.tobytes())
        for action in actions:
            intervals=gaits.get(action,(45 if action=='PullUp' else 30,0))[0]
            f.write(struct.pack('<ii',clips.index(action),intervals+1))
            for i in range(intervals+1):
                phase=i/intervals
                matrices=motion_frame(action,phase);posed=np.zeros_like(positions)
                for joint,ids,weights,points in influences:
                    m=matrices[joint]
                    posed[ids]+=(points@m[:3,:3].T+m[:3,3])*weights
                posed[:,2]-=posed[:,2].min()-.016
                f.write(np.rint(posed*64).astype('<i2').tobytes())
    return positions

def make_actors():
    main=bake('traveler',hero(),clips)
    disguise=bake('visitor',build(True),clips)
    bake('attendant',build(False),['Idle','Walk','Run'])
    for i,(stem,*_) in enumerate(people):
        bake(stem,build_person(i),['Idle','Walk','Run'] if i>=5 else ['Idle','Walk'])
    bake('prologue',opening_visitor(),['Idle','Walk'])
    with (OUT/'stair.skin').open('wb') as file:
        for positions in (main,disguise):
            p=positions.copy();side=p[:,1]>0
            for group in (side,~side):
                sole=group&(p[:,2]<3.1)
                p[group,0]-=(p[sole,0].max()+p[sole,0].min())*.5
                p[group,2]-=p[sole,2].min()
            file.write(struct.pack('<i',len(p)))
            file.write(np.column_stack((p,side)).astype('<f4').tobytes())
    tables=[]
    for name,(intervals,length) in gaits.items():
        values=','.join(f'{v:.5f}f' for v in np.linspace(0,length,intervals+1))
        tables.append(f'static constexpr float {name}Distance[] = {{{values}}};')
    (GEN/'Stride.inc').write_text('\n'.join(tables)+'\n','ascii')
    roots=[]
    for t in np.linspace(0,1,46):
        slide=t*t*(3-2*t);lift=1-(1-t)**2
        roots.append('{%.5ff,%.5ff}'%(-56*(1-slide),-90*(1-lift)))
    (GEN/'LedgeRoot.inc').write_text('static constexpr P ledgeRoot[] = {'+','.join(roots)+'};\n','ascii')

if __name__=='__main__':make_actors()
