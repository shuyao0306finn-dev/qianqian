import bpy,bmesh,json,math,hashlib
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion
from mathutils.bvhtree import BVHTree
folder=Path(__file__).resolve().parent;scene=bpy.context.scene;objects=bpy.data.objects;scene.frame_set(1)
source=Path(bpy.data.filepath);sha=hashlib.sha256(source.read_bytes()).hexdigest()
def bmworld(o):
 bm=bmesh.new();bm.from_mesh(o.data);bm.transform(o.matrix_world);return bm
def bounds(o):
 p=[o.matrix_world@v.co for v in o.data.vertices];return [[min(v[i]for v in p),max(v[i]for v in p)]for i in range(3)]
def overlaps(a,b):return all(min(a[i][1],b[i][1])-max(a[i][0],b[i][0])>1e-5 for i in range(3))
def exact(a,b):
 p=a.copy();p.data=a.data.copy();scene.collection.objects.link(p);p.parent=None;p.matrix_world=a.matrix_world.copy();m=p.modifiers.new('Check','BOOLEAN');m.operation='INTERSECT';m.solver='EXACT';m.use_self=True;m.use_hole_tolerant=True;m.object=b
 ev=p.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh();bm=bmesh.new();bm.from_mesh(me);bm.transform(ev.matrix_world);v=abs(bm.calc_volume());bm.free();ev.to_mesh_clear();bpy.data.objects.remove(p,do_unlink=True);return v
fixed=['01_LowerBelly_Black','S71_UpperShell_InternalSeat_CandidateA','03_Upper_Deck_Tray_Printable']+[o.name for o in objects if o.type=='MESH'and not o.hide_render and(o.name.startswith('E')or o.name.startswith('HW_11_MG90S'))]
trees={};bb={}
for n in fixed:
 bm=bmworld(objects[n]);trees[n]=BVHTree.FromBMesh(bm);bm.free();bb[n]=bounds(objects[n])
result=[]
for i in range(4):
 o=objects[f'P20_PTK_{i}_BODY'];base=o.matrix_world.copy();k=objects[f'P20_Knee_{i}'];q=k.matrix_world.translation.copy();a=k.matrix_world.col[2].xyz.normalized();X=base.col[0].xyz.normalized();Y=-a if i<2 else(base.col[1].xyz.normalized());trials=[]
 for clock in range(0,360,15):
  xx=Quaternion(Y,math.radians(clock))@X;xx=(xx-Y*xx.dot(Y)).normalized();zz=xx.cross(Y).normalized();M=Matrix(((xx.x,Y.x,zz.x,0),(xx.y,Y.y,zz.y,0),(xx.z,Y.z,zz.z,0),(0,0,0,1)));M.translation=q-Y*26.6;o.matrix_world=M;bpy.context.view_layer.update();ob=bounds(o);bm=bmworld(o);tree=BVHTree.FromBMesh(bm);bm.free()
  crosses={n:len(tree.overlap(trees[n]))for n in fixed if overlaps(ob,bb[n])};trials.append({'clock_deg':clock,'matrix':[list(r)for r in M],'surface_crossings':crosses,'rank':sum(crosses.values())})
 for row in sorted(trials,key=lambda r:r['rank'])[:3]:
  o.matrix_world=Matrix(row['matrix']);bpy.context.view_layer.update();ob=bounds(o);hits=[]
  for n in fixed:
   if not overlaps(ob,bb[n]):continue
   v=exact(o,objects[n])
   if v>.001:hits.append({'fixed':n,'mm3':v})
  row['exact_hits']=hits;row['exact_pair_volume_sum_mm3']=sum(h['mm3']for h in hits);print('LEG',i,'CLOCK',row['clock_deg'],'HITS',hits,flush=True)
 o.matrix_world=base;result.append({'leg':i,'shaft_origin_mm':list(q),'shaft_direction':list(Y),'trials':trials})
out={'source_sha256':sha,'scope':'Motor fixed to upper leg, same output-axis line;24clockings each, BVH ranking then3 exact static candidates/leg. Not exhaustive continuous search, not physical fit or complete load connection.','legs':result}
(folder/'P38_上腿固定电机结果.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
