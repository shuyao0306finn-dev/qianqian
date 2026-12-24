from pathlib import Path
import json
from PIL import Image,ImageDraw,ImageFont
def rd(tag):return json.loads(Path(tag+'.json').read_text())
a=list(rd('P1048').values())
b=list(rd('P1055').values())
data=[('估计重量',min(x['baseline']for x in a)),('各件重量 ±5%',min(x['tol_5pct']for x in a)),('各件完整重量范围',min(x[0]for x in b)),('再加重心偏差 A',min(x[1]for x in b)),('再加重心偏差 B',min(x[2]for x in b))]
im=Image.new('RGB',(1170,620),'#faf9f5');d=ImageDraw.Draw(im)
def label(x,y,s,h=24,c='#1b3237',bold=False):
 font=ImageFont.truetype('C:/Windows/Fonts/msyh'+('bd'if bold else '')+'.ttc',h)
 d.text((x,y),s,font=font,fill=c,anchor='lm')
label(45,52,'换脚时还剩多少支撑余量？',34,bold=True)
label(46,108,'P1050    /    三轮短步   ·   10 组模型的最小动态支撑余量（毫米）',23)
for j in range(-1,6):
 x=395+j*125;d.line((x,179,x,479),fill='#ccd6d3' if j else '#273d41',width=1 if j else 2)
 label(x-8,157,str(j),19)
for i,(name,val) in enumerate(data):
 y=210+i*60;label(45,y,name,23);x=395+val*125
 col='#167b73' if i<2 else '#b95a11' if val>0 else '#b22f26'
 d.rectangle((min(x,395),y-12,max(x,395),y+12),col)
 label(max(x,395)+14,y,f'{val:+.3f}',23,col,True)
label(46,521,'A    电池和线束各轴重心分别偏 ±1、±5 mm。B    分别偏 ±2、±10 mm。两组独立试算。',21)
label(46,568,'负值表示模型所需的地面合力作用点越过支撑边界。假设范围未实测，仍需带载验证。',21)
im.save('P1059_支撑余量.png')

