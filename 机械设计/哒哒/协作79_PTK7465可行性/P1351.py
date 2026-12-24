import csv
from pathlib import Path
a=list(csv.DictReader(open('P1347.csv')))
s=['<svg xmlns="http://www.w3.org/2000/svg" width="950" height="835" font-family="Microsoft YaHei,sans-serif"><rect width="950" height="835" fill="#faf9f5"/>']
def label(x,y,t,c='#15364b',z=17):s.append(f'<text x="{x}" y="{y}" font-size="{z}" fill="{c}">{t}</text>')
label(48,54,'关节偏差复查  /  新旧轨迹的薄弱位置',z=29)
label(48,94,'按调整后的轨迹试算。每点枚举 256 种 ±0.5° 组合，橙色为负余量。')
for x,t in [(45,'工况'),(135,'采样点'),(284,'最差支撑余量（等效 mm）'),(732,'提前触地组合数')]:label(x,139,t)
for i,r in enumerate(a):
 y=172+32*i;v=float(r['margin']);c='#bd4b29' if v<0 else '#087867'
 label(55,y,r['case']);label(150,y,r['k']);label(585,y,'%.3f'%v,c);label(795,y,r['bad'])
 s.append(f'<rect x="{500+min(0,24*v)}" y="{y-12}" width="{abs(v)*24}" height="12" fill="{c}"/>')
s.append('<path d="M500 150V764" stroke="#15364b"/>')
label(48,799,'提前触地的组合另计，排除在三足余量之外。检查点专挑薄弱位置，数量不代表摔倒概率。',z=16)
Path('P1351.svg').write_text(''.join(s)+'</svg>',encoding='utf8')
