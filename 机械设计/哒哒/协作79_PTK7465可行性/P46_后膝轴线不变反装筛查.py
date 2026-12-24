from pathlib import Path
import bpy,bmesh,json,math
from mathutils import Vector,Matrix,Quaternion
folder=Path(__file__).resolve().parent
exec(compile((folder/'P38_上腿固定电机筛查.py').read_text(encoding='utf8').split('result=[]')[0],'own38','exec'))
folder=Path(__file__).resolve().parent
fixed += [f'P20_Foot_{i}'for i in range(4)]
for n in fixed:
 bm=bmworld(objects[n]);trees[n]=BVHTree.FromBMesh(bm);bm.free();bb[n]=bounds(objects[n])
out=[];selected=[]
for i in [2,3]:
 o=objects[f'P20_PTK_{i}_BODY'];base=o.matrix_world.copy();sh=objects[f'P20_PTK_{i}_SHAFT'];shbase=sh.matrix_world.copy();q=objects[f'P20_Knee_{i}'].matrix_world.translation.copy();Y=-base.col[1].xyz.normalized();X=base.col[0].xyz.normalized();rows=[]
 for clock in range(0,360,15):
  xx=Quaternion(Y,math.radians(clock))@X;zz=xx.cross(Y).normalized();M=Matrix(((xx.x,Y.x,zz.x,0),(xx.y,Y.y,zz.y,0),(xx.z,Y.z,zz.z,0),(0,0,0,1)));M.translation=q-Y*26.6;o.matrix_world=M;bpy.context.view_layer.update();ob=bounds(o);bm=bmworld(o);tree=BVHTree.FromBMesh(bm);bm.free();crosses={n:len(tree.overlap(trees[n]))for n in fixed if overlaps(ob,bb[n])};rows.append({'clock_deg':clock,'matrix':[list(r)for r in M],'rank':sum(crosses.values())})
 for row in sorted(rows,key=lambda r:r['rank'])[:4]:
  o.matrix_world=Matrix(row['matrix']);bpy.context.view_layer.update();ob=bounds(o);hits=[]
  for n in fixed:
   if overlaps(ob,bb[n]):
    v=exact(o,objects[n])
    if v>.001:hits.append({'fixed':n,'mm3':v})
  row['hits']=hits;print('CHECK',i,row['clock_deg'],hits,flush=True)
 found=next((r for r in rows if 'hits'in r and not r['hits']),None)
 if found:
  M=Matrix(found['matrix']);hp=objects[f'P20_Hip_{i}'];sh.parent=hp;sh.matrix_world=M@base.inverted()@shbase;o.parent=hp;o.matrix_world=M;selected.append({'leg':i,**found})
 else:o.matrix_world=base
 out.append({'leg':i,'rows':rows})
report={'source_sha256':sha,'scope':'Reversed shaft direction on same rear knee line; upper-fixed body. Static body vs listed protected central/E/MG/4feet only. Does not close real linkage/OEM horn or gait.','legs':out,'selected':selected}
if len(selected)==2:
 file=folder/'P46_四膝本体局部容纳_未闭合连接.blend';bpy.ops.wm.save_as_mainfile(filepath=str(file));report['candidate_sha256']=hashlib.sha256(file.read_bytes()).hexdigest()
(folder/'P46_后膝反装结果.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
