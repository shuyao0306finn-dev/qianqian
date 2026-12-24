from pathlib import Path
import json,math,itertools
import numpy as np
from scipy.spatial import ConvexHull
from scipy.optimize import least_squares
folder=Path(__file__).resolve().parent
exec(compile((folder/'P242_真实轴四足闭链预移重核对.py').read_text(encoding='utf8').split('result=')[0],'own_FK','exec'))
base=np.zeros(14);base[8:10]=np.radians([2.5,-2.5]);base_ms=mats(base);directions=[np.array(v)for v in [(1,1),(1,-1),(-1,1),(-1,-1)]]
choices=[[p[np.argmax(p[:,:2]@d)] for d in directions]for p in soles];attempts=[];best=None
for omit,delta in itertools.product([2,3,0,1],[(1,0),(-1,0),(0,-1),(0,1)]):
    stance=[i for i in range(4) if i!=omit]
    for indexes in itertools.product(range(4),repeat=3):
        local={i:choices[i][j]for i,j in zip(stance,indexes)};targets={i:fk(local[i][None,:],i,base,base_ms)[0]for i in stance};eq=ConvexHull(np.array([targets[i][:2]for i in stance])).equations
        swing_angle=math.radians((48.2773304 if omit<2 else 20)*(1 if omit in [0,3]else -1))
        def residual(x,fraction=1):
            ms=mats(x);closure=np.concatenate([fk(local[i][None,:],i,x,ms)[0]-targets[i]for i in stance])
            return np.r_[closure,x[0]-delta[0]*fraction,x[1]-delta[1]*fraction,x[5]*50,(x[6+omit]-base[6+omit])*50,(x[10+omit]-swing_angle)*50]
        initial=base.copy();initial[:2]=delta;initial[10+omit]=swing_angle
        fit=least_squares(residual,initial,bounds=np.array(bounds).T,ftol=1e-10,xtol=1e-10,gtol=1e-10,max_nfev=100);x=fit.x;ms=mats(x);floor=[float(fk(full[i],i,x,ms)[:,2].min())for i in range(4)];err=float(abs(residual(x)).max());margin=float(margins(x,eq,False).min());wr=float(margins(x,eq,True).min())
        row={'omit':omit,'delta_xy_mm':delta,'pivot_choices':indexes,'residual_scaled_mm':err,'whole_foot_min_z_mm':floor,'nominal_margin_mm':margin,'interval_margin_mm':wr,'pose14_mm_radians':x.tolist(),'fixed_local_contact_points_mm':{str(i):p.tolist()for i,p in local.items()},'fixed_world_contact_points_mm':{str(i):p.tolist()for i,p in targets.items()},'necessary_endpoint_pass':bool(err<.005 and min(floor)>=-.0021 and floor[omit]>5 and margin>=3)};attempts.append(row)
        if row['necessary_endpoint_pass']:best=row;break
    print(json.dumps({'omit':omit,'delta_xy_mm':delta,'attempts':len(attempts),'found':best is not None}),flush=True)
    if best is not None:break
result={'scope':'Finite local one-millimeter body endpoint screen in four directions with64corner families maximum per omitted foot. Not a closed gait or no-slip continuous path, load, collision, wires or actual test. Full CG uncertainty still separate and may fail. No mesh modification or arbitrary ground tolerance relaxation.', 'best':best,'attempts':attempts}
(folder/'P249_三足多方向位移结果.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps({'best':best,'attempted':len(attempts)}),flush=True)
