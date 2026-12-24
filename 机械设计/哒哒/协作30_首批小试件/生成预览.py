from pathlib import Path
import sys,json
import cadquery as cq
from PIL import Image,ImageDraw,ImageFont,ImageOps

folder=Path(__file__).resolve().parent
sys.path.insert(0,str(folder.parents[1]))
from render_geometry import render
from tempfile import TemporaryDirectory

source=folder.parent.parent/'实物测量/MG90S_样机01_20261128'
photos=sorted(source.glob('*.jpg'))
assert len(photos)==14
photo_sheet=Image.new('RGB',(1250,960),'#ffffff')
caption=ImageDraw.Draw(photo_sheet)
for i,path in enumerate(photos):
    with Image.open(path) as opened:
        small=ImageOps.contain(ImageOps.exif_transpose(opened), (244,280))
    x,y=(i%5)*250,(i//5)*320
    photo_sheet.paste(small,(x+(245-small.width)//2,y))
    caption.text((x+10,y+288),path.stem.split('_')[0],fill='#152d44',font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',18))
photo_sheet.save(folder/'测量来源索引.jpg',quality=91)

report=json.loads((folder/'数字检查.json').read_text(encoding='utf-8'))
output=Image.new('RGB',(1480,1140),'#edf3f7');draw=ImageDraw.Draw(output)

def label(x,y,text,size=22,bold=False,color='#22384f'):
    font='msyhbd.ttc' if bold else 'msyh.ttc'
    draw.text((x,y),text,font=ImageFont.truetype(f'C:/Windows/Fonts/{font}',size),fill=color)

label(34,24,'首批四件  ·  STEP 尺寸与贴板方向',34,True)
label(36,78,'毫米尺度  /  所有文件 Z=0 贴平台  /  CAD 预览非切片',22)
with TemporaryDirectory(dir=folder) as tmp:
    for i,record in enumerate(report['records']):
        step=folder/'模型'/(record['id']+'.step')
        part=cq.importers.importStep(str(step)).val()
        x,y=34+722*(i%2),132+485*(i//2)
        draw.rounded_rectangle((x,y,x+690,y+455),radius=18,fill='white')
        fp=Path(tmp)/'model.png'
        render([(part,(.24,.56,.72) if i==0 else (.81,.56,.23),1)],fp,focus=(0,0,part.BoundingBox().zlen/2),scale=12.8 if i==0 else 23,size=(645,330))
        with Image.open(fp) as snapshot:output.paste(snapshot,(x+20,y+62))
        label(x+22,y+13,record['id'].replace('_','  '),25,True)
        if i==0:
            label(x+22,y+393,'外廓 16×14×11  ·  Φ1.6×3.2 盲孔朝上',21)
            label(x+22,y+423,'Φ4.9 止口朝上，外壳前侧平面贴平台',20)
        else:
            w,l=record['slot_cad_readback_mm']
            label(x+22,y+393,f'外廓 20×38×4  ·  槽宽×槽长 {w:.2f}×{l:.2f}',21)
            label(x+22,y+423,'从厚度方向贯通，宽面贴平台',20)
output.save(folder/'首批试件预览.png')
