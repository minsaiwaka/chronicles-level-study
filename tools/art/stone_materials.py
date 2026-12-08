from paths import fonts
import numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image,ImageDraw,ImageFont
from paths import T as O
n=384;y,x=np.mgrid[:n,:n];rng=np.random.default_rng(311)
def noise(s):
    a=gaussian_filter(rng.normal(size=(n,n)),s,mode='wrap');return a/max(.0001,a.std())
def mat(i):
    grains=noise(.38);mid=noise(4);cloud=noise(15);deep=noise(35)
    colors=[(185,177,151),(119,126,121),(132,88,56),(49,60,59),(87,57,41),(157,158,145),(154,125,76),(35,44,45),(173,168,146),(66,73,73),(145,100,67),(180,146,92),(131,62,47),(67,93,87),(219,208,178),(53,63,61)]
    if i in (1,13,15):
        band=np.sin(2*np.pi*(y/n*1.15+x/n*.72)+.83*cloud+.6*deep);seam=np.maximum(0,(band-.94)/.06)**2
        h=4.7*grains+3*mid+6*cloud+3*deep+2.5*band+5.5*seam
    elif i in (0,5,8):
        h=4*grains+2.4*mid+3.2*deep+3*cloud
        fleck=np.maximum(0,abs(grains)-1.55)*13;h+=fleck*np.sign(grains)
    elif i in (2,4,10):
        vein=np.sin(2*np.pi*(x/n*22)+.8*np.sin(2*np.pi*y/n)+.55*cloud)
        h=3.5*vein+1.7*np.cos(vein*5.5)+1.5*grains+2*deep
    elif i in (6,11):
        h=2*grains+2.3*gaussian_filter(rng.normal(size=(n,n)),(0,12))*5+3*deep+2*cloud
    else:h=2*grains+2.5*cloud+1.4*mid
    base=np.uint8(np.clip(np.array(colors[i])[None,None]+h[:,:,None],0,255))
    dy,dx=np.gradient(gaussian_filter(h,.6,mode='wrap'));nr=np.stack([-dx,-dy,np.ones_like(dx)*(45 if i in (1,13,15) else 93)],2);nr/=np.linalg.norm(nr,axis=2)[:,:,None]
    rough=[.71,.81,.54,.37,.57,.31,.32,.45,.78,.55,.54,.30,.60,.83,.78,.88][i]
    rm=np.uint8(np.clip(rough*255+3*mid+2*cloud,0,255));normal=np.uint8((nr*.5+.5)*255)
    return base,np.dstack((normal,rm))
atlas=Image.new('RGB',(n*4,n*4));normal=Image.new('RGBA',atlas.size)
for i in range(16):
    base,nr=mat(i);p=((i%4)*n,(i//4)*n);atlas.paste(Image.fromarray(base),p);normal.paste(Image.fromarray(nr),p)
atlas.save(O/'Gallery_StoneWoodMetal.png');normal.save(O/'Gallery_NormalRoughness.png')
sign=Image.new('RGB',(1024,256),'#d8cfb4');s=ImageDraw.Draw(sign)
def t(x,y,txt,h,fill='#323d37'):s.text((x,y),txt,font=ImageFont.truetype(fonts['serif'],h),fill=fill)
s.rectangle((25,30,33,224),fill='#914f3d');t(56,28,'画中展廊',95);t(60,162,'复旦大学博物馆藏品选读',37);t(865,69,'壹',80,'#965441')
sign.save(O/'ExhibitionSign.png')
