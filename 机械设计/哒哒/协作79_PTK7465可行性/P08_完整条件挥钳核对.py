"""Conditional-axis sequence review, never hardware calibration or gait proof."""
from pathlib import Path
import bpy,bmesh,json,hashlib,math
from mathutils import Vector,Matrix,Quaternion
from mathutils.bvhtree import BVHTree
folder=Path(__file__).resolve().parent
source=Path(bpy.data.filepath);source_sha=hashlib.sha256(source.read_bytes()).hexdigest()
helper=(folder.parent/'协作71_局部接口与固定/复核71_过程15.py').read_text(encoding='utf8').split('from itertools import combinations, product')[0]
exec(compile(helper,'own71_geometry_helpers','exec'))
folder=Path(__file__).resolve().parent
scene=bpy.context.scene;scene.frame_set(1)
hip=objects['A67_P_HipAxis_Conditional'];knee=objects['A67_P_KneeAxis_Model']
for o in [hip,knee]:o.animation_data_clear()
bpy.context.view_layer.update();hb=hip.matrix_world.copy();kb=knee.matrix_world.copy()
h=hb.translation.copy();q=kb.translation.copy();axis=kb.to_3x3()@Vector((0,0,1));axis.normalize()
skin=objects['PTK79_ClawRootReprofile_SkinCandidate'];body=objects['PTK79_BODY_DrawingRebuild_23p9_12_26p6'];upper=objects['A67_P_UpperLink']
bm=world_bmesh(skin);skinpoints=[v.co.copy()for v in bm.verts];bm.free()
original=objects['A67_P_DistalClaw'];contact=[original.matrix_world@v.co for v in original.data.vertices if abs((original.matrix_world@v.co).z)<.002]
staticnames=['01_LowerBelly_Black','S71_UpperShell_InternalSeat_CandidateA','03_Upper_Deck_Tray_Printable','05c_FrontClaw_Mirrored_Planted','06a_RearLeg_Right_Teardrop_Orange','06b_RearLeg_Left_Teardrop_Orange']
statictrees={}
for n in staticnames:
 bm=world_bmesh(objects[n]);statictrees[n]=BVHTree.FromBMesh(bm,epsilon=.00001);bm.free()
def smooth(v):return 3*v*v-2*v*v*v
def trajectory(t):
 if t<=1:return 48.2773304*smooth(t),0,'lift'
 if t<=1.25:return 48.2773304,-15*smooth((t-1)/.25),'swing'
 if t<=1.75:return 48.2773304,-15+30*smooth((t-1.25)/.5),'swing'
 if t<=2:return 48.2773304,15*(1-smooth((t-1.75)/.25)),'swing'
 return 48.2773304*(1-smooth(t-2)),0,'lower'
poses=[];exact=[]
for i in range(61):
 t=i/20;angle,yaw,phase=trajectory(t)
 H=Matrix.Translation(h)@Matrix.Rotation(math.radians(yaw),4,'Z')@Matrix.Translation(-h)
 K=Matrix.Translation(q)@Quaternion(axis,math.radians(angle)).to_matrix().to_4x4()@Matrix.Translation(-q)
 hip.matrix_world=H@hb;bpy.context.view_layer.update();knee.matrix_world=H@K@kb;bpy.context.view_layer.update()
 warnings={}
 bm=world_bmesh(upper);utree=BVHTree.FromBMesh(bm,epsilon=.00001);bm.free()
 for o in [skin,body]:
  bm=world_bmesh(o);tree=BVHTree.FromBMesh(bm,epsilon=.00001);bm.free()
  warnings[o.name]={n:len(tree.overlap(tr))for n,tr in {**statictrees,upper.name:utree}.items()}
 poses.append({'time_s':t,'phase':phase,'knee_design_deg':angle,'hip_design_deg':yaw,'minimum_all_claw_z_mm':min((H@K@p).z for p in skinpoints),'minimum_original_contact_z_mm':min((H@K@p).z for p in contact),'surface_crossing_triangle_pairs':warnings})
 if i in [0,10,20,25,30,35,40]:
  for a,b in [(body,upper),(skin,upper)]:exact.append({'time_s':t,'a':a.name,'b':b.name,'intersection_mm3':intersection(a,b)})
 # Store the same reviewed geometry for all three requested cycles.
 for cycle in range(3):
  frame=1+i+60*cycle
  for o in [hip,knee]:
   o.rotation_mode='QUATERNION'
   o.keyframe_insert(data_path='location',frame=frame)
   o.keyframe_insert(data_path='rotation_quaternion',frame=frame)
 print('POSE',i,round(poses[-1]['minimum_all_claw_z_mm'],4),flush=True) if i%10==0 else None
for o in [hip,knee]:
 if o.animation_data and o.animation_data.action:
  for fc in o.animation_data.action.fcurves:
   for key in fc.keyframe_points:key.interpolation='LINEAR'
scene.render.fps=20;scene.frame_start=1;scene.frame_end=181
scene['P08_scope']='Right-side conditional design axes only; no real horn/shaft closure, no left-side/PTK rear assembly, no loaded/thermal/power/STOP/wiring or gait acceptance.'
scene.frame_set(1)
bpy.ops.object.camera_add(location=(240,-315,180));cam=bpy.context.object;cam.name='P08_ReviewCamera';cam.rotation_euler=(Vector((0,0,40))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=280;scene.camera=cam
scene.render.engine='BLENDER_WORKBENCH';scene.display.shading.light='STUDIO';scene.display.shading.color_type='MATERIAL';scene.display.shading.show_shadows=True;scene.display.shading.show_cavity=True
scene.render.resolution_x=1100;scene.render.resolution_y=850;scene.render.resolution_percentage=100
outpath=folder/'P08_单侧三循环条件动作_未验承力.blend';bpy.ops.wm.save_as_mainfile(filepath=str(outpath))
for frame,label in [(1,'站姿'),(26,'负15度'),(36,'正15度')]:
 scene.frame_set(frame);scene.render.filepath=str(folder/f'P08_过程_{label}.png');bpy.ops.render.render(write_still=True)
out={'source_model_sha256':source_sha,'output_model_sha256':hashlib.sha256(outpath.read_bytes()).hexdigest(),'scope':scene['P08_scope'],'cad_fps':20,'cad_frame_range':[1,181],'unique_sample_count':61,'cycles_in_cad':3,'per_cycle_s':3,'conditional_hip_mm':list(h),'conditional_knee_mm':list(q),'conditional_knee_axis':list(axis),'poses':poses,'selected_exact_checks':exact,'minimum_held_whole_claw_z_mm':min(p['minimum_all_claw_z_mm']for p in poses if p['phase']=='swing'),'minimum_held_original_contact_z_mm':min(p['minimum_original_contact_z_mm']for p in poses if p['phase']=='swing'),'peak_ideal_knee_speed_deg_s':48.2773304*1.5,'peak_ideal_knee_acceleration_deg_s2':48.2773304*6,'peak_ideal_hip_speed_deg_s':90,'peak_ideal_hip_acceleration_deg_s2':1440,'continuous_sweep_verified':False,'left_claw_completed':False,'real_actuation_verified':False,'wiring_checked':False,'full_gait_verified':False,'STOP_verified':False,'sampling_note':'20Hz discrete mesh review, not continuous collision proof; no contact forces or heat in repeated geometry.'}
(folder/'P08_完整条件挥钳结果.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
print('RESULT',out['minimum_held_whole_claw_z_mm'],out['minimum_held_original_contact_z_mm'],flush=True)
