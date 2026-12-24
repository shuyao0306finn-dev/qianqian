"""Four-PTK design study, retaining front axes and horizontal rear knees.
Actual outer foot vertices, fixed chosen material contacts; no physical calibration.
"""
from pathlib import Path
import json,numpy as np
from scipy.optimize import minimize
folder=Path(__file__).resolve().parent
code=(folder/'P15_仅后膝改轴移重.py').read_text(encoding='utf8').split('\n for omit in [2,3]:')[0]
code=code.replace("[(45,'rear_horizontal'),(50,'rear_horizontal'),(55,'rear_horizontal')]","[(50,'rear_horizontal')]")
code=code.replace('if n==uppers[i]:','if n in uppergroups[i]:')
exec(compile(code,'ownP15_functions','exec'))
folder=Path(__file__).resolve().parent
previous=json.loads((folder/'P15_仅后膝改轴移重结果.json').read_text(encoding='utf8'))
paths=[]
def all_support_margin(x,contacts):
 centers=pose_data(x,contacts)[2];eq=ConvexHull(contacts[:,:2]).equations;values=[]
 for e in eq:
  coeff=np.array([max(p[:,:2]@e[:2])for p in centers]);ratio=float(coeff@nom/sum(nom))
  for unused in range(30):
   weights=np.where(coeff>ratio,hi,lo);new=float(coeff@weights/sum(weights))
   if abs(new-ratio)<1e-11:break
   ratio=new
  values.append(-(new+e[2]))
 return float(min(values))

frozen=json.loads((folder/'P34_同版移重质量输入.json').read_text(encoding='utf8'))
rows=[{'name':r['name'],'mass_range_g':r['mass'],'nominal_center':r['center'],'corners':r['corners'],'motion_group':r['motion_group']}for r in frozen['mass_records']]
names=[r['name']for r in rows];lo=np.array([r['mass_range_g'][0]for r in rows]);hi=np.array([r['mass_range_g'][1]for r in rows]);nom=(lo+hi)/2;cc=[np.array(r['corners'])for r in rows];nc=np.array([r['nominal_center']for r in rows])
groups=[set(r['name']for r in rows if r['motion_group']==f'knee_{i}')for i in range(4)];uppergroups=[set(r['name']for r in rows if r['motion_group']==f'hip_{i}')for i in range(4)]
raw=np.load(folder/'P34_同版足网格.npz');full_zero=[raw[f'foot{i}'][ConvexHull(raw[f'foot{i}']).vertices]for i in range(4)]
oldpaths=json.loads((folder/'P17_预移重与抬后足路径.json').read_text(encoding='utf8'))['paths']

for omit in [2,3]:
 endpoint=next(r for r in previous['attempts']if r['layout_rear_offset_deg']==50 and r['released_foot']==feet[omit] and r['passed_endpoint_necessary_checks'])
 contacts=np.array(oldpaths[omit-2]['fixed_material_contact_points_mm']);seed=np.array(oldpaths[omit-2]['pre_shift'][-1]['pose14'])
 endsolve=minimize(lambda v:np.sum(((v[:3]-seed[:3])/10)**2)+np.sum(((v[3:]-seed[3:])/.3)**2),seed,method='SLSQP',bounds=bounds,constraints=[{'type':'eq','fun':lambda v:(pose_data(v,contacts)[0]-contacts).ravel()/50},{'type':'ineq','fun':lambda v:whole_ground(v)+.00005},{'type':'ineq','fun':lambda v:margin_at(v,contacts,omit)-3.1}],options={'maxiter':500,'ftol':1e-10})
 end=endsolve.x;print('NEW_END',omit,'closure',abs(pose_data(end,contacts)[0]-contacts).max(),'ground',whole_ground(end).min(),'margin',margin_at(end,contacts,omit).min(),flush=True)
 startmargin=float(margin_at(np.zeros(14),contacts,omit).min());poses=[];x=np.zeros(14)
 for step in range(41):
  u=step/40;required=startmargin+(3.1-startmargin)*u;target=u*end
  def objective(v):return float(np.sum(((v[:3]-target[:3])/5)**2)+np.sum(((v[3:]-target[3:])/.15)**2))
  cons=[{'type':'eq','fun':lambda v:(pose_data(v,contacts)[0]-contacts).ravel()/50},{'type':'ineq','fun':lambda v:whole_ground(v)+.00005},{'type':'ineq','fun':lambda v:margin_at(v,contacts,omit)-required}]
  res=minimize(objective,x+end/40 if step else x,method='SLSQP',bounds=bounds,constraints=cons,options={'maxiter':220,'ftol':1e-10})
  x=res.x.copy();closure=float(abs(pose_data(x,contacts)[0]-contacts).max());ground=float(whole_ground(x).min());margin=float(margin_at(x,contacts,omit).min());four=all_support_margin(x,contacts)
  ok=closure<.001 and ground>=-.001 and four>=3 and margin>=required-.001
  poses.append({'phase':'pre_shift','u':u,'pose14':x.tolist(),'closure_mm':closure,'whole_foot_minimum_z_mm':ground,'four_point_robust_margin_mm':four,'prospective_tripod_robust_margin_mm':margin,'required_tripod_margin_mm':required,'necessary_checks_pass':ok})
  print('PATH',omit,step,'CLOSURE',closure,'GROUND',ground,'MARGINS',four,margin,'OK',ok,flush=True)
  if not ok:break
 successful=len(poses)==41 and all(p['necessary_checks_pass']for p in poses)
 lifting=[]
 if successful:
  held=x.copy();angle=None
  # Lift the released rear foot until the complete mesh clears10mm.
  for sign in [-1,1]:
   for degrees in np.linspace(0,40,161):
    test=held.copy();test[10+omit]+=math.radians(sign*degrees);z=whole_ground(test)[omit]
    if z>=10:angle=math.radians(sign*degrees);break
   if angle is not None:break
  if angle is not None:
   for step in range(21):
    u=step/20;test=held.copy();test[10+omit]+=angle*(3*u*u-2*u*u*u)
    z=whole_ground(test);pos=pose_data(test,contacts)[0];closed=float(abs(pos[np.arange(4)!=omit]-contacts[np.arange(4)!=omit]).max());m=float(margin_at(test,contacts,omit).min())
    ok=closed<.001 and min(z)>=-.001 and m>=3
    lifting.append({'u':u,'phase':'rear_lift','pose14':test.tolist(),'whole_foot_z_each_mm':z.tolist(),'three_contact_closure_mm':closed,'robust_tripod_margin_mm':m,'necessary_checks_pass':ok})
   successful=successful and all(p['necessary_checks_pass']for p in lifting)
  else:successful=False
 paths.append({'released_foot':feet[omit],'fixed_material_contact_points_mm':contacts.tolist(),'pre_shift':poses,'lift':lifting,'pre_shift_and_10mm_lift_samples_pass':successful,'rear_zero_deg':50,'hip_mm':hip.tolist(),'knee_mm':kp.tolist(),'knee_axes':ap.tolist(),'mass_rows':rows,'return_note':'Reverse these same sampled rigid poses for landing and return; no STOP/physical deceleration/continuous interpolation certification.'})
 (folder/'P35_同版移重续算结果.json').write_text(json.dumps({'scope':'Retained front design axes; new horizontal rear axes; P34 same-model mass envelopes and actual foot meshes;1micron ground acceptance tolerance, no physical approval. Entire foot convex hull checked. Not calibrated/loaded/wiring/continuous or current CAD collision acceptance.','paths':paths},ensure_ascii=False,indent=2),encoding='utf8')
