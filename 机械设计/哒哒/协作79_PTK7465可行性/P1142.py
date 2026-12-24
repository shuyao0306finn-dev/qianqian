from pathlib import Path
exec(Path('P1071.py').read_text(encoding='utf-8-sig').split('r={}')[0])
for i,n in enumerate(['P289_0','P340_Arc','P289_5','P289_6']):
 o=D[n];x,y,z=hp[i]
 for t in [0,2,3,4,5,6,8,10]:
  tr=ts['P300_Joined']; print(i,t,[round(p.z,2) for a in D['P300_Joined'].data.polygons[:0] for p in []],end=' ')
  for k in range(4):
   p=tr.ray_cast((x+t,y,20),(0,0,1),40)[0] if not k else tr.ray_cast((x+t,y,p.z+.01),(0,0,1),40)[0]
   if p is None:break
   print(round(p.z,2),end=' ')
  print()
 for dz in [.3,3,10,24,35]:
  b=bmesh.new();b.from_mesh(o.data);b.transform(Matrix.Translation((0,0,dz))@o.matrix_world);v=BVHTree.FromBMesh(b).overlap(tr)
  if v:
   b.faces.ensure_lookup_table();pts=np.array([tuple(w.co) for a,c in v for w in b.faces[a].verts]);print(dz,pts.min(0).round(1),pts.max(0).round(1))
  b.free()
