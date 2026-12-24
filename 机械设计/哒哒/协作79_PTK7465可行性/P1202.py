from pathlib import Path
exec(Path('P850.py').read_text(encoding='utf-8-sig').replace('P801','P880').replace('assert len(mov)==21 and len(fixed)==65','assert len(mov)>21').split('hits={}')[0])
import numpy as np
qs=[Quaternion(json.loads(Path('P1112.json').read_text())[o.name])for o in hs+ks]
q=np.vstack([np.load(f)['X'] for f in Path.cwd().glob('P1197_*.npz')])
r={}
for i in [2,3]:
 x=np.degrees(q[:,6+i]);v={}
 for t in np.r_[np.arange(-6.5,6.51,.1),x.min(),x.max(),x.min()-.5,x.max()+.5]:
  hs[i].rotation_quaternion=qs[i]@Quaternion((0,0,1),math.radians(t));bpy.context.view_layer.update()
  for o in [D['P289_'+str(i+3)],D[f'P20_PTK_{i}_BODY']]:
   a=tree(o)
   for b in fixed:
    if a.overlap(cache[b]):v.setdefault(o.name+'/'+b.name,[]).append(t)
 r[i]=[x.min(),x.max(),{k:[min(a),max(a)]for k,a in v.items()}]
 Path('P1202.json').write_text(json.dumps(r))
print(r)
