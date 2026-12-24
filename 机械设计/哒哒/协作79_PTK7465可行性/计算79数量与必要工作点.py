from pathlib import Path
import json,copy,hashlib,math
import numpy as np
folder=Path(__file__).resolve().parent
baseline=folder.parent/'协作74_两路线承载比较/可行性裁决_模型输入.json'
(folder/'可行性裁决_模型输入.json').write_bytes(baseline.read_bytes())
helpers=(folder.parent/'协作72_真实线束与后腿/求解可行性裁决.py').read_text(encoding='utf8').split('results=[]')[0]
exec(compile(helpers,'own72_static_functions','exec'))
original=copy.deepcopy(data);feet=list(data['patches'])
hiprefs=[(58.4,-24.45,67.25),(-57.4,-19.35,67.25),(-57.4,18.75,67.25),(57.4,18.75,67.25)]
hipnames=['HW_11_MG90S_Hip_FL_PosX','HW_11_MG90S_Hip_FR_NegX','HW_11_MG90S_Hip_RR_NegX','HW_11_MG90S_Hip_RL_PosX']
uppernames=['A67_P_UpperLink','04f_Femur_Revised_MinusX','04c_Femur_RearRight_Black','04d_Femur_RearLeft_Black']
def rotation(axis,angle):
 w=np.array(axis);w=w/np.linalg.norm(w);x,y,z=w;K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]]);return np.eye(3)+math.sin(angle)*K+(1-math.cos(angle))*(K@K)
def update_cg(c):
 total=sum(sum(r['mass_range_g'])/2 for r in c['mass_sources']);c['cg_nominal_mm']=list(sum((np.array(r['nominal_center'])*sum(r['mass_range_g'])/2 for r in c['mass_sources']),np.zeros(3))/total)
def ranges(c):
 nom=solve(c);inter=solve(c,True)
 return {'nominal':nom,'interval':inter,'support_margin':support_margin(c)}
def hip_static_components(c):
 out=[]
 # These are PROXY locations / assumed vertical yaw axes, NOT real8axis calibration.
 for f,q,upper in zip(feet,hiprefs,uppernames):
  groups=c['joints'][f]['distal_group']+[upper];signed={}
  for label,axis in [('Mx',[1,0,0]),('My',[0,1,0]),('yaw_tau_Z',[0,0,1])]:
   probe=copy.deepcopy(c);probe['joints']={f:{'origin':q,'axis':axis,'distal_group':groups}}
   contacts,masses,bounds,eq,ub,rhs,coeff=make_problem(probe,True)
   lo=linprog(coeff[f],A_ub=ub,b_ub=rhs,A_eq=eq,b_eq=np.zeros(3),bounds=bounds,method='highs')
   hi=linprog(-coeff[f],A_ub=ub,b_ub=rhs,A_eq=eq,b_eq=np.zeros(3),bounds=bounds,method='highs')
   signed[label]=[float(coeff[f]@lo.x),float(coeff[f]@hi.x)] if lo.success and hi.success else None
  bend=None
  if signed['Mx'] is not None:bend=math.hypot(max(abs(v)for v in signed['Mx']),max(abs(v)for v in signed['My']))
  out.append({'foot_group':f,'hip_proxy_mm':q,'signed_components_Nm':signed,'transverse_rectangular_upper_bound_Nm':bend,'scope':'Vertical reactions/gravity only; yaw0 under assumed Z axis DOES NOT establish MG90S hip sufficient. Horizontal friction/inertia/side rating missing.'})
 return out
results=[]
for count,extra in [(4,False),(8,False),(4,True),(8,True)]:
 data=copy.deepcopy(original)
 for c in data['cases']:
  names=[j['distal_group'][1] for j in c['joints'].values()]+(hipnames if count==8 else [])
  for r in c['mass_sources']:
   if r['name'] in names:r['mass_range_g']=[13,13]
  if extra:
   for n in names:
    r=next(r for r in c['mass_sources']if r['name']==n)
    c['mass_sources'].append({'name':'planned_extra_interface_'+n,'mass_range_g':[2,5],'nominal_center':r['nominal_center'],'corners':r['corners']})
  update_cg(c)
 rows=data['cases'][0]['mass_sources'];lo=sum(r['mass_range_g'][0]for r in rows);hi=sum(r['mass_range_g'][1]for r in rows)
 item={'count':count,'extra2_to5g_per_changed_axis_budget':extra,'mass_range_g':[lo,hi],'nominal_g':(lo+hi)/2,'servo_price_RMB':count*59.85,'cases':[]}
 for c in [data['cases'][0],data['cases'][1],data['cases'][-2],data['cases'][-1]]:
  item['cases'].append({'id':c['id'],**ranges(c)})
 if extra and count==4:
  item['hip_static_scope']=hip_static_components(data['cases'][1])
 results.append(item)
 print(count,extra,[lo,hi],(lo+hi)/2,'wave10_upper',max(v['max_abs']for v in item['cases'][1]['interval']['knee_torque_Nm'].values()),flush=True)

# Frozen-axes original-contact-patch20mm target, not full-robot FK.
study=json.loads((folder/'P02_图纸与条件挥钳筛查.json').read_text(encoding='utf8'))
data=copy.deepcopy(original)
for c in data['cases']:
 for r in c['mass_sources']:
  if r['name'] in [j['distal_group'][1]for j in c['joints'].values()]:r['mass_range_g']=[13,13]
wave=[]
for legindex,leg in enumerate(study['legs']):
 q=np.array(leg['conditional_knee_mm']);w=np.array(leg['conditional_axis']);hip=np.array(leg['conditional_hip_mm']);a=leg['required_knee_design_deg'];foot=feet[legindex]
 for angle,yaw in [(0,0),(a/2,0),(a,0),(a,-15),(a,15)]:
  c=copy.deepcopy(data['cases'][0]);R=rotation(w,math.radians(angle));H=rotation([0,0,1],math.radians(yaw));moving=c['joints'][foot]['distal_group']
  for r in c['mass_sources']:
   if r['name'] in moving:
    r['nominal_center']=(hip+H@(q+R@(np.array(r['nominal_center'])-q)-hip)).tolist()
    r['corners']=[(hip+H@(q+R@(np.array(p)-q)-hip)).tolist()for p in r['corners']]
  # Axis moves with hip yaw; lifting only the foot/claw-group about its knee axis.
  c['joints'][foot]['origin']=(hip+H@(q-hip)).tolist();c['joints'][foot]['axis']=(H@w).tolist()
  c['support']=[f for f in feet if f!=foot]if angle else feet;update_cg(c)
  wave.append({'foot':foot,'knee_design_deg':angle,'hip_design_yaw_deg':yaw,**ranges(c)})
out={'baseline_input_sha256':hashlib.sha256(baseline.read_bytes()).hexdigest(),'baseline_model_sha256':original['model_sha256'],'drawing_model_sha256':study['model_sha256'],'scope':'Legacy56-mass ledger, old foot contacts and CONDITIONAL axes;13g replacements and optional interface budget. Not final PTK whole-assembly mass/real8axis/load/heat acceptance. Partial new skin/core is NOT credited as completed lightweight structure.','quantity_scenarios':results,'conditional20mm_wave':wave,'power_screen':{'manufacturer_min_V':5.0,'seller_min_V':4.8,'example_module_low_V':4.95,'remaining_before_wire_drop_if_min5p0_V':-.05,'remaining_if_min4p8_V':.15,'note':'Example prior module tolerance low edge, no measured loaded output. Precise unit/version and transient minimum must be checked.'},'inertia_friction_note':'No trajectory inertial/Coriolis/friction demand or dwell/thermal rating established; not using arbitrary50%stall as continuous rating.','user_target':study['user_wave_target']}
(folder/'数量与条件静载结果.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
