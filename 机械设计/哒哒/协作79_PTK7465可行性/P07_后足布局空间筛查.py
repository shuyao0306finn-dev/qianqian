from pathlib import Path
import bpy,bmesh,json,math,hashlib
from mathutils import Vector,Matrix
root=Path.cwd();folder=Path(__file__).resolve().parent
helpers=(folder.parent/'协作71_局部接口与固定/复核71_过程15.py').read_text(encoding='utf8').split('from itertools import combinations, product')[0]
exec(compile(helpers,'own_geometry_helpers','exec'));folder=Path(__file__).resolve().parent
bpy.context.scene.frame_set(1)
groups=[{'h':(-57.4,18.75,67.25),'angle':-33,'foot':'06a_RearLeg_Right_Teardrop_Orange','arm':'04c_Femur_RearRight_Black','case':'HW_KneeServo_06a_RearLeg_Right_Teardrop_Orange'}, {'h':(57.4,18.75,67.25),'angle':33,'foot':'06b_RearLeg_Left_Teardrop_Orange','arm':'04d_Femur_RearLeft_Black','case':'HW_KneeServo_06b_RearLeg_Left'}]
out={'source_model_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'scope':'Static zero-stance design alternative, NOT a performed motion with planted feet, not installed PTK rear mechanics or calibrated8axis. Old rear meshes retain their existing unresolved axes/connections.','before':[],'after':[]}
scene=bpy.context.scene
bpy.ops.object.camera_add(location=(0,0,350));cam=bpy.context.object;cam.name='P07_FootprintCamera';cam.rotation_euler=(Vector((0,0,0))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=275;scene.camera=cam
scene.render.resolution_x=1000;scene.render.resolution_y=900;scene.render.resolution_percentage=100
scene.render.filepath=str(folder/'P07_后足原始布置.png');bpy.ops.render.render(write_still=True)
for stage in ['before','after']:
 for g in groups:
  if stage=='after':
   h=Vector(g['h']);T=Matrix.Translation(h)@Matrix.Rotation(math.radians(g['angle']),4,'Z')@Matrix.Translation(-h)
   for name in [g['foot'],g['arm'],g['case']]:
    o=bpy.data.objects[name];o.matrix_world=T@o.matrix_world;o['P07_scope']='Static rear stance reference only. PTK replacement/horn/connection still open, not an actual calibrated yaw command.'
  for name in [g['foot'],g['arm']]:
   v=intersection(bpy.data.objects[name],bpy.data.objects['01_LowerBelly_Black']);out[stage].append({'part':name,'belly_intersection_mm3':v});print(stage,name,v,flush=True)
scene.render.filepath=str(folder/'P07_后足33度布置候选.png');bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=str(folder/'P07_后足布置候选_未验机构.blend'));out['candidate_model_sha256']=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
(folder/'P07_后足布置空间结果.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
