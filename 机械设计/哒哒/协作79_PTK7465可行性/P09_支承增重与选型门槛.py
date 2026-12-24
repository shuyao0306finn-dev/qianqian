"""Sensitivity, not an achieved bearing assembly or continuous motor rating."""
from pathlib import Path
import json,copy,hashlib,math
import numpy as np
folder=Path(__file__).resolve().parent
helper=(folder/'计算79数量与必要工作点.py').read_text(encoding='utf8').split('\nresults=[]')[0]
exec(compile(helper,'own79_static_helpers','exec'))
folder=Path(__file__).resolve().parent
geometry=json.loads((folder/'P06_支承候选几何.json').read_text(encoding='utf8'))
printed_volume=sum(p['volume_mm3']for p in geometry['parts']if not p['name'].startswith('P06_Bearing'))
printed_mass=printed_volume*.00124
per_hip_catalog_plus_print=2*4.02+printed_mass
results=[]
for count in [4,8]:
 data=copy.deepcopy(original)
 for c in data['cases']:
  changed=[j['distal_group'][1]for j in c['joints'].values()]+(hipnames if count==8 else [])
  for r in c['mass_sources']:
   if r['name']in changed:r['mass_range_g']=[13,13]
  for n in changed:
   r=next(r for r in c['mass_sources']if r['name']==n)
   c['mass_sources'].append({'name':'axis_interface_budget_'+n,'mass_range_g':[2,5],'nominal_center':r['nominal_center'],'corners':r['corners']})
  for i,h in enumerate(hiprefs):
   point=[h[0],h[1],h[2]+8]
   c['mass_sources'].append({'name':f'UNFITTED_support_and_fastening_budget_{i}','mass_range_g':[per_hip_catalog_plus_print+1,per_hip_catalog_plus_print+3],'nominal_center':point,'corners':[point]})
  update_cg(c)
 rows=data['cases'][0]['mass_sources'];low=sum(r['mass_range_g'][0]for r in rows);high=sum(r['mass_range_g'][1]for r in rows)
 item={'PTK_count':count,'mass_range_g':[low,high],'nominal_g':(low+high)/2,'motor_price_only_RMB':59.85*count,'fixed_body_cases':[]}
 for c in [data['cases'][0],data['cases'][1],data['cases'][-2],data['cases'][-1]]:
  item['fixed_body_cases'].append({'id':c['id'],**ranges(c)})
 if count==4:item['conditional_hip_side_moments']=hip_static_components(data['cases'][1])
 # Full requested 20mm-contact lift static endpoints, no inertial or heat claim.
 q=np.array(original['cases'][0]['joints'][feet[0]]['origin']);w=np.array(original['cases'][0]['joints'][feet[0]]['axis']);h=np.array(hiprefs[0]);item['requested_wave_static_samples']=[]
 for ang,yaw in [(24.1386652,0),(48.2773304,0),(48.2773304,-15),(48.2773304,15)]:
  c=copy.deepcopy(data['cases'][0]);R=rotation(w,math.radians(ang));H=rotation([0,0,1],math.radians(yaw));moving=c['joints'][feet[0]]['distal_group']
  for r in c['mass_sources']:
   if r['name']in moving:
    r['nominal_center']=(h+H@(q+R@(np.array(r['nominal_center'])-q)-h)).tolist()
    r['corners']=[(h+H@(q+R@(np.array(p)-q)-h)).tolist()for p in r['corners']]
  c['joints'][feet[0]]['origin']=(h+H@(q-h)).tolist();c['joints'][feet[0]]['axis']=(H@w).tolist();c['support']=feet[1:];update_cg(c)
  item['requested_wave_static_samples'].append({'knee_design_deg':ang,'hip_design_yaw_deg':yaw,**ranges(c)})
 results.append(item)
 print('COUNT',count,'MASS',low,high,'10deg_upper',max(v['max_abs']for v in item['fixed_body_cases'][1]['interval']['knee_torque_Nm'].values()),flush=True)
out={'scope':'Old mass/conditional-axis ledger plus UNFITTED bearing-module mass sensitivity. No completed lighter claw credited. Not full final assembly mass or evidence of motor continuous capability. Bounds on equilibrium torque are not simultaneous realized peaks.','source_ledger_sha256':hashlib.sha256((folder/'可行性裁决_模型输入.json').read_bytes()).hexdigest(),'P06_geometry_sha256':geometry['model_sha256'],'bearing_reference':{'model':'NSK688AZZ1','dimensions_mm':[8,16,5],'mass_each_g':4.02,'catalog_Cr_N':1770,'catalog_C0r_N':710,'catalog_url':geometry['bearing_source'],'note':'Reference exact NSK part only, not any generic688ZZ; no purchase or fit approval.'},'printed_volume_per_hip_mm3':printed_volume,'printed_PLA_density_assumption_g_mm3':.00124,'printed_mass_per_hip_g':printed_mass,'bearing_and_printed_mass_four_hips_g':4*per_hip_catalog_plus_print,'additional_unmodeled_chassis_fastening_mass_four_hips_g':[4,12],'bearing_center_spacing_mm':5,'results':results,'purchased_quantity_approved':None,'four_sufficient_verified':False,'eight_required_proven':False,'continuous_torque_rating_5V_Nm':None}
(folder/'P09_支承增重与工作点.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
