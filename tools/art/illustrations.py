"""Generate the landscape layers, ceramic glazes, lamp and title on a blank canvas."""
import math
import numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image,ImageDraw,ImageFont
from paths import T, fonts

def landscape(stem,seed,rgb):
    rng=np.random.default_rng(seed)
    w,h=1024,480
    x=np.linspace(0,1,w)
    ridge=.60+.11*np.sin(2*math.pi*x+seed)+.10*np.sin(5*math.pi*x)
    for scale,amp in [(12,.13),(43,.045),(122,.015)]:
        ridge+=amp*np.interp(x,np.linspace(0,1,scale),rng.uniform(-1,1,scale))
    if stem=='grove':
        ridge-=.10*(1-abs((x*84)%1*2-1))
    cut=(ridge*h).astype(int)
    distance=np.arange(h)[:,None]-cut[None,:]
    grain=gaussian_filter(rng.normal(0,1,(h,w)),(1.2,3))
    shade=11*np.sin(x[None,:]*36+distance*.019)+16*grain
    color=np.uint8(np.clip(np.array(rgb)+shade[:,:,None],0,255))
    alpha=np.uint8(np.clip(distance*2,0,1)*235)
    Image.fromarray(np.dstack((color,alpha))).save(T/(stem+'.png'))

def make():
    for i,(stem,color) in enumerate([('ridge_far',(161,172,158)),
            ('ridge_mid',(127,142,132)),('ridge_near',(98,111,103)),('grove',(74,88,75))]):
        landscape(stem,15+i,color)
    n=512;y,x=np.mgrid[:n,:n];rng=np.random.default_rng(35)
    texture=gaussian_filter(rng.normal(0,1,(n,n)),3)*42+rng.normal(0,2,(n,n))
    bronze=Image.fromarray(np.uint8(np.clip(np.array([113,119,82])+texture[:,:,None],0,255)))
    painter=ImageDraw.Draw(bronze)
    for i in range(0,n,32):
        painter.line([(i,16),(i+24,16),(i+24,35),(i+8,35),(i+8,23),(i+17,23)],fill='#afa072',width=2)
    bronze.save(T/'铜锈与雷纹.png')
    ceramic=Image.new('RGB',(n,n),'#e7e5d3');painter=ImageDraw.Draw(ceramic)
    for j in range(4):
        cy=65+j*128
        painter.line([(i,cy+int(15*math.sin(i*math.pi/64))) for i in range(n)],fill='#44647d',width=3)
        for i in range(0,n,64):
            painter.arc((i,cy-22,i+29,cy+2),145,335,fill='#526d89',width=3)
    ceramic.save(T/'青花缠枝纹.png')
    lamp=Image.new('RGB',(128,128),'#eece8f');d=ImageDraw.Draw(lamp)
    for i in range(4,128,16):d.line((i,0,i,127),fill='#9f744b',width=2)
    lamp.save(T/'lamp.png')

def title():
    image=Image.new('RGBA',(1920,1080))
    draw=ImageDraw.Draw(image)
    for label,y,size in [('Chronicles',435,86),('Level Design Study',553,72),('ENTER',947,30)]:
        draw.text((960,y),label,font=ImageFont.truetype(str(fonts['serif']),size),fill='#27382e',anchor='mm')
    return image

def mist():
    rng=np.random.default_rng(105)
    y,x=np.mgrid[:256,:512]
    fields=[]
    for k in [1.6,4,9,18]:
        v=gaussian_filter(rng.random((256,512)),k)
        v=(v-v.min())/max(.001,np.ptp(v))
        fields.append(np.uint8(v*(.15+.26*(1-y/256))*255))
    return Image.fromarray(np.stack(fields,-1))
