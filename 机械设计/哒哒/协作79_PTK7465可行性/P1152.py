from pathlib import Path
exec(Path('P1147.py').read_text(encoding='utf-8-sig').split("base=D")[0])
ar=['P289_0','P340_Arc','P289_5','P289_6'];m={}
for k in ar+['P300_Joined']:
 o=D[k];m[k]=assess(o);print(k,m[k][0],len(m[k][1]))
put('P1152mesh',m)
exec(Path("P1134.py").read_text(encoding="utf-8-sig").replace('P1134','P1152tools'))
exec(Path("P1110.py").read_text(encoding="utf-8-sig").split('from pathlib import Path')[1].replace("'P289_5','P289_6'","'P289_5','P289_6','P289_0','P340_Arc','P300'").replace("P1110mesh","P1152geo"))
obs2={k:t for k,t in ts.items()if k.startswith(('P300','A82_Post'))};res={}
for i,n in enumerate(ar):
 for k in [n]+[o.name for o in obs if o.name.startswith(('A82_Hip'+str(i),'A82_Drive'+str(i),'A82_Bridge'+str(i),'P20_PTK_'+str(i)))]:
  o=D[k];b=bmesh.new();b.from_mesh(o.data);b.transform(o.matrix_world)
  for j in range(146):
   t=BVHTree.FromBMesh(b)
   for p,v in obs2.items():
    if v.overlap(t):res.setdefault(k+'/'+p,[]).append(j*.25)
   b.transform(Matrix.Translation((0,0,.25)))
  b.free()
put("P1152",res);print({k:[min(v),max(v)]for k,v in res.items()})
