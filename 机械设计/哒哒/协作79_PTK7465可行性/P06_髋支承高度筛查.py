from pathlib import Path
root=Path.cwd()
s=(root/'机械设计/哒哒/协作71_局部接口与固定/复核71_过程15.py').read_text(encoding='utf8').split('from itertools import combinations, product')[0]
exec(compile(s,'own_geometry_helpers','exec'));folder=Path(__file__).resolve().parent
names=[o.name for o in bpy.data.collections['P06_髋独立支承提案_未采购未装配验收'].objects]+['HW_11_MG90S_Hip_FL_PosX']
obstacles=['01_LowerBelly_Black','S71_UpperShell_InternalSeat_CandidateA','03_Upper_Deck_Tray_Printable','E03_S2_PCB','E04_S2_headers_components','E05_S3_PCB','E06_S3_connector_and_module']
obstacles=[n for n in obstacles if n in bpy.data.objects]
poses={n:bpy.data.objects[n].matrix_world.copy()for n in names}
def bbox(o):
 ps=[o.matrix_world@Vector(v)for v in o.bound_box];return [(min(p[i]for p in ps),max(p[i]for p in ps))for i in range(3)]
def potential(a,b):
 aa=bbox(a);bb=bbox(b);return all(max(x[0],y[0])<min(x[1],y[1])-1e-6 for x,y in zip(aa,bb))
out={'source_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'scope':'Single provisional hip module packaging. Only displayed components + old conservative MG box. Case-to-axis registration/actuator and original horn interface/chassis fastening NOT verified. A collision-free result is not completed load path.','trials':[]}
for dz in [0,-2,-4,-6,-8,-10]:
 for n in names:
  m=poses[n].copy();m.translation.z+=dz;bpy.data.objects[n].matrix_world=m
 bpy.context.view_layer.update();items=[]
 for n in names:
  for obs in obstacles:
   if potential(bpy.data.objects[n],bpy.data.objects[obs]):
    v=intersection(bpy.data.objects[n],bpy.data.objects[obs])
    if v>1e-5:items.append({'part':n,'fixed':obs,'intersection_mm3':v})
 row={'hip_delta_z_mm':dz,'nonzero_pairs':items,'sum_pair_intersection_mm3':sum(r['intersection_mm3']for r in items)};out['trials'].append(row);print(dz,row['sum_pair_intersection_mm3'],flush=True)
best=min(out['trials'],key=lambda r:r['sum_pair_intersection_mm3']);out['minimum_trial']=best
for n in names:
 m=poses[n].copy();m.translation.z+=best['hip_delta_z_mm'];bpy.data.objects[n].matrix_world=m
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(folder/'P06b_髋轴高度空间候选_未验传力.blend'))
out['candidate_sha256']=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
(folder/'P06_髋支承高度结果.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
