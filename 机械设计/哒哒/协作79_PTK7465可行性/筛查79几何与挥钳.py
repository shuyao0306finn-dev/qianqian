from pathlib import Path
import bpy,bmesh,json,hashlib,math
import numpy as np
from mathutils import Vector,Matrix,Quaternion
from mathutils.bvhtree import BVHTree
root=Path.cwd();folder=Path(__file__).resolve().parent
bpy.context.scene.frame_set(1)
data=json.loads((folder.parent/'协作74_两路线承载比较/可行性裁决_模型输入.json').read_text(encoding='utf8'))
objects=bpy.data.objects
def bm_world(o,transform=None):
 bm=bmesh.new();bm.from_object(o,bpy.context.evaluated_depsgraph_get());bm.transform(o.matrix_world)
 if transform is not None:bm.transform(transform)
 return bm
def stats(o):
 bm=bm_world(o);out={'name':o.name,'volume_mm3':abs(bm.calc_volume()),'nonmanifold_edges':sum(not e.is_manifold for e in bm.edges),'bbox_mm':[[min(v.co[i] for v in bm.verts),max(v.co[i] for v in bm.verts)]for i in range(3)]};bm.free();return out
out={'model_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'scope':'Seller-drawing reconstruction and inherited CONDITIONAL axes. Surface-crossing warnings only; zero warning is NOT clearance/containment/continuous collision acceptance. Not real8axis or hardware motion.','parts':[stats(objects[n])for n in ['PTK79_BODY_DrawingRebuild_23p9_12_26p6','PTK79_SHAFT_ENVELOPE_25T_NOT_TEETH','PTK79_EarCradle_27p8_M1p6_PROPOSAL']],
 'user_wave_target':{'minimum_lift_mm':20,'hip_swing_design_deg':[-15,15],'cycle_s':3,'cycles':3},'legs':[]}
obstacles=['01_LowerBelly_Black','S71_UpperShell_InternalSeat_CandidateA','03_Upper_Deck_Tray_Printable']
static={}
for n in obstacles:
 bm=bm_world(objects[n]);static[n]=BVHTree.FromBMesh(bm,epsilon=.00001);bm.free()
feet=list(data['patches'])
for foot,name,hip in [(feet[0],'B75_ClawSkin_1p2_working',(58.4,-24.45,67.25)),(feet[1],feet[1],(-57.4,-19.35,67.25))]:
 joint=data['cases'][0]['joints'][foot];q=Vector(joint['origin']);axis=Vector(joint['axis']);o=objects[name]
 bm=bm_world(o);verts=[v.co.copy()for v in bm.verts];bm.free()
 def rot(angle):return Matrix.Translation(q)@Quaternion(axis,math.radians(angle)).to_matrix().to_4x4()@Matrix.Translation(-q)
 sign=1 if min((rot(10)@p).z for p in verts)>min((rot(-10)@p).z for p in verts)else -1
 contact=[p for p in verts if abs(p.z)<.002]
 samples=[(a,min((rot(sign*a)@p).z for p in verts),min((rot(sign*a)@p).z for p in contact))for a in range(0,91,5)]
 eligible=[a for a,z,zc in samples if zc>=20]
 result={'foot':foot,'mesh':name,'conditional_hip_mm':hip,'conditional_knee_mm':list(q),'conditional_axis':list(axis),'sign':sign,'lift_samples_deg_allmesh_contact_mm':samples,'can_raise_original_contact_patch20mm_within_relaxed90deg':bool(eligible),'poses':[]}
 # Full revolution envelope gives a necessary bound, independent of motor throw.
 vv=np.array([tuple(p-q)for p in verts]);alternatives={'old_axis':np.array(axis),'horizontal_projection':np.array([axis.x,axis.y,0.])}
 vfoot=sum(contact,Vector())/len(contact)-q
 alternatives['horizontal_tangent_contact']=np.array([-vfoot.y,vfoot.x,0.])
 result['fixed_body_full_revolution_axis_studies']=[]
 for label,w in alternatives.items():
  w=w/np.linalg.norm(w);parallel=vv@w;constant=q.z+parallel*w[2];aa=vv[:,2]-parallel*w[2];bb=np.cross(w,vv)[:,2]
  best=-1e9;best_angle=None
  for degrees in np.arange(-180,180.001,.25):
   rad=math.radians(degrees);height=float(np.min(constant+aa*math.cos(rad)+bb*math.sin(rad)))
   if height>best:best=height;best_angle=float(degrees)
  radial=np.linalg.norm(vv-parallel[:,None]*w,axis=1)
  error=float(radial.max()*math.radians(.125))
  result['fixed_body_full_revolution_axis_studies'].append({'axis_case':label,'axis':w.tolist(),'best_sample_knee_deg':best_angle,'maximum_minimum_allmesh_z_mm':best,'sampling_upper_error_mm':error,'upper_bound_on_minimum_z_mm':best+error,'scope':'Frozen knee/body and same claw mesh, unconstrained full360deg, NOT physical travel/fit/new axis acceptance.'})
 if eligible:
  lo=max(0,eligible[0]-5);hi=eligible[0]
  for unused in range(22):
   mid=(lo+hi)/2
   if min((rot(sign*mid)@p).z for p in contact)<20:lo=mid
   else:hi=mid
  target=hi;result['required_knee_design_deg']=sign*target
  # 1s lift, 1s swing, 1s lower; angle references are design only, NOT servo PWM.
  path=[(target*i/10,0,'lift')for i in range(11)]+[(target,h,'swing')for h in [0,-3,-6,-9,-12,-15,-12,-9,-6,-3,0,3,6,9,12,15,12,9,6,3,0]]+[(target*(1-i/10),0,'lower')for i in range(1,11)]
  for angle,yaw,phase in path:
   H=Matrix.Translation(Vector(hip))@Matrix.Rotation(math.radians(yaw),4,'Z')@Matrix.Translation(-Vector(hip));transform=H@rot(sign*angle)
   bm=bm_world(o,transform);tree=BVHTree.FromBMesh(bm,epsilon=.00001)
   crossing={n:len(tree.overlap(t))for n,t in static.items()};zmin=min(v.co.z for v in bm.verts);bm.free()
   result['poses'].append({'phase':phase,'knee_design_deg':sign*angle,'hip_design_yaw_deg':yaw,'minimum_z_mm':zmin,'surface_crossing_pairs':crossing})
  result['max_surface_crossing_pairs']=max(sum(p['surface_crossing_pairs'].values())for p in result['poses'])
  result['one_s_lift_cubic_peak_speed_deg_s']=1.5*target
  result['one_s_lift_cubic_peak_acceleration_deg_s2']=6*target
 out['legs'].append(result)
(folder/'P02_图纸与条件挥钳筛查.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({ 'parts':out['parts'],'wave':[{k:v for k,v in r.items()if k not in ['poses','lift_samples_deg_allmesh_contact_mm']}for r in out['legs']]},ensure_ascii=False),flush=True)
