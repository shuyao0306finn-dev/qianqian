from pathlib import Path
import bpy,bmesh,json
from mathutils import Matrix,Vector
folder=Path(__file__).resolve().parent;objects=bpy.data.objects;scene=bpy.context.scene;scene.frame_set(1)
d=json.loads((folder/'P38_上腿固定电机结果.json').read_text(encoding='utf8'));row=next(r for r in d['legs'][0]['trials']if 'exact_hits'in r);a=objects['P20_PTK_0_BODY'];b=objects['01_LowerBelly_Black'];base=Matrix(row['matrix']);out=[]
for offset in [0,500]:
 a.matrix_world=Matrix.Translation((offset,0,0))@base;bpy.context.view_layer.update()
 for self_intersections,hole in [(True,True),(False,False)]:
  p=a.copy();p.data=a.data.copy();scene.collection.objects.link(p);p.parent=None;p.matrix_world=a.matrix_world.copy();m=p.modifiers.new('Negative control','BOOLEAN');m.operation='INTERSECT';m.solver='EXACT';m.use_self=self_intersections;m.use_hole_tolerant=hole;m.object=b;bpy.context.view_layer.update();ev=p.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh();bm=bmesh.new();bm.from_mesh(me);bm.transform(ev.matrix_world);pts=[v.co.copy()for v in bm.verts];r={'far_offset_mm':offset,'use_self':self_intersections,'hole_tolerant':hole,'volume_mm3':abs(bm.calc_volume()),'vertices':len(pts),'bbox':[[min(v[i]for v in pts),max(v[i]for v in pts)]for i in range(3)]if pts else None};out.append(r);print(r,flush=True);bm.free();ev.to_mesh_clear();bpy.data.objects.remove(p,do_unlink=True)
(folder/'P41_布尔负对照结果.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
