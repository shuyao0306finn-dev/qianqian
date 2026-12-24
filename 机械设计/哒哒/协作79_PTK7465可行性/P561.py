from pathlib import Path
import traceback
try:
 src=Path('P487.py').read_text(encoding='utf-8-sig').split(' swing=')[0].replace('P460','P513').replace('P485','P515')
 exec(src+"""
 off=-T/2
 tag=np.array(read('P512')['tag']);active=tag=='move';t=np.arange(len(L))
 results=[]
 for number,(tol,err) in enumerate([(0,.05),(.01,.05),(.02,.05),(.03,.05),(.05,.05),(.1,0)]):
  worst=1e6;minthird=10;contacts=np.zeros(len(L),bool);late=contacts.copy();peak=0;worsterr=0
  for ss in itertools.product([-1,1],repeat=4):
   K=2*(1+tol*np.array(ss));h=np.sum(a*a/K,1)
   for ee in itertools.product([-1,1],repeat=4):
    ang=off+T/K+np.radians(err*np.array(ee))
    u=np.sum(V*(z+J*ang),1)
    lam=np.clip(-u/h,low,high)
    R=N+lam[:,None]*V
    omit=R.argmin(1)
    gap=np.where((omit==L)&(R.min(1)<1e-7),(u+h*lam)/V[t,omit],0)*1000
    g=gap[active].min();contacts|=(R[t,L]>.001)&active;late|=(R[t,L]>.001)&(tag=='guard')
    minthird=min(minthird,float(np.sort(R)[:,1].min()))
    peak=max(peak,float(R[t,L][active].max()))
    da=ang+J*(R-N)/K
    worsterr=max(worsterr,mx(np.degrees(da)))
    if g<worst:
     worst=g;choice=dict(force=R.tolist(),angle_change=np.degrees(da).tolist(),ss=ss,ee=ee)
  save('P'+str(562+number)+'trace',choice)
  results.append(dict(stiff_tol=tol,deg=err,min_air_mm=worst,bad=int(contacts.sum()),guards=int(late.sum()),third_N=minthird,peak_N=peak,maxerr=worsterr,stiff_sign=choice['ss'],angle_sign=choice['ee']))
 save('P561',results)
solve(110)
""")
except:Path('P561err.txt').write_text(traceback.format_exc())

