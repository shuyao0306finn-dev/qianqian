from pathlib import Path
import json,math
import numpy as np
from scipy.spatial import ConvexHull
from scipy.optimize import least_squares
folder=Path(__file__).resolve().parent
exec(compile((folder/'P242_真实轴四足闭链预移重核对.py').read_text(encoding='utf8').split('result=')[0],'own_FK','exec'))
candidate=json.loads((folder/'P249_三足多方向位移结果.json').read_text(encoding='utf8'))['best']
if candidate is None:raise RuntimeError('No endpoint to continue')
omit=candidate['omit'];local={int(i):np.array(p)for i,p in candidate['fixed_local_contact_points_mm'].items()};targets={int(i):np.array(p)for i,p in candidate['fixed_world_contact_points_mm'].items()};eq=ConvexHull(np.array([p[:2]for p in targets.values()])).equations
base=np.zeros(14);base[8:10]=np.radians([2.5,-2.5]);x=base.copy();x[12]=-math.radians(20);delta=np.array(candidate['delta_xy_mm']);out=[]
for fraction in np.linspace(0,1,21):
    def residual(v):
        ms=mats(v);closure=np.concatenate([fk(local[i][None,:],i,v,ms)[0]-targets[i]for i in local])
        return np.r_[closure,v[0]-delta[0]*fraction,v[1]-delta[1]*fraction,v[5]*50,(v[8]-base[8])*50,(v[12]+math.radians(20))*50]
    fit=least_squares(residual,x,bounds=np.array(bounds).T,ftol=1e-11,xtol=1e-11,gtol=1e-11,max_nfev=100);x=fit.x;ms=mats(x);floor=[float(fk(full[i],i,x,ms)[:,2].min())for i in range(4)];err=float(abs(residual(x)).max());margin=float(margins(x,eq,False).min());wr=float(margins(x,eq,True).min());out.append({'fraction':float(fraction),'pose14_mm_radians':x.tolist(),'fixed_contact_residual_scaled_mm':err,'whole_foot_min_z_mm':floor,'nominal_support_margin_mm':margin,'interval_support_margin_mm':wr,'necessary_conditions_pass':bool(err<.005 and min(floor)>=-.0021 and floor[omit]>5 and margin>=3)})
result={'scope':'Continuation of actual P249 three-foot fixed-point closure in21poses, rear2 lifted20deg and bodyX0..1mm. Numerical ground tolerance0.0021mm retained. NOT a complete step/landing/repeated net gait, no collision/harness/strength or physical validation. Full uncertainty not passed.', 'all_sampled_necessary_pass':all(r['necessary_conditions_pass']for r in out),'rows':out}
(folder/'P250_横移连续续解结果.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps({'all_sampled_necessary_pass':result['all_sampled_necessary_pass'],'closure_max_mm':max(r['fixed_contact_residual_scaled_mm']for r in out),'min_ground_mm':min(min(r['whole_foot_min_z_mm'])for r in out),'min_nominal_margin_mm':min(r['nominal_support_margin_mm']for r in out),'min_interval_margin_mm':min(r['interval_support_margin_mm']for r in out)}),flush=True)
