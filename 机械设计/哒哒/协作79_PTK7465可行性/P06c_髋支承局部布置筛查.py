from pathlib import Path
root=Path.cwd()
s=(root/'机械设计/哒哒/协作71_局部接口与固定/复核71_过程15.py').read_text(encoding='utf8').split('from itertools import combinations, product')[0]
exec(compile(s,'own_geometry_helpers','exec'));folder=Path(__file__).resolve().parent
bpy.context.scene.frame_set(1)
names=[o.name for o in bpy.data.collections['P06_髋独立支承提案_未采购未装配验收'].objects]+['HW_11_MG90S_Hip_FL_PosX']
obs=['01_LowerBelly_Black','S71_UpperShell_InternalSeat_CandidateA','03_Upper_Deck_Tray_Printable','E03_S2_PCB','E04_S2_headers_components','E05_S3_PCB','E06_S3_connector_and_module'];obs=[n for n in obs if n in bpy.data.objects]
poses={n:bpy.data.objects[n].matrix_world.copy()for n in names}
plate='P06_DrivePlate_OEMHornInterface_OPEN';p=poses[plate].translation.copy();poses[plate]=Matrix.Translation(p)@Matrix.Rotation(math.pi/2,4,'Z')@Matrix.Translation(-p)@poses[plate]
def bb(o):
 ps=[o.matrix_world@Vector(v)for v in o.bound_box];return [(min(p[i]for p in ps),max(p[i]for p in ps))for i in range(3)]
def overlap(a,b):return all(max(x[0],y[0])<min(x[1],y[1])-1e-6 for x,y in zip(bb(a),bb(b)))
out={'scope':'Packaging-only hip support alternative: drive plate turned90deg, hip shifted inward/down; no actual horn registration/chassis or thigh connection. No real8axis claim.','source_model_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'trials':[]}
best=None
for dx,dz in [(-2,-6),(-4,-6),(-2,-8),(0,-6),(-4,-4)]:
 for n in names:
  m=poses[n].copy();m.translation.x+=dx;m.translation.z+=dz;bpy.data.objects[n].matrix_world=m
 bpy.context.view_layer.update();items=[]
 for n in names:
  for fixed in obs:
   if overlap(bpy.data.objects[n],bpy.data.objects[fixed]):
    v=intersection(bpy.data.objects[n],bpy.data.objects[fixed])
    if v>1e-5:items.append({'part':n,'fixed':fixed,'intersection_mm3':v})
 row={'dx_mm':dx,'dz_mm':dz,'nonzero_pairs':items,'sum_pair_volume_mm3':sum(r['intersection_mm3']for r in items)};out['trials'].append(row);print(dx,dz,row['sum_pair_volume_mm3'],flush=True)
 if best is None or row['sum_pair_volume_mm3']<best['sum_pair_volume_mm3']:best=row
 if not items:break
for n in names:
 m=poses[n].copy();m.translation.x+=best['dx_mm'];m.translation.z+=best['dz_mm'];bpy.data.objects[n].matrix_world=m
bpy.context.view_layer.update();out['best']=best
bpy.ops.wm.save_as_mainfile(filepath=str(folder/'P06c_髋支承局部空间候选_未验连接.blend'));out['candidate_sha256']=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
(folder/'P06c_髋支承局部布置结果.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
