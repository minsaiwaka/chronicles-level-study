from paths import T, fonts
from PIL import Image,ImageDraw,ImageFont
from collection_catalog import items
def make():
    W,H=512,128
    image=Image.new('RGB',(W*2,H*8),'#d7d4c5')
    serif=ImageFont.truetype(fonts['serif'],42);sans=ImageFont.truetype(fonts['sans'],17)
    for i in [*range(5,14),0,1]:
        x=(i%2)*W;y=(i//2)*H;d=ImageDraw.Draw(image)
        if i<2:
            d.rectangle((x,y,x+W-1,y+H-1),fill='#283937')
            d.line((x+18,y+19,x+18,y+109),fill='#c19668',width=4)
            d.text((x+41,y+14),'↓  下沉展厅' if i==0 else 'B1   馆藏陈列',font=serif,fill='#f0ecdc')
            d.text((x+46,y+83),'LOWER GALLERY   /   STAIR' if i==0 else 'COLLECTION GALLERY',font=sans,fill='#c7bd9f')
        else:
            d.rectangle((x,y,x+W-1,y+H-1),fill='#e3dfcc')
            d.text((x+21,y+13),items[i][0],font=ImageFont.truetype(fonts['serif'],35 if len(items[i][0])>10 else 39),fill='#293933')
            d.line((x+22,y+72,x+W-22,y+72),fill='#a99470',width=2)
            d.text((x+24,y+84),items[i][1],font=sans,fill='#555a4f')
    path=T/'展柜铭牌与导视.png';image.save(path);return path
if __name__=='__main__':make()
