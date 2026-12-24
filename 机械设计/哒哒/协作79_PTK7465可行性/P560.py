from pathlib import Path
s=Path('P542.py').read_text(encoding='utf-8-sig').replace("['536','537_0.0001']","['536']").replace('P542','P560').replace('[0,.00005,.0002]','[.00005,.0002,.0005,.001,.002,.005]')
s=s.replace("   c=b.copy()","""   c=old.copy()
   bmesh.ops.dissolve_limit(c,angle_limit=.0001,verts=list(c.verts),edges=list(c.edges),delimit={'MATERIAL'})
   bmesh.ops.triangulate(c,faces=[f for f in c.faces if len(f.verts)>3],ngon_method='BEAUTY')
""").replace("dist=tol)","dist=tol)\n    bmesh.ops.remove_doubles(c,verts=list(c.verts),dist=tol*.1)")
exec(s)
