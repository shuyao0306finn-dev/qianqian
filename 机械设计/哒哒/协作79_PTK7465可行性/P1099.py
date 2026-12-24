from pathlib import Path
exec(Path('P850.py').read_text(encoding='utf-8-sig').replace('P801','P880').replace('assert len(mov)==21 and len(fixed)==65','assert len(mov)>21').split('hits={}')[0])
import numpy as np
for i in (2,3):
 a=D['P289_'+str(i+3)];b=D['A82_Hip%d_0'%i]
 for t in (-6,6):
  hs[i].rotation_quaternion=qs[i]@Quaternion((0,0,1),math.radians(t));bpy.context.view_layer.update()
  p=np.array([list(a.matrix_world@a.data.vertices[u].co)for j,_ in tree(a).overlap(tree(b))for u in a.data.polygons[j].vertices])
  if len(p):print('pair',i,t,p.min(0),p.max(0))

