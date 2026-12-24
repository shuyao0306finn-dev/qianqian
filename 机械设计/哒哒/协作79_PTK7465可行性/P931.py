import json,numpy as np
from PIL import Image,ImageDraw,ImageFont
im=Image.new('RGB',(1440,950),'#f3f6fa');d=ImageDraw.Draw(im)
def txt(x,y,t,n=24,c='#162a40'):
 d.text((x,y),t,font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',n),fill=c)
txt(52,28,'小螃蟹  /  内部固定与拆装剖面',36)
txt(52,92,'P888  修改前',24,'#b84230');txt(756,92,'P916  复核副本',24,'#087764')
for j,(title,detail) in enumerate([('保险座压片','底孔深 3.65 mm   ·   螺杆进入 2.80 mm'),('动力稳压板压片','底孔深 3.28 mm   ·   螺杆进入 2.40 mm'),('逻辑稳压板','拆去上层板后，螺钉上方已让空')]):
 for i in range(2):
  x=48+700*i;y=140+j*245
  d.rounded_rectangle((x,y,x+650,y+230),14,fill='white')
  txt(x+22,y+32,title,23);txt(x+22,y+80,detail if i else ['螺杆悬空','螺杆悬空','上方挡位阻挡工具'][j],17,'#087764' if i else '#b84230')
for col,file in enumerate(['P923geo.json','P922geo.json']):
 data=json.load(open(file))
 for row,(X,Y,Z,sc) in enumerate([(-22.996,0,73,17),(.004,21,51,17),(.004,44,42,14)]):
  for part in sorted(data,key=lambda s:s.startswith('F71')):
   if not part.startswith(('P278','P300','C71','F71','E10','E05')):continue
   b=data[part];v=np.array(b['vertices'])[b['faces']];lines=[]
   for tr in v[(v[:,:,0].min(1)<X)&(v[:,:,0].max(1)>X)]:
    l=[]
    for a,h in zip(tr,np.roll(tr,-1,axis=0)):
     if (a[0]-X)*(h[0]-X)<0:
      _,y,z=a+(h-a)*(X-a[0])/(h[0]-a[0]);l.append([(y-Y)*sc, (Z-z)*sc])
    if len(l)==2:lines.append(l)
   color={'P':'#177d79','C':'#ef9c36','F':'#28374b','E':'#b6c4d3'}[part[0]]
   for k in range(-100,101):
    cuts=sorted(u+(w-u)*(k-r)/(s-r)for ((u,r),(w,s))in lines if min(r,s)<=k<max(r,s))
    for u,w in zip(cuts[::2],cuts[1::2]):
     if w<-140 or u>140:continue
     X0=533+col*700;Y0=255+row*245+k
     d.line((X0+max(-140,u),Y0,X0+min(140,w),Y0),fill=color)
txt(52,895,'青绿为托盘或底腹，橙色为压片，深色为螺钉。取自 Blender 实体近轴剖面，省略部分硬件，未表示螺纹。',21)
im.save('P931.png');im.resize((864,570)).save('P931small.png')
