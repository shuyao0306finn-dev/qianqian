from pathlib import Path
exec(next(Path(__file__).parent.glob('P319*.py')).read_text(encoding='utf8'))
from scipy.optimize import linprog
def support(i,x):
 ms=mats(x)
 sp=np.vstack([fk(soles[j],j,x,ms)for j in range(4)if j!=i])
 eq=ConvexHull(sp[:,:2]).equations
 cc,cs=mass_centers(x,ms)
 def worst(a):
  a=np.maximum.reduceat(a[:,:2]@eq[:,:2].T,starts,axis=0)
  u=nom@a/nom.sum()
  for _ in range(12):
   w=np.where(a>u,hi[:,None],lo[:,None]);u=(w*a).sum(axis=0)/w.sum(axis=0)
  return u
 return eq[:,:2],-eq[:,2]-worst(cs-corners),-eq[:,2]-worst(cs),-eq[:,2]-eq[:,:2]@(nom@cc[:,:2]/nom.sum())
def solve(A,b):
 r=linprog([0,0,-1],A_ub=np.c_[A,np.ones(len(A))],b_ub=b,bounds=[(None,None)]*3,method='highs')
 return r.x.tolist()
def write(name,data):
 (folder/name).write_text(json.dumps(data,indent=2),encoding='utf8')

from scipy.spatial import HalfspaceIntersection
As=[];Bs=[];logs=[]
def add(x,i,key):
 a,b,c,d=support(i,x)
 As.extend(a);Bs.extend(b)
 logs.append(dict(leg=i,phase=key,slack_at_nominal_reference=float(min(b-a@np.array(ledger['current_nominal_cg_mm'][:2]))),nominal=float(min(d)),full=float(min(c))))

original=[p.copy()for p in soles]
out={}
for mode in ['patch','half','center','z0.001','z0.0005']:
 soles=[]
 for p in original:
  if mode=='patch':q=p
  elif mode=='half':q=p.mean(0)+(p-p.mean(0))*.5
  elif mode=='center':q=p.mean(0)[None,:]
  else:
   pp=np.array(geo['feet'][len(soles)]['sole_vertices_mm'])
   q=pp[pp[:,2]<pp[:,2].min()+float(mode[1:])]
  soles.append(q)
 As=[];Bs=[];logs=[]
 for stage in json.loads(next(folder.glob("P320*.json")).read_text(encoding="utf8"))['rear_reposition_paths'][:2]:
  for r in stage['rows']:add(np.array(r['pose14_mm_radians']),stage['leg'],stage['stage'])
 for i in range(2):
  for t in sorted(list(np.arange(31)/10)+[1.05,1.95]):
   x=np.zeros(14);x[8:10]=np.radians([5,-5]);u=min(t,3-t,.6)/.6
   x[10+i]=np.radians(48.2773304*(10*u**3-15*u**4+6*u**5)*(1-2*i))
   x[6+i]=np.radians(15*math.sin(math.tau*(t-.6)/1.8)**3) if .6<=t<=2.4 else 0
   add(x,i,'wave'+str(i))
 A=np.array(As);B=np.array(Bs)
 out[mode]=dict(max_disk=solve(A,B),margin_at_reference=min(r['slack_at_nominal_reference'] for r in logs),minimum_nominal=min(r['nominal']for r in logs),area_mm2=[float(ConvexHull(q[:,:2]).volume) if len(q)>2 else 0 for q in soles])
write('P329.json',out)

