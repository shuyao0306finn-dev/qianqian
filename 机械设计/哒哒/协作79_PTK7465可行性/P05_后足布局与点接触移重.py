"""Design exploration only. Legacy conditional joints; NOT a true calibrated8axis gait.
Point-contact IK MUST be rejected if actual original sole vertices penetrate ground.
"""
from pathlib import Path
import json,copy,math,hashlib
import numpy as np
from scipy.spatial import ConvexHull
from scipy.optimize import minimize
from scipy.spatial.transform import Rotation
folder=Path(__file__).resolve().parent
src=folder.parent/'协作74_两路线承载比较/可行性裁决_模型输入.json'
d=json.loads(src.read_text(encoding='utf8'));case=d['cases'][0];feet=list(d['patches'])
hip=np.array([[58.4,-24.45,67.25],[-57.4,-19.35,67.25],[-57.4,18.75,67.25],[57.4,18.75,67.25]])
knees=np.array([case['joints'][f]['origin']for f in feet]);axes=np.array([case['joints'][f]['axis']for f in feet]);patches=[np.array(d['patches'][f])for f in feet]
old=json.loads((folder.parent/'协作72_真实线束与后腿/舵机承载先决核算.json').read_text(encoding='utf8'))
footcenters=np.array([old['foot_centroids_mm'][f]for f in feet])
uppers=['A67_P_UpperLink','04f_Femur_Revised_MinusX','04c_Femur_RearRight_Black','04d_Femur_RearLeft_Black']
mass=copy.deepcopy(case['mass_sources'])
for r in mass:
 if r['name']in [j['distal_group'][1]for j in case['joints'].values()]:r['mass_range_g']=[13,13]
def R(w,a):return Rotation.from_rotvec(np.array(w)*a).as_matrix()
def signed_margin(cg,polys):
 eq=ConvexHull(np.vstack(polys)[:,:2]).equations
 return float(np.min(-eq[:,:2]@cg[:2]-eq[:,2]))
def cg_nom(rows):
 weights=np.array([sum(r['mass_range_g'])/2 for r in rows]);c=np.array([r['nominal_center']for r in rows]);return weights@c/weights.sum()
def worst_margin(rows,polys):
 eq=ConvexHull(np.vstack(polys)[:,:2]).equations;values=[]
 for e in eq:
  coeff=np.array([max(np.dot(e[:2],p[:2])for p in r['corners'])for r in rows]);lo=np.array([r['mass_range_g'][0]for r in rows]);hi=np.array([r['mass_range_g'][1]for r in rows]);ratio=float(coeff@((lo+hi)/2)/sum((lo+hi)/2))
  for unused in range(100):
   w=np.where(coeff>ratio,hi,lo);updated=float(coeff@w/sum(w))
   if abs(updated-ratio)<1e-12:break
   ratio=updated
  values.append(-(updated+e[2]))
 return float(min(values))
layouts=[];cached={}
for angle in [0,10,20,25,30,33,35,40]:
 kp=knees.copy();ap=axes.copy();fp=footcenters.copy();pp=copy.deepcopy(patches);rows=copy.deepcopy(mass)
 for i,sign in [(2,-1),(3,1)]:
  Z=R([0,0,1],math.radians(angle*sign));kp[i]=hip[i]+Z@(kp[i]-hip[i]);ap[i]=Z@ap[i];fp[i]=hip[i]+Z@(fp[i]-hip[i]);pp[i]=(Z@(pp[i]-hip[i]).T).T+hip[i]
  names=case['joints'][feet[i]]['distal_group']+[uppers[i]]
  for rec in rows:
   if rec['name']in names:
    rec['nominal_center']=(hip[i]+Z@(np.array(rec['nominal_center'])-hip[i])).tolist()
    rec['corners']=[(hip[i]+Z@(np.array(p)-hip[i])).tolist()for p in rec['corners']]
 cg=cg_nom(rows)
 result={'rear_hip_zero_offset_abs_deg':angle,'foot_centers_mm':fp.tolist(),'nominal_cg_mm':cg.tolist(),'nominal_release_margins_mm':{feet[i]:signed_margin(cg,[p for j,p in enumerate(pp)if j!=i])for i in range(4)}}
 result['interval_worst_release_margins_mm']={feet[i]:worst_margin(rows,[p for j,p in enumerate(pp)if j!=i])for i in range(4)}
 layouts.append(result);cached[angle]=(kp,ap,fp,pp,rows)

attempts=[]
for layout_angle in [0,30,33]:
 kp,ap,fp,pp,rows=cached[layout_angle];weight=np.array([sum(r['mass_range_g'])/2 for r in rows]);centers=np.array([r['nominal_center']for r in rows]);massnames=[r['name']for r in rows]
 groups=[set(case['joints'][f]['distal_group'])for f in feet]
 def transforms(x):
  B=Rotation.from_rotvec(x[3:6]).as_matrix();t=x[:3];H=[R([0,0,1],a)for a in x[6:10]];K=[R(a,q)for a,q in zip(ap,x[10:14])];return B,t,H,K
 def feet_world(x):
  B,t,H,K=transforms(x)
  return np.array([t+B@(hip[i]+H[i]@(kp[i]-hip[i]+K[i]@(fp[i]-kp[i])))for i in range(4)])
 def actual_cg(x):
  B,t,H,K=transforms(x);c=centers.copy()
  for n,name in enumerate(massnames):
   for i in range(4):
    if name in groups[i]:c[n]=hip[i]+H[i]@(kp[i]-hip[i]+K[i]@(c[n]-kp[i]));break
    if name==uppers[i]:c[n]=hip[i]+H[i]@(c[n]-hip[i]);break
  c=(B@c.T).T+t;return weight@c/weight.sum()
 def ground(x):
  B,t,H,K=transforms(x);mins=[]
  for i in range(4):
   pts=(K[i]@(pp[i]-kp[i]).T).T+kp[i]-hip[i];pts=(H[i]@pts.T).T+hip[i];pts=(B@pts.T).T+t;mins.append(float(pts[:,2].min()))
  return mins
 bounds=[(-30,30),(-30,30),(-15,15)]+[(-math.radians(10),math.radians(10))]*3+[(-math.radians(35),math.radians(35))]*4+[(-math.radians(45),math.radians(45))]*4
 for omit in [2,3]:
  robust_loss=signed_margin(cg_nom(rows),[p for i,p in enumerate(pp)if i!=omit])-worst_margin(rows,[p for i,p in enumerate(pp)if i!=omit])
  nominal_target=3+robust_loss
  hull=ConvexHull(np.vstack([p for i,p in enumerate(pp)if i!=omit])[:,:2]).equations
  def margin(x):return float(np.min(-hull[:,:2]@actual_cg(x)[:2]-hull[:,2]))
  def objective(x):return float(np.dot(x[:3]/15,x[:3]/15)+np.dot(x[3:]/.5,x[3:]/.5))
  constraints=[{'type':'eq','fun':lambda x:(feet_world(x)-fp).ravel()/50},{'type':'ineq','fun':lambda x:margin(x)-nominal_target}]
  best=None
  for guess_y in [0,5,-5]:
   x0=np.zeros(14);x0[1]=guess_y
   result=minimize(objective,x0,method='SLSQP',bounds=bounds,constraints=constraints,options={'ftol':1e-10,'maxiter':500})
   closure=float(np.max(np.abs(feet_world(result.x)-fp)));m=margin(result.x)
   rank=closure+max(0,nominal_target-m)*10
   if best is None or rank<best[0]:best=(rank,result,closure,m)
  _,res,closure,m=best;mins=ground(res.x)
  # Vertex-center distance and ground are independent of optimizer success flags.
  accepted_point=closure<.001 and m>=nominal_target-.001
  attempts.append({'layout_rear_offset_deg':layout_angle,'released_foot':feet[omit],'optimizer_success':bool(res.success),'message':str(res.message),'max_point_closure_error_mm':closure,'nominal_tripod_margin_mm':m,'nominal_margin_target_with_frozen_interval_loss_mm':nominal_target,'body_translation_mm':res.x[:3].tolist(),'body_rotvec_rad':res.x[3:6].tolist(),'hip_design_q_rad':res.x[6:10].tolist(),'knee_design_q_rad':res.x[10:14].tolist(),'original_sole_minimum_z_each_mm':mins,'point_contact_solution':accepted_point,'passes_necessary_original_sole_ground_check':accepted_point and min(mins)>=-.05,'scope':'Single end pose only. Frozen interval-loss margin is a conservative DESIGN TARGET, NOT exact uncertainty after changing pose. No path/collision/actual joint/print fit validation. If original sole penetrates, reject as physical pre-shift proof.'})
  print(layout_angle,omit,'closure',closure,'margin',m,'ground',mins,flush=True)
out={'source_input_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'source_model_sha256':d['model_sha256'],'scope':'Legacy conditional axes,13g knees, novel rear stance ZERO-offset exploration and NOMINAL point-contact IK. Not measured/calibrated8axis, no real actuator sufficiency or gait acceptance. Ground filter is necessary only; not whole-limb collision.','layouts':layouts,'pre_shift_endpoint_attempts':attempts,'full_cycle_proven':False}
(folder/'P05_后足布局与移重结果.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
