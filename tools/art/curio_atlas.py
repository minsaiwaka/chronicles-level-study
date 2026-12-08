from paths import T, fonts
from PIL import Image, ImageDraw, ImageFont, ImageOps
import math
n=384
im=Image.new('RGB',(n*4,n*4));metal=Image.open(T/'铜锈与雷纹.png').convert('L')
fabric=Image.open(T/'Gallery_StoneWoodMetal.png').convert('L')
for i,(lo,hi) in enumerate([('#3e4937','#b19d75'),('#6d6755','#d8bb85'),('#172d35','#709d92'),('#232f33','#68747a'),('#343e31','#9a9e69'),('#e0dcce','#faf5e8'),('#2e453e','#b6a67a'),('#c8bfa3','#e5e1c9')]):
    tex=ImageOps.fit(metal if i in (0,1,6) else fabric.crop((0,0,180,180)),(n,n))
    tile=ImageOps.colorize(ImageOps.autocontrast(tex),lo,hi);d=ImageDraw.Draw(tile)
    if i==2:
        for r in (46,70,95):d.arc((n/2-r,n/2-r,n/2+r,n/2+r),207,335,fill='#c2dcca',width=5)
        for j in range(6):d.line((56,293+j*7,295-j*17,293+j*7),fill='#9cbaa8',width=2)
    if i==4:
        for j in range(6):
            d.line([(x,152+j*11+int(8*math.sin(x*math.tau/n*6))) for x in range(n)],fill='#505943',width=3)
    if i==5:
        for y in (40,48,148,155,305,312,350):d.line((0,y,n,y),fill='#35547b',width=3)
        for j in range(4):
            x=39+j*96;y=210+12*(j%2)
            if j%2:
                # Cobalt silhouette of a running animal, with an upturned tail and swept mane.
                body=[(-34,-16),(-29,-13),(-23,-6),(-12,-11),(0,-10),(12,-6),(20,-14),(23,-22),(27,-20),(31,-25),(31,-17),(37,-14),(35,-10),(28,-9),(23,-2),(19,4),(31,11),(33,18),(28,18),(25,14),(12,9),(5,6),(-9,8),(-20,17),(-31,21),(-34,17),(-25,12),(-16,3),(-21,-1),(-28,-2),(-34,-7),(-38,-15),(-36,-23),(-33,-26),(-34,-19)]
                d.polygon([(x+a,y+b) for a,b in body],fill='#34577c')
                d.line([(x-11,y-6),(x+1,y-4),(x+6,y-1)],fill='#a4b2b0',width=2)
                d.ellipse((x+28,y-15,x+30,y-13),fill='#dad9c8')
            else:
                d.arc((x-32,y-38,x+15,y+19),6,157,fill='#254c74',width=5)
                d.arc((x-25,y-34,x+37,y+10),31,149,fill='#507194',width=4)
                d.line([(x+6,y),(x+16,y-13),(x+17,y-34),(x+26,y-37),(x+34,y-35)],fill='#344d76',width=3)
            for k in (0,1):d.arc((x-42+k*17,81,x+8+k*17,112),177,340,fill='#49658b',width=3)
    if i==6:
        # Mirror reverse: inscribed band and its fine diagonal edge hatch.
        for r in (72,80,140,152,167,178):d.ellipse((192-r,192-r,192+r,192+r),outline='#c8b681',width=2)
        for j in range(100):
            a=math.tau*j/100;d.line((192+155*math.sin(a),192-155*math.cos(a),192+165*math.sin(a+.025),192-165*math.cos(a+.025)),fill='#b7ad83',width=2)
        for j,c in enumerate('见日之光天下大明'):
            a=math.tau*j/8
            d.text((192+111*math.sin(a),192-111*math.cos(a)),c,anchor='mm',font=ImageFont.truetype(fonts['serif'],27),fill='#ddd0a0')
    im.paste(tile,((i%4)*n,(i//4)*n))
# Image tiles for famille rose, cinnabar lacquer, carved timber, silver inlay and painted pottery.
for i,(lo,hi) in enumerate([('#b8c9be','#ede5d1'),('#521e19','#a74d32'),('#443027','#916443'),('#392b24','#a18056'),('#818e8a','#e1e3cc'),('#9e6e50','#deba8c'),('#8c784a','#e4c780'),('#645740','#93836a')],8):
    src=ImageOps.autocontrast(ImageOps.fit(fabric,(n,n)))
    tile=ImageOps.colorize(src,lo,hi);d=ImageDraw.Draw(tile)
    if i==8:
        for y in range(-10,n+10,7):
            d.line([(x,y+3*math.sin(x*.07+y*.031)) for x in range(0,n+2,2)],fill='#b7c8ba')
        for row in range(3):
            cy=78+row*108
            d.line([(x,cy+18*math.sin(x*math.tau/128)) for x in range(n)],fill='#657967',width=2)
            for j in range(4):
                x=32+96*j+(row%2)*12;y=cy+6*math.sin(j)
                for si in (-1,1):
                    d.polygon([(x+si*6,y+4),(x+si*16,y+12),(x+si*36,y+11),(x+si*27,y+5)],fill='#72866b',outline='#687970')
                for r,col in [(13,'#bd7d83'),(8,'#cf9ba0')]:
                    for k in range(5):
                        a=k*math.tau/5;xx=x+r*.60*math.cos(a);yy=y+r*.60*math.sin(a)
                        d.ellipse((xx-r*.58,yy-r*.5,xx+r*.58,yy+r*.5),fill=col,outline='#aa7478')
                d.ellipse((x-3,y-3,x+3,y+3),fill='#c9ad57')
    if i in (9,10,11):
        for j in range(35):
            y=j*12;line=[(x,y+int((3+i%3)*math.sin(x*.018+j*.8)+1.7*math.sin(x*.08+j))) for x in range(0,n+2,3)]
            d.line(line,fill=('#803c29' if i==9 else '#715239'),width=1)
        if i==11:
            for j in range(6):
                x=j*64;d.line([(x,95),(x+32,59),(x+64,95),(x+32,131),(x,95)],fill='#463325',width=5)
    if i==13:
        for j in range(30):
            x=(j*47)%n;y=(j*73)%n;d.arc((x-13,y-3,x+33,y+8),19,139,fill='#b58a69',width=1)
    im.paste(tile,((i%4)*n,(i//4)*n))
im.save(T/'鉴赏器物图集.png')
