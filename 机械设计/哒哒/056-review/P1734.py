"""离线核对公开结果和正常停步表。无控制器、串口、网络或打印接口。"""
from pathlib import Path
import json
p=Path(__file__).resolve().parent
def get(n):return json.loads((p/('P'+str(n)+'.json')).read_text(encoding="utf8"))
def check(b,why):
 if not b:raise ValueError(why)
cross=get(1713)
check(cross['checks']==98615 and len(cross['frames'])==568,'扫掠数不符')
known=set()
for i in range(4):
 known.add('P20_PTK_%s_SHAFT + %s_%s'%(i,'P156_HornPlanEnvelope'if i<2 else 'P191_RearHornPlanEnvelope',i))
 for j in [0,1]:known.add(f'A82_Drive{i}_{j} + A82_Hip{i}_3')
check(set(cross['hits'])==known and all(len(t)==568 for t in cross['hits'].values()),'安装接触变化')
w=get(1715)
check(w[:2]==[14787,11324] and not w[3],'局部余线异常')
a=get(1714)
check(max(r['roof']for r in a.values())<=91.99,'顶壳越界')
check(min(a[k]['lowSweep'] for k in ['Wave A','Wave B'])>13.5,'挥钳退化')
check(all(max(a[k]['liftMax'])<20 for k in ['Wave A','Wave B']),'需复核挥钳目标')
e=get(1704)
check(len(e)==126 and all(t['physical_output']=='ACT_NONE'for t in e),'动作锁异常')
check(sum(r['immediate_failed']for r in get(1718).values())==156,'急停反例不符')
check(sum(r['failed']for r in get(1725).values())==18,'快档对照异常')
check(min(get(1724)['1_24'].values())>3 and min(get(1724)['1_20'].values())<3,'位置敏感性不符')
check(len(get(1733))==5 and min(r['minimum']for r in get(1733).values())>3,'常规时序异常')
n=0
for k,rows in get('1727steps').items():
 g=get(1727)[k];rev=get(1728)[k.split('_')[0]]
 check(len(rows)==rev['states']==g['n'] and rev['min_mm']>=3 and rev['max_mu']<=.33,'停步余量不够')
 for j,r in enumerate(rows):
  u=[4]+r['steps'];check(j==r['at'] and not r['extra'] and r['gap']>=3.28 and len(u)<=11,'停步边界异常')
  check(all(0<b<=a for a,b in zip(u,u[1:])),'减速次序不符')
  n+=1
check(n==858,'停步总数错误')
print('PASS: local data consistency, 858 planned stops, 126 offline events. HOLD: print, motion, hardware.')

