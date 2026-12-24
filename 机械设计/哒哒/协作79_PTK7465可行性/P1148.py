from pathlib import Path
exec(Path('P1071.py').read_text(encoding='utf-8-sig').split('r={}')[0])
o=D['P289_6'];tr=ts['P300_Joined']
for j in [1,2,4,8,12,16,20,26,32,60,70]:
 b=bmesh.new();b.from_mesh(o.data);b.transform(Matrix.Translation((0,0,j*.25))@o.matrix_world);b.faces.ensure_lookup_table()
 p=[]
 for a,c in BVHTree.FromBMesh(b).overlap(tr):
  for e in b.faces[a].edges:
   u,w=[v.co for v in e.verts];h=tr.ray_cast(u,w-u,(w-u).length)[0]
   if h:p.append(tuple(h))
 if p:
  for sub in [np.array([v for v in p if v[1]>25]),np.array([v for v in p if v[1]<=25])]:
   if len(sub):print(j,sub.min(0).round(2),sub.max(0).round(2))
 b.free()
