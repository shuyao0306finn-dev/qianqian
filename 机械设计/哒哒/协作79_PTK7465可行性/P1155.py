from pathlib import Path
exec(Path('P1147.py').read_text(encoding='utf-8-sig').split("base=D")[0])
exec("def trim"+Path('P1150.py').read_text(encoding='utf-8-sig').split('def trim')[1].split('for sig in')[0])
for i in [2,3]:
 x,y,z=hp[i];sig=np.sign(x);o=D['P289_'+str(i+3)]
 a=math.radians(53*sig);rot=Matrix.Translation((x,y,0))@Matrix.Rotation(a,4,'Z')@Matrix.Translation((-x,-y,0))
 for u in obs:
  if u.name.startswith((f'A82_Drive{i}_1',f'A82_Tie{i}_')):u.matrix_world=rot@u.matrix_world
 bpy.context.view_layer.update()
 def pt(d,z):return rot@Vector((x,y-d,z))
 union(o,box(pt(8,69.16),(6.1,15.5,2.23),a))
 for d in [10,13]:union(o,cyl(pt(d,69.15),.88,4.8),'DIFFERENCE')
 union(o,cyl((x,y,30.1),1.816,10.99),'DIFFERENCE')
 trim(o)
 print(o.name,assess(o))
 for u in [o,D[f'A82_Drive{i}_1']]:
  t=tree(u);print(u.name,[k for k,v in ts.items()if k!=u.name and t.overlap(v) and not k.startswith(('A82_Tie','A82_Drive'))])
s.name='P1155 | 后髋转臂与装配验证'
bpy.ops.wm.save_as_mainfile(filepath=str(Path.cwd()/'P1155_后髋转臂与落装.blend'),compress=True)
