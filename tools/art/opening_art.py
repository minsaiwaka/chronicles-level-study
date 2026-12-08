"""Render opening captions at the final 1080p pixel density."""
from PIL import Image,ImageDraw,ImageFont
from paths import fonts
from pathlib import Path
import os
lines=['那天，我一個人去復旦的博物館看展。','人都走遠了，我還站在那幅畫前。','隔著玻璃，墨色竟漫上了我的衣袖。','回頭時，展廳的門已不見了。','畫中少了一面銅鏡，還有一件青銅簠。','把散落的文物找齊，才有路回去。']
def add_opening(add):
    path=fonts['serif']
    for i,s in enumerate(lines+['Enter  略過']):
        f=ImageFont.truetype(str(path),39 if i<len(lines) else 22)
        im=Image.new('RGBA',(int(f.getlength(s))+20,70 if i<len(lines) else 44))
        d=ImageDraw.Draw(im);d.text((im.width/2,im.height/2),s,font=f,anchor='mm',fill='#e8dfc8',stroke_width=1,stroke_fill='#2f2a24')
        add('film'+(str(i) if i<len(lines) else 'skip'),im)
