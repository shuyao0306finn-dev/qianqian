"""One support-phase feasibility screen. Does NOT represent a closed walking cycle."""
from pathlib import Path
import json,math,itertools
import numpy as np
from scipy.spatial import ConvexHull
from scipy.optimize import least_squares
folder=Path(__file__).resolve().parent
exec(compile((folder/'P242_真实轴四足闭链预移重核对.py').read_text(encoding='utf8').split('result=')[0],'own_FK','exec'))
base=np.zeros(14);base[8:10]=np.radians([2.5,-2.5]);omit=2;stance=[0,1,3];base_ms=mats(base)
directions=[np.array(v)for v in [(1,1),(1,-1),(-1,1),(-1,-1)]]
choices=[[p[np.argmax(p[:,:2]@d)] for d in directions]for p in soles]
attempts=[];best=None
for indexes in itertools.product(range(4),repeat=3):
    local={i:choices[i][j] for i,j in zip(stance,indexes)}
    targets={i:fk(local[i][None,:],i,base,base_ms)[0]for i in stance}
    eq=ConvexHull(np.array([targets[i][:2]for i in stance])).equations
    def residual(x,fraction=1):
        ms=mats(x)
        closure=np.concatenate([fk(local[i][None,:],i,x,ms)[0]-targets[i] for i in stance])
        return np.r_[closure,x[0],x[1]+fraction,x[5]*50,(x[8]-base[8])*50,(x[12]+math.radians(20))*50]
    initial=base.copy();initial[1]=-1;initial[12]=-math.radians(20)
    fit=least_squares(residual,initial,bounds=np.array(bounds).T,ftol=1e-10,xtol=1e-10,gtol=1e-10,max_nfev=100)
    x=fit.x;ms=mats(x);floor=[float(fk(full[i],i,x,ms)[:,2].min())for i in range(4)]
    residual_mm=float(abs(residual(x)).max());margin=float(margins(x,eq,False).min());wr=float(margins(x,eq,True).min())
    row={'pivot_choices':indexes,'residual_scaled_mm':residual_mm,'whole_foot_min_z_mm':floor,'nominal_margin_mm':margin,'interval_margin_mm':wr,'pose14_mm_radians':x.tolist(),'necessary_endpoint_pass':bool(residual_mm<.005 and min(floor)>=-.0021 and floor[omit]>5 and margin>=3)}
    attempts.append(row)
    if row['necessary_endpoint_pass']:
        best=row;break
result={'scope':'Only one1mm forward body translation with actual3fixed material contact points and existing joint ranges, rear hips initially+2.5/-2.5. Enumerated64sole-corner choices maximum. Passing endpoint is NOT a walking cycle, support transfer, no-slip continuous path, collision, wiring or strength validation. Failing this finite local search is NOT proof of global impossibility.', 'attempted':len(attempts),'best':best,'attempts':attempts}
(folder/'P247_三足闭链一毫米前移结果.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'attempted':len(attempts),'best':best,'smallest_ik_residual_scaled_mm':min(a['residual_scaled_mm']for a in attempts),'max_floor_among_closed':max((min(a['whole_foot_min_z_mm'])for a in attempts if a['residual_scaled_mm']<.005),default=None)}),flush=True)
