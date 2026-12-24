from pathlib import Path
exec(Path('P1147.py').read_text(encoding='utf-8-sig').split("base=D")[0])
exec("def trim"+Path('P1150.py').read_text(encoding='utf-8-sig').split('def trim')[1].split('for sig in')[0])
for i,n in enumerate(['P289_0','P340_Arc','P289_5','P289_6']):
 o=D[n];x,y,z=hp[i]
 if i>=2:
  union(o,cyl((x,y,70),2.27,6.8),'DIFFERENCE')
  for d in [10,13]:D[f'A82_Tie{i}_{d}'].location.z+=.03
 h=D[f'P20_PTK_{i}_BODY'];b=bmesh.new();b.from_mesh(h.data);b.transform(h.matrix_world)
 p=np.mean([list(v.co)for v in b.verts],0)
 for v in b.verts:v.co=Vector(p)+(v.co-Vector(p))*1.014
 union(o,b,'DIFFERENCE');trim(o)
 b=bmesh.new();b.from_mesh(o.data);b.transform(o.matrix_world)
 for w in range(3):
  edges=[min(f.edges,key=lambda e:e.calc_length())for f in b.faces if f.calc_area()<1e-9]
  if not edges:break
  bmesh.ops.collapse(b,edges=list(set(edges)))
 b.transform(o.matrix_world.inverted());b.to_mesh(o.data);b.free();o.data.update();bpy.context.view_layer.update()
 print(i,assess(o),len(tree(o).overlap(tree(h))))
s.name='P1158 | 四髋落装与后转臂'
bpy.ops.wm.save_as_mainfile(filepath=str(Path.cwd()/'P1158_四髋落装与后转臂.blend'),compress=True)
