from pathlib import Path
import json,sys,tempfile
import cadquery as cq
from PIL import Image,ImageDraw,ImageFont

folder=Path(__file__).resolve().parent
sys.path.insert(0,str(folder.parents[1]))
from render_geometry import render

r=json.loads((folder/'第二批数字核查.json').read_text(encoding='utf-8'))
image=Image.new('RGB',(1500,740),'#ecf2f7')
draw=ImageDraw.Draw(image)

def label(x,y,text,size=24,bold=False,color='#172b43'):
    file='msyhbd.ttc' if bold else 'msyh.ttc'
    draw.text((x,y),text,font=ImageFont.truetype(f'C:/Windows/Fonts/{file}',size),fill=color)

label(36,29,'第二批局部试件   ·   审核预览',38,True)
label(38,86,'显示打印朝向   /   毫米、100%   /   图示无切片层线',23)
with tempfile.TemporaryDirectory(dir=folder) as temp:
    for i,(kind,description,color) in enumerate([
        ('P2','双支座屏窗 · 孔形与双点定位',(.35,.64,.82)),
        ('P3','H7 原位旁壁 · 断电插合与出线',(.83,.60,.32)),
    ]):
        x=34+i*724
        draw.rounded_rectangle((x,140,x+702,679),radius=20,fill='white')
        label(x+20,151,f'{kind}  {description}',28,True)
        shape=cq.importers.importStep(str(folder/'审核用模型'/r[kind]['digital']['STEP'])).val()
        b=shape.BoundingBox()
        fp=Path(temp)/f'{kind}.png'
        render([(shape,color,1)],fp,focus=((b.xmin+b.xmax)/2,(b.ymin+b.ymax)/2,4),scale=42,size=(662,360))
        with Image.open(fp) as preview:image.paste(preview,(x+20,204))
        size=' × '.join(f'{dim:g}' for dim in r[kind]['digital']['size_print_mm'])
        label(x+21,573,f'外廓 {size} mm，Z=0 外侧平面贴板',21)
        label(x+21,615,'孔朝上，保留两处 M2 盲孔和窗口' if kind=='P2' else '短定位柱朝上，右侧保留真实壳壁',23)
label(37,699,'P3 可先验 H7 路径。两件均作为提提审核文件，现场逐层预览须保留孔、柱和接触面。',21)
image.save(folder/'P2与P3朝向预览.png')
