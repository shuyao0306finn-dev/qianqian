from pathlib import Path
import bpy,bmesh,json,math,hashlib
from mathutils import Vector,Matrix
folder=Path(__file__).resolve().parent
helper=(folder/'P38_上腿固定电机筛查.py').read_text(encoding='utf8').split('result=[]')[0];exec(compile(helper,'own38','exec'));folder=Path(__file__).resolve().parent
fixed+=['P20_Foot_0','P20_Foot_1']
for n in ['P20_Foot_0','P20_Foot_1']:bb[n]=bounds(objects[n])
old=json.loads((folder/'P38_上腿固定电机结果.json').read_text(encoding='utf8'));out=[];selected=[]
for i in [0,1]:
 o=objects[f'P20_PTK_{i}_BODY'];base=o.matrix_world.copy();q=objects[f'P20_Knee_{i}'].matrix_world.translation.copy();a=objects[f'P20_Knee_{i}'].matrix_world.col[2].xyz.normalized();candidates=sorted([r for r in old['legs'][i]['trials']if 'exact_hits'in r],key=lambda r:r['exact_pair_volume_sum_mm3']);found=None
 for row in candidates[:3]:
  for offset in ([3,5,6,8,10]if i==0 else[0]):
   M=Matrix(row['matrix']);Y=M.col[1].xyz.normalized();M.translation+=Y*offset;o.matrix_world=M;bpy.context.view_layer.update();ob=bounds(o);hits=[]
   for n in fixed:
    if not overlaps(ob,bb[n]):continue
    v=exact(o,objects[n])
    if v>.001:hits.append({'fixed':n,'mm3':v})
   delta=M.translation+Y*26.6-q;line_error=(delta-a*delta.dot(a)).length
   result={'leg':i,'clock_deg':row['clock_deg'],'axial_offset_mm':offset,'shaft_line_error_mm':line_error,'exact_hits':hits,'matrix':[list(r)for r in M]};out.append(result);print(result,flush=True)
   if not hits:found=result;break
  if found:break
 if found:
  M=Matrix(found['matrix']);hp=objects[f'P20_Hip_{i}'];shaft=objects[f'P20_PTK_{i}_SHAFT'];shaftM=M@base.inverted()@shaft.matrix_world;shaft.parent=hp;shaft.matrix_world=shaftM;o.parent=hp;o.matrix_world=M;o['mount_status']='Upper-fixed drawing body; unchanged shaft line. OEM horn seating/load closure unverified.';selected.append(found)
 else:o.matrix_world=base
report={'source_model_sha256':sha,'scope':'Static front motor body mounting only. Axial translation preserves infinite knee rotation line; it does not determine OEM horn seating.0.001mm3 overlap reporting cutoff; not distance/tolerance, strength, dynamic sweep or whole assembly acceptance.','trials':out,'selected':selected}
if len(selected)==2:
 scene.frame_set(1);file=folder/'P42_前膝上置轴向修正_局部检查.blend';bpy.ops.wm.save_as_mainfile(filepath=str(file));report['local_model_sha256']=hashlib.sha256(file.read_bytes()).hexdigest()
(folder/'P42_前膝轴向与足部结果.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
