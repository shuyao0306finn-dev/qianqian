# Derived read-only from own72 exporter; output redirected only to74.
from pathlib import Path
import json
root=Path.cwd();folder=root/'机械设计/哒哒/协作72_真实线束与后腿'
s=(folder/'舵机承载先决核算.py').read_text(encoding='utf8')
prefix=s[:s.index('c=centers_at_frame(1);j=joint_axes();')]
exec(compile(prefix,'own_torque_export_helpers','exec'))
folder=root/"机械设计/哒哒/协作74_两路线承载比较"
from mathutils import Quaternion
base=bpy.data.objects['A67_P_KneeAxis_Model'];scene.frame_set(1);q0=base.rotation_quaternion.copy()
scene.frame_set(40);q10=base.rotation_quaternion.copy();delta=q0.rotation_difference(q10)
scene.frame_set(1)
if base.animation_data:base.animation_data.action=None
def hull(pts):
 ps=sorted(set((round(p[0],5),round(p[1],5))for p in pts))
 def cross(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
 def chain(seq):
  out=[]
  for p in seq:
   while len(out)>1 and cross(out[-2],out[-1],p)<=1e-10:out.pop()
   out.append(p)
  return out
 return chain(ps)[:-1]+chain(ps[::-1])[:-1]
patches={}
for f in feet:
 vv=coords(objects[f]);objects[f].data.calc_loop_triangles();pp=[]
 for tri in objects[f].data.loop_triangles:
  ps=[vv[i]for i in tri.vertices]
  if all(abs(p.z)<.002 for p in ps):pp.extend(ps)
 patches[f]=[[p[0],p[1],0.]for p in hull(pp)]
cases=[]
for angle in [0,10,20,30,45,60]:
 base.rotation_quaternion=q0@Quaternion(delta.axis,delta.angle*angle/10);bpy.context.view_layer.update()
 centers=centers_at_frame(1);joints=joint_axes()
 cg=sum((centers[n]*weights[n]for n in mass),Vector())/sum(weights.values())
 support=list(feet)if angle==0 else list(feet[1:])
 rows=[]
 for n,r in mass.items():
  corners=[list(centers[n])]
  if 'location_min_mm'in r:corners=[list(p)for p in itertools.product(*zip(r['location_min_mm'],r['location_max_mm']))]
  rows.append({'name':n,'mass_range_g':r['mass_g'],'nominal_center':list(centers[n]),'corners':corners})
 cases.append({'id':'four_stand'if angle==0 else 'front_plus_knee_'+str(angle),'angle_deg':angle,'support':support,'cg_nominal_mm':list(cg),'mass_sources':rows,'joints':{f:{'origin':list(joints[f][0]),'axis':list(joints[f][1]),'distal_group':groups[f]}for f in feet},'claw_min_z_mm':min(v.z for v in coords(objects[feet[0]])),'scope':'Angles beyond10 are relaxed torque-only exploration, no collision/actual travel/pose acceptance'})
base.rotation_quaternion=q0;bpy.context.view_layer.update()
for omit in feet[2:]:
 c=dict(cases[0]);c.update(id='rear_release_'+omit,support=[f for f in feet if f!=omit],scope='Fixed stance, no body shift; not a test of all possible shifted gaits');cases.append(c)
# Current assembly blockers independently reproduced in this model identity.
clashes=[]
for a,b in [('04c_Femur_RearRight_Black','01_LowerBelly_Black'),('04d_Femur_RearLeft_Black','01_LowerBelly_Black'),('04c_Femur_RearRight_Black','HW_KneeServo_06a_RearLeg_Right_Teardrop_Orange'),('04d_Femur_RearLeft_Black','HW_KneeServo_06b_RearLeg_Left')]:
 clashes.append({'a':a,'b':b,'intersection_mm3':intersection(objects[a],objects[b])})
out={'model_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'patches':patches,'cases':cases,'assembly_blockers':clashes,'reference_stall_Nm':stall,'halfstall_screen_Nm':screen,'scope':'Data for current-model feasibility decision. Full contact vertices and listed interval uncertainties; source axes and mass assumptions remain conditional, never actual hardware test.'}
(folder/'可行性裁决_模型输入.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
print('EXPORTED',len(cases),len(rows),clashes,flush=True)
