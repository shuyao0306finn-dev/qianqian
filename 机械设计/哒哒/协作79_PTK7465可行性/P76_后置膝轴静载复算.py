from pathlib import Path
import json,numpy as np
from scipy.optimize import linprog
folder=Path(__file__).resolve().parent
exec(compile((folder/'P75_后置膝轴输入.py').read_text(encoding='utf8'),'ownP75','exec'))
code='soles='+ (folder/'P67_新轴静载工作点.py').read_text(encoding='utf8').split('soles=',1)[1]
code=code.replace('P67_新轴静载工作点结果.json','P76_后置膝轴静载结果.json')
exec(compile(code,'ownP67_LP_updated_input','exec'))
best=[]
for omit in [None,0,1,2,3]:
 ps=np.vstack([p for i,p in enumerate(soles)if i!=omit]);owner=np.concatenate([np.full(len(p),i)for i,p in enumerate(soles)if i!=omit]);n=len(ps);A=np.vstack([np.ones(n),ps[:,0],ps[:,1]]);cg=(nc*nom[:,None]).sum(0)/nom.sum();b=nom.sum()*g*np.array([1,cg[0],cg[1]]);U=[];V=[];cs=[];offsets=[]
 for i in range(4):
  c=np.where(owner==i,np.cross(ps-kp[i],np.array([0,0,1]))@ax[i]/1000,0);offset=-g*sum(nom[j]*(np.cross(nc[j]-kp[i],np.array([0,0,1]))@ax[i]/1000)for j,gp in enumerate(groups)if gp==f'knee_{i}');U.extend([np.r_[c,-1],np.r_[-c,-1]]);V.extend([-offset,offset]);cs.append(c);offsets.append(offset)
 res=linprog(np.r_[np.zeros(n),1],A_ub=np.array(U),b_ub=np.array(V),A_eq=np.c_[A,np.zeros(3)],b_eq=b,bounds=[(0,None)]*(n+1),method='highs');row={'omitted_leg':omit,'success':bool(res.success)}
 if res.success:row.update(best_possible_max_abs_knee_torque_Nm=float(res.fun),torques_Nm=[float(c@res.x[:n]+o)for c,o in zip(cs,offsets)],vertical_force_by_leg_N=[float(res.x[:n][owner==i].sum())for i in range(4)],max_balance_residual=float(abs(A@res.x[:n]-b).max()))
 best.append(row)
result={'scope':'P74 geometry and rear knee(+-44,42.3,41), provisional mass and prior remaining connection budgets. P76 extreme LP reused P67 assumptions. Minimax is ideal nominal ground-force redistribution, not an implemented controller or guaranteed load. No 5V continuous/side-load/dynamic or physical acceptance. Current black belly collisions unresolved.','mass_range_g':[float(lo.sum()),float(hi.sum())],'minimax_nominal':best}
(folder/'P76_后置膝轴最优反力对照.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps(result),flush=True)
