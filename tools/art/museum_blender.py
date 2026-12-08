from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bpy,math,random,struct
import numpy as np
from mathutils import Vector
from paths import W,G,T,OUT
S=.014;pi=math.pi;rng=random.Random(641)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
def collection(name):
    a=bpy.data.collections.new(name);sc.collection.children.link(a);return a
C=collection('01  石壁与玻璃幕墙');P=collection('02  可行走楼层与检修梯');D=collection('03  陈列与馆藏');L=collection('04  日光与展柜灯');V=collection('05  窗外远山');F=collection('06  前景与水庭')
atlas=bpy.data.images.load(str(T/'Gallery_StoneWoodMetal.png'));norm=bpy.data.images.load(str(T/'Gallery_NormalRoughness.png'));norm.colorspace_settings.name='Non-Color'
def img(path):return bpy.data.images.load(str(path),check_existing=True)
mountain=lambda n:img(T/(n+'.png'))
extra={18:mountain('ridge_near'),19:img(T/'ExhibitionSign.png'),21:mountain('ridge_far'),22:mountain('ridge_mid'),23:mountain('ridge_near'),24:mountain('grove'),25:img(T/'lamp.png')}
colors=[(185,177,151),(119,126,121),(132,88,56),(49,60,59),(87,57,41),(157,158,145),(154,125,76),(35,44,45),(173,168,146),(66,73,73),(145,100,67),(180,146,92),(131,62,47),(67,93,87),(219,208,178),(53,63,61)]
names=['砂岩','灰岩','白橡木','深色铝框','胡桃木','水磨石','拉丝黄铜','铸铁','清水混凝土','镀锌钢','展柜木饰面','黄铜包边','朱砂漆','青石','灰泥','片麻岩','夹层玻璃','暖白灯','使团长卷','展览铭牌','青白瓷','远峰','双峰','山崖','树线','灯罩','水庭','青花釉彩']
materials=[]
extra[20]=img(T/'青花缠枝纹.png');extra[28]=img(T/'铜锈与雷纹.png');names.append('雷纹青铜')
for i,name in enumerate(names):
    m=bpy.data.materials.new(name);m['slot']=i;m.use_nodes=True;nodes=m.node_tree.nodes;links=m.node_tree.links;bs=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Roughness'].default_value=.65
    if i<16:
        b=nodes.new('ShaderNodeTexImage');b.image=atlas;links.new(b.outputs['Color'],bs.inputs['Base Color'])
        t=nodes.new('ShaderNodeTexImage');t.image=norm;normal=nodes.new('ShaderNodeNormalMap');normal.inputs['Strength'].default_value=.63;links.new(t.outputs['Color'],normal.inputs['Color']);links.new(normal.outputs['Normal'],bs.inputs['Normal']);links.new(t.outputs['Alpha'],bs.inputs['Roughness'])
        if i in (3,6,7,9,11):bs.inputs['Metallic'].default_value=.76
    elif i in extra:
        t=nodes.new('ShaderNodeTexImage');t.image=extra[i];links.new(t.outputs['Color'],bs.inputs['Base Color'])
        if i in (20,28):bs.inputs['Roughness'].default_value=.19 if i==20 else .54
        if i==28:bs.inputs['Metallic'].default_value=.64
        if 21<=i<=24:links.new(t.outputs['Alpha'],bs.inputs['Alpha'])
    elif i in (16,26):
        bs.inputs['Base Color'].default_value=(.58,.82,.79,1);bs.inputs['Transmission Weight'].default_value=.86;bs.inputs['Roughness'].default_value=.08;bs.inputs['IOR'].default_value=1.49 if i==16 else 1.33
    elif i==17:
        bs.inputs['Emission Color'].default_value=(1,.68,.35,1);bs.inputs['Emission Strength'].default_value=3
    else:
        bs.inputs['Base Color'].default_value=(.83,.85,.68,1) if i==20 else (.055,.16,.26,1);bs.inputs['Roughness'].default_value=.22
    materials.append(m)
def mesh(name,vs,fs,mat,c,uvs=None):
    me=bpy.data.meshes.new(name);me.from_pydata(np.array(vs)*S,[],fs);me.update()
    ob=bpy.data.objects.new(name,me);c.objects.link(ob);me.materials.append(materials[mat])
    uv=me.uv_layers.new();positions=np.asarray(vs)
    for face in me.polygons:
        direction=np.argmax(abs(np.array(face.normal)))
        a,b=(1,2) if direction==0 else (0,2) if direction==1 else (0,1)
        poly=positions[list(face.vertices)];xx=poly[:,a];yy=poly[:,b];uu=(xx-xx.min())/max(.00001,xx.max()-xx.min());vv=(yy-yy.min())/max(.00001,yy.max()-yy.min())
        for j,li in enumerate(face.loop_indices):
            tx,ty=uvs[face.index][j] if uvs is not None else (uu[j],vv[j])
            if mat<16:tx=((mat%4)+.008+.984*tx)/4;ty=(3-mat//4+.008+.984*ty)/4
            uv.data[li].uv=(tx,ty)
    return ob
boxmesh={}
def box(name,x,y,z,w,d,h,m,c=C,bevel=0):
    key=(round(w,3),round(d,3),round(h,3),m)
    if key in boxmesh:o=bpy.data.objects.new(name,boxmesh[key]);c.objects.link(o)
    else:
        v=[(0,0,0),(w,0,0),(w,d,0),(0,d,0),(0,0,h),(w,0,h),(w,d,h),(0,d,h)]
        o=mesh(name,v,[(0,3,2,1),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],m,c);boxmesh[key]=o.data
    o.location=(x*S,y*S,z*S)
    if bevel:
        b=o.modifiers.new('石材倒角','BEVEL');b.width=min(bevel,w*.2,d*.2,h*.2)*S;b.segments=2
    return o

bridge_half_width=41
bridge_start_y=643
bridge_joint=.18

def landing_panel(name,x,y,z,w,d,h,mat,bevel,portals,notch_end,near_edge):
    # Follow the cut edge of a single slab. Keep its top and bottom continuous
    # so the stone/wood grain still spans the entire original panel.
    intervals=[]
    for center in sorted(portals):
        a=max(0,center-bridge_half_width-bridge_joint-x)
        b=min(w,center+bridge_half_width+bridge_joint-x)
        if b>a:intervals.append((a,b))
    if not intervals:return box(name,x,y,z-h,w,d,h,mat,P,bevel)
    edge=0 if near_edge else d
    far_edge=d if near_edge else 0
    outline=[]
    def point(px,py):
        if not outline or outline[-1]!=(px,py):outline.append((px,py))
    previous=0
    for a,b in intervals:
        if a>previous:point(previous,edge);point(a,edge)
        point(a,notch_end-y);point(b,notch_end-y)
        previous=b
    if previous<w:point(previous,edge);point(w,edge)
    point(w,far_edge);point(0,far_edge)
    if not near_edge:outline.reverse()
    n=len(outline)
    vertices=[(px,py,height) for height in (0,h) for px,py in outline]
    faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]
    faces.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
    ob=mesh(name,vertices,faces,mat,P);ob.location=(x*S,y*S,(z-h)*S)
    trim=ob.modifiers.new('板边倒角','BEVEL');trim.width=bevel*S;trim.segments=2
    return ob
def panel(name,x,y,z,w,h,m,c=D):
    return mesh(name,[(x,y,z),(x+w,y,z),(x+w,y,z+h),(x,y,z+h)],[(0,1,2,3)],m,c,[[(0,0),(1,0),(1,1),(0,1)]])
def lathe(name,x,y,z,rings,m,c=D,n=24):
    pts=[];faces=[];uvs=[]
    for r,h in rings:
        for j in range(n):pts.append((x+r*math.cos(j*2*pi/n),y+r*math.sin(j*2*pi/n),z+h))
    for i in range(len(rings)-1):
        for j in range(n):
            k=(j+1)%n;faces.append((i*n+j,i*n+k,(i+1)*n+k,(i+1)*n+j));uvs.append([(j/n,i/len(rings)),((j+1)/n,i/len(rings)),((j+1)/n,(i+1)/len(rings)),(j/n,(i+1)/len(rings))])
    faces+=[tuple(reversed(range(n))),tuple(range(len(pts)-n,len(pts)))];uvs += [[(.5+.47*math.cos(j*2*pi/n),.5+.47*math.sin(j*2*pi/n)) for j in ids] for ids in [reversed(range(n)),range(n)]]
    o=mesh(name,pts,faces,m,c,uvs)
    for f in o.data.polygons[:-2]:f.use_smooth=True
    return o
def beam(name,a,b,r,m,c=C):
    dv=Vector(b)-Vector(a);o=box(name,-r,-r,0,r*2,r*2,dv.length,m,c)
    o.data=o.data.copy();o.data.transform(__import__('mathutils').Matrix.Translation((-r*S,-r*S,0)))
    o.location=Vector(a)*S;o.rotation_euler=dv.to_track_quat('Z','Y').to_euler();return o
def crag(name,x,y,bottom,rx,ry,h,m,c,seed):
    r=random.Random(seed);N=15;angles=[2*pi*(j+r.uniform(-.16,.16))/N for j in range(N)];rad=[r.uniform(.71,1.17) for j in range(N)]
    q=[];fs=[]
    for k,(height,sz) in enumerate([(0,1.11),(.19,1.03),(.43,.86),(.65,.92),(.86,.74),(1,.48)]):
        for j,a in enumerate(angles):
            radius=rad[j]*sz*(1+r.uniform(-.1,.1));q.append((x+rx*(math.cos(a)*radius-.19*height),y+ry*(math.sin(a)*radius+.12*height),bottom+h*(height+r.uniform(-.036,.036))))
    for k in range(5):
        for j in range(N):
            a=k*N+j;b=k*N+(j+1)%N;fs.extend([(a,b,b+N),(a,b+N,a+N)])
    fs.extend([tuple(reversed(range(N))),tuple(range(5*N,6*N))])
    o=mesh(name,q,fs,m,c)
    sub=o.modifiers.new('风化圆角','SUBSURF');sub.levels=2;sub.render_levels=2
    for f in o.data.polygons:f.use_smooth=True
    return o
def spot(name,pos,target,power,color,angle=.94):
    data=bpy.data.lights.new(name,'SPOT');data.energy=power;data.color=color;data.spot_size=angle;data.spot_blend=.60;data.shadow_soft_size=.12
    o=bpy.data.objects.new(name,data);L.objects.link(o);o.location=Vector(pos)*S;o.rotation_euler=(Vector(target)*S-o.location).to_track_quat('-Z','Y').to_euler()
from museum_route import decks as route, lanes, cases, shadows, stairs as flights, lower_limits, ladders
with bpy.data.libraries.load(str(G/'馆藏与设备.blend'),link=False) as (src,dst):
    dst.objects=[n for n in src.objects if n not in ('黑客手机','全息投影仪')]
displaymesh={o['item_id']:o.data for o in dst.objects}
signmat=bpy.data.materials.new('馆藏展签 · 印刷铝板');signmat['slot']=35;signmat.use_nodes=True
signtex=signmat.node_tree.nodes.new('ShaderNodeTexImage');signtex.image=img(T/'展柜铭牌与导视.png')
signmat.node_tree.links.new(signtex.outputs['Color'],signmat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
def sign(label,x,y,z,width,height,tile):
    ob=panel(label,x,y,z,width,height,19,D);ob.data.materials[0]=signmat
    for k in ob.data.uv_layers.active.data:
        u,v=k.uv;k.uv=((tile%2+.006+u*.988)/2,1-(tile//2+.018+(1-v)*.964)/8)
def displayitem(id,x,y,z,size):
    ob=bpy.data.objects.new('馆藏陈列 · '+displaymesh[id].name,displaymesh[id]);D.objects.link(ob)
    ob.scale=(S*size,)*3;ob.location=(x*S,y*S,z*S)
    return ob
# Four public stairs join the lower floor to the front edge of the -384 gallery.
# Cut the same opening through the decking, fascia and under-beams.
wells0=[(a-44,a+t*n) for _,a,t,n,h,y in flights if h==-384]
well_back=617
for left,right,z in route:
    portals=[p for lane in lanes if lane[2]==z for p in lane[3:5]]
    x=left
    while x<right-.01:
        w=min(144,right-x);end=x+w
        wells=[(lo,hi) for lo,hi in wells0 if z==-384 and lo<end and hi>x]
        divisions=sorted({x,end}|{edge for a,b in wells for edge in (a,b) if x<edge<end})
        for a,b in zip(divisions,divisions[1:]):
            cut=any(l<=(a+b)/2<r for l,r in wells)
            y=well_back if cut else 535
            # Fine tile joint only on the original module seam.
            width=b-a-(.35 if b==end else 0)
            if width<=.01:continue
            landing_panel('通路面板',a,y,z,width,771-y,14,5 if z<0 else 2,1,
                          portals,bridge_start_y-bridge_joint,False)
            if not cut:
                box('桥面包边',a,531,z-17,b-a,5,16,3,P);box('黄铜导向线',a,551,z+.04,b-a,2,.42,6,P)
            if z<0:
                by=well_back+1 if cut else 557
                box('石桥边梁',a+.25,by,z-41,b-a-.5,17,27,1,P,1)
                box('内侧承重边梁',a+.25,742,z-39,b-a-.5,11,25,1,P,.8)
                if b-a>16:box('桥底暖光槽',a+8,by-2,z-35,b-a-16,2,1.6,17,P)
            else:box('栈桥钢梁',a,570,z-40,b-a,21,25,7,P)
        x=end
    if z==0:
        for x in np.arange(left+15,right-10,92):
            if any(abs(x+44-portal)<82 for lane in lanes for portal in lane[3:5]):continue
            box('玻璃栏板',x,762,z+6,min(88,right-x),1.8,56,16,P);box('栏板夹座',x+2,758,z,5,8,12,3,P);box('橡木扶手',x-1,760,z+62,min(93,right-x),5,3,2,P)
            if int((x-left)//92)%3==0:box('钢柱',x+3,724,-384,10,15,345,3,P)
for x in ladders:
    for edge in (-13,13):box('检修梯扶手',x+edge,620,-383,3.4,4,392,6,P,1)
    for k in range(16):box('防滑梯级',x-13,620,-372+24*k,29,5,3.6,3,P,1)
def cabinet(x,y,z,width=118):
    box('展柜脚座',x+4,y+2,z,width-8,40,5,3,D,1.1);box('胡桃木展台',x,y,z+5,width,46,46,4,D,1.5)
    box('拉丝铜沿',x-1,y-1,z+50,width+2,48,2.8,6,D,.6);box('绒布衬座',x+3,y+3,z+53,width-6,40,4,14,D)
    box('展柜透光顶',x,y,z+110,width,46,.9,16,D)
    for yy in (y,y+45):box('低铁玻璃',x,yy,z+56,width,1,54,16,D)
    for xx in (x,x+width-1):box('低铁玻璃侧板',xx,y,z+56,1,46,54,16,D)
    for xx in (x+1,x+width-2):
        for yy in (y+.5,y+44.5):box('铜角线',xx,yy,z+55,1,1,56,6,D)
    cx=x+width*.53;cy=y+22
    id=next((int(i) for xx,zz,i in cases if abs(x-xx)<.1 and abs(zz-z)<.1),5)
    size=19 if id==0 else 22 if id==1 else 20
    bottom=-min(v.co.z for v in displaymesh[id].vertices)
    displayitem(id,cx,cy,z+57+bottom*size,size)
    sign('柜前藏品签',x+16,y-.24,z+19,width-32,24,id)
    box('展签',x+15,y+6,z+57,width*.19,9,1,14,D,.3)
for i in range(-4,13):
    x=496*i
    box('山墙背面的石材铺地',x,762,-405,496,580,20,5,C)
    box('幕墙铝框',x,1090,-384,8,15,880,3,C,1);box('夹层幕墙',x+8,1098,-382,488,1.7,870,16,C)
    for z in [-198,92,380]:box('横向幕墙框',x,1089,z,496,11,4,3,C)
    box('展厅顶梁',x,565,365,496,24,36,8,C,2)
    box('采光顶后梁',x,1107,458,496,38,28,0,C,2)
    for j in range(8):
        xx=x+j*62;beam('采光顶木格栅',(xx,585,394),(xx,1120,482),3.8,2)
    if i%2==0:
        box('石柱',x+80,964,-384,38,53,788,0,C,2.2)
        box('檐下灯轨',x+32,842,320,278,3,4,7)
        for j in (45,160,272):
            box('投射灯吊杆',x+j,841,302,2,2,20,3);lathe('铝筒射灯',x+j,841,291,[(4.8,0),(5.2,2),(5.2,12)],3,C);lathe('透镜',x+j,841,290,[(4,0),(4,.9)],17,C)
        spot('3000K 展陈射灯',(x+160,842,292),(x+140,720,-310),1600,(1,.72,.44),.80)
    if i%3!=1:
        for j in range(3):
            crag('采石庭原石',x+52+j*94,1180+j*51,-390,87-j*7,91,178+j*45,15 if j%2 else 1,V,i*36+j+599)
    if i in (-3,-1,2,4,6):
        crag('片麻岩承重山墙',x+220,945,-405,102,101,620,1,C,i+989)
        for j in range(2):crag('山墙基岩',x+122+j*116,902,-394,78,70,126+j*35,15,C,i*7+j+674)
    if i==3:
        xx=x+30;zz=-304 if i<=0 else 60
        for dx in (3,308):box('屏风柱脚',xx+dx,919,-383,8,14,zz+505,3,D)
        box('卷轴装裱底框',xx,905,zz,325,7,112,4,D,1.2)
        panel('画心',xx+7,904.2,zz+7,311,98,18)
        box('展题牌铜框',xx,898,zz-44,175,3,40,6,D);panel('展览题签',xx+2,897.4,zz-42,171,36,19)
    if i in (-2,1,4):box('高侧窗铜饰带',x,1086,210,496,4,3,6)
for x,z,id in cases:cabinet(x,719,z,130)
# Lower conservation gallery, readable through the gaps beneath the player's route.
# The foreground water court and the deeper arcade occupy different depth planes.
def reading_stair(run_start,tread,count,level,center):
    bottom=-548;rise=(level-bottom)/count;top=run_start+tread*count
    near=center-32;far=center+32
    # Extend the toe into the lower corridor. At the head, the slab joins the main deck.
    box('入厅平台',run_start-48,near,bottom-16,48,590-near,16,5,C,.4)
    if level==0:box('上层转角平台',top,near,level-14,58,535-near,14,5,C,.4)
    sign('下行指引',top+1,711,level+76,101,25,0)
    for xx in (top+2,top+95):box('导视牌立脚',xx,712,level,3,3,101,3,D,.3)
    for at,height in [(run_start-24,bottom),(top+26,level)]:
        box('楼梯导向铜嵌',at-10,center-22,height+.015,20,2,.04,6,D)
    profile=[(run_start,bottom)]
    for i in range(count):
        a=run_start+i*tread;b=a+tread
        profile.extend([(a,bottom+(i+1)*rise),(b,bottom+(i+1)*rise)])
    profile.extend([(top,level-15),(run_start,bottom-15)])
    n=len(profile)
    verts=[(a,y,h) for y in (near,far) for a,h in profile]
    faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]
    faces.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
    stairs=mesh('下沉厅楼梯踏步',verts,faces,5,D)
    edge=stairs.modifiers.new('踏鼻磨圆','BEVEL');edge.width=.48*S;edge.segments=2
    for i in range(count):
        a=run_start+i*tread
        box('踏鼻防滑铜条',a+2,near+2,bottom+(i+1)*rise-.22,1.7,far-near-4,.27,6,D,.05)
    for y in (near+2,far-2):
        for i in sorted(set(range(0,count,4))|{count-1}):
            h=bottom+(i+1)*rise
            box('楼梯扶手立柱',run_start+i*tread+6,y-1,h,2,2,44,3,D,.25)
        rail_start=run_start+7;low=bottom+rise+44
        beam('楼梯扶手',(rail_start,y,low),(rail_start+(count-1)*tread,y,low+(count-1)*rise),1.55,2,D)
        beam('平台扶手',(rail_start+(count-1)*tread,y,low+(count-1)*rise),(top+5,y,level+44),1.55,2,D)
        box('平台扶手端柱',top+4,y-1,level,2,2,44,3,D,.25)

for _,a,t,n,h,y in flights:reading_stair(a,t,n,h,y)
for bay in range(-4,13):
    x=bay*430;z=-548;front=590
    is_stair=any(x<=a+t*n<x+430 for _,a,t,n,h,y in flights)
    box('下层展廊水磨石楼板',x,front,z-22,430,376,22,5,C,.8)
    box('回廊青石踢脚',x,875,z,430,20,15,13,C,.8)
    box('展廊后墙',x,903,z,430,16,154,0,C,1)
    for xx in (x+7,x+(371 if is_stair else 223)):
        if any(abs(xx+10-(a-24))<42 for _,a,t,n,h,y in flights):continue
        box('下层清水混凝土柱',xx,603,z,19,30,155,8,C,1.8)
        box('柱脚铜圈',xx-1,601,z,21,33,9,6,C,.7)
        bracey=642 if is_stair else 616
        beam('桥底斜撑',(xx+10,bracey,-421),(xx+53,bracey,-401),3,7,C)
    box('展廊顶灯轨',x+26,743,-410,361,3,4,3,C)
    for xx in (x+70,x+243,x+351):
        lathe('下层洗墙灯',xx,743,-421,[(3.6,0),(4.3,2),(4.3,11)],3,C)
        lathe('暖白灯面',xx,743,-422,[(3.6,0),(3.6,1)],17,C)
    cabinet_bay=any(zc==-548 and xc<x+430 and xc+130>x for xc,zc,_ in cases)
    if bay%3==0:
        box('修复室窗框',x+40,889,z+26,303,12,92,4,D,1.8)
        box('修复窗深色衬板',x+48,887,z+34,287,2,74,7,D)
        for k in range(14):box('修复窗木百叶',x+50+k*20,883,z+36,9,4,70,2,D,.5)
        box('修复工作台',x+62,766,z+38,222,52,7,2,D,1)
        for xx in (x+70,x+266):box('工作台钢脚',xx,770,z,6,34,38,3,D)
        box('修复记录夹',x+112,783,z+45,22,18,1,14,D,.2)
        beam('软毛清扫笔',(x+162,792,z+46),(x+183,795,z+46),.7,2,D)
    elif not is_stair and not cabinet_bay:
        box('阅览案',x+56,776,z+49,120,40,6,2,D,1);box('阅览案底柜',x+65,782,z,100,28,49,4,D,1);box('候展长凳',x+228,720,z+25,141,30,5,2,D,1.2)
        for xx in (x+237,x+347):box('长凳铸铝脚',xx,723,z,7,22,25,3,D)
    if bay in (-3,-1,2,4,7):
        box('庭石浅池',x+40,372,-518,210,64,14,13,F,2)
        for j in range(3):crag('水庭叠石',x+82+54*j,398+j*5,-504,33+j*4,23,37+j*11,15,F,884+bay*9+j)
for lo,hi in lower_limits:
    sign('下层馆牌',lo+36,876,-498,123,31,1)
    for edge in (lo-17,hi+14):
        box('展廊尽端格栅底座',edge,591,-548,4,155,7,3,D)
        for k in range(10):box('展廊端部木格栅',edge,593+k*16,-541,4,6,106,2,D,.7)
box('池岸条石铺地',-1718,437,-568,5580,153,11,13,F,1)
for x in (1040,1520,2240,2820):
    # Additional mezzanine at eye level from the upper bridge.
    box('夹层观展廊',x,799,-154,324,186,15,5,C,1.3)
    box('夹层木饰封边',x,795,-153,324,5,14,4,C,.7)
    for xx in (x+23,x+289):box('夹层钢柱',xx,911,-384,11,14,230,3,C,1)
    for j in range(4):
        xx=x+j*81;box('夹层栏板',xx+2,800,-138,77,2,42,16,C)
        box('夹层扶手',xx,799,-95,81,4,3,2,C)
    box('夹层阅览桌',x+75,855,-98,116,44,6,2,D,1)
    for xx in (x+82,x+177):box('阅览桌脚',xx,859,-139,5,35,41,3,D)
for x in [877,3152]:
    box('文物箱缓冲底座',x-35,658,0,70,48,6,7,D,1)
    box('文物箱漆木箱体',x-32,660,6,64,44,33,4,D,2)
    box('带铜护角的箱盖',x-34,658,38,68,48,8,10,D,2)
    for dx in [-23,18]:box('环抱铜带',x+dx,657,6,4,49,39,6,D,.7)
    box('双叶锁',x-4,655.5,24,8,2.3,14,6,D,.7)
for x in [-1225,-330,575,1645,2525,3290]:
    for j in range(2):crag('近景水庭石',x+j*65,333+j*18,-610,85,58,90+j*49,15,F,int(x)+1400+j)
    box('镜池压顶',x-42,389,-535,338,9,7,1,F,1.1)
box('静水反射池',-1700,300,-556,5540,140,1.5,26,F)
for x in [-1060,575,1920,3085]:box('近景细立柱',x,365,-493,10,20,849,3,F,1)
for left,right,z,a,b,back in lanes:
    landing_panel('后廊步道',left,back-47,z,right-left,98,14,5,1.2,
                  (a,b),back+bridge_joint,True)
    box('后廊承重边梁',left,back+18,z-32,right-left,14,18,3,C,.7)
    for xx in np.linspace(left+18,right-34,max(3,math.ceil((right-left)/300)+1)):
        box('后廊承重柱',xx,back+12,-548,18,25,z-32+548,8,C,1)
        box('后廊柱帽',xx-3,back+9,z-39,24,31,7,3,C,.7)
    trim_start=left
    for end in (a,b):
        trim_end=end-bridge_half_width-bridge_joint
        if trim_end>trim_start:box('后廊铜沿',trim_start,back-49,z-9,trim_end-trim_start,3,5,6,P)
        trim_start=end+bridge_half_width+bridge_joint
    if trim_start<right:box('后廊铜沿',trim_start,back-49,z-9,right-trim_start,3,5,6,P)
    for portal in (a,b):
        box('前后景连桥',portal-bridge_half_width,bridge_start_y,z-12,
            2*bridge_half_width,back-bridge_start_y,12,2,P,1)
        for yy in range(676,int(back)-14,24):
            box('黄铜横贯线',portal-18,yy,z+.35,36,2,.45,11,P)
        for side in (-1,1):
            beam('连桥扶手',(portal+side*42,765,z+43),(portal+side*42,back-36,z+43),1.6,6,P)
    for xx in range(int(left)+17,int(right),109):
        box('后廊后侧栏板',xx,back+46,z+3,min(102,right-xx),2,48,16,P)
for l,r,z in shadows:
    back=942 if l>3000 else 876
    box('接待台前伸楼板',l-6,back-118,z-14,r-l+12,71,14,5,P,.7)
    box('接待台前梁',l-6,back-116,z-28,r-l+12,13,14,3,C,.6)
    for xx in (l+14,r-29):
        box('接待台承重柱',xx,back-113,-548,15,17,z-28+548,8,C,.75)
    box('暗柜后壁',l,back+56,z,r-l,13,165,7,P,2)
    box('遮光顶棚',l,back-91,z+146,r-l,158,13,4,P,2)
    for xx in (l,r-7):box('暗柜边柱',xx,back+28,z,7,35,146,3,P)
    box('不透光接待柜',l+8,back-105,z,r-l-16,41,78,4,P,2)
    box('柜面铜边',l+5,back-108,z+78,r-l-10,47,3,6,P,1)
box('前廊防护隔断',3731,542,0,12,224,175,3,P,1)
for x in (4333,4349):
    box('升降闸导轨',x,882,0,4,7,176,6,P);box('升降闸导轨',x,996,0,4,7,176,6,P)
box('闸机顶箱',4331,880,165,27,125,17,3,P)
box('开闸立柱',4082,964,0,13,12,75,3,P,2)
box('开闸铜键',4084,960,61,8,4,8,17,P,1)
for x in (5182,5325):box('归馆门套',x,729,0,14,24,186,1,P,1)
box('归馆门楣',5182,729,176,157,24,18,1,P,1)
panel('归馆门屏',5196,747,0,129,176,21,P)
for i in range(10):
    for k,(y,z,w,h,m) in enumerate([(4150,-630,1220,1680,21),(2890,-518,926,1040,22),(2080,-468,883,625,23),(1570,-403,670,265,24)]):
        panel('水墨远景',-2540+i*w*.91+k*202,y,z,w,h,m,V)
exec(compile((W/'cinematic_set.py').read_text('utf8'),str(W/'cinematic_set.py'),'exec'))
sun=bpy.data.lights.new('山窗斜阳','SUN');sun.energy=3;sun.angle=.075;sun.color=(1,.84,.61);ob=bpy.data.objects.new('山窗斜阳',sun);L.objects.link(ob);ob.rotation_euler=Vector((.65,-.9,-1.3)).to_track_quat('-Z','Y').to_euler()
world=bpy.data.worlds.new('天光');world.use_nodes=True;world.node_tree.nodes.get('Background').inputs[0].default_value=(.54,.64,.70,1);world.node_tree.nodes.get('Background').inputs[1].default_value=.5;sc.world=world
cam=bpy.data.cameras.new('廊桥相机');co=bpy.data.objects.new('廊桥相机',cam);L.objects.link(co);co.location=Vector((-534,-315,45))*S;target=Vector((-451,640,-275))*S;co.rotation_euler=(target-co.location).to_track_quat('-Z','Y').to_euler();cam.lens=32;cam.dof.use_dof=True;cam.dof.focus_distance=(co.location-target).length;cam.dof.aperture_fstop=3.5;sc.camera=co
sc.render.resolution_x=1280;sc.render.resolution_y=720;sc.render.resolution_percentage=100
bpy.context.preferences.filepaths.save_version=0
for im in bpy.data.images:
    if im.filepath and not im.packed_file:im.pack()
bpy.ops.wm.save_as_mainfile(filepath=str(G/'石庭与玻璃展廊.blend'))
dg=bpy.context.evaluated_depsgraph_get();chunks=[]
for o in sc.objects:
    if o.type!='MESH':continue
    eo=o.evaluated_get(dg);me=eo.to_mesh();me.calc_loop_triangles();vs=np.zeros(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',vs);vs=vs.reshape(-1,3);mat=np.asarray(eo.matrix_world);world=(vs@mat[:3,:3].T+mat[:3,3])/S
    uv=np.zeros(len(me.loops)*2,'f4');me.uv_layers.active.uv.foreach_get('vector',uv);uv=uv.reshape(-1,2);uv[:,1]=1-uv[:,1]
    tris=np.array([f.vertices[:] for f in me.loop_triangles],int);loops=np.array([f.loops[:] for f in me.loop_triangles]);ps=world[tris];normal=np.cross(ps[:,1]-ps[:,0],ps[:,2]-ps[:,0]);normal/=np.maximum(1.e-9,np.linalg.norm(normal,axis=1)[:,None]);n=np.repeat(normal[:,None,:],3,axis=1)
    cn=np.zeros(len(me.loops)*3,'f4');me.corner_normals.foreach_get('vector',cn);cn=cn.reshape(-1,3)@np.linalg.inv(mat[:3,:3]);cn/=np.maximum(1.e-9,np.linalg.norm(cn,axis=1)[:,None]);n=cn[loops]
    slot=int(me.materials[0]['slot']);data=np.concatenate((ps,n,uv[loops]),axis=2).astype('<f4').reshape(-1,8)
    if slot in (18,19,21,22,23,24):assert np.ptp(data[:,6])>.9 and np.ptp(data[:,7])>.9,o.name
    chunks.append((slot,data));eo.to_mesh_clear()
with (OUT/'gallery.geometry').open('wb') as f:
    f.write(struct.pack('<i',len(chunks)))
    for slot,a in chunks:f.write(struct.pack('<ii',slot,len(a)));f.write(a.tobytes())
print('gallery objects',len(chunks),'tris',sum(len(a)//3 for _,a in chunks))
