from pathlib import Path
exec(Path("P1030.py").read_text(encoding="utf-8-sig").split("r={'J'")[0])
f=1.3
x=np.load('P1031_'+str(f)+'.npz')['X'];u=np.linspace(0,1,len(x));x-=(3*u**2-2*u**3)[:,None]*(x[-1]-Y[-1])
u=np.clip((np.arange(313)-140)/16,0,1)
x=Y+(x-Y)*(1-u*u*(3-2*u))[:,None]
apply(x)
sets[880]['X']=np.vstack([X,X[1:]+Y[-1],X[1:]+Y[-1]*2])
from scipy.ndimage import gaussian_filter1d,maximum_filter1d
exec(use(1012)[use(1012).index("def reduce"):].split('r={}')[0])
d0=dt.copy()
dt=np.array(rd("P1044")["0.6_3"]["dt"])
met,res,tr=calc(dt)
del met['minSupport']
put('P1045',dict(metric=met,scenarios=res,signs=[[a[2],a[3]]for a in tr],X=sets[880]['X'].tolist()))
np.savez_compressed('P1045_v.npz',dt=dt,force=np.array([a[0]for a in tr]),da=np.array([a[1]for a in tr]))
exec(use(1018)[use(1018).index("def robust"):].split("results={}")[0])
out={}
for n in (1007,1006):
 src2=use(n).split('if __name__')[0]
 src2=src2[src2.index('savedfull='):].replace('P1005_', 'P1045_').replace('P'+str(n)+'_', 'P'+str(n+40)+'_')
 exec(src2)
 check('v')
 for i in range(5):out[f'{n}_{i}']=robust(dict(np.load(f'P{n+40}_v_{i}.npz')))
 put("P1048",out)
