from pathlib import Path
exec(next(Path(__file__).parent.glob("P303_*.py")).read_text(encoding="utf8"))
result=[]
for i in [0,1]:
 tests=[]
 for hd,kd in [(0,0),(-15,48.2773304),(0,48.2773304),(15,48.2773304)]:
  x=np.zeros(14);x[8:10]=np.radians([5,-5]);x[6+i]=np.radians(hd);x[10+i]=np.radians(kd*(1 if i==0 else -1));ms=mats(x)
  sp=np.vstack([fk(soles[j],j,x,ms) for j in range(4) if j!=i]);eq=ConvexHull(sp[:,:2]).equations
  cc,cs=mass_centers(x,ms)
  def evaluate(rad,m):
   a=np.maximum.reduceat(cs[:,:2]@eq[:,:2].T,starts,axis=0)
   b=cc[:,:2]@eq[:,:2].T
   a=b+(a-b)*rad
   ratio=nom@a/nom.sum()
   for _ in range(20):
    w=nom[:,None]+np.where(a>ratio,1.,-1.)*(hi-lo)[:,None]*m/2
    ratio=(a*w).sum(axis=0)/w.sum(axis=0)
   return -ratio-eq[:,2],w,a,b
  v,w,a,b=evaluate(1,1);j=v.argmin()
  delta=w[:,j]*(a[:,j]-b[:,j])/w[:,j].sum()
  rank=[(rows[k]['name'],float(delta[k])) for k in np.argsort(-delta)[:6]]
  tests.append(dict(angles=[hd,kd],nominal=float(evaluate(0,0)[0].min()),mass_only=float(evaluate(0,1)[0].min()),position_only=float(evaluate(1,0)[0].min()),full=float(v.min()),position_contribution_mm=rank))
 result.append(tests)
 print(i,[min(t[k] for t in tests)for k in ['nominal','mass_only','position_only','full']],min(tests,key=lambda t:t['full'])['position_contribution_mm'])
(folder/'P305_误差分解.json').write_text(json.dumps(result,indent=2),encoding='utf8')
