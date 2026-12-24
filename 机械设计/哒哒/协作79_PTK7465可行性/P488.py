from PIL import Image,ImageDraw,ImageFont
import json
from pathlib import Path
def load(n):return json.loads(Path(n+'.json').read_text())
im=Image.new('RGB',(1440,860),'#f6f4ef');d=ImageDraw.Draw(im)
ink='#162735';sub='#546470';red='#d95528';green='#00776d'
def txt(x,y,s,n=24,c=ink,b=False):
 d.text((x,y),s,font=ImageFont.truetype('C:/Windows/Fonts/msyh'+('bd' if b else '')+'.ttc',n),fill=c)
txt(60,38,'钳钳   /   换脚时，哪只脚还在承重？',41,ink,True)
txt(61,112,'第 1 次交接    ·    左后足落地，左前钳卸载    /    105 帧每秒    /    竖向反力模拟',24,sub)
d.rounded_rectangle((55,185,1385,578),22,'white')
txt(94,207,'左前钳 1   N',23,ink,True)
a=load('P485trace')['normals'];b=load('P487trace')['passive']
for x,c,label in [(680,red,'无弹性补偿'),(980,green,'按假定刚度补偿')]:
 d.line((x,229,x+45,229),fill=c,width=6);txt(x+58,210,label,22,c)
X=lambda k:155+(k-54)*22
Y=lambda y:505-y*73
d.rectangle((X(64),277,X(76),505),'#f8efdc')
for j in range(4):
 d.line((155,Y(j),1299,Y(j)),'#e3e7e7',2);txt(108,Y(j)-16,str(j),21,sub)
for k in [54,64,76,86,96,106]:txt(X(k)-15,522,str(k+1),21,sub)
for data,col in [(b,red),(a,green)]:d.line([(X(i),Y(data[i][1])) for i in range(54,107)],col,6)
txt(1170,520,'帧号',20,sub)
txt(62,610,'误差测试   /   496 个计划离地采样中，仍可能承重的采样数',27,ink,True)
for i,(name,key) in enumerate([('理想匹配','matched'),('角度误差 ±0.1°','e1'),('再加刚度偏差 ±5%','K0.05'),('再加刚度偏差 ±10%','K0.1')]):
 x=65+i*335;v=load('P487')[0]['rows'][key][2];txt(x,675,name,22,sub);txt(x,713,str(int(v))+' / 496',32,green if not v else red,True)
txt(64,798,'后两组角度误差均为 ±0.1°。各采样取不利方向，反力超过 0.001 N 计入。未做实机测试。',21,sub)
im.save('P488_换脚承力过程.png')
im.resize((720,430)).save('P488_small.png')

