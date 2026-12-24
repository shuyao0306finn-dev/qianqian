from pathlib import Path
root=Path.cwd()
base=(root/'机械设计/哒哒/协作71_局部接口与固定/复核71_过程15.py').read_text(encoding='utf8').split('from itertools import combinations, product')[0]
exec(compile(base,'own_geometry_helpers','exec'))
folder=root/'机械设计/哒哒/协作72_真实线束与后腿'
import numpy as np,itertools
scene=bpy.context.scene;scene.frame_set(1)
ledger=json.loads((root/'机械设计/哒哒/协作71_局部接口与固定/过程15_质量与支撑更新.json').read_text(encoding='utf8'))
mass=ledger['mass_sources']
def centroid_volume(o):
 bm=world_bmesh(o);origin=average([v.co for v in bm.verts]);bmesh.ops.triangulate(bm,faces=list(bm.faces));V=0.;moment=Vector()
 for f in bm.faces:
  a,b,c=(v.co-origin for v in f.verts);v=a.dot(b.cross(c))/6;V+=v;moment+=(a+b+c)*(.25*v)
 bm.free();return origin+moment/V,abs(V)
mass.pop('S71_UpperShell_LocalSeat_CandidateB',None)
for n in ['03_Upper_Deck_Tray_Printable','S71_UpperShell_InternalSeat_CandidateA']:
 c,v=centroid_volume(objects[n]);mass[n]={'mass_g':[v*.0005,v*.00124],'center_XYZ_mm':list(c),'source':'Actual current A shell/tray geometry with old uniform density assumptions; no as-built weighing'}
mass['E08_NKK_switch_body']['center_XYZ_mm'][1]-=2
feet=['A67_P_DistalClaw','05c_FrontClaw_Mirrored_Planted','06a_RearLeg_Right_Teardrop_Orange','06b_RearLeg_Left_Teardrop_Orange']
servos=['A67_P_DistalServo','HW_KneeServo_Mirrored_Stand_Proxy','HW_KneeServo_06a_RearLeg_Right_Teardrop_Orange','HW_KneeServo_06b_RearLeg_Left']
groups={feet[0]:[feet[0],servos[0],'A67_P_DistalHardware_Estimated']}
for f,s in zip(feet[1:],servos[1:]):groups[f]=[f,s,s+'_horn_mounting_hardware']
footpoints={}
for n in feet:
 o=objects[n];vs=coords(o);o.data.calc_loop_triangles();A=0.;C=Vector()
 for tri in o.data.loop_triangles:
  ps=[vs[i]for i in tri.vertices]
  if all(abs(p.z)<.002 for p in ps):
   area=(ps[1]-ps[0]).cross(ps[2]-ps[0]).length/2;A+=area;C+=sum(ps,Vector())*(area/3)
 assert A>0,n;footpoints[n]=C/A
baseposes={n:objects[n].matrix_world.copy()for n in [feet[0],servos[0]]}
weights={n:sum(r['mass_g'])/2 for n,r in mass.items()}
def centers_at_frame(frame):
 scene.frame_set(frame);bpy.context.view_layer.update();centers={}
 for n,r in mass.items():
  p=Vector(r['center_XYZ_mm'])
  if n in baseposes:p=objects[n].matrix_world@baseposes[n].inverted()@p
  if n=='A67_P_DistalHardware_Estimated':p=objects['A67_P_KneeAxis_Model'].matrix_world.translation
  centers[n]=p
 return centers
def joint_axes():
 out={}
 for f,s in zip(feet,servos):
  o=objects[s];pts=np.array([tuple(o.matrix_world@v.co)for v in o.data.vertices]);shaft=pts[-48:];gear=pts[-96:-48]
  values,vectors=np.linalg.eigh(np.cov(shaft.T,bias=True));axis=Vector(vectors[:,np.argmax(values)]);c=Vector(shaft.mean(axis=0));g=Vector(gear.mean(axis=0))
  if axis.dot(c-g)<0:axis=-axis
  datum=c-axis*5.2
  if f==feet[0]:
   datum=objects['A67_P_KneeAxis_Model'].matrix_world.translation.copy();axis=(objects['A67_P_KneeAxis_Model'].matrix_world.to_3x3()@Vector((0,0,1))).normalized()
  out[f]=(datum,axis)
 return out
def signed_lever(p,q,axis):return axis.dot((p-q).cross(Vector((0,0,1))))
g=9.80665;stall=1.8*.0980665;screen=stall*.5
def own_gravity(f,centers,joints):
 q,axis=joints[f];return sum(weights[n]*.001*g*signed_lever(centers[n],q,axis)/1000 for n in groups[f])
def torques(Fs,centers,joints):
 out={}
 for f,F in zip(feet,Fs):
  q,axis=joints[f];s=signed_lever(footpoints[f],q,axis)
  tau=F*s/1000-own_gravity(f,centers,joints)
  moment=(footpoints[f]-q).cross(Vector((0,0,float(F))))
  for n in groups[f]:moment+=(centers[n]-q).cross(Vector((0,0,-weights[n]*.001*g)))
  moment/=1000
  bending=(moment-axis*moment.dot(axis)).length
  out[f]={'reaction_N':float(F),'effective_ground_force_lever_mm':s,'required_signed_torque_Nm':tau,'abs_torque_Nm':abs(tau),'transverse_bending_moment_Nm':bending,'fraction_of_reference_stall':abs(tau)/stall,'fraction_of_halfstall_screen':abs(tau)/screen}
 return out
c=centers_at_frame(1);j=joint_axes();M=sum(weights.values());CG=sum((c[n]*weights[n]for n in mass),Vector())/M
A=np.array([[1.]*4,[footpoints[f].x for f in feet],[footpoints[f].y for f in feet]])
b=np.array([M*.001*g,M*.001*g*CG.x,M*.001*g*CG.y]);part=np.linalg.lstsq(A,b,rcond=None)[0];null=np.linalg.svd(A,full_matrices=True)[2][-1];tlo=-1e9;thi=1e9
for x,d in zip(part,null):
 if d>1e-12:tlo=max(tlo,-x/d)
 elif d< -1e-12:thi=min(thi,-x/d)
a=[];bb=[]
for k,f in enumerate(feet):
 q,axis=j[f];lever=signed_lever(footpoints[f],q,axis)/1000;a.append(null[k]*lever);bb.append(part[k]*lever-own_gravity(f,c,j))
candidates=[tlo,thi]
lines=[(sign*aa,sign*b0)for aa,b0 in zip(a,bb)for sign in [-1,1]]
for (aa,b0),(cc,d0) in itertools.combinations(lines,2):
 if abs(aa-cc)>1e-12:
  t=(d0-b0)/(aa-cc)
  if tlo<=t<=thi:candidates.append(t)
best=min(candidates,key=lambda t:max(abs(aa*t+b0)for aa,b0 in zip(a,bb)))
standing=torques(part+best*null,c,j)
# Single front claw lifted: determinate 3-contact centroid model.
c=centers_at_frame(40);j=joint_axes();M=sum(weights.values());CG40=sum((c[n]*weights[n]for n in mass),Vector())/M
support=feet[1:];T=np.array([[1.]*3,[footpoints[f].x for f in support],[footpoints[f].y for f in support]]);inv=np.linalg.inv(T)
F=inv@np.array([M*.001*g,M*.001*g*CG40.x,M*.001*g*CG40.y]);allF=[0.]+list(F)
wave=torques(allF,c,j);intervals={}
for i,f in enumerate(support):
 q,axis=j[f];lf=signed_lever(footpoints[f],q,axis);row=inv[i];lo=hi=0.;flo=fhi=0.
 for n,r in mass.items():
  corners=[c[n]]
  if 'location_min_mm'in r:corners=[Vector(p)for p in itertools.product(*zip(r['location_min_mm'],r['location_max_mm']))]
  coeff=[];bs=[]
  for p in corners:
   beta=row[0]+row[1]*p.x+row[2]*p.y;bs.append(beta);coeff.append(lf*beta-(signed_lever(p,q,axis)if n in groups[f]else 0))
  vals=[m*v for m in r['mass_g']for v in coeff];lo+=min(vals);hi+=max(vals)
  valsf=[m*v for m in r['mass_g']for v in bs];flo+=min(valsf);fhi+=max(valsf)
 tmin=0 if lo<=0<=hi else min(abs(lo),abs(hi))*g/1e6;tmax=max(abs(lo),abs(hi))*g/1e6
 intervals[f]={'conservative_static_reaction_range_N':[flo*g/1000,fhi*g/1000],'static_torque_abs_range_Nm':[tmin,tmax],'upper_fraction_of_reference_stall':tmax/stall,'upper_fraction_of_halfstall_screen':tmax/screen}
out={'model_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'ledger_source_sha256':ledger['model_sha256'],'scope':'Conditional current modeled axes, gravity only, contact patch centroids, listed mass/position intervals. Actual MG90S shafts not calibrated, rear links not connected. Not actual reaction sensing, thermal/continuous torque, friction, impact, dynamics or motion validation. Full final harness mass/position not frozen. Four-foot allocation is the OPTIMISTIC best minimax torque distribution, not proven controllable actual load sharing.','reference_sources':{'original_manufacturer':'https://towerpro.com.tw/product/mg90s-3/','reference_stall_4p8V_kgfcm':1.8,'reference_stall_Nm':stall,'actual_project_supply':'DFR0753 nominal5V; actual servo-end voltage and batch torque unknown','halfstall_screen_Nm':screen,'halfstall_note':'Provisional engineering screening reserve, NOT manufacturer continuous torque rating; no interpolation to 5V or use of6V/6.6V high-voltage torque.'},'mass_interval_g':[sum(r['mass_g'][0]for r in mass.values()),sum(r['mass_g'][1]for r in mass.values())],'nominal_mass_g':M,'foot_centroids_mm':{n:list(p)for n,p in footpoints.items()},'four_feet_optimistic_nominal':standing,'single_front_wave_frame40_nominal':wave,'single_front_wave_interval_support_joints':intervals,'rear_foot_lift_stability':'Existing negative support margins remain; no quasistatic walking acceptance.','gate':'Do not freeze shape/scale/print until motor capacity + real kinematics + load transfer close. No new procurement/voltage change or student powered stall tests authorized.'}
(folder/'舵机承载先决核算.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(out,ensure_ascii=False),flush=True)
