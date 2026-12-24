from pathlib import Path
exec(Path('P530.py').read_text(encoding='utf-8-sig').split("out={}")[0])
from mathutils.kdtree import KDTree
out={}
for tol in ['0.0001','0.001','0.005','0.01']:
 for n,d in json.loads(Path('P537_'+tol+'.json').read_text()).items():
  if n in out and out[n][-1][-1]:continue
  o=bpy.data.objects[n]
  m=bpy.data.meshes.new(n+'_clean');m.from_pydata(d['v'],[],d['f']);m.update()
  b=bmesh.new();b.from_mesh(m)
  for eps in [0,0.00005,.0002,.001]:
   c=b.copy()
   if eps:
    bmesh.ops.remove_doubles(c,verts=list(c.verts),dist=eps)
    bmesh.ops.triangulate(c,faces=[f for f in c.faces if len(f.verts)>3])
    c.normal_update()
   v=measure(c);w=c.copy();w.transform(o.matrix_world);u=measure(w);w.free()
   ok=all(not any(k[l] for l in ['short','zero','open','winding','selfhits']) for k in [u,v])
   out.setdefault(n,[]).append([tol,eps,v,u,ok])
   if ok:
    c.to_mesh(m);m.update()
    kd=KDTree(len(o.data.polygons))
    for f in o.data.polygons:kd.insert(f.center,f.index)
    kd.balance()
    for mat in o.data.materials:m.materials.append(mat)
    for f in m.polygons:
     p=o.data.polygons[kd.find(f.center)[1]];f.material_index=p.material_index;f.use_smooth=p.use_smooth
    o.data=m;c.free();break
   c.free()
  b.free()
  Path('P539.json').write_text(json.dumps(out))
bpy.ops.wm.save_as_mainfile(filepath=bpy.path.abspath('//P539_先抬再迈与装配清理.blend'),compress=True)
