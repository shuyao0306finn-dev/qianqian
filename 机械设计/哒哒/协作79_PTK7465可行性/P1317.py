from pathlib import Path
import json,numpy as np
s=['<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="720" font-family="Microsoft YaHei,sans-serif"><rect width="1120" height="720" fill="#f8f7f3"/>']
def label(x,y,w,z=17,c='#193448'):s.append(f'<text x="{x}" y="{y}" font-size="{z}" fill="{c}">{w}</text>')
label(38,52,'稳压板布线与保险丝让位',30)
label(38,88,'机身局部俯视  /  同一比例，省略上壳和其他内件。虚线为保险丝位置。')
a=json.loads(Path('P1297.json').read_text())+json.loads(Path('P1285.json').read_text())
r=np.load('P1313.npy')
for i in [0,1]:
 X=295+540*i
 label(X-250,142,['01   合盖位置 · 两条束带固定','02   开盖并松开束带 · 让出保险丝'][i],20)
 s.append(f'<g transform="translate({X} 245) scale(6 -6)">')
 def box(x,y,w,h,c):
  s.append(f'<rect x="{x-w/2}" y="{y-h/2}" width="{w}" height="{h}" fill="{c}"/>')
 box(0,-30,18,12,'#ccc6b3');box(2,-7,30,17,'#68b1b1')
 box(2,-7-i*6,43,17,'#38699c');box(6,-24,9,16,'#3b8d68');box(-13,-32,16,5,'#795698')
 if not i:
  for x in [-9,14.6]:box(x,-7,2.4,18.6,'#daa246')
 for j in range(4):
  pts=np.array(a[j]) if not i or j==3 else r[j,-1]
  col=['#b83e3b','#232d36','#ec933d','#ec933d'][j]
  s.append(f'<polyline fill="none" stroke="{col}" stroke-width="{2.9 if j<2 else 3.6}" points="'+' '.join('%.2f,%.2f'%(x,y)for x,y,z in pts[::2])+'"/>')
 s.append('<rect x="-28.5" y="-15" width="11" height="4" fill="none" stroke="#111" stroke-width=".55" stroke-dasharray="1 .6"/></g>')
 label(X-44,250+36*i,'6V UBEC',16,'white')
 label(X-250,535,['两根输入线落到 E15 分电件占位面','板先上抬 6 mm，再上抬 6 mm 并前移 6 mm'][i])
 label(X-250,565,['输出端经磁环到插头，未模拟内部绕组','保险丝上拔 13 mm，末姿已脱离座体'][i])
label(42,632,'红黑为输入线假设走向，橙色为输出，绿色为磁环，紫色为插头。')
label(42,667,'仅检查空间。未验证真实焊点、手指抓取、束带拆卸、弯曲寿命与带载供电。',18,'#924637')
Path('P1317.svg').write_text(''.join(s)+'</svg>',encoding='utf8')
