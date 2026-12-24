"""A bounded numerical motion candidate; no PWM angles or hardware release."""
from pathlib import Path
import json, math
import numpy as np
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation
folder=Path(__file__).resolve().parent
# Reuse only definitions/data, not the endpoint-search execution.
code=(folder/'P242_真实轴四足闭链预移重核对.py').read_text(encoding='utf8').split('result=')[0]
exec(compile(code,'own_P242_FK_definitions','exec'))

def target_pose(t,i):
    phase=t%3
    if abs(phase)<1e-8 and t>0:phase=3
    kd=48.2773304
    if phase<.6:
        u=phase/.6;k=kd*(10*u**3-15*u**4+6*u**5);h=0
    elif phase<=2.4:
        u=(phase-.6)/1.8;k=kd;h=15*math.sin(2*math.pi*u)**3
    else:
        u=(phase-2.4)/.6;k=kd*(1-(10*u**3-15*u**4+6*u**5));h=0
    return h,k

result={'scope':'Current P238 geometry, body held in rest pose, opposite three feet unchanged. Each3s raise-swing-return,3repeats=9s. Full material contact hull for supporting feet, full mass/CG interval retained. This is a conditional kinematic/static calculation, not a balanced walking controller or physical wave pass. Original-contact lift20mm is chosen as visible wave target with whole moving lower-part floor clearance>=5mm; this is explicitly NOT whole claw20mm. OEM horn/screw fit remains assumed.', 'motions':[]}
for i in [0,1]:
    eq=ConvexHull(np.vstack([p for j,p in enumerate(soles) if i!=j])[:,:2]).equations
    records=[]
    for t in np.linspace(0,9,301):
        hd,kd=target_pose(float(t),i);x=np.zeros(14);x[6+i]=math.radians(hd);x[10+i]=math.radians(kd*(1 if i==0 else -1));ms=mats(x)
        cc,cs=mass_centers(x,ms);foot=fk(full[i],i,x,ms);oldsole=fk(soles[i],i,x,ms)
        records.append({'t_s':float(t),'hip_deg':hd,'knee_lift_deg':kd,'whole_lower_min_z_mm':float(foot[:,2].min()),'original_contact_min_z_mm':float(oldsole[:,2].min()),'nominal_support_margin_mm':float(margins(x,eq,False).min()),'interval_support_margin_mm':float(margins(x,eq,True).min()),'nominal_cg_mm':(nom@cc/nom.sum()).tolist()})
    peak=[r for r in records if r['knee_lift_deg']>48.27]
    motion={'leg':i,'cycle_seconds':3,'cycles':3,'rows':records,'sample_count':len(records),
        'peak_original_contact_min_z_mm':min(r['original_contact_min_z_mm'] for r in peak),
        'peak_whole_lower_min_z_mm':min(r['whole_lower_min_z_mm'] for r in peak),
        'nominal_min_support_margin_mm':min(r['nominal_support_margin_mm'] for r in records),
        'interval_min_support_margin_mm':min(r['interval_support_margin_mm'] for r in records),
        'nominal_3mm_support_pass':min(r['nominal_support_margin_mm'] for r in records)>=3,
        'full_interval_3mm_support_pass':min(r['interval_support_margin_mm'] for r in records)>=3,
        'planned_knee_peak_speed_deg_s':48.2773304*1.875/.6,
        'planned_knee_peak_acceleration_rad_s2':math.radians(48.2773304)*5.773502692/.6**2,
        'planned_hip_peak_speed_deg_s':15*(2/math.sqrt(3))*2*math.pi/1.8,
        'planned_hip_peak_acceleration_rad_s2':math.radians(15)*3*(2*math.pi/1.8)**2}
    result['motions'].append(motion)
    print(json.dumps({k:v for k,v in motion.items() if k!='rows'}),flush=True)
(folder/'P243_三秒三次挥钳条件结果.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
