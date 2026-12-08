"""Ink HUD for equipment, contextual actions, and guard attention."""
def build(add,ui,items):
    new,text,stroke,poly,box,oval,icon,font,unit=ui
    white='#f4eedc';dim='#c0c2b5';steel='#a0aaa0';brass='#dac08b';verm='#b65a46'
    def cutplate(im,x,y,w,h,c=(21,32,31,226)):
        poly(im,[(x+7,y),(x+w,y),(x+w,y+h-7),(x+w-7,y+h),(x,y+h),(x,y+7)],c)
    def diamond(im,x,y,r,fill,outline,w=1):
        p=[(x,y-r),(x+r,y),(x,y+r),(x-r,y)]
        poly(im,p,fill);stroke(im,tuple(v for q in p+[p[0]] for v in q),outline,w)
    def key(im,x,y,letter,w=23):
        cutplate(im,x,y,w,18,'#e6e5d7');text(im,x+w/2,y+9,letter,12,'#25312e','latin','mm')
    def sigil(im,x,y,kind,s,c):
        def ln(coords,w=1.5):
            stroke(im,tuple(x+v*s if i%2==0 else y+v*s for i,v in enumerate(coords)),c,w)
        def solid(coords,color):
            poly(im,[(x+a*s,y+b*s) for a,b in coords],color)
        def arc(cx,cy,rx,ry):
            oval(im,(x+(cx-rx)*s,y+(cy-ry)*s,x+(cx+rx)*s,y+(cy+ry)*s),outline=c,w=1.4)
        if kind=='phone':
            solid([(-7,-13),(5,-15),(8,11),(-4,14)],c)
            solid([(-5.4,-10.2),(3.5,-11.6),(5.2,6.8),(-3.5,8.3)],'#30403e')
            ln((-3,1,-1,1,0,-3,1.5,3,2.5,0,4,0),1)
            ln((8,-8,10,-5,10,-1));ln((11,-11,14,-6,14,-1))
        elif kind=='projector':
            solid([(-12,6),(-4,1),(9,4),(12,8),(4,12),(-11,9)],c)
            ln((-7,2,-4,-9,4,-13,8,-10,8,-5,4,-1,7,3))
            ln((-2,-2,-5,2,3,4,6,2));ln((-11,-3,-14,-9));ln((11,-4,14,-10))
        elif kind=='case':
            ln((-11,9,11,9));ln((-9,6,-9,-7,9,-7,9,6,-9,6));ln((-2,-4,2,-4,1,-1,4,3,-4,3,-1,-1,-2,-4),1)
        elif kind=='path':
            ln((-8,9,6,-5));ln((-3,-5,6,-5,6,4));ln((-10,3,-10,11,-2,11))
        elif kind=='box':
            ln((-10,-4,10,-4,11,8,-11,8,-10,-4,-7,-8,7,-8,10,-4));ln((0,-4,0,2))
        elif kind=='ladder':
            ln((-6,-10,-6,10));ln((5,-10,5,10))
            for dy in (-7,-1,5):ln((-6,dy,5,dy))
        elif kind=='cover':ln((-9,8,-9,1,-3,-2,1,0,5,2,10,-3));ln((-11,10,11,10))
        elif kind=='gate':ln((-9,10,-9,-9,9,-9,9,10));ln((-5,3,0,-3,5,3));ln((0,-3,0,8))
        else:ln((-9,0,-1,-7,8,0,-1,7,-9,0));arc(-1,0,2,2)
    for i,name,kind in ((0,'黑客手机','phone'),(1,'全息投影仪','projector')):
        im=add('kit'+str(i),new(261,79));cutplate(im,1,1,258,75)
        stroke(im,(14,1,246,1),'#899086',.7);stroke(im,(253,7,253,26),verm,2)
        for j,glyph in enumerate(('phone','projector')):
            cx=29+j*40;active=i==j
            diamond(im,cx,32,22 if active else 17,'#394842' if active else '#24322f',white if active else '#737e73',1.3)
            sigil(im,cx-1,32,glyph,1 if active else .78,white if active else '#a5ada0')
            text(im,cx,62,str(j+1),11,brass if active else dim,'latin','mm')
        stroke(im,(95,10,95,65),'#69746a',.8)
        text(im,108,10,name,18,white,'serif')
    for k,val in [('jam','干扰巡馆员'),('dress','开启游客伪装'),('undress','解除伪装')]:
        im=add('use'+k,new(139,22));key(im,0,1,'Q',20);text(im,28,3,val,14,white)
    for k,val in [('range','靠近巡馆员以干扰'),('walk','步行可维持伪装'),('sprint','疾跑将暴露身份'),('active','通讯干扰中'),('cooling','手机冷却中')]:
        im=add('hint'+k,new(138,19));text(im,0,1,val,12,brass if k in ('sprint','active') else dim)
    for i in range(13):
        im=add('seconds'+str(i),new(30,19));text(im,28,2,str(i)+'s',13,brass,'latin','rt')
    def prompt(k,keycode,label,glyph):
        w=69+round(font(15,'sans').getlength(label)/1.5)
        im=add(k,new(w,34));cutplate(im,1,1,w-2,31)
        sigil(im,15,16,glyph,.76,brass);key(im,30,7,keycode,20)
        text(im,56,8,label,15,white)
    for i in [0,1,*range(5,len(items))]:prompt('case'+str(i),'E',items[i][0],'case')
    for k,keycode,val,g in [('stairin','S','转入楼梯','path'),('stairhall','W','进入底层展厅','path'),('stairmain','W','回到主廊','path'),('stairwalk','A/D','沿踏步行走','ladder'),('chest','E','开启文物箱','box'),('climb','W','攀梯','ladder'),('back','W','进入后廊','path'),('front','S','返回前廊','path'),('gate','E','开启闸门','gate'),('exit','E','归馆','path'),('cover','S','蹲入柜后','cover')]:prompt(k,keycode,val,g)
    for k,(label,symbol) in enumerate([('已隐入暗处','hide'),('巡馆员起疑','eye'),('巡馆员正在追赶','eye'),('闸门即将落下','gate'),('通讯已被干扰','phone'),('游客伪装已开启','projector'),('伪装已解除','projector'),('手机正在冷却','phone'),('附近没有巡馆员','phone'),('疾跑已中断伪装','projector'),('游客伪装中','projector')]):
        w=47+round(font(15,'sans').getlength(label)/1.5);im=add('state'+str(k),new(w,33))
        cutplate(im,1,1,w-2,30);tone=('#e58a71' if k in (2,9) else brass if k in (1,3,7,8) else '#c5d2bf')
        if symbol in ('eye','hide'):icon(im,8,6,symbol,tone,20)
        else:sigil(im,18,16,symbol,.68,tone)
        text(im,36,7,label,15,white)
    im=add('travel',new(425,33));cutplate(im,0,0,425,32)
    for x,k,label,w in [(8,'A D','移动',29),(91,'SPACE','跳跃',43),(192,'SHIFT','疾跑',39),(292,'TAB','人物行囊',32)]:
        key(im,x,7,k,w);text(im,x+w+5,8,label,13,white)
    im=add('baghint',new(109,32));cutplate(im,0,0,109,31);key(im,8,6,'TAB',30);text(im,45,8,'人物行囊',13,white)
