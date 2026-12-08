"""The in-game interface. Sprites use logical 1280x720 coordinates baked at 1920x1080."""
from pathlib import Path
from functools import lru_cache
import math,os
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageOps
from collection_catalog import items,inspection_notes
W=Path(__file__).resolve().parent
S=1.5
paper='#f4f0e5'; ink='#24342f'; muted='#59665c'; gold='#c4aa72'; line='#c7c6b7'; red='#994537'; cream='#eee9d8'
from paths import fonts, T, GEN
@lru_cache(None)
def font(n,face):return ImageFont.truetype(str(fonts[face]),round(n*S))
def unit(a):return tuple(round(v*S) for v in a)
def new(w,h,color=(0,0,0,0)):return Image.new('RGBA',unit((w,h)),color)
def text(im,x,y,value,n,fill=ink,face='sans',anchor='lt'):
    ImageDraw.Draw(im).text(unit((x,y)),value,font=font(n,face),fill=fill,anchor=anchor)
def stroke(im,coords,color,width=1):ImageDraw.Draw(im).line(unit(coords),fill=color,width=max(1,round(width*S)),joint='curve')
def box(im,coords,col,outline=None,r=0):
    ImageDraw.Draw(im).rounded_rectangle(unit(coords),radius=round(r*S),fill=col,outline=outline,width=1)
def oval(im,coords,fill=None,outline=None,w=1):ImageDraw.Draw(im).ellipse(unit(coords),fill=fill,outline=outline,width=max(1,round(w*S)))
def poly(im,points,fill):ImageDraw.Draw(im).polygon([unit(p) for p in points],fill=fill)
def tag(im,x,y,key,dark=False):
    w=max(24,8+len(key)*7);c=cream if dark else ink
    box(im,(x,y,x+w,y+23),c,r=4);text(im,x+w/2,y+12,key,12,ink if dark else paper,'latin','mm');return w
def logo(im,x,y,k=1,c=red):
    poly(im,[(x,y+10*k),(x+10*k,y),(x+20*k,y+10*k),(x+10*k,y+20*k)],c)
    stroke(im,(x+5*k,y+12*k,x+9*k,y+6*k,x+12*k,y+11*k,x+14*k,y+8*k,x+16*k,y+12*k),paper,k)
def icon(im,x,y,kind,c,sz=28):
    def coords(a):return [val*sz/32+(x if i%2==0 else y) for i,val in enumerate(a)]
    def path(*a):stroke(im,coords(a),c,1.5)
    def circ(*a):oval(im,coords(a),outline=c,w=1.4)
    def rect(*a):box(im,coords(a),None,c,r=1.2)
    if kind=='phone':rect(9,2,23,30);path(12,7,20,7);path(14,25,18,25);path(12,17,15,17,16,13,18,20,20,16)
    elif kind=='projector':rect(2,10,30,25);circ(17,12,27,22);path(6,14,11,14);path(6,18,11,18);path(6,25,6,27);path(25,25,25,27)
    elif kind=='mirror':circ(4,4,28,28);circ(7,7,25,25);circ(12,12,20,20)
    elif kind=='bronze':path(3,14,29,14,25,24,7,24,3,14);path(5,11,27,11,24,8,8,8,5,11);path(5,16,1,14,1,18,5,20);path(27,16,31,14,31,18,27,20);path(8,24,7,27);path(23,24,24,27)
    elif kind=='lock':rect(7,14,25,28);path(10,14,10,9,12,5,19,5,22,9,22,14);path(16,19,16,23)
    elif kind=='mouse':rect(8,2,24,29);path(16,3,16,13);path(8,14,23,14)
    elif kind=='eye':path(1,16,7,10,15,7,23,10,31,16,24,21,16,24,8,21,1,16);circ(12,12,20,20)
    elif kind=='hide':path(3,14,9,20,15,22,23,21,30,15);path(7,22,5,25);path(16,23,16,27);path(25,21,27,24)
    elif kind=='pointer':poly(im,[(x,y),(x+2*sz/3,y+sz*.57),(x+sz*.35,y+sz*.61),(x+sz*.22,y+sz*.9)],ink);stroke(im,(x,y,x+2*sz/3,y+sz*.57,x+sz*.35,y+sz*.61,x+sz*.22,y+sz*.9,x,y),cream,1)
def wrap(im,x,y,words,width,n,leading,fill=ink,face='sans'):
    f=font(n,face);chunk=''
    for ch in words:
        if chunk and f.getlength(chunk+ch)>width*S:
            text(im,x,y,chunk,n,fill,face);y+=leading;chunk=''
        chunk+=ch
    if chunk:text(im,x,y,chunk,n,fill,face);y+=leading
    return y
def ridge():
    return Image.open(T/'ridge_near.png').convert('RGBA')
def studio(w,h):
    size=unit((w,h));yy,xx=np.mgrid[:size[1],:size[0]];xx=xx/size[0];yy=yy/size[1]
    v=.2+.60*np.exp(-((xx-.5)/.46)**2-((yy-.42)/.58)**2)
    a=np.array([23,41,43])+v[:,:,None]*np.array([66,70,60])
    rng=np.random.default_rng(42);a+=rng.normal(0,.62,xx.shape)[:,:,None]
    im=Image.fromarray(a.astype('uint8')).convert('RGBA')
    mt=ridge();mt.thumbnail(unit((w*1.24,h*.50)))
    alpha=mt.getchannel('A').point(lambda v:int(v*.14));mt=ImageOps.colorize(ImageOps.grayscale(mt),'#152729','#7b8576').convert('RGBA');mt.putalpha(alpha);im.alpha_composite(mt,(-int(mt.width*.05),int(im.height-mt.height)))
    oval(im,(w*.28,h*.78,w*.72,h*.855),outline=(158,160,133,95),w=.65)
    return im
def common(im,left,title,right):
    box(im,(0,0,1192,632),paper)
    logo(im,32,29,.91);text(im,62,30,left,17,ink,'serif')
    text(im,187,33,title,12,muted,'latin')
    stroke(im,(31,68,1161,68),line)
    text(im,1148,35,right,12,muted,'sans','rt')
def button(im,x,y,label,key,invert=False):
    w=round(font(15,'sans').getlength(label)/S)+max(24,8+len(key)*7)+31
    box(im,(x,y,x+w,y+37),ink if invert else '#e8e6d9',None if invert else '#b8bdaf',r=3)
    n=tag(im,x+6,y+7,key,dark=invert)
    text(im,x+n+14,y+11,label,15,paper if invert else ink)
    return w
def install():
    sprites={}
    def add(k,im):sprites[k]=im;return im
    def heading(k,chapter,sub):
        im=add(k,new(315,75))
        # An ink gradient leaves the view visible beyond the task text.
        a=np.zeros((im.height,im.width,4),np.uint8);a[:,:,:3]=[22,37,35];a[:,:,3]=(225*np.clip((1-np.arange(im.width)/im.width)*3,0,1))[None,:].astype('uint8')
        im.alpha_composite(Image.fromarray(a));logo(im,14,13,.64,'#a95846');text(im,38,12,chapter,24,paper,'serif');text(im,39,47,sub,14,'#e0dbcb');stroke(im,(16,38,16,62),gold)
    for i,(n,sub) in enumerate([('序厅','寻回见日之光镜'),('长卷厅','寻回蔡侯青铜簠'),('转运廊','开启转运闸门，携文物归馆')]):heading('chapter'+str(i),n,sub)
    from opening_art import add_opening
    add_opening(add)
    from museum_hud import build as build_hud
    build_hud(add,(new,text,stroke,poly,box,oval,icon,font,unit),items)
    ids=[0,1,*range(5,len(items))]
    def footer(im,x,y):
        icon(im,x,y-2,'mouse',muted,22);text(im,x+31,y+1,'按住左键拖动旋转',15,ink)
        text(im,x+185,y+2,'J / L  横转     U / O  翻看',13,muted)
    plate=add('exhibit',new(1192,632));common(plate,'馆藏鉴赏','COLLECTION VIEW','复旦大学博物馆藏品')
    plate.alpha_composite(studio(612,461),unit((30,86)))
    text(plate,52,107,'器物细观',18,cream,'serif')
    stroke(plate,(51,145,77,145),gold,1.5)
    for x in (53,620):stroke(plate,(x,516,x,525),gold)
    stroke(plate,(31,564,1161,564),line);footer(plate,35,588)
    for i in ids:
        im=add('dossier'+str(i),new(495,462,paper));name,date,a,b,c,source,_=items[i]
        text(im,4,18,date,17,red,'sans');text(im,1,62,name,30 if len(name)>10 else 34,ink,'serif')
        stroke(im,(4,123,480,123),line);text(im,4,146,'器物与纹饰',15,muted)
        y=wrap(im,4,180,a+b+c,472,20,33)
        foot={0:'翻看镜背，可找到中央的桥形钮，再沿圆周循读八字铭文。',1:'沿短边转动器身，观察两端的耳，再从侧面比较器盖和器身的轮廓。',5:'从侧面转到肩部，可以看到成对的系耳，以及纹带绕过腹部的位置。',6:'沿瓶身转一周，再稍稍俯视，可以看清细腰处分隔上下纹饰的横带。',**inspection_notes}[i]
        y=wrap(im,4,y+12,foot,472,15,24,muted)
        stroke(im,(4,367,480,367),line);text(im,4,387,'藏品出处',13,red);wrap(im,4,414,source,473,15,24)
    bag=add('bag',new(1192,632));common(bag,'人物行囊','FIELD INVENTORY','「画中客」')
    text(bag,33,101,'已得文物',19,ink,'serif');stroke(bag,(135,113,380,113),line)
    text(bag,33,313,'随身道具',19,ink,'serif');stroke(bag,(135,325,380,325),line)
    stroke(bag,(401,86,401,548),line);stroke(bag,(31,564,1161,564),line);footer(bag,35,588)
    for i in range(5):
        for sel in (0,1):
            n=items[i][0];kind=['mirror','bronze','phone','projector','lock'][i]
            im=add('row'+str(i)+str(sel),new(352,63))
            if sel:box(im,(0,0,351,62),'#304a46',r=3);box(im,(0,8,3,54),'#c6a978')
            else:stroke(im,(4,62,347,62),line)
            icon(im,13,16,kind,cream if sel else muted,30)
            text(im,61,20,n,19,paper if sel else ink,'serif');text(im,332,30,'›',22,gold if sel else muted,'latin','mm')
    for i in range(5):
        im=add('carried'+str(i),new(720,466,paper));name,date,a,b,c,src,_=items[i]
        im.alpha_composite(studio(720,239),(0,0));text(im,18,15,'器物细观',15,cream,'serif')
        text(im,3,259,date,14,red);text(im,1,289,name,30,ink,'serif')
        stroke(im,(3,340,714,340),line);wrap(im,3,357,a+b+c,704,17,27);text(im,3,443,src,13,muted)
    for key,title,keycap,invert in [('return','返回','ESC',False),('continue','继续前行','E',True),('equip','装备','E',True),('equipped','已装备','E',False),('resume','继续游戏','ESC',True),('retry','重试检查点','R',False),('again','再次入画','ENTER',True),('soundOn','声音 开','M',False),('soundOff','声音 关','M',False)]:
        w=round(font(15,'sans').getlength(title)/S)+max(24,8+len(keycap)*7)+31
        im=add(key,new(w+1,38));button(im,0,0,title,keycap,invert)
    for k,heading,txt in [('pause','暂停','当前展厅与入藏进度已保留。'),('caught','行迹已露','巡馆员发现了你，即将返回检查点。'),('end','画外归来','见日之光镜与蔡侯青铜簠已归馆。')]:
        im=add(k,new(500,242,paper));logo(im,31,28,1);text(im,65,31,'Chronicles Level Design Study',16,muted,'serif')
        stroke(im,(30,60,468,60),line);text(im,30,80,heading,40,ink,'serif');text(im,33,143,txt,17,muted)
    im=add('focusHint',new(231,37));box(im,(1,1,229,35),'#344b45','#b5a57c',r=4)
    icon(im,10,7,'mouse',cream,21);text(im,42,10,'单击游戏窗口以继续操作',15,cream)
    im=add('cursor',new(18,22));icon(im,1,1,'pointer',ink,18)
    # Pack at final pixel density; reserve two texels of padding against filter bleed.
    sheets=[];entries=[];sz=2048;x=y=row=2
    for name,im in sprites.items():
        if x+im.width+2>sz:x=2;y+=row+3;row=0
        if not sheets or y+im.height+2>sz:
            sheets.append(Image.new('RGBA',(sz,sz)));x=y=2;row=0
        sheets[-1].paste(im,(x,y));entries.append((name,len(sheets)-1,x,y,im.width,im.height));x+=im.width+3;row=max(row,im.height)
    meta='struct UiSprite{int texture,x,y,w,h;};\nnamespace uiart {\n'
    for name,idx,x,y,w,h in entries:meta+=f'constexpr UiSprite s_{name}={{{38+idx},{x},{y},{w},{h}}};\n'
    (GEN/'MuseumUIAtlas.inc').write_text(meta+'}\n','ascii')
    return [im.crop((0,0,im.width,min(sz,((im.getbbox()[3]+31)//32)*32))) for im in sheets]
