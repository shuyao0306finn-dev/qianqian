from pathlib import Path
exec(Path("P1071.py").read_text(encoding='utf-8-sig').split("r={}")[0])
from mathutils import Quaternion
r={}
for i,n in enumerate(['P289_0','P340_Arc','P289_5','P289_6']):
 o=D[n];H=o.parent;q=H.rotation_quaternion.copy()
 rods={f'{j}_{e}':BVHTree.FromBMesh(cyl((*slot(j,e),85),2.002,56.8)) for j in range(4) for e in (-1,1)}
 for a in range(-10,11):
  H.rotation_quaternion=q@Quaternion((0,0,1),math.radians(a/2));bpy.context.view_layer.update()
  t=tree(o);v=t.overlap(ts['P300_Joined'])
  pts=np.array([tuple(o.matrix_world@o.data.vertices[k].co)for f in set(x[0]for x in v)for k in o.data.polygons[f].vertices])
  rr=[len(v),[k for k,b in rods.items()if b.overlap(t)],([pts.min(0).tolist(),pts.max(0).tolist()] if len(v)else [])]
  r[f'{i}_{a}']=rr
  if a in (-10,0,10):print(i,a,rr[:2],rr[2] if a==0 else '')
 H.rotation_quaternion=q
put('P1140',r)
