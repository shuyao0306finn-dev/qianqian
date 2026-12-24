from pathlib import Path
exec(Path("P1071.py").read_text(encoding='utf-8-sig').split("r={}")[0])
r={}
for i,n in enumerate(['P289_0','P340_Arc','P289_5','P289_6']):
 o=D[n]
 for dz in [.3,.6,1,2,3,4,5,6,8,10,15,20]:
  b=bmesh.new();b.from_mesh(o.data);b.transform(Matrix.Translation((0,0,dz))@o.matrix_world)
  r[f'{i}_{dz}']=[a for a in hits(b) if not a.startswith(('S71','A82_Slack','A82_JR','A82_Aux','E0','E1','P278','C71','F71')) and D[a].parent==D['P20_BodyPose']];b.free()
put('P1136',r)
