from pathlib import Path
exec(next(Path(__file__).parent.glob('P303*.py')).read_text(encoding='utf8'))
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

out={}
for i in range(4):
 cases=[]
 for h in [-15,-10,-5,0,5,10,15]:
  for k in [-5,0,5]:
   x=np.zeros(14);x[6:10]=np.radians([h,-h,k,-k])
   a,b,c,d=support(i,x);cases.append([h,k,d.min(),c.min(),(b-a@np.array([-.42,1.82])).min()])
 out[str(i)]=sorted(cases,key=lambda r:-r[3])
out['sole']=[[len(p),p.min(0).tolist(),p.max(0).tolist()]for p in soles]
write('P309.json',out)

