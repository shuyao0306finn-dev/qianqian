from P1253 import *
a=np.loadtxt('P1257.csv',delimiter=',',skiprows=1)
assert a.shape==(114,5)
b=np.loadtxt('P1255.csv',delimiter=',',skiprows=1)
assert np.array_equal(stops,a[:,0])
ok=plan[np.isin(plan[:,2],stops[a[:,4]>.03])]
data=[]
for k in range(936):
 p=ok[ok[:,1]>=k]
 if not len(p):data.append([k,-1,-1,-1,-1]);continue
 ti=T[p[:,1].astype(int)]+p[:,4]-T[k]
 j=ti.argmin()
 data.append([k,*p[j,1:3],ti[j],a[stops==p[j,2],4][0]])
np.savetxt('P1258.csv',data,delimiter=',',fmt=['%d']*3+['%.7f']*2,header='request,brake,hold,total_s,min_N',comments='')
s=['<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="550" style="font-family:Microsoft YaHei,sans-serif"><rect width="100%" height="100%" fill="#f7f6f2"/>']
def label(x,y,t,size=18,c='#193447'):
 s.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{c}">{t}</text>')
label(52,55,'四足停稳试算   /   114 个停姿',30)
label(52,96,'膝角偏差 ±0.5°，各足高度偏差 ±0.05 mm   ·   纵轴为最轻一足的支承力下界估计（N）')
for v in range(-2,4):
 y=326-58*v
 s.append(f'<path d="M98 {y}H1020" stroke="{("#193447" if not v else "#cdd7db")}"/>')
 label(39,y+6,f'{v/10:.1f}')
for col,c,pos,name in [(4,'#b6532b',110,'原停姿'),(2,'#00736d',515,'微调试算')]:
 for i,v in enumerate(a[:,col]):
  s.append(f'<circle cx="{101+i*8.1}" cy="{326-v*580}" r="3.5" fill="{c}"/>')
 label(pos,485,f'{name}   {sum(a[:,col]<=0)} / 114 个出现卸载风险',19,c)
label(52,528,'横向按停姿编号排列。零线以下表示四足同时承重的假设失效，不能据此判定翻倒。',17)
Path('P1258.svg').write_text(''.join(s)+'</svg>',encoding='utf-8')
Path('P1258.txt').write_text(str([int((abs(b[:,1:5])<.09).sum()),len(ok),a.min(0).tolist(),(a[:,1:]<=0).sum(0).tolist()]))
