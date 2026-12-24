from pathlib import Path
import bpy,json
s=bpy.context.scene;s.frame_set(1);out={}
for o in s.objects:
 if o.type=='MESH' and (o.visible_get() or o.name.startswith('Visual')) and (o.name.startswith(('P289_0','P340','P20_PTK_0','P20_PTK_1','HW_11_MG90S_Hip_F','Visual','P300_','S71_'))):
  m=o.data;m.calc_loop_triangles()
  out[o.name]=dict(vertices=[list(o.matrix_world@v.co)for v in m.vertices],faces=[list(t.vertices)for t in m.loop_triangles],parent=o.parent.name if o.parent else '',visible=o.visible_get(),render=not o.hide_render)
Path('P751.json').write_text(json.dumps(out))
