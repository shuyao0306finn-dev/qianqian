from pathlib import Path
exec(Path("P1071.py").read_text(encoding='utf-8-sig').split("r={}")[0])
ts={k:v for k,v in ts.items() if (k=='P300_Joined' or k.startswith('A82_Hip'))}
r={}
for i,n in enumerate(['P289_0','P340_Arc','P289_5','P289_6']):
 o=D[n];r[n]={}
 for a in [-1]:
  u=Vector((math.cos(math.radians(a)),math.sin(math.radians(a)),0))
  for j in range(0,161):
   b=bmesh.new();b.from_mesh(o.data);b.transform(Matrix.Translation(Vector((0,0,-j*.25)))@o.matrix_world)
   bad=hits(b);b.free()
   if bad:break
  r[n][a]=[j*.25,bad]
 print(n,sorted(r[n].items(),key=lambda q:-q[1][0])[:3],flush=True)
put('P1139',r)

