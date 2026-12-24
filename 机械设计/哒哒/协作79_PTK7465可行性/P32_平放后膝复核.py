from pathlib import Path
import bpy,bmesh,json,hashlib,math
from mathutils import Vector
folder=Path(__file__).resolve().parent
helper=(folder.parent/'协作71_局部接口与固定/复核71_过程15.py').read_text(encoding='utf8').split('from itertools import combinations, product')[0];exec(compile(helper,'own71','exec'));folder=Path(__file__).resolve().parent;objects=bpy.data.objects
identity=json.loads((folder/'P31_装配与动作身份.json').read_text(encoding='utf8'));sha=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest();assert sha==identity['model_sha256']
def bb(o):
 p=[o.matrix_world@v.co for v in o.data.vertices];return [[min(v[i]for v in p),max(v[i]for v in p)]for i in range(3)]
def overlap(a,b):return all(min(a[i][1],b[i][1])-max(a[i][0],b[i][0])>1e-5 for i in range(3))
fixed=['01_LowerBelly_Black','S71_UpperShell_InternalSeat_CandidateA','03_Upper_Deck_Tray_Printable']+[o.name for o in objects if o.type=='MESH'and not o.hide_render and(o.name.startswith('E')or o.name.startswith('HW_11_MG90S'))]
out={'model_sha256':sha,'scope':'Same saved fourPTK CAD re-read. Five discrete poses, true transformed foot meshes and exact drawing-body/fixed-item intersections after AABB. Not continuous sweep, print/strength/OEM-lock/power acceptance. P17 old-ledger support margins do not certify this changed assembly.','poses':[]}
for frame in [1,41,61,171,191]:
 bpy.context.scene.frame_set(frame);bpy.context.view_layer.update();bounds={n:bb(objects[n])for n in fixed};row={'frame':frame,'foot_min_z_mm':{},'motor_hits':[]}
 for n in identity['foot_objects']:row['foot_min_z_mm'][n]=bb(objects[n])[2][0]
 for n in identity['active_PTK_bodies']:
  a=objects[n];aa=bb(a)
  for name in fixed:
   if not overlap(aa,bounds[name]):continue
   v=intersection(a,objects[name])
   if v>.001:row['motor_hits'].append({'motor':n,'fixed':name,'intersection_mm3':v})
 out['poses'].append(row);print('FRAME',frame,'FOOT',row['foot_min_z_mm'],'HITS',row['motor_hits'],flush=True)
 (folder/'P32_平放后膝复核.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
out['all_case_space_checks_pass']=all(not r['motor_hits']for r in out['poses']);out['all_foot_ground_checks_pass']=all(min(r['foot_min_z_mm'].values())>=-.001 for r in out['poses'])
(folder/'P32_平放后膝复核.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
