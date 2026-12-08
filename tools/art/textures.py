"""Materials and UI share a numbered texture library with the native renderer."""
import runpy
import struct
from PIL import Image,ImageDraw
from paths import OUT,T,GEN,W
import illustrations
from npc_fabrics import outfit
from museum_people import people
from opening_person import fabric
from museum_ui import install
from wayfinding import make as signs

def load(name):
    with Image.open(T/name) as img:return img.convert('RGBA')

def make():
    illustrations.make()
    runpy.run_path(str(W/'stone_materials.py'))
    runpy.run_path(str(W/'curio_atlas.py'))
    signs()
    empty=Image.new('RGBA',(1,1))
    sheets=[empty]*38
    staff,staff_norm=outfit(False)
    visitor,visitor_norm=outfit(True)
    sheets[0]=Image.new('RGBA',(2,2),'white')
    sheets[1]=visitor.copy()
    d=ImageDraw.Draw(sheets[1])
    for tile,color in [(0,'#414a43'),(1,'#323934'),(2,'#8e7551'),(3,'#743d35'),(4,'#a09679'),(7,'#343331'),(14,'#282b26')]:
        x=tile%4*256;y=tile//4*256;d.rectangle((x,y,x+255,y+255),fill=color)
        for k in range(3,256,6):d.line((x+k,y,x+k-3,y+255),fill=tuple(max(0,int(color[i:i+2],16)-5) for i in (1,3,5)))
    sheets[2]=staff;sheets[3]=load('Gallery_StoneWoodMetal.png')
    sheets[4:8]=[load(n+'.png') for n in ['ridge_far','ridge_mid','ridge_near','grove']]
    sheets[8]=sheets[6];sheets[9]=illustrations.title();sheets[11]=sheets[4]
    sheets[13]=Image.new('RGBA',(64,32));ImageDraw.Draw(sheets[13]).ellipse((2,5,62,29),fill=(25,23,20,72))
    sheets[14:16]=sheets[5:7]
    for idx,file in [(16,'Gallery_NormalRoughness.png'),(17,'ExhibitionSign.png'),(18,'lamp.png'),
                     (20,'青花缠枝纹.png'),(21,'铜锈与雷纹.png'),(33,'鉴赏器物图集.png'),(36,'展柜铭牌与导视.png')]:
        sheets[idx]=load(file)
    sheets[19]=visitor;sheets[22]=illustrations.mist();sheets[34]=staff_norm;sheets[35]=visitor_norm
    sheets.extend(install())
    (GEN/'NpcTextures.inc').write_text(f'static constexpr int castTextureBase={len(sheets)};\n','ascii')
    for i in range(len(people)+1):
        color,norm=fabric() if i==len(people) else outfit(True,i)
        sheets.extend([color,norm])
    with (OUT/'museum.art').open('wb') as file:
        file.write(struct.pack('<i',len(sheets)))
        for sheet in sheets:
            sheet=sheet.convert('RGBA')
            file.write(struct.pack('<ii',*sheet.size));file.write(sheet.tobytes('raw','BGRA'))

if __name__=='__main__':make()
