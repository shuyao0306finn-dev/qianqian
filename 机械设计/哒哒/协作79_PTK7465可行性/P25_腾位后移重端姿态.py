"""Design-axis search with fixed actual sole vertices and entire sole ground inequalities.
No calibrated servo angles or physical verification. Never accept a solver flag alone.
"""
from pathlib import Path
import json,copy,math
import numpy as np
from scipy.spatial import ConvexHull
from scipy.optimize import minimize
from scipy.spatial.transform import Rotation
folder=Path(__file__).resolve().parent
prefix=(folder/'P05_后足布局与点接触移重.py').read_text(encoding='utf8').split('\nattempts=[]')[0]
prefix=prefix.replace('[0,10,20,25,30,33,35,40]', '[0,10,20,25,30,33,35,40,45,50,55]')
exec(compile(prefix,'ownP05_layout_functions','exec'))
raw=np.load(folder/'P12_整足原网格输入.npz')
full=[raw[f'foot{i}'][ConvexHull(raw[f'foot{i}']).vertices]for i in range(4)]
folder=Path(__file__).resolve().parent
answers=[]
for layout_angle,axis_mode in [(50,'rear_horizontal')]:
 kp,old_ap,fp,pp,oldrows=cached[layout_angle];kp=kp.copy();kp[2]=[-50.5,47.3,40.583641052246094];kp[3]=[50.5,47.3,40.583641052246094];ap=old_ap.copy();rows=copy.deepcopy(oldrows)
 for i in range(4):
  if axis_mode=='all_horizontal' or(axis_mode=='rear_horizontal' and i>=2):
   v=kp[i]-hip[i];ap[i]=np.array([-v[1],v[0],0.]);ap[i]/=np.linalg.norm(ap[i])
 for i,h in enumerate(hip):
  # Motor mass is a13g budget, with its case-CG allowed anywhere inside the drawing bounding box.
  if i<2:
   X=np.array([-.68806177,-.72565252,0.]) if i==0 else np.array([.68806177,-.72565252,0.]);Y=ap[i];X=X-Y*np.dot(X,Y);X/=np.linalg.norm(X)
  else:
   Y=ap[i] if i==2 else -ap[i];X=np.array([0.,-math.cos(math.radians(90)),math.sin(math.radians(90))]);X=X-Y*np.dot(X,Y);X/=np.linalg.norm(X)
  Z=np.cross(X,Y);A=np.stack([X,Y,Z],axis=1);origin=kp[i]-Y*26.6
  servo=case['joints'][feet[i]]['distal_group'][1]
  rec=next(r for r in rows if r['name']==servo)
  rec['nominal_center']=(origin+A@np.array([5.65,13.3,0.])).tolist()
  rec['corners']=[(origin+A@np.array([x,y,z])).tolist()for x in [-10.25,21.55]for y in [0,26.6]for z in [-6,6]]
  rows.append({'name':f'P22_upper_conn_{i}','mass_range_g':[4,11],'nominal_center':((h+kp[i])/2).tolist(),'corners':[p.tolist()for p in [h,kp[i],fp[i]]]})
  rows.append({'name':f'P22_lower_conn_{i}','mass_range_g':[4,10],'nominal_center':((kp[i]+fp[i])/2).tolist(),'corners':[p.tolist()for p in [kp[i],fp[i]]]})
  rows.append({'name':f'P22_fixed_hip_extra_{i}','mass_range_g':[1,4],'nominal_center':(h+[0,0,-17]).tolist(),'corners':[(h+[0,0,-17]).tolist()]})
 # Same14 electronics/mount parts moved in actual P23 Blender file; no electrical change.
 for rec in rows:
  n=rec['name'];T=np.eye(3);off=None
  if 'DFR_logic'in n or n=='E16_DFR0753_logic':off=np.array([-36,1.5,-3.5])
  elif 'DFR_motor'in n or n=='E16_DFR0753_motor':T=np.diag([-1.,-1.,1.]);off=np.array([-36.,63.3,10.])
  elif 'fuse'in n.lower()or'MINI297'in n:off=np.array([-23.,-44.,26.75])
  elif n=='E15_distribution_piece':off=np.array([37.,-23.,-11.55])
  if off is not None:
   rec['nominal_center']=(T@np.array(rec['nominal_center'])+off).tolist();rec['corners']=[(T@np.array(p)+off).tolist()for p in rec['corners']]
 names=[r['name']for r in rows];groups=[set(case['joints'][f]['distal_group']+[f'P22_lower_conn_{i}'])for i,f in enumerate(feet)]
 lo=np.array([r['mass_range_g'][0]for r in rows]);hi=np.array([r['mass_range_g'][1]for r in rows]);nom=(lo+hi)/2
 cc=[np.array(r['corners'])for r in rows];nc=np.array([r['nominal_center']for r in rows])
 def pose_data(x,contacts):
  B=Rotation.from_rotvec(x[3:6]).as_matrix();t=x[:3];H=[R([0,0,1],v)for v in x[6:10]];K=[R(a,v)for a,v in zip(ap,x[10:14])]
  def legpts(i,pts):return ((B@((H[i]@((K[i]@(pts-kp[i]).T).T+kp[i]-hip[i]).T).T+hip[i]).T).T+t)
  positions=np.array([legpts(i,contacts[i][None,:])[0]for i in range(4)]);polys=[legpts(i,pp[i])for i in range(4)]
  allcenters=[]
  for j,n in enumerate(names):
   points=cc[j].copy()
   for i in range(4):
    if n in groups[i]:points=(H[i]@((K[i]@(points-kp[i]).T).T+kp[i]-hip[i]).T).T+hip[i];break
    if n in [uppers[i],f'P22_upper_conn_{i}']:points=(H[i]@(points-hip[i]).T).T+hip[i];break
   allcenters.append((B@points.T).T+t)
  return positions,polys,allcenters
 def margin_at(x,contacts,omit):
  pos,polys,centers=pose_data(x,contacts)
  hull=ConvexHull(np.delete(contacts,omit,axis=0)[:,:2]).equations
  margins=[]
  for e in hull:
   coeff=np.array([max(p[:,:2]@e[:2])for p in centers]);ratio=float(coeff@nom/sum(nom))
   for it in range(30):
    weights=np.where(coeff>ratio,hi,lo);new=float(coeff@weights/sum(weights))
    if abs(new-ratio)<1e-11:break
    ratio=new
   margins.append(-(new+e[2]))
  return np.array(margins)
 bounds=[(-35,35),(-35,35),(-20,20)]+[(-math.radians(18),math.radians(18))]*3+[(-math.radians(50),math.radians(50))]*4+[(-math.radians(65),math.radians(65))]*4
 full_zero=[p.copy()for p in full]
 for i,sign in [(2,-1),(3,1)]:full_zero[i]=(R([0,0,1],math.radians(layout_angle*sign))@(full_zero[i]-hip[i]).T).T+hip[i]
 def whole_ground(x):
  B=Rotation.from_rotvec(x[3:6]).as_matrix();t=x[:3];z=[]
  for i in range(4):
   H=R([0,0,1],x[6+i]);K=R(ap[i],x[10+i]);p=(B@((H@((K@(full_zero[i]-kp[i]).T).T+kp[i]-hip[i]).T).T+hip[i]).T).T+t;z.append(p[:,2].min())
  return np.array(z)
 for omit in [2,3]:
  contacts=fp.copy();best=None;x=np.zeros(14)
  for outer in range(7):
   # First solve point closure and robust support; then select actual low sole corners.
   def fun(x):return np.sum((x[:3]/25)**2)+np.sum((x[3:]/.7)**2)
   def eq(x):return (pose_data(x,contacts)[0]-contacts).ravel()/50
   cons=[{'type':'eq','fun':eq},{'type':'ineq','fun':lambda x:margin_at(x,contacts,omit)-3}]
   if outer>=1:cons.append({'type':'ineq','fun':lambda x:whole_ground(x)+.001})
   attempts=[]
   for dx in [0,12*(-1 if omit==3 else 1)]:
    guess=x.copy();guess[0]+=dx
    res=minimize(fun,guess,method='SLSQP',bounds=bounds,constraints=cons,options={'maxiter':180,'ftol':1e-9})
    pos,polys,centers=pose_data(res.x,contacts);closure=float(abs(pos-contacts).max());ground=float(whole_ground(res.x).min());margin=float(margin_at(res.x,contacts,omit).min())
    rank=closure+max(0,3-margin)*5+max(0,-.001-ground)*3
    attempts.append((rank,res,closure,ground,margin,polys))
   _,res,closure,ground,margin,polys=min(attempts,key=lambda a:a[0]);x=res.x.copy()
   result={'layout_rear_offset_deg':layout_angle,'axis_design_mode':axis_mode,'released_foot':feet[omit],'outer_contact_iteration':outer,'solver_success':bool(res.success),'closure_mm':closure,'minimum_sole_z_mm':ground,'robust_tripod_point_margin_mm':margin,'design_pose_14':x.tolist(),'fixed_material_contact_points_mm':contacts.tolist(),'knees_mm':kp.tolist(),'knee_axes_design':ap.tolist(),'hips_design_mm':hip.tolist(),'passed_endpoint_necessary_checks':closure<.001 and ground>=-.0011 and margin>=2.999,'scope':'Endpoint only with full source-mesh convex hull ground check on designed axes. Actual servo/horn/frame/whole-limb space, path, force, compliance and power NOT validated.'}
   answers.append(result);print(layout_angle,axis_mode,omit,outer,'CLOSURE',closure,'GROUND',ground,'ROBUST',margin,flush=True)
   (folder/'P25_腾位后移重端姿态.json').write_text(json.dumps({'attempts':answers,'scope':'Design search, no real motion or whole-assembly qualification'},ensure_ascii=False,indent=2),encoding='utf8')
   if result['passed_endpoint_necessary_checks']:break
   contacts=np.array([pp[i][np.argmin(polys[i][:,2])]for i in range(4)])
