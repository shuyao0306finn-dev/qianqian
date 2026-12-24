from pathlib import Path
exec(Path('P893.py').read_text(encoding='utf-8-sig').split('auditdata={}')[0])
r={}
for name in ['P289_0','P340_Arc']:
 o=D[name];m=o.data;m.calc_loop_triangles()
 r[name]=dict(vertices=[list(o.matrix_world@v.co)for v in m.vertices],faces=[list(t.vertices)for t in m.loop_triangles])
Path("P990.json").write_text(json.dumps(r))
