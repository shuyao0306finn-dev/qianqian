from pathlib import Path
exec(Path("P530.py").read_text(encoding='utf-8-sig').split("out={}")[0])
from mathutils import Vector
import numpy as np
def dev(a,b):
 tree=BVHTree.FromBMesh(b)
 pts=[v.co for v in a.verts]+[f.calc_center_median()for f in a.faces]
 return max(tree.find_nearest(p)[3]for p in pts)
def topology(b):return len(b.verts)-len(b.edges)+len(b.faces)
out={}
for src in ['0.0001','0.0005','0.001','0.002','0.005','0.01']:
 path=Path('P597_'+src+'.json')
 if not path.exists():continue
 for n,d in json.loads(path.read_text()).items():
  if n in out and out[n][-1]['pass']:continue
  o=bpy.data.objects[n];old=bmesh.new();old.from_mesh(o.data)
  m=bpy.data.meshes.new(n+'_repair');m.from_pydata(d['v'],[],d['f']);m.update()
  b=bmesh.new();b.from_mesh(m)
  for tol in [0]:
   c=b.copy()
   if tol:
    bmesh.ops.dissolve_degenerate(c,edges=list(c.edges),dist=tol)
    bmesh.ops.triangulate(c,faces=[f for f in c.faces if len(f.verts)>3])
    c.normal_update()
   v=measure(c);w=c.copy();w.transform(o.matrix_world);u=measure(w);w.free()
   diff=max(dev(c,old),dev(old,c));dv=abs(v['vol']-old.calc_volume(signed=True))
   ok=all(not any(k[l] for l in ['short','zero','open','winding','selfhits']) for k in [u,v]) and topology(c)==topology(old) and diff<.02 and dv<.2
   out.setdefault(n,[]).append(dict(source=src,tol=tol,local=v,world=u,diff=diff,dv=dv,euler=[topology(c),topology(old)],**{'pass':ok}))
   if ok:
    c.to_mesh(m);m.update()
    old.faces.ensure_lookup_table();tree=BVHTree.FromBMesh(old)
    for mat in o.data.materials:m.materials.append(mat)
    for f in m.polygons:
     p=old.faces[tree.find_nearest(f.center)[2]];f.material_index=p.material_index;f.use_smooth=p.smooth
    o.data=m;c.free();break
   c.free()
  b.free();old.free()
  Path('P598.json').write_text(json.dumps(out))
bpy.ops.wm.save_as_mainfile(filepath=bpy.path.abspath('//P598_四足分段卸载工程核查.blend'),compress=True)

