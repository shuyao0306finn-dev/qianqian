from pathlib import Path
exec(Path('P1071.py').read_text(encoding='utf-8-sig').split('r={}')[0])
r={}
for i,n in enumerate(['P289_0','P340_Arc','P289_5','P289_6']):
 o=D[n];tr=ts[n];x,y,z=hp[i];sol=[]
 for a in range(0,360,15):
  u=Vector((math.cos(math.radians(a)),math.sin(math.radians(a)),0))
  for j in range(1,81):
   bad=False
   for k in range(4):
    h=D[f'A82_Hip{i}_{k}'];b=bmesh.new();b.from_mesh(h.data);b.transform(Matrix.Translation(u*(j*.5))@h.matrix_world)
    bad=bool(tr.overlap(BVHTree.FromBMesh(b)));b.free()
    if bad:break
   if bad:break
  if not bad:sol.append(a)
 print(i,sol)
 vv={}
 for j in range(1,81):
  b=bmesh.new();b.from_mesh(o.data);b.transform(Matrix.Translation((0,0,j*.25))@o.matrix_world)
  v=BVHTree.FromBMesh(b).overlap(ts['P300_Joined']);b.faces.ensure_lookup_table()
  if v:
   p=np.array([tuple(w.co) for a,c in v for w in b.faces[a].verts]);vv[j]=[p.min(0).round(2).tolist(),p.max(0).round(2).tolist()]
  b.free()
 r[i]=[sol,vv]
 if i in [0,2]:print({k:v for k,v in vv.items()if k%8==0})
put('P1145',r)
