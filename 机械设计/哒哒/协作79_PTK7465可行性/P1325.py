import numpy as np,json
from pathlib import Path
def readj(n):return json.loads(Path('P%d.json'%n).read_text())
a=readj(1324);base=np.array([list(v.values()) for k,v in a.items() if k.startswith('base')]);new=np.array([list(v.values()) for k,v in a.items() if k.startswith('trial')])
b=np.array([v['optional_1'][0]for k,v in readj(1311).items() if k.startswith('P')])
p=readj(1323);t=np.array([v['optional_1'][0] for v in p.values()])
s=['<svg xmlns="http://www.w3.org/2000/svg" width="980" height="585" font-family="Microsoft YaHei,sans-serif"><rect width="980" height="585" fill="#faf9f5"/>']
def label(x,y,m,c='#183545',size=17):s.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{c}">{m}</text>')
label(55,55,'行走减速时的最小支撑余量',size=30)
label(55,94,'十组模拟工况   /   单位 mm       灰色为原时序，蓝绿色为调整后')
for i,(k,v) in enumerate(p.items()):
 y=140+i*39
 label(55,y+5,k[-8:])
 for j,(x,c) in enumerate([(b[i],'#9aa8b2'),(t[i],'#00766e')]):
  s.append(f'<rect x="176" y="{y-10+j*11}" width="{x*1830}" height="9" rx="3" fill="{c}"/>')
 label(814,y+5,'%.3f → %.3f'%(b[i],t[i]))
label(55,556,'总用时不变。部分工况的余量下降，最弱工况改善。未计实机回差和地面打滑。')
Path('P1325.svg').write_text(''.join(s)+'</svg>',encoding='utf8')
Path('P1325.txt').write_text(str([base.max(0),new.max(0),(new-base).max(0),np.min([[v['optional_'+str(j)][0] for j in range(3)]for v in p.values()],0),int((t>b).sum())]))
