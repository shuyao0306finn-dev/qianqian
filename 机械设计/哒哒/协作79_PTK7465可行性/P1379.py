import csv,numpy as np,json
from pathlib import Path
def load(n):return {(r['case'],r['k']):float(r['margin']) for r in csv.DictReader(open(f'P{n}.csv'))}
old=load(1347);new=load(1375);assert len(new)==23
s=['<svg xmlns="http://www.w3.org/2000/svg" width="960" height="805" font-family="Microsoft YaHei,sans-serif"><rect width="960" height="805" fill="#f8f7f4"/>']
def label(x,y,t,c='#14344c',z=16):s.append(f'<text x="{x}" y="{y}" font-size="{z}" fill="{c}">{t}</text>')
label(40,50,'换脚复核  /  原 19 个薄弱位置',z=29)
label(40,90,'每行取 256 种关节偏差组合中的最小支撑余量，单位为等效毫米。')
for x,t in [(45,'工况 · 采样点'),(240,'前一版'),(445,'零线'),(726,'新时序')]:label(x,135,t)
for i,(k,v) in enumerate(old.items()):
 y=168+i*30
 label(46,y,k[0]+' · '+k[1])
 for b,c,r,a in [(v,'#b45f37',-12,185),(new[k],'#00766e',-2,728)]:
  s.append(f'<rect x="{458+min(0,b*22)}" y="{y+r}" width="{abs(b)*22}" height="7" fill="{c}"/>')
  label(a,y,f'{b:+.3f}',c)
s.append('<path d="M458 145V727" stroke="#12344d"/>')
label(42,768,'该图只对比旧检查位置。新增检查单独记录，未验证实物承重与防滑。')
Path('P1379.svg').write_text(''.join(s)+'</svg>',encoding='utf8')
