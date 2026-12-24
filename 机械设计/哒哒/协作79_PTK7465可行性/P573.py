from pathlib import Path
exec(Path('P441.py').read_text(encoding='utf-8-sig').split('XX=')[0])
from scipy.optimize import linprog
import traceback
def solve(rows):
 r=np.array(rows);res=linprog([0,0,-1],A_ub=r[:,:3],b_ub=r[:,3],bounds=[(None,None)]*3)
 active=np.where(res.slack<.00001)[0]
 return dict(xyt=res.x.tolist(),limiting=r[active,4:].tolist(),original=float(min(r[:,3])))
out={}
try:
 for first,last,path,rate in [(521,526,526,110),(553,558,558,90),(562,568,568,110)]:
  cumulative=[]
  for j in range(first,last):
   d=json.loads(Path(f'P{path}_{j}.json').read_text());X=np.array(d['X']);L=d['leg']
   C=np.array([mass_centers(x,mats(x))[0] for x in X])
   acc=np.diff(np.vstack([C[:1],C,C[-1:]]),n=2,axis=0)*rate**2
   F=(acc+[0,0,9806.65])*nom[None,:,None]*1e-6
   total=F.sum(axis=1);Q=(C[:,:,:2]*F[:,:,2:3]-C[:,:,2:3]*F[:,:,:2]).sum(axis=1)/total[:,2:3]
   rows=[]
   for k,x in enumerate(X):
    ids=[u for u in range(4) if u!=L[k]]
    p=coords(x,sole(x,full));E=ConvexHull(p[ids,:2]).equations
    for a,b,c in E:rows.append([a,b,1,-a*Q[k,0]-b*Q[k,1]-c,j,k,L[k]])
   cumulative.extend(rows)
   out[j]=[solve(rows),solve(cumulative)]
   save('P573.json',out)
except:Path('P573err.txt').write_text(traceback.format_exc())
