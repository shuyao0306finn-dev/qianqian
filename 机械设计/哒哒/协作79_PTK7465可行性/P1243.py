import numpy as np,json
from pathlib import Path
T=np.r_[0,np.cumsum(np.tile(np.load("P1234.npz")['dt'][:312],4))]
exec('def schedule'+Path('P1242.py').read_text(encoding='utf-8-sig').split('def schedule')[1].split('def index')[0])
m=json.loads(Path('P1242.json').read_text())
assert len(m['cases'])==10
V=np.min([a for a,b in m['cases'].values()],axis=0);Z=np.max([b for a,b in m['cases'].values()],axis=0)
ids={tuple(p):i for i,p in enumerate(m['pairs'])}
out={}
def metrics(n,x):
 out[n]=dict(count=len(x),worst=x[x[:,5].argmax()].tolist(),wait=x[:,3].max(),mean=x[:,5].mean(),tails=len(set(x[:,2])),mins=x[:,6:8].min(0).tolist(),bad=int((x[:,6:8].min(1)<=0).sum()),z=x[:,-1].max(),lastCycleExtensions=int((x[:,2]>936).sum()))
a=[]
for h in [.14,.2,.3]:
 r=schedule(h);j=[ids[tuple(k[1:3])]for k in r]
 v=np.c_[r,V[j],Z[j]];metrics(str(h),v);a.append(v)
for threshold in [0,.25,.34,.45]:
 x=np.array([next((r for r in s if r[6:8].min()>threshold and r[-1]<.01),s[-1])for s in zip(*a)])
 metrics('mixed'+str(threshold),x)
 np.savetxt(f'P1243_{threshold}.csv',x,delimiter=',',header='request,brake,hold,wait_s,ramp_s,total_s,tail5_mm,tail6_mm,max_z_mm',comments='',fmt=['%d']*3+['%.7f']*6)
Path('P1243.json').write_text(json.dumps(out))
