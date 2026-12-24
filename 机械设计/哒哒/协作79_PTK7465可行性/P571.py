from pathlib import Path
s=Path('P542.py').read_text(encoding='utf-8-sig').replace("['536','537_0.0001']","['536']").replace('P542','P571').replace('[0,.00005,.0002]','[.0002,.0005,.001,.002,.005,.01,.02,.05]')
s=s[:s.index('   c=b.copy()')]+"""   c=old.copy()
   edgeverts={v for e in c.edges if e.calc_length()<.00003 for v in e.verts}
   edgeverts.update(v for f in c.faces if f.calc_area()<1e-9 for v in f.verts)
   initial={v:v.co.copy() for v in edgeverts}
   bmesh.ops.smooth_vert(c,verts=list(edgeverts),factor=tol,use_axis_x=True,use_axis_y=True,use_axis_z=True)
   for vert,pos in initial.items():
    delta=vert.co-pos
    if delta.length>.003:vert.co=pos+delta.normalized()*.003
   c.normal_update()
"""+s[s.index('   v=measure(c)'):]
s=s.replace('diff=max(dev(c,old),dev(old,c))','diff=max((v.co-p).length for v,p in initial.items())').replace('c.to_mesh(m);m.update()', 'c.to_mesh(m);m.update()')
exec(s)
