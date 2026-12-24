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

# Project the complete support polygon onto one fixed unit normal.
# If even its largest possible support is below one admissible CG, that pose family cannot be robust.
def extrema(p,h,lim,u):
 v=p[:2]-h[:2];a=v@u;b=np.array([-v[1],v[0]])@u
 vals=[a*np.cos(q)+b*np.sin(q) for q in [-lim,lim]]
 for q in [np.arctan2(b,a),np.arctan2(-b,-a)]:
  if abs(q)<=lim:vals.append(a*np.cos(q)+b*np.sin(q))
 return min(vals)+h[:2]@u,max(vals)+h[:2]@u
def bound(i,angle):
 x=np.zeros(14);a,b,c,d=support(i,x);u=rz(np.radians(angle))[:2,:2]@a[c.argmin()]
 ix=[np.argmax(corners[owner==k,:2]@u) for k in range(len(rows))]
 points=corners[starts+ix];proj=points[:,:2]@u;t=proj@nom/nom.sum()
 for _ in range(30):
  weights=np.where(proj>t,hi,lo);t=proj@weights/weights.sum()
 lows=[];supports=[]
 for k,p in enumerate(points):
  if groups[k]=='body':lows.append(p[:2]@u);continue
  j=int(groups[k][-1]);lows.append(extrema(p,hp[j],np.radians(15 if j<2 else 5),u)[0])
 for j in range(4):
  if j!=i:supports.append(max(extrema(p,hp[j],np.radians(15 if j<2 else 5),u)[1] for p in soles[j]))
 low=sum(weights[k]*lows[k] for k,g in enumerate(groups) if g=='body')
 for j in range(4):
  mask=np.array([g in ['hip_'+str(j),'knee_'+str(j)]for g in groups])
  w=weights[mask];p=w@points[mask]/w.sum()
  low+=w.sum()*extrema(p,hp[j],np.radians(15 if j<2 else 5),u)[0]
 low/=weights.sum()
 return dict(leg=i,normal=u.tolist(),support_max=supports,cg_projection_lower=low,margin_upper=max(supports)-low,witness_mass=weights.tolist(),witness_cg=points.tolist())

out=[]
for i in range(4):
 cases=[bound(i,k/10)for k in range(-55,56)]
 out.append(min(cases,key=lambda v:v['margin_upper']))
write('P327.json',out)

