from pathlib import Path
import bpy,bmesh,json
from mathutils import Vector,Matrix
folder=Path(__file__).resolve().parent
exec(compile((folder/'P38_上腿固定电机筛查.py').read_text(encoding='utf8').split('result=[]')[0],'own38','exec'))
folder=Path(__file__).resolve().parent
def detail(a,b):
 p=a.copy();p.data=a.data.copy();scene.collection.objects.link(p);p.parent=None;p.matrix_world=a.matrix_world.copy();m=p.modifiers.new('Check','BOOLEAN');m.operation='INTERSECT';m.solver='EXACT';m.use_self=True;m.use_hole_tolerant=True;m.object=b
 ev=p.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh();bm=bmesh.new();bm.from_mesh(me);bm.transform(ev.matrix_world);v=abs(bm.calc_volume());pts=[v.co.copy()for v in bm.verts];box=[[min(p[i]for p in pts),max(p[i]for p in pts)]for i in range(3)]if pts else None;bm.free();ev.to_mesh_clear();bpy.data.objects.remove(p,do_unlink=True);return v,box
rows=[]
for i,sg in [(3,1),(2,-1)]:
 o=objects[f'P20_PTK_{i}_BODY'];base=o.matrix_world.copy()
 for z in [44,45,46,47,48]:
  Y=Vector((sg,0,0));X=Vector((0,1,0));Z=X.cross(Y);M=Matrix(((X.x,Y.x,Z.x,0),(X.y,Y.y,Z.y,0),(X.z,Y.z,Z.z,0),(0,0,0,1)));M.translation=Vector((sg*41,31,z))-Y*26.6;o.matrix_world=M;bpy.context.view_layer.update();ob=bounds(o);hits=[]
  for n in fixed:
   if overlaps(ob,bb[n]):
    v,box=detail(o,objects[n])
    if v>.001:hits.append({'fixed':n,'mm3':v,'intersection_bbox_mm':box})
  row={'leg':i,'q_mm':[sg*41,31,z],'matrix':[list(r)for r in M],'hits':hits};rows.append(row);print('CHECK',i,z,hits,flush=True)
 o.matrix_world=base
(folder/'P45_后膝碰点结果.json').write_text(json.dumps({'source_sha256':sha,'scope':'10 static body poses, exact overlap and intersection locations. Source proxies and missing fixtures remain limitations. No gait/clearance/load acceptance.','rows':rows},ensure_ascii=False,indent=2),encoding='utf8')
