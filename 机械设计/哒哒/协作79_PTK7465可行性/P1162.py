from pathlib import Path
exec(Path('P1071.py').read_text(encoding='utf-8-sig').split('r={}')[0])
r={}
for i,n in enumerate(['P289_0','P340_Arc','P289_5','P289_6']):
 group=[D[f'A82_Hip{i}_{k}']for k in range(4)]+[D[f'A82_Drive{i}_{k}']for k in range(2)]
 fixed=[ts[n]]+([ts[f'A82_Bridge{i}']]if i<2 else [])
 r[i]={}
 for deg in range(0,360,15):
  u=Vector((math.cos(math.radians(deg)),math.sin(math.radians(deg)),0))
  for j in range(0,201):
   bad=False
   for o in group:
    b=bmesh.new();b.from_mesh(o.data);b.transform(Matrix.Translation(u*(j*.25))@o.matrix_world);t=BVHTree.FromBMesh(b);b.free()
    if any(t.overlap(t0) for t0 in fixed):bad=o.name;break
   if bad:break
  r[i][deg]=[j*.25,bad]
 put('P1162',r)
 print(i,[k for k,v in r[i].items() if not v[1]])

