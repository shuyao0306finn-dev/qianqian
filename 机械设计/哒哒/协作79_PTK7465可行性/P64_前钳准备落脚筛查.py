from pathlib import Path
import json,itertools
import numpy as np
folder=Path(__file__).resolve().parent
exec(compile((folder/'P60_新轴质量与移重必要条件.py').read_text(encoding='utf8').split('for omit in [2,3]:')[0],'ownP60_functions','exec'))
soles=[p[p[:,2]<p[:,2].min()+.001]for p in foot]
def area_margin(x,omit):
 pts=np.vstack([transform(x,i,soles[i])for i in range(4)if i!=omit]);edges=ConvexHull(pts[:,:2]).equations;cs=centers(x,True);vals=[]
 for e in edges:
  a=np.array([np.max(p[:,:2]@e[:2])for p in cs]);ratio=a@nom/nom.sum()
  for unused in range(60):
   w=np.where(a>ratio,hi,lo);new=a@w/w.sum()
   if abs(new-ratio)<1e-10:break
   ratio=new
  vals.append(-new-e[2])
 return float(min(vals))
initial=[area_margin(np.zeros(14),i)for i in range(4)];rows=[]
for a,b in itertools.product(range(-15,16,3),repeat=2):
 x=np.zeros(14);x[6:8]=np.radians([a,b]);m=[area_margin(x,i)for i in range(4)];rows.append({'front_hip_deg':[a,b],'margin_by_omitted_leg_mm':m,'score':min(m[2:]),'pose14':x.tolist()})
rows.sort(key=lambda r:r['score'],reverse=True)
out={'scope':'Full actual sole area support, front preparation step endpoint screening with fixed body. Provisional P60 mass/CG assumptions and design axes; no connection/clearance/force/current or net gait acceptance. Only final flat-foot hip changes; not claiming all four material contacts remain fixed.','initial_interval_margin_by_omitted_leg_mm':initial,'grid_count':len(rows),'best':rows[:12]}
# Check lifts at original front hip, then sweep and land; only pursue a genuinely stable candidate.
plans=[]
for target in rows[:4]:
 for order in [(0,1),(1,0)]:
  x=np.zeros(14);phases=[];passed=True
  for leg in order:
   if abs(target['front_hip_deg'][leg])<1e-9:continue
   lift=None
   for sign in [-1,1]:
    for deg in np.linspace(0,65,261):
     test=x.copy();test[10+leg]=np.radians(deg*sign)
     if transform(test,leg,full[leg])[:,2].min()>=10:
      lift=test[10+leg];break
    if lift is not None:break
   if lift is None:passed=False;break
   base=x.copy()
   for phase in ['lift','swing','land']:
    for step in range(21):
     u=step/20;test=base.copy()
     if phase=='lift':test[10+leg]=u*lift
     elif phase=='swing':test[10+leg]=lift;test[6+leg]=base[6+leg]+u*(target['pose14'][6+leg]-base[6+leg])
     else:test[10+leg]=(1-u)*lift;test[6+leg]=target['pose14'][6+leg]
     z=ground(test);margin=area_margin(test,leg);ok=z.min()>=-.001 and margin>=3
     phases.append({'leg':leg,'phase':phase,'u':u,'pose14':test.tolist(),'foot_min_z_mm':z.tolist(),'support_interval_margin_mm':margin,'necessary_checks_pass':bool(ok)})
     if not ok:passed=False;break
    if not passed:break
   if not passed:break
   x[6+leg]=target['pose14'][6+leg]
  plans.append({'target_deg':target['front_hip_deg'],'order':order,'all_samples_pass':bool(passed),'samples':phases})
out['preparation_plans']=plans
(folder/'P64_前钳准备落脚结果.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'initial':initial,'best':[{k:v for k,v in r.items()if k!='pose14'}for r in rows[:3]],'plans':[{'target':p['target_deg'],'order':p['order'],'pass':p['all_samples_pass'],'samples':len(p['samples'])}for p in plans]},ensure_ascii=False),flush=True)
