"""Reference joints in artist coordinates (across, forward, up)."""
import numpy as np

_center = dict(Hips=(0,0,63), Spine1=(0,0,70), spine2=(0,0,78),
               spine3=(0,0,85), Spine4=(0,0,94), neck=(0,0,99),
               Head=(0,0,106))
_side = dict(up_arm=(13,0,94), forearm=(30,0,93), wrist=(46,.4,92),
             upLeg=(6,0,64), leg=(6.3,.4,35), foot=(6.3,-2.5,6),
             ball=(6.3,5,2))
bones = {name:np.array(point,dtype=float) for name,point in _center.items()}
for side,sign in [('l_',1),('r_',-1)]:
    for name,(x,y,z) in _side.items():
        bones[side+name]=np.array([sign*x,y,z])
