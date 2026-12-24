"""Conditional necessary-condition calculation, NOT a closed/realized robot test."""
from pathlib import Path
import json,math,itertools,hashlib
import numpy as np
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation
from scipy.optimize import minimize
folder=Path(__file__).resolve().parent
data=json.loads((folder/'P59_MCP同版几何与检查输入.json').read_text(encoding='utf8'))
geo={r['name']:r for r in data['meshes']}
rows=json.loads((folder/'P34_同版移重质量输入.json').read_text(encoding='utf8'))['mass_records']
hip=np.array([r['hip_mm']for r in data['axes']]);kp=np.array([r['knee_mm']for r in data['axes']]);ax=np.array([r['knee_axis']for r in data['axes']])
foot=[np.array(geo[f'P20_Foot_{i}']['vertices_mm'])for i in range(4)]
full=[p[ConvexHull(p).vertices]for p in foot]
def corners(box):return np.array(list(itertools.product(*box)),float)
for r in rows:
 n=r['name'];g=r['motion_group']
 if g.startswith('knee_')and r['mass']==[13,13]:
  i=int(g[-1]);o=geo[f'P20_PTK_{i}_BODY'];r.update(center=np.mean(o['bbox'],axis=1).tolist(),corners=corners(o['bbox']).tolist(),motion_group=f'hip_{i}')
 if n in ['01_LowerBelly_Black','03_Upper_Deck_Tray_Printable']:
  # Retain prior material/infill density assumptions; no claim of measured mass.
  oldvol=r['mass'][1]/.00124;ratio=geo[n]['volume_mm3']/oldvol;r['mass']=[v*ratio for v in r['mass']]
 if n in ['new_KneeUpper_2','new_KneeUpper_3']:
  i=int(n[-1]);sel=[o for o in data['meshes']if o['name'].startswith((f'P58_EarPad_{i}_',f'P58_EarLeg_{i}_',f'P58_HipUpper_{i}_',f'P56_HipUpper_{i}_'))or o['name']==f'P58_EarTie_{i}'];box=[[min(o['bbox'][j][0]for o in sel),max(o['bbox'][j][1]for o in sel)]for j in range(3)];r.update(mass=[0,sum(o['volume_mm3']for o in sel)*.00136],center=np.mean(box,axis=1).tolist(),corners=corners(box).tolist())
 if n in ['new_KneeLower_2','new_KneeLower_3']:
  # Explicitly UNREALIZED budget, retaining old mass cap only as a sensitivity assumption.
  i=int(n[-1]);p=np.vstack((full[i],kp[i]));box=np.array([p.min(0),p.max(0)]).T;r.update(center=p.mean(0).tolist(),corners=corners(box).tolist())
lo=np.array([r['mass'][0]for r in rows]);hi=np.array([r['mass'][1]for r in rows]);nom=(lo+hi)/2
cc=[np.array(r['corners'])for r in rows];nc=np.array([r['center']for r in rows]);groups=[r['motion_group']for r in rows]
def R(a,t):return Rotation.from_rotvec(a*t).as_matrix()
def transform(x,i,p):
 B=Rotation.from_rotvec(x[3:6]).as_matrix();H=R(np.array([0,0,1]),x[6+i]);K=R(ax[i],x[10+i]);return ((p-kp[i])@K.T+kp[i]-hip[i])@H.T@B.T+hip[i]@B.T+x[:3]
def centers(x,box=False):
 B=Rotation.from_rotvec(x[3:6]).as_matrix();out=[]
 for j,g in enumerate(groups):
  p=cc[j]if box else nc[j][None,:]
  if g.startswith('knee_'):p=transform(x,int(g[-1]),p)
  elif g.startswith('hip_'):
   i=int(g[-1]);p=((p-hip[i])@R(np.array([0,0,1]),x[6+i]).T+hip[i])@B.T+x[:3]
  else:p=p@B.T+x[:3]
  out.append(p)
 return out
contacts=np.array(json.loads((folder/'P17_预移重与抬后足路径.json').read_text(encoding='utf8'))['paths'][0]['fixed_material_contact_points_mm'])
def support(x,omit,robust=True):
 eq=ConvexHull(np.delete(contacts,omit,0)[:,:2]).equations;cs=centers(x,robust);vals=[]
 for e in eq:
  a=np.array([np.max(p[:,:2]@e[:2])for p in cs]);ratio=a@nom/nom.sum()
  if robust:
   for unused in range(60):
    w=np.where(a>ratio,hi,lo);new=a@w/w.sum()
    if abs(new-ratio)<1e-10:break
    ratio=new
   ratio=new
  vals.append(-ratio-e[2])
 return np.array(vals)
def closure(x):return np.array([transform(x,i,contacts[i][None,:])[0]-contacts[i]for i in range(4)]).ravel()
def ground(x):return np.array([transform(x,i,p)[:,2].min()for i,p in enumerate(full)])
bounds=[(-35,35),(-35,35),(-20,20)]+[(-math.radians(18),math.radians(18))]*3+[(-math.radians(15),math.radians(15))]*2+[(-math.radians(5),math.radians(5))]*2+[(-math.radians(65),math.radians(65))]*2+[(-math.radians(35),math.radians(35))]*2
out={'scope':'P59 new design FK with actual foot meshes. Updated upper motor/carrier positions; old provisional lower/front connection mass budgets remain UNREALIZED. Density/CG/13g assumptions retained, no closed load chain, real calibration, force/torque/current, collision or path pass. Endpoint necessary condition only. Solver failure is not proof of global infeasibility.','source_sha256':hashlib.sha256((folder/'P59_MCP同版几何与检查输入.json').read_bytes()).hexdigest(),'mass_range_g':[lo.sum(),hi.sum()],'mass_records':rows,'axes':data['axes'],'contact_points_mm':contacts.tolist(),'initial':[],'attempts':[]}
for omit in [2,3]:
 z=np.zeros(14);out['initial'].append({'omit':omit,'nominal_margin_mm':float(support(z,omit,False).min()),'interval_margin_mm':float(support(z,omit).min())})
 for seednum in range(3):
  x=np.zeros(14)
  if seednum:x[0]=(-1 if omit==3 else 1)*[0,6,12][seednum];x[4]=math.radians([0,5,-5][seednum])
  def obj(v):return float(np.sum((v[:3]/20)**2)+np.sum((v[3:]/.4)**2))
  constraints=[{'type':'eq','fun':lambda v:closure(v)/50},{'type':'ineq','fun':lambda v:ground(v)+.00005},{'type':'ineq','fun':lambda v:support(v,omit)-3}]
  res=minimize(obj,x,method='SLSQP',bounds=bounds,constraints=constraints,options={'maxiter':150,'ftol':1e-9});v=res.x;c=float(abs(closure(v)).max());g=float(ground(v).min());m=float(support(v,omit).min());row={'omit':omit,'seed':seednum,'solver_success':bool(res.success),'message':str(res.message),'pose14':v.tolist(),'closure_mm':c,'whole_foot_min_z_mm':g,'interval_margin_mm':m,'endpoint_necessary_conditions_pass':bool(c<.001 and g>=-.001 and m>=2.999)};out['attempts'].append(row);print(json.dumps(row),flush=True)
  (folder/'P60_新轴移重必要条件结果.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
  if row['endpoint_necessary_conditions_pass']:break
