from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bpy, math, struct
from mathutils import Vector, Matrix
import numpy as np
from paths import W,G,OUT
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
image=bpy.data.images.load(str(G/'surfaces/鉴赏器物图集.png'));image.pack()
atlas=bpy.data.materials.new('馆藏器物 · 图集');atlas.use_nodes=True;atlas['slot']=34
node=atlas.node_tree.nodes.new('ShaderNodeTexImage');node.image=image
atlas.node_tree.links.new(node.outputs['Color'],atlas.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
verts=[];faces=[];tex=[];pi=math.pi
def surface(rows,n,tile,cap=True,heights=None):
    start=len(verts);verts.extend(v for row in rows for v in row)
    def face(ids,uv):faces.append([start+i for i in ids]);tex.append((tile,uv))
    for k in range(len(rows)-1):
        for j in range(n):
            q=(j+1)%n;u=j/n;v=(j+1)/n;h=k/(len(rows)-1);H=(k+1)/(len(rows)-1)
            if heights is not None:h,H=heights[k:k+2]
            face([k*n+j,k*n+q,(k+1)*n+q,(k+1)*n+j],[(u,h),(v,h),(v,H),(u,H)])
    if cap:
        for k,js in [(0,list(reversed(range(n)))),(len(rows)-1,list(range(n)))]:
            f=[k*n+j for j in js];uv=[(.5+.495*math.cos(2*pi*j/n),.5+.495*math.sin(2*pi*j/n)) for j in js]
            face(f,uv)
def lat(rings,tile,n=80,cap=True):
    heights=None
    if tile in (4,5,8):
        # Use actual traveled distance, including horizontal lip and foot-ring sections.
        length=np.r_[0,np.cumsum(np.linalg.norm(np.diff(rings,axis=0),axis=1))]
        peak=int(np.argmax(np.asarray(rings)[:,1]))
        if 0<peak<len(rings)-1:
            heights=np.r_[length[:peak+1]/length[peak],1-(length[peak+1:]-length[peak])/(length[-1]-length[peak])]
        else:heights=length/length[-1]
    surface([[(r*math.cos(2*pi*j/n),r*math.sin(2*pi*j/n),z) for j in range(n)] for r,z in rings],n,tile,cap,heights)
def pipe(points,r,tile,n=14):
    p=[Vector(v) for v in points];rows=[]
    for i,v in enumerate(p):
        t=(p[min(len(p)-1,i+1)]-p[max(i-1,0)]).normalized()
        ref=Vector((0,1,0)) if abs(t.y)<.86 else Vector((0,0,1))
        a=t.cross(ref).normalized();b=t.cross(a).normalized()
        rows.append([tuple(v+r*(a*math.cos(j*2*pi/n)+b*math.sin(j*2*pi/n))) for j in range(n)])
    surface(rows,n,tile)
def rounded(w,h,r):
    pts=[]
    for cx,cy,a in [(w-r,h-r,0),(-w+r,h-r,90),(-w+r,-h+r,180),(w-r,-h+r,270)]:
        for j in range(6):
            t=math.radians(a+j*90/5);pts.append((cx+r*math.cos(t),cy+r*math.sin(t)))
    return pts
def slab(levels,tile):
    surface([[(x,y,z) for x,y in rounded(w,h,r)] for w,h,r,z in levels],24,tile)
def shiftpart(k,axis,angle,offset):
    m=Matrix.Rotation(angle,3,axis)
    for i in range(k,len(verts)):verts[i]=tuple(m@Vector(verts[i])+Vector(offset))
def lens(x,y,z,r,tile):
    k=len(verts);lat([(r*.90,-.035),(r,0),(r,.03),(r*.88,.048)],tile,36);shiftpart(k,'X',pi/2,(x,y,z))
def mirror():
    lat([(.95,-.045),(1,-.035),(1,.018),(.98,.043)],0,120)
    lat([(.94,.040),(.94,.046)],6,120)
    for j in range(24):
        a=2*pi*j/24
        pipe([(.35*math.cos(a),.35*math.sin(a),.05),(.39*math.cos(a+.05),.39*math.sin(a+.05),.055),(.43*math.cos(a+.025),.43*math.sin(a+.025),.05)],.008,1,8)
    for rad in (.30,.34,.90,.965):
        lat([(rad-.009,.041),(rad,.059),(rad+.009,.041),(rad,.037),(rad-.009,.041)],1,96,False)
    p=[(.23*math.cos(t),0,.047+.15*math.sin(t)) for t in np.linspace(0,pi,30)]
    pipe(p,.043,0);shiftpart(0,'X',pi/2,(0,0,0))
def vessel():
    slab([(.65,.35,.05,-.40),(.78,.44,.06,-.29),(1,.55,.075,.01),(1.02,.56,.075,.05)],0)
    slab([(1,.55,.07,.06),(.99,.55,.07,.10),(.76,.37,.065,.31),(.66,.32,.06,.34)],0)
    for z,w,h in [(-.20,.84,.48),(-.13,.918,.526),(.03,1.015,.56),(.11,.985,.55),(.24,.84,.43)]:
        slab([(w,h,.06,z),(w+.008,h+.008,.06,z+.018)],1)
    for side in (-1,1):
        pipe([(side*.96,-.17,0),(side*1.13,-.14,-.015),(side*1.15,0,-.09),(side*1.13,.14,-.015),(side*.96,.17,0)],.05,0)
        for yy in (-.16,.16):
            bead(side*.994,yy,.015,.087,.073,.068,0)
            bead(side*1.046,yy-.018,.039,.032,.043,.024,1)
        for f in (-1,1):
            k=len(verts);slab([(.12,.08,.014,-.55),(.12,.08,.02,-.48),(.07,.075,.02,-.39)],0)
            shiftpart(k,'Z',0,(side*.58,f*.29,0))
def phone():
    slab([(.48,.91,.075,-.06),(.49,.93,.085,-.035),(.49,.93,.085,.035),(.47,.91,.08,.065)],3)
    slab([(.441,.845,.075,.064),(.441,.845,.075,.072)],2)
    for x in (-.275,-.055):
        k=len(verts);lat([(.079,-.10),(.093,-.09),(.093,-.061)],3,32);shiftpart(k,'Z',0,(x,.71,0))
    pipe([(-.12,.868,.075),(.12,.868,.075)],.009,3)
    shiftpart(0,'X',pi/2,(0,0,0))
def projector():
    slab([(.78,.51,.15,-.34),(.89,.6,.15,-.27),(.89,.6,.15,.16),(.83,.55,.13,.25)],3)
    slab([(.84,.55,.14,.24),(.82,.54,.13,.27)],1)
    for i in range(10):
        x=-.70+i*.063;pipe([(x,-.603,-.18),(x+.07,-.603,.09)],.014,1,8)
    lens(.40,-.62,-.01,.245,1);lens(.40,-.68,-.01,.196,2);lens(.40,-.72,-.01,.108,3)
    lat([(.25,.27),(.27,.29),(.24,.32)],2,48)
def jar():
    body([(.34,-.88),(.42,-.85),(.48,-.71),(.66,-.50),(.77,-.10),(.74,.24),(.59,.45),(.35,.54),(.29,.65),(.30,.79),(.37,.83),(.37,.91),(.28,.91),(.25,.80),(.26,.65),(.39,.50),(.58,.30),(.59,.20)],4)
    for idx in range(3):
        angle=np.linspace(0,math.tau,161);h=-.12+idx*.045
        pipe([((.767-.016*idx)*math.cos(a),(.767-.016*idx)*math.sin(a),h+.012*math.sin(9*a)) for a in angle],.008,4,8)
    for sign in (-1,1):pipe([(sign*.62,0,.3),(sign*.78,0,.47),(sign*.72,0,.55),(sign*.53,0,.49)],.048,4)
def gourd():
    body([(.31,-1),(.37,-.97),(.39,-.89),(.53,-.7),(.59,-.46),(.56,-.2),(.43,-.01),(.25,.12),(.23,.24),(.30,.34),(.35,.49),(.32,.63),(.22,.75),(.13,.83),(.12,.96),(.15,.98),(.15,1.02),(.10,1.02),(.097,.91)],5,96)
    for r,z in ((.365,-.96),(.122,.954)):band(r,z,.009,5)
exec(compile((W/'artisan_forms.py').read_text('utf8'),str(W/'artisan_forms.py'),'exec'))
def finish(id,name):
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
    ob=bpy.data.objects.new(name,me);s.collection.objects.link(ob);me.materials.append(atlas);ob['item_id']=id
    layer=me.uv_layers.new()
    for f,(slot,coords) in zip(me.polygons,tex):
        f.use_smooth=len(f.vertices)==4
        for k,(u,v) in zip(f.loop_indices,coords):
            layer.data[k].uv=((slot%4+.009+.982*u)/4,1-(slot//4+.009+.982*(1-v))/4)
    verts.clear();faces.clear();tex.clear()
    me.calc_loop_triangles();vs=np.array([v.co[:] for v in me.vertices]);ns=np.array([a.vector[:] for a in me.corner_normals])
    uv=np.array([a.vector[:] for a in layer.uv]);uv[:,1]=1-uv[:,1];iv=np.array([t.vertices[:] for t in me.loop_triangles]);il=np.array([t.loops[:] for t in me.loop_triangles])
    data=np.concatenate((vs[iv],ns[il],uv[il]),axis=2).astype('<f4');return data
things=[(0,'见日之光镜',mirror),(1,'蔡侯青铜簠',vessel),(2,'黑客手机',phone),(3,'全息投影仪',projector),(5,'原始瓷水波纹双系壶',jar),(6,'青花瑞兽云鹤纹葫芦瓶',gourd),(7,'粉彩轧道花卉纹罐',porcelain),(8,'错银铜带钩',belt),(9,'朱漆曲柄人兽蛇纹双连杯',cups),(10,'人蛇纹木雕带盖烟盒',boxcarving),(11,'博局镜',squaremirror),(12,'彩绘马',horse),(13,'铜当卢',forehead)]
with (OUT/'collection.mesh').open('wb') as file:
    file.write(struct.pack('<i',len(things)))
    for i,name,make in things:
        make();data=finish(i,name);file.write(struct.pack('<ii',i,data.shape[0]*3));file.write(data.tobytes())
        ob=bpy.data.objects[name];ob.location.x=i*2.7
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(G/'馆藏与设备.blend'))
