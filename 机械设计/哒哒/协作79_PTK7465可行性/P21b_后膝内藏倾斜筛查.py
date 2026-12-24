import bpy,bmesh,json,math,hashlib
from pathlib import Path
from mathutils import Vector,Matrix
folder=Path(__file__).resolve().parent
helper=(folder.parent/'协作71_局部接口与固定/复核71_过程15.py').read_text(encoding='utf8').split('from itertools import combinations, product')[0];exec(compile(helper,'own71','exec'));folder=Path(__file__).resolve().parent
objects=bpy.data.objects
body=objects['PTK79_BODY_DrawingRebuild_23p9_12_26p6'];oldbody=body.matrix_world.copy();Ms=objects['PTK79_Frame_ConditionalPackagingOnly'].matrix_world.copy();local=Ms.inverted()@oldbody
h=Vector((57.4,18.75,67.25));trials=[]
fixed=['01_LowerBelly_Black','S71_UpperShell_InternalSeat_CandidateA','03_Upper_Deck_Tray_Printable','E03_S2_PCB','E04_S2_headers_components','E05_S3_PCB','E06_S3_connector_and_module','HW_02_Battery_2S']
def bb(o):
 p=[o.matrix_world@v.co for v in o.data.vertices];return [[min(v[i]for v in p),max(v[i]for v in p)]for i in range(3)]
for qv in [(49.7,46.6,50,75),(49.7,46.6,52,75),(49.7,46.6,50,60),(49.7,42.6,50,75),(45.7,42.6,50,75)]:
 q=Vector(qv[:3]);beta=math.radians(qv[3]);a=Vector((-(q.y-h.y),q.x-h.x,0)).normalized();Y=-a;X=Vector((0,-math.cos(beta),math.sin(beta)));X=(X-Y*X.dot(Y)).normalized();Z=X.cross(Y).normalized();M=Matrix(((X.x,Y.x,Z.x,0),(X.y,Y.y,Z.y,0),(X.z,Y.z,Z.z,0),(0,0,0,1)));M.translation=q-Y*26.6;body.matrix_world=M@local;bpy.context.view_layer.update();aa=bb(body);hits=[]
 for name in fixed:
  if name not in objects:continue
  b=objects[name];bounds=bb(b)
  if any(min(aa[i][1],bounds[i][1])-max(aa[i][0],bounds[i][0])<=1e-5 for i in range(3)):continue
  v=intersection(body,b)
  if v>.001:hits.append({'fixed':name,'intersection_mm3':v})
 row={'long_axis_beta_deg':qv[3],'q_mm':list(q),'design_axis':list(a),'shaft_unit':list(Y),'body_frame':[list(r)for r in M],'body_bbox':aa,'hits':hits,'sum_pair_mm3':sum(r['intersection_mm3']for r in hits)};trials.append(row);print(row,flush=True)
body.matrix_world=oldbody
out={'source_model_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'scope':'Rear+X PTK actual drawing-body positioning study, long direction vertical, shaft outboard/body inboard. No physical fit, horn, wire or motion acceptance.','trials':trials}
(folder/'P21b_后膝内藏倾斜结果.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
