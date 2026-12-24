import json,numpy as np
from PIL import Image,ImageDraw,ImageFont
im=Image.new('RGB',(1440,1180),'#f3f6fa');d=ImageDraw.Draw(im)
def txt(x,y,t,n=24,c='#162a40'):
 d.text((x,y),t,font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',n),fill=c)
txt(48,24,'四膝检修通道与内部限位   /   Blender 实体剖面',33)
for col,file in enumerate(['P951.json','P950.json']):
 data=json.load(open(file))
 txt(47+700*col,85,['P916   原装配','P944   修正副本'][col],24,['#a7412f','#087764'][col])
 for row,(title,parts,ax,h,mid,sc) in enumerate([
 ('前钳 0  /  沿膝轴',['0'],1,.013,[17,0],14),
 ('后足 2  /  沿膝轴',['2'],1,.013,[10,0],20),
 ('前髋  /  水平剖切',[k for k in data if 'Hip_FL' in k or 'S71' in k],2,66.753,[64.4,-34.9],19),
 ('动力板  /  边缘限位',[k for k in data if 'motor' in k],0,5.01,[24,48.5],13)]):
  x=46+col*700;y=140+row*238
  d.rounded_rectangle((x,y,x+652,y+222),14,fill='white')
  txt(x+15,y+12,title,21)
  txt(x+335,y+13,[['工具碰到钳壳','Φ4.40 mm 通道'],['工具碰到后足','Φ4.32 mm 通道，孔边加厚'],['顶角约 0.15 mm','顶角约 0.55 mm'],['板边上方空隙 6.60 mm','板边上方空隙 0.35 mm']][row][col],19,'#087764' if col else '#a7412f')
  for part in parts:
   lines=[]
   for tr in np.array(data[part]):
    l=[]
    for a,b in zip(tr,np.roll(tr,-1,axis=0)):
     if (a[ax]-h)*(b[ax]-h)<0:
      v=a+(b-a)*(h-a[ax])/(b[ax]-a[ax])
      Y,Z=v[[2,0] if ax==1 else [0,1]if ax==2 else [1,2]]
      l.append([(Y-mid[0])*sc,(mid[1]-Z)*sc])
    if len(l)==2:lines.append(l)
   color='#ef9131' if part.startswith(('S71','C71')) else '#243950' if part.startswith(('E16','HW')) else '#177d79'
   for k in range(-80,81):
    cuts=sorted(u+(w-u)*(k-r)/(s-r)for ((u,r),(w,s))in lines if min(r,s)<=k<max(r,s))
    for u,w in zip(cuts[::2],cuts[1::2]):
     if w<-310 or u>310:continue
     d.line((x+326+max(-310,u),y+131+k,x+326+min(310,w),y+131+k),fill=color)
  if row<2:
   for k in range(0,580,16):d.line((x+36+k,y+131,x+46+k,y+131),fill='#e84933',width=2)
txt(46,1100,'红虚线为中心工具方向。前两排仅显示钳足，省略舵机和底腹。后膝整机通道另见 P954 候选，未验证实物锁紧。',20)
im.save('P962.png');im.resize((864,708)).save('P962small.png')
