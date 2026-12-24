from pathlib import Path
import numpy as np,json
src=Path('P1242.py').read_text(encoding='utf-8-sig')
exec(src[src.index('T=np.r_'):src.index('def extend')])
s=np.loadtxt('P1243_0.csv',delimiter=',',skiprows=1)
o=json.loads(Path('P1244.json').read_text())
assert len(o['cases'])==10
v=np.min([a for a,b in o['cases'].values()],axis=0)
z=np.max([b for a,b in o['cases'].values()],axis=0)
rep={}
for minimum in [.04,.06,.08,.1]:
 a=s.copy()
 for (k,p),margin,h in zip(o['pairs'],v,z):
  t=2*(T[p]-T[k])
  if margin.min()>.66 and h<.01 and minimum<=t<a[k,5]:
   a[k]=[k,k,p,0,t,t,*margin,h]
 rep[minimum]=dict(changed=int(sum(a[:,5]<s[:,5])),worst=a[a[:,5].argmax()].tolist(),mean=a[:,5].mean(),maxWait=a[:,3].max(),maxEndZ=a[:,-1].max(),minMargins=a[:,6:8].min(0).tolist(),sample=a[380].tolist(),sample2=a[395].tolist())
 if minimum==.08:np.savetxt('P1246.csv',a,delimiter=',',header='request,brake,hold,wait_s,ramp_s,total_s,tail5_mm,tail6_mm,max_z_mm',comments='',fmt=['%d']*3+['%.7f']*6)
Path('P1246.json').write_text(json.dumps(rep))
