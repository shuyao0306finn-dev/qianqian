from pathlib import Path
import numpy as np
exec(Path('P850.py').read_text(encoding='utf-8-sig').replace('P801','P880').replace('assert len(mov)==21 and len(fixed)==65','assert len(mov)>21').split('hits={}')[0])
r={}
for i in (2,3):
 a=D['P289_'+str(i+3)]
 for t in np.arange(-9,9.01,.25):
  hs[i].rotation_quaternion=qs[i]@Quaternion((0,0,1),math.radians(t));bpy.context.view_layer.update()
  for o in (a,D['P20_PTK_%d_BODY'%i]):
   z=tree(o)
   for b in fixed:
    if cache[b].overlap(z):r.setdefault(o.name+'/'+b.name,[]).append(t)
Path('P1122.json').write_text(json.dumps({n:[min(v),max(v)]for n,v in r.items()}))
