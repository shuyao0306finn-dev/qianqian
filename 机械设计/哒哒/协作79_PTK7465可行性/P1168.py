from pathlib import Path
exec(Path('P1147.py').read_text(encoding='utf-8-sig').split("base=D")[0])
for i,n in enumerate(['P289_0','P340_Arc','P289_5','P289_6']):
 o=D[n]
 if i<2:
  w=D['A82_Bridge'+str(i)]
  b=bmesh.new();b.from_mesh(w.data);b.transform(w.matrix_world);union(o,b)
  bpy.data.objects.remove(w,do_unlink=True)
 for d in [10,13]:
  a=D[f'A82_Tie{i}_{d}']
  x,y,z=np.mean([list(a.matrix_world@v.co)for v in a.data.vertices],0)
  h=tree(o).ray_cast((x+1.15,y,78),(0,0,-1),11)[0]
  print(i,d,x,y,z,h)
  if i<2:union(o,cyl((x,y,69),.88,4.8),'DIFFERENCE')
  a.matrix_world=Matrix.Translation((0,0,(69.94 if i<2 else 70.275)+.47-z))@a.matrix_world
  arm=D[f'A82_Drive{i}_1'];union(arm,cyl((x,y,66.44),.85,4.5),'DIFFERENCE')
  make(cyl((x,y,(65.1+(69.94 if i<2 else 70.275))/2),.79,(69.94 if i<2 else 70.275)-65.1),f'TestPin_{i}_{d}',o.parent,(.5,.5,.5,1))
 print(n,assess(o)[0],len(assess(o)[1]))
s.name='P1168 | 试孔定位'
bpy.ops.wm.save_as_mainfile(filepath=str(Path.cwd()/'P1168_转臂试孔自验.blend'),compress=True)
