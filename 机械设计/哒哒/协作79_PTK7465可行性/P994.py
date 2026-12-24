from pathlib import Path
exec(Path("P893.py").read_text(encoding="utf-8-sig").split("auditdata={}")[0])
orig=Path("P758.py").read_text(encoding="utf-8-sig")
g=orig[orig.index(" for j in range(N):"):orig.index("Path('P758.json'")]
g=g.replace('1.68-.18*u','radius')
data={};md={}
for i,name in enumerate(['P289_0','P340_Arc']):
 o=D[name];old=geo(o)
 v=[];faces=[];N=32;M=36
 for k in range(M+1):
  u=k/M
  if i==0:
   y=-24.55-u*12.65;x=72.366-.552*(y+28.01);z=50.287-.361*(y+28.01)
   top=z+.89;bot=z-7.45+4.6*u**4;radius=1.84-.22*u
  else:
   y=-25.53-u*14.42;x=-69.39+.169*(y+19.35);z=49.2-.103*(y+20)
   top=z+.65;bot=z-6.7+.9*u+2.45*u**9;radius=1.76-.15*u
  j0=i
  exec(g[:g.index('faces+=')].replace('if i:', 'if k:').replace('(i-1)','(k-1)').replace(' for j in range(N):','for j in range(N):',1))
 exec(g[g.index('faces+='):])
 if world['short']:
  b=bmesh.new();b.from_mesh(o.data);bmesh.ops.dissolve_degenerate(b,edges=list(b.edges),dist=.00002);b.normal_update();b.to_mesh(o.data);o.data.update();b.free()
  b=bmesh.new();b.from_mesh(o.data);local=measure(b);b.transform(o.matrix_world);world=measure(b);b.free()
 print(name,world,islands)
 md[name]=[local,world,islands]
 o.data.calc_loop_triangles()
 data[name]=dict(vertices=[list(o.matrix_world@v.co)for v in o.data.vertices],faces=[list(t.vertices)for t in o.data.loop_triangles])
 for p in obs:
  if p!=o and (num:=len(geo(o).overlap(geo(p)))):print('pair',p.name,num)
Path('P994.json').write_text(json.dumps(data))
Path('P994metrics.json').write_text(json.dumps(md))
assert all(not any(v[k] for k in ['short','zero','open','winding','selfhits']) for record in md.values()for v in record[:2])
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.wm.save_as_mainfile(filepath=bpy.path.abspath('//P994_双臂渐变加强_三轮短步.blend'),compress=True)
