from pathlib import Path
import numpy as np,json
def j(n):return json.loads(Path(f'P{n}.json').read_text())
d=j(1331)
with open('P1333.txt','w') as f:
 for prefix in ['trial','jit']:
  a=np.array([list(v.values())for k,v in d.items()if k.startswith(prefix)])
  print(prefix,len(a),a.max(0),file=f)
 for n in [1323,1330]:
  print(n,np.array([[v['optional_'+str(i)][0] for i in range(3)]for v in j(n).values()]).min(0),file=f)
a,b=[np.load(p).min((0,1,2))for p in ['P1328.npy','P1329all.npy']]
s=['<svg width="1020" height="540" xmlns="http://www.w3.org/2000/svg" font-family="Microsoft YaHei,sans-serif"><rect width="1020" height="540" fill="#faf9f5"/>']
def label(x,y,t,size=17,c='#173349'):s.append(f'<text x="{x}" y="{y}" fill="{c}" font-size="{size}">{t}</text>')
label(48,54,'±5% 时间扰动下的支撑余量',30)
label(48,93,'每个周期 312 个采样相位，取十组轨迹、三个周期和四种误差组合中的最小值')
for n in [-.4,-.2,0,.2,.4,.6]:
 y=350-350*n
 s.append(f'<path d="M90 {y}H980" stroke="{("#193447" if not n else "#d0dbdd")}"/>')
 label(40,y+6,str(n))
for arr,c,name,x in [(a,'#b24c32','原时序',130),(b,'#007363','新时序',530)]:
 for k in range(312):
  v=arr[np.arange(k-1 if k else 311,935,312)].min()
  if v<=.62:s.append(f'<circle cx="{90+k*2.84}" cy="{350-350*v}" r="3.4" fill="{c}"/>')
 label(x,520,name+'  最小值 %.3f mm'%arr.min(),18,c)
label(480,458,'只显示接近零线的相位。负值表示支撑判据失效。',16)
Path('P1333.svg').write_text(''.join(s)+'</svg>',encoding='utf8')
