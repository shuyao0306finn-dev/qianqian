from pathlib import Path
import json,numpy as np
from scipy.optimize import linprog
folder=Path(__file__).resolve().parent
exec(compile((folder/'P60_新轴质量与移重必要条件.py').read_text(encoding='utf8').split('for omit in [2,3]:')[0],'ownP60_functions','exec'))
soles=[p[p[:,2]<p[:,2].min()+.001]for p in foot]
results=[];g=.00980665
for omit in [None,0,1,2,3]:
 ps=np.vstack([p for i,p in enumerate(soles)if i!=omit]);owner=np.concatenate([np.full(len(p),i)for i,p in enumerate(soles)if i!=omit]);n=len(ps)
 for mode in ['nominal','mass_CG_envelope_balanced_subset']:
  if mode=='nominal':mp=nc.copy();mo=np.arange(len(rows));ranges=[(m,m)for m in nom]
  else:mp=np.vstack(cc);mo=np.concatenate([np.full(len(p),i)for i,p in enumerate(cc)]);ranges=[(0,None)]*len(mp)
  A=np.zeros((3,n+len(mp)));A[0,:n]=1;A[0,n:]=-g;A[1,:n]=ps[:,0];A[1,n:]=-g*mp[:,0];A[2,:n]=ps[:,1];A[2,n:]=-g*mp[:,1];bounds=[(0,None)]*n+ranges
  U=[];V=[]
  if mode!='nominal':
   for j in range(len(rows)):
    v=np.zeros(n+len(mp));v[n:]=(mo==j).astype(float);U.extend([v,-v]);V.extend([hi[j],-lo[j]])
  kwargs={'A_eq':A,'b_eq':np.zeros(3),'bounds':bounds,'method':'highs'}
  if U:kwargs.update(A_ub=np.array(U),b_ub=np.array(V))
  feasible=linprog(np.zeros(n+len(mp)),**kwargs);item={'omitted_leg':omit,'mode':mode,'static_vertical_balance_exists':bool(feasible.success),'knees':[]}
  if feasible.success:
   for i in range(4):
    lever=np.cross(ps-kp[i],np.array([0,0,1]))@ax[i]/1000;c=np.zeros(n+len(mp));c[:n]=np.where(owner==i,lever,0)
    distal=np.array([groups[j]==f'knee_{i}'for j in mo]);ml=np.cross(mp-kp[i],np.array([0,0,1]))@ax[i]/1000;c[n:]=-g*ml*distal
    maxv=linprog(-c,**kwargs);minv=linprog(c,**kwargs);force=np.zeros(n+len(mp));force[:n]=(owner==i);fr=linprog(-force,**kwargs)
    item['knees'].append({'leg':i,'torque_range_Nm':[float(minv.fun),float(-maxv.fun)],'absolute_static_extreme_Nm':float(max(abs(minv.fun),abs(maxv.fun))),'ground_vertical_force_max_N':float(-fr.fun)})
  results.append(item)
out={'scope':'Static vertical-only contact LP on actual sole vertices and P60 provisional mass/CG/design axes. Motor mass now on upper leg. Envelope mode ranges only over statically BALANCED assignments, not a guarantee all assignments can balance. No inertia/impact/friction, gear loss, print/shaft side-load or 5V continuous capability pass. Hip Z gravity torque0 by axis choice does not validate MG hip/bearing ability. No completed lower load chain.','results':results}
(folder/'P67_新轴静载工作点结果.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
for r in results:print(r['omitted_leg'],r['mode'],r['static_vertical_balance_exists'],[round(x['absolute_static_extreme_Nm'],6)for x in r['knees']],flush=True)
