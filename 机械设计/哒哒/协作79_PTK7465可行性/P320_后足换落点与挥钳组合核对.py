from pathlib import Path
import json, math,itertools
import numpy as np
from scipy.spatial import ConvexHull
folder=Path(__file__).resolve().parent
exec(compile((folder/'P319_设计轴四足闭链预移重核对.py').read_text(encoding='utf8').split('result=')[0],'own_FK','exec'))

def support_at(x,omit):
    ms=mats(x);sp=np.vstack([fk(soles[i],i,x,ms) for i in range(4) if i!=omit]);eq=ConvexHull(sp[:,:2]).equations
    return float(margins(x,eq,False).min()),float(margins(x,eq,True).min())

grid=[]
for h2,h3 in itertools.product([-5,-2.5,0,2.5,5],repeat=2):
    x=np.zeros(14);x[8:10]=np.radians([h2,h3]);vals=[]
    for omit in [0,1]:
        vv=[]
        for front_hip,kd in [(0,0),(-15,48.2773304),(0,48.2773304),(15,48.2773304)]:
            z=x.copy();z[6+omit]=math.radians(front_hip);z[10+omit]=math.radians(kd*(1 if omit==0 else -1));vv.append(support_at(z,omit))
        vals.append({'front':omit,'nominal_margin_mm':min(v[0]for v in vv),'interval_margin_mm':min(v[1]for v in vv)})
    grid.append({'rear_hip_deg':[h2,h3],'front_wave_cases':vals,'minimum_nominal_margin_mm':min(v['nominal_margin_mm']for v in vals)})
grid.sort(key=lambda r:r['minimum_nominal_margin_mm'],reverse=True);best=grid[0];base=np.zeros(14);base[8:10]=np.radians(best['rear_hip_deg']);paths=[]
for stage,leg in [('spread_rear_2',2),('spread_rear_3',3),('restore_rear_3',3),('restore_rear_2',2)]:
    if stage=='spread_rear_2':start=np.zeros(14);end=base.copy();end[9]=0
    elif stage=='spread_rear_3':start=base.copy();start[9]=0;end=base.copy()
    elif stage=='restore_rear_3':start=base.copy();end=base.copy();end[9]=0
    else:start=base.copy();start[9]=0;end=np.zeros(14)
    rows_out=[]
    for phase in np.linspace(0,1,41):
        if phase<.3:
            u=phase/.3;x=start.copy();k=20*(10*u**3-15*u**4+6*u**5)
        elif phase<=.7:
            u=(phase-.3)/.4;x=start+(end-start)*(10*u**3-15*u**4+6*u**5);k=20
        else:
            u=(phase-.7)/.3;x=end.copy();k=20*(1-(10*u**3-15*u**4+6*u**5))
        x[10+leg]=math.radians(k*(-1 if leg==2 else 1));ms=mats(x);mn,wr=support_at(x,leg)
        rows_out.append({'phase':float(phase),'pose14_mm_radians':x.tolist(),'nominal_support_margin_mm':mn,'interval_support_margin_mm':wr,'whole_swing_lower_min_z_mm':float(fk(full[leg],leg,x,ms)[:,2].min())})
    paths.append({'stage':stage,'leg':leg,'minimum_nominal_margin_mm':min(r['nominal_support_margin_mm']for r in rows_out),'minimum_interval_margin_mm':min(r['interval_support_margin_mm']for r in rows_out),'rows':rows_out})
result={'scope':'Actual rear hip yaw changes landing points while body stays fixed, no fictitious body translation. Grounded three feet remain at unchanged coordinates in each swing stage. Pre-spread2then3, wave, restore3then2 candidate; no collision/harness or strength pass. All interval CG checks retained. Full walking/net body displacement not solved.', 'grid':grid,'chosen':best,'rear_reposition_paths':paths}
(folder/'P320_后足换落点与挥钳组合结果.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'chosen':best,'path_summaries':[{k:v for k,v in p.items() if k!='rows'}for p in paths]}),flush=True)
