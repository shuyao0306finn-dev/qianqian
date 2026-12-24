from pathlib import Path
exec(Path('P1150.py').read_text(encoding='utf-8-sig').split('exec("r')[0])
for i,n in enumerate(['P289_0','P340_Arc','P289_5','P289_6']):
 x,y,z=hp[i]
 union(base,cyl((x,y,29.64),1.52,5.05),'UNION')
 union(D[n],cyl((x,y,30.1),1.8,11.0),'DIFFERENCE')
 trim(D[n])
trim(base)
for i,a in enumerate(['Aux_OPTION','Slack3','Slack4','Slack7','JR4']):
 dv=Vector([(0,-2.5,.5),(.25,0,0),(3.75,0,.25),(0,0,.5),(1.25,0,-.25)][i])
 for k in ['A82_'+a]+(['A82_卷线示意_'+a[-1]] if a.startswith('Slack') else []):
  o=D[k];o.matrix_world=Matrix.Translation(dv)@o.matrix_world
bpy.context.view_layer.update()
s.name='P1151 | 落装支点与工具通道试验'
bpy.ops.wm.save_as_mainfile(filepath=str(Path.cwd()/'P1151_底腹下轴落装试验.blend'),compress=True)
