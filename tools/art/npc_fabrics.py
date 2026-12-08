from paths import fonts
import numpy as np
from PIL import Image,ImageDraw,ImageFont

def outfit(guest,variant=None):
    size=256;y,x=np.mgrid[:size,:size];u=(x+.5)/size;v=(y+.5)/size
    rng=np.random.default_rng(481 if guest else 310)
    detail=3*np.sin(x*1.7)*np.cos(y*1.4)+rng.normal(0,2,(size,size))
    colors=([(167,109,67),(102,65,47),(66,76,85),(95,68,49),(103,62,40),(205,157,130),(194,143,116),(61,80,75),
             (211,195,162),(212,202,178),(47,39,35),(162,137,91),(181,164,134),(104,97,80),(208,193,158),(134,155,140)]
            if guest else
            [(54,75,84),(35,49,53),(47,56,66),(50,40,37),(78,55,38),(185,137,108),(183,137,107),(96,63,54),
             (221,212,180),(201,192,167),(40,37,33),(175,153,104),(62,49,41),(41,40,39),(165,175,168),(158,162,139)])
    if variant is not None:
        from museum_people import people
        from PIL import ImageColor
        cloth,trim,trous,hair=[ImageColor.getrgb(c) for c in people[variant][3]]
        colors=list(colors)
        for j,vv in [(0,cloth),(1,trim),(2,trous),(10,hair)]:colors[j]=vv
        colors[7]=[(117,95,76),(109,101,75),(158,147,117),(99,89,70),(116,108,79),(94,72,72),(97,93,75)][variant]
        colors[14]=(176,178,152) if variant!=6 else (182,184,126)
        colors[5]=tuple(c+k for c,k in zip(colors[5],[(1,1,1),(-7,-4,-3),(0,0,1),(-14,-10,-7),(-3,-2,0),(-8,-5,-4),(-13,-9,-4)][variant]))
        colors[6]=tuple(c-4 for c in colors[5])
        rng=np.random.default_rng(510+variant)
    rough=[.86,.77,.88,.45,.49,.66,.69,.75,.42,.36,.75,.32,.65,.84,.82,.58]
    albedo=Image.new('RGB',(4*size,4*size));norm=Image.new('RGBA',albedo.size)
    def gauss(x,y,cx,cy,rx,ry):return np.exp(-((x-cx)/rx)**2-((y-cy)/ry)**2)
    for i,col in enumerate(colors):
        grain=rng.normal(0,1,(size,size))
        height=grain*.26
        tint=np.broadcast_to(np.array(col,dtype=float),(size,size,3)).copy()
        if i in (0,1,2,7,14):
            diagonal=np.sin(2*np.pi*(x+y*.54)/5.1)
            herring=np.cos(2*np.pi*(x+np.abs((y%30)-15)*.65)/5.8)
            height=(herring*.58+diagonal*.38+grain*.29) if not guest or i!=0 else np.cos(x*1.36+.17*np.sin(y*.03))*.86+grain*.24
            folds=np.cos(u*np.pi*8+.65*np.sin(5*v))*(3.1 if i==0 else 1.7)
            shade=.44*detail+height*3.1+folds+2.8*np.cos((u-.42)*2*np.pi)
            if variant in (1,2,3,6) and i in (0,1):
                repeat=(12,23,8,17)[(1,2,3,6).index(variant)]
                weave=(np.cos(2*np.pi*(y+(np.abs((x%32)-16) if variant==1 else 0))/repeat)+.55*np.cos(2*np.pi*x/repeat))
                shade+=weave*(4.8 if variant==1 else 2.7)
            tint+=shade[:,:,None]
        elif i==5:
            # Front-projected portrait, following the real lip, brow and jaw heights.
            xx=(u-.5)*17;zz=120-v*22
            def wash(cx,cz,wx,wz,color):tint[:]+=gauss(xx,zz,cx,cz,wx,wz)[:,:,None]*np.array(color)
            for sign in (-1,1):
                wash(sign*3.95,106.5,2.65,2.6,(12,-2,-3))
                wash(sign*2.5,110.15,1.7,.78,(-26,-24,-21))
                wash(sign*2.7,108.85,1.4,.53,(-10,-10,-8))
                wash(sign*1.05,106.65,.48,.29,(-27,-24,-22))
                wash(sign*5.6,104.1,1.65,3.5,(-19,-16,-12))
            wash(0,107.85,.67,1.65,(9,7,4));wash(0,103.9,2.1,.42,(0,-23,-21))
            wash(0,104.35,1.83,.18,(-40,-34,-28));wash(0,101.5,2.8,.65,(8,5,3))
            wash(0,100,4.7,1.15,(-20,-18,-12))
            if not guest:wash(0,103.0,4.1,1.8,(-10,-7,-4))
            tint+=(grain*1.25)[:,:,None]
        elif i==10:
            height=.85*np.sin(1.47*x+3*np.sin(y*.018))+.6*np.cos(x*.61+y*.047)+.4*grain
            tint+=(height*3.5+4*np.sin(u*18))[:,:,None]
        elif i in (3,4,12,13):
            height=grain*.8+.35*np.sin(x*.32+y*.15)
            tint+=(detail*.30+height*2.8+3*np.cos(v*5))[:,:,None]
        else:tint+=(grain*1.4)[:,:,None]
        rgb=Image.fromarray(np.uint8(np.clip(tint,0,255)));dx=np.gradient(height,axis=1);dy=np.gradient(height,axis=0)
        packed=np.stack((128-dx*18,128-dy*18,np.full_like(dx,251),np.clip(rough[i]*255+height*2,0,255)),axis=2)
        xy=((i%4)*size,(i//4)*size);albedo.paste(rgb,xy);norm.paste(Image.fromarray(np.uint8(np.clip(packed,0,255))),xy)
    if not guest:
        idcard=Image.new('RGB',(size,size),'#ded9c5');draw=ImageDraw.Draw(idcard)
        draw.rectangle((0,0,size,51),fill='#3b5457');draw.rectangle((19,67,93,166),fill='#809393')
        draw.ellipse((42,78,70,111),fill='#c8ad8d');draw.polygon([(24,151),(40,118),(69,116),(87,151)],fill='#394a4a')
        f=ImageFont.truetype(fonts['sans'],25)
        draw.text((106,83),'巡馆员',font=f,fill='#333f3d')
        for i in range(17,231,5):draw.rectangle((i,192,i+(1 if i%3 else 3),222),fill='#424b49')
        albedo.paste(idcard,(0,2*size))
    return albedo,norm
