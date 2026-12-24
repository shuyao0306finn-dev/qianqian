from pathlib import Path
root=Path.cwd();out=root/'机械设计/哒哒/协作72_真实线束与后腿'
base=(root/'机械设计/哒哒/协作71_局部接口与固定/复核71_过程15.py').read_text(encoding='utf8').split('from itertools import combinations, product')[0]
exec(compile(base,'own_measurement_helpers','exec'))
import numpy as np
records=[]
for side,servo,arm in [('RR','HW_KneeServo_06a_RearLeg_Right_Teardrop_Orange','04c_Femur_RearRight_Black'),('RL','HW_KneeServo_06b_RearLeg_Left','04d_Femur_RearLeft_Black')]:
 o=objects[servo];v=np.array([tuple(o.matrix_world@q.co)for q in o.data.vertices])
 shaft=v[-48:];c=shaft.mean(axis=0);vals,vecs=np.linalg.eigh(np.cov(shaft.T,bias=True));axis=Vector(vecs[:,np.argmax(vals)])
 gear=v[-96:-48];g=Vector(gear.mean(axis=0));c=Vector(c)
 if axis.dot(c-g)<0:axis=-axis
 # Only archived source reconstruction: NOT real MG90S shaft calibration.
 datum=c-axis*5.2
 p0=Vector((-68 if side=='RR' else 68,32,42))
 p1=Vector(((-79.5 if side=='RR' else 79.5),37.5,datum.z))
 diff=p1-p0;hubaxis=diff.to_track_quat('X','Z')@Vector((0,0,1))
 angle=math.degrees(math.acos(min(1,max(-1,abs(hubaxis.dot(axis))))))
 line_offset=(p1-datum).cross(axis).length
 rec={'side':side,'servo':servo,'arm':arm,'archived_shaft_datum':list(datum),'archived_shaft_axis':list(axis),'shaft_mesh_center':list(c),'gear_mesh_center':list(g),'shaft_fit_eigenvalues':vals.tolist(),'archived_black_hub_center':list(p1),'archived_black_hub_axis':list(hubaxis),'axis_angle_deg':angle,'hub_center_to_shaft_line_mm':line_offset,'case_arm_overlap_mm3':intersection(o,objects[arm]),'belly_arm_overlap_mm3':intersection(objects['01_LowerBelly_Black'],objects[arm])}
 records.append(rec)
res={'model_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'source_file':'Antigravity协作/外观方案/Blender外观/build_engineering_crab_v5.py','source_sha256':hashlib.sha256((root/'Antigravity协作/外观方案/Blender外观/build_engineering_crab_v5.py').read_bytes()).hexdigest(),'scope':'Read-only reconstruction of the existing modeled cylinder and archived build formula. It demonstrates a modeling-axis mismatch, NOT actual shaft/horn calibration. No material removed.','records':records,'source_vs_measured':{'source_body_height_assumed_mm':22.5,'source_ear_upper_from_bottom_mm':22.5-3.99,'measured_ear_upper_from_bottom_mm':19.93,'difference_mm':19.93-(22.5-3.99),'source_tip_from_bottom_mm':22.5+7.2,'measured_tip_from_bottom_mm':31.75,'difference_tip_mm':31.75-(22.5+7.2),'note':'Do not shift physical ears or shaft solely from these differences: source datum/body-height assumptions need reconciliation; preserve measured holes/slots and original pending axis question.'}}
(out/'后腿原轴线与承力接口审计.json').write_text(json.dumps(res,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(res,ensure_ascii=False))
