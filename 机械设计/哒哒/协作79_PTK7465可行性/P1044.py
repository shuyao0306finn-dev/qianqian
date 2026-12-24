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
exec(use(1018)[use(1018).index("def robust"):].split(' def f(ll')[0]+"""
 for _ in range(5):
  wgt=np.where(V-F*m[:,:,None]>0,lo,hi)
  m=(V*wgt).sum(2)/(F*wgt).sum(2)
 return m
""")
dset=[dict(np.load(f'P{n}_v_{i}.npz')) for n in [1039,1040] for i in range(5)]
d0=dt.copy()
out={}
for s in [.3,.45,.6,.8]:
 for w in [3,6,9]:
  p=np.arange(312)+.5
  z=np.max([np.exp(-.5*((p-k)/w)**2)for k in (35,96,135,229,283)],0)
  dt=reduce(d0*(1+s*z))
  r=np.vstack([robust(dict(d,dt=dt)).min(1) for d in dset])
  k,jx=np.unravel_index(r.argmin(),r.shape)
  out[f'{s}_{w}']=dict(worst=r.min(),case=int(k),pos=int(jx%312),speed=2.5/dt.sum(),dt=dt.tolist())
  put('P1044',out)
