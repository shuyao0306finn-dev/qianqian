from pathlib import Path
import traceback
try:
 exec(Path('P461.py').read_text(encoding='utf-8-sig').split(" cmd=-T")[0]+"""
 from scipy.ndimage import gaussian_filter1d
 import itertools
 result=[]
 t=np.arange(len(L))
 for sigma in [1.25,2,2.75]:
  for amplitude in [.2,.35,.5,.65,.85]:
   extra=np.zeros_like(N)
   for j in range(4):
    for k in np.flatnonzero(np.diff((L==j).astype(int))!=0):
     extra+=V*(amplitude*np.exp(-.5*((t-k-.5)/3.5)**2)/V[:,j])[:,None]
   off=gaussian_filter1d(X[:,10:]-T/2+extra*J/2,sigma,axis=0,mode='nearest')-X[:,10:]
   def worst(tol,eps):
    cases=[evaluate(off,2*(1+tol*np.array(s)),eps) for s in itertools.product([-1,1],repeat=4)]
    R=np.array([c[1] for c in cases])
    third=np.sort(R,axis=-1)[:,:,:,1].min()
    return [max(c[0][1] for c in cases),max(c[0][2] for c in cases),float(third),mx(R-N),mx(np.diff(R,axis=2))]
   y=X[:,10:]+off
   result.append(dict(s=sigma,a=amplitude,mild=worst(.05,.1),hard=worst(.1,.2),motion=[mx(np.degrees(np.diff(y,n=i,axis=0)))*fps**i for i in (1,2,3)],bias=mx(np.degrees(off))))
 save('P462',result)
solve(105)
""")
except:Path('P462err.txt').write_text(traceback.format_exc())
