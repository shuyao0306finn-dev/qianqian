from pathlib import Path
s0=Path('P530.py').read_text(encoding='utf-8-sig')
exec(s0.split('out={}')[0])
out={}
for o in s.objects:
 if not o.visible_get() or o.type!='MESH' or not o.name.startswith(('P289','P170','P340','P316','P297','P300','S71','P278','C71')):continue
 b=bmesh.new();b.from_mesh(o.data);before=measure(b);orig=b.calc_volume(signed=True)
 trials=[]
 for tol in [0,.0001,.0005,.001,.002,.005,.01]:
  c=b.copy()
  if tol:
   bmesh.ops.dissolve_degenerate(c,edges=list(c.edges),dist=tol)
   bmesh.ops.remove_doubles(c,verts=list(c.verts),dist=tol*.1)
   bmesh.ops.triangulate(c,faces=[f for f in c.faces if len(f.verts)>3])
   c.normal_update()
  a=measure(c);w=c.copy();w.transform(o.matrix_world);v=measure(w);w.free()
  ok=all(not any(m[k] for k in ['short','zero','open','winding','selfhits']) for m in [a,v]) and abs(a['vol']-orig)<.02
  trials.append([tol,a,v,ok])
  if ok:
   if tol:
    o.data=o.data.copy();c.to_mesh(o.data);o.data.update()
   c.free();break
  c.free()
 b.free();out[o.name]=trials
 Path('P532.json').write_text(json.dumps(out))
bpy.ops.wm.save_as_mainfile(filepath=bpy.path.abspath('//P532_先抬再迈装配网格复核.blend'),compress=True)
