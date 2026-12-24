from pathlib import Path
import json,itertools
import numpy as np
from scipy.optimize import linprog
folder=Path(__file__).resolve().parent
exec(compile((folder/'P60_新轴质量与移重必要条件.py').read_text(encoding='utf8').split('for omit in [2,3]:')[0],'ownP60_functions','exec'))
def J(p,g):
 x,y,z=p;A=np.zeros((3,14));A[:,:3]=np.eye(3);A[:,3:6]=np.array([[0,z,-y],[-z,0,x],[y,-x,0]])
 if g!='body':
  i=int(g[-1]);A[:,6+i]=np.cross([0,0,1],p-hip[i])
  if g.startswith('knee_'):A[:,10+i]=np.cross(ax[i],p-kp[i])
 return A
soles=[p[p[:,2]<p[:,2].min()+.001]for p in foot]
choices=[]
for p in soles:
 ids=sorted(set([int(np.argmin(p[:,0])),int(np.argmax(p[:,0])),int(np.argmin(p[:,1])),int(np.argmax(p[:,1]))]));choices.append(p[ids])
groundJ=np.vstack([J(p,f'knee_{i}')[2]for i,ps in enumerate(soles)for p in ps]);scale=np.diag([1,1,1]+[.02]*11);results=[]
for omit in [2,3]:
 cases=[]
 for ids in itertools.product(*[range(len(p))for p in choices]):
  contacts=np.array([choices[i][j]for i,j in enumerate(ids)]);C=np.vstack([J(p,f'knee_{i}')for i,p in enumerate(contacts)]);U,S,V=np.linalg.svd(C@scale,full_matrices=True);rank=sum(S>1e-8);D=scale@V[rank:].T
  if D.shape[1]==0:continue
  edges=ConvexHull(np.delete(contacts,omit,0)[:,:2]).equations;values=[];grads=[]
  for e in edges:
   idsmax=[int(np.argmax(p[:,:2]@e[:2]))for p in cc];a=np.array([cc[i][j,:2]@e[:2]for i,j in enumerate(idsmax)]);ratio=a@nom/nom.sum()
   for unused in range(60):
    w=np.where(a>ratio,hi,lo);new=a@w/w.sum()
    if abs(new-ratio)<1e-10:break
    ratio=new
   values.append(-new-e[2]);grads.append(-sum(w[i]*(e[:2]@J(cc[i][j],groups[i])[:2])for i,j in enumerate(idsmax))/w.sum())
  k=int(np.argmin(values));grad=grads[k];res=linprog(-(grad@D),A_ub=-groundJ@D,b_ub=np.full(len(groundJ),1e-9),bounds=[(-1,1)]*D.shape[1],method='highs')
  if not res.success:continue
  direction=D@res.x;improvement=float(grad@direction)
  cases.append({'omit':omit,'corner_indices':ids,'contacts_mm':contacts.tolist(),'nullspace_dim':D.shape[1],'initial_interval_margin_mm':float(min(values)),'margin_derivative_mm_per_step':improvement,'direction14':direction.tolist(),'max_contact_velocity_mm':float(abs(C@direction).max()),'minimum_sole_vertical_velocity':float((groundJ@direction).min())})
 cases.sort(key=lambda r:r['margin_derivative_mm_per_step'],reverse=True);results.append({'omit':omit,'tested_contact_modes':len(cases),'best_modes':cases[:4]})
out={'scope':'Infinitesimal design-axis contact-mode test, not finite pose/path or physical feasibility. Actual sole points within0.001mm Z band. Ground/closure Jacobians analytic. Provisional P60 mass assumptions retained.','results':results}
(folder/'P62_接地点局部自由度结果.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps(out,ensure_ascii=False))
