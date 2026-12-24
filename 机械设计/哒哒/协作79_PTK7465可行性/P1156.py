from pathlib import Path
exec(Path('P1134.py').read_text(encoding='utf-8-sig').replace('P1134','P1156tools'))
for i,n in enumerate(['P289_0','P340_Arc','P289_5','P289_6']):
 o=D[n];b=bmesh.new();b.from_mesh(o.data);b.transform(o.matrix_world);b.faces.ensure_lookup_table()
 print(i,[(k,len(t.overlap(ts[n])))for k,t in ts.items()if k!=n and D[k].parent==o.parent and t.overlap(ts[n])])
 for a in b.faces:
  if a.calc_area()<1e-10:print('zero',[tuple(u.co) for u in a.verts])
 for k in [f'P20_PTK_{i}_BODY',f'A82_Center{i}']:
  pts=[]
  for a,c in ts[n].overlap(ts[k]):
   for e in b.faces[a].edges:
    u,w=[v.co for v in e.verts];hh=ts[k].ray_cast(u,w-u,(w-u).length)[0]
    if hh:pts.append(tuple(hh))
  if pts:print(k,np.min(pts,0),np.max(pts,0))
 b.free()
print([v for v in r.values() if len(v)>1])
