from pathlib import Path
import bpy,bmesh,json,math,hashlib
from mathutils import Vector,Matrix
folder=Path(__file__).resolve().parent
exec(compile((folder/'P38_上腿固定电机筛查.py').read_text(encoding='utf8').split('result=[]')[0],'own38','exec'))
folder=Path(__file__).resolve().parent
o=objects['P20_PTK_3_BODY'];base=o.matrix_world.copy();trials=[]
for x,y,z in [(x,y,z)for x in [41,43]for y in [29,31,33]for z in [44,46,48,50,52]]:
 q=Vector((x,y,z));Y=Vector((1,0,0));X=Vector((0,1,0));Z=X.cross(Y);M=Matrix(((X.x,Y.x,Z.x,0),(X.y,Y.y,Z.y,0),(X.z,Y.z,Z.z,0),(0,0,0,1)));M.translation=q-Y*26.6;o.matrix_world=M;bpy.context.view_layer.update();ob=bounds(o);bm=bmworld(o);tree=BVHTree.FromBMesh(bm);bm.free();crosses={n:len(tree.overlap(trees[n]))for n in fixed if overlaps(ob,bb[n])};trials.append({'q_mm':list(q),'matrix':[list(r)for r in M],'surface_crossings':crosses,'rank':sum(crosses.values())})
for row in sorted(trials,key=lambda r:r['rank'])[:12]:
 o.matrix_world=Matrix(row['matrix']);bpy.context.view_layer.update();ob=bounds(o);hits=[]
 for n in fixed:
  if overlaps(ob,bb[n]):
   v=exact(o,objects[n])
   if v>.001:hits.append({'fixed':n,'mm3':v})
 row['exact_hits']=hits;print('CANDIDATE',row['q_mm'],hits,flush=True)
o.matrix_world=base
(folder/'P43_后膝上移结果.json').write_text(json.dumps({'source_model_sha256':sha,'scope':'30 rear+X upper-fixed motor positions,12 exact checks. Static packaging search only; knee axes change and old gait is invalid. Not whole leg or procurement acceptance.','trials':trials},ensure_ascii=False,indent=2),encoding='utf8')
