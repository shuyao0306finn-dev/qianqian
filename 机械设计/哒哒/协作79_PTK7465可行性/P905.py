from pathlib import Path
exec(Path('P893.py').read_text(encoding='utf-8-sig').split('auditdata={}')[0])
for o in obs:
 if o.name.startswith(('P300','P289_5','P289_6')):
  for d in [.0001,.0005,.001,.005,.01,.02]:
   b=bmesh.new();b.from_mesh(o.data);b.transform(o.matrix_world)
   bmesh.ops.dissolve_degenerate(b,dist=d,edges=list(b.edges));b.normal_update();r=measure(b)
   print(o.name,d,*(r[k]for k in ('open','zero','short','selfhits','vol')));b.free()
