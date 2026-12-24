from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import json
r=json.loads(Path('P573.json').read_text())
im=Image.new('RGB',(1440,900),'#f7f6f1');d=ImageDraw.Draw(im)
ink='#172c34';muted='#465d63';red='#b84420';green='#00766f';amber='#905d19'
def text(x,y,s,size=23,col=ink,b=False):
 d.text((x,y),s,font=ImageFont.truetype('C:/Windows/Fonts/msyh'+('bd' if b else '')+'.ttc',size),fill=col)
text(62,38,'先抬脚，再迈步   /   重心能救回多少余量？',41,ink,True)
text(64,112,'用 10.47 秒走完设计行程 15 毫米    ·    正数在支撑范围内    ·    负数越界',25,muted)
d.rounded_rectangle((52,176,1388,708),18,'white')
text(83,200,'最低动态支撑余量   mm',24,ink,True)
for x,c,name in [(666,'#4d6487','原布局'),(912,green,'允许统一平移后的理论上限')]:
 d.rounded_rectangle((x,212,x+30,227),4,c);text(x+42,199,name,22,muted)
X=lambda v:round(844+57*v)
for i in [-8,-4,0,3,6]:
 x=X(i);d.line((x,278,x,660),'#819393' if i==0 else '#e1e8e6',3 if i==0 else 1)
 text(x-12,665,str(i),20,muted)
for i,(name,k) in enumerate([('理想匹配',521),('±5%   /   ±0.1°',522),('±10%  /   ±0.1°',523),('±20%  /   ±0.1°',524),('±20%  /   ±0.2°',525)]):
 y=302+77*i;text(80,y-3,name,26,ink,True)
 for j,v in enumerate([r[str(k)][0]['original'],r[str(k)][0]['xyt'][2]]):
  c=['#4d6487',green][j];xx=X(v);y0=y-12+j*29
  d.rectangle((min(xx,X(0)),y0,max(xx,X(0)),y0+17),c)
  text(xx+(10 if v>0 else -69),y0-8,format(v,'.2f'),21,red if v<0 else c,True)
text(64,750,'每行选一个刚度与角度误差组合回算。两条柱分别表示原布局和该组合单独优化的理论结果。',24,ink)
text(64,805,'平移仅用于判断原路径还有多少改善空间，未移动电池。角度和刚度均为假设，未做实机测试。',22,muted)
im.save('P575_支撑边界与移重上限.png');im.resize((720,450)).save('P575_preview.png')
