from pathlib import Path
exec(next(Path(__file__).parent.glob('P303*.py')).read_text(encoding='utf8'))
from scipy.optimize import linprog
A=[];B=[];C=[];W=[];report=[]
def record(i,x,label):
 ms=mats(x)
 eq=ConvexHull(np.vstack([fk(soles[j],j,x,ms)for j in range(4)if i!=j])[:,:2]).equations
 v=margins(x,eq,False);w=margins(x,eq,True)
 A.extend(eq[:,:2]);B.extend(v);C.extend(w);W.extend([label]*len(eq))
 report.append([label,float(v.min()),float(w.min())])
for i in [0,1]:
 for t in sorted(list(np.arange(31)/10)+[1.05,1.95]):
  x=np.zeros(14);x[8:10]=np.radians([5,-5])
  u=min(t,3-t,.6)/.6
  x[10+i]=np.radians(48.2773304*(10*u**3-15*u**4+6*u**5)*(1-2*i))
  x[6+i]=np.radians(15*math.sin(math.tau*(t-.6)/1.8)**3) if .6<t<2.4 else 0
  record(i,x,'wave'+str(i))
for p in json.loads(next(folder.glob("P304*.json")).read_text(encoding='utf8'))['rear_reposition_paths'][:2]:
 for row in p['rows']:record(p['leg'],np.array(row['pose14_mm_radians']),p['stage'])
def solve(b):
 m=linprog([0,0,-1],A_ub=np.c_[A,np.ones(len(A))],b_ub=b,bounds=[(None,None)]*3,method='highs')
 return dict(xy_shift_mm=m.x[:2].tolist(),best_common_margin_mm=float(m.x[2]),limiting=list(set(W[j] for j in np.where(m.slack<.0001)[0])))
out=dict(scope='P300. Test hypothetical constant horizontal CG shift shared by all wave and rear poses. Fixed feet for support legs. No slip, no dynamic effects. Not a body motion or a recommendation to move a component.',nominal=solve(B),full=solve(C),worst_by_stage={n:[min(v[j]for v in report if v[0]==n)for j in [1,2]] for n in sorted(set(W))},rows=report)
(folder/'P307_固定重心调整上界.json').write_text(json.dumps(out,indent=2),encoding='utf8')
