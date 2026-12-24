from pathlib import Path
import numpy as np
exec(Path('P850.py').read_text(encoding='utf-8-sig').replace('P801','P880').replace('assert len(mov)==21 and len(fixed)==65','assert len(mov)>21').split('hits={}')[0])
targets={i:[o for o in fixed if o.name.startswith(('P300','A82_Post'+str(i),'A82_Hip'+str(i),'A82_Slack','A82_JR'))]for i in (2,3)}
r={}
for f in sorted(Path('../../../动作研究/迈迈/协作82').glob('lean*.npz')):
 X=np.load(f)['X'];rr={}
 print(f,np.max(abs(X[312:624,6:]-X[:312,6:])))
 for k,x in enumerate(X[:313]):
  for j in [2,3,6,7]:(hs+ks)[j].rotation_quaternion=qs[j]@Quaternion((0,0,1),x[j+6])
  bpy.context.view_layer.update()
  for i in [2,3]:
   a=D['P316_Rear_'+str(i)]
   t=tree(a)
   for o in targets[i]:
    if t.overlap(cache[o]):rr.setdefault(str(i)+o.name,[]).append(k)
 r[f.stem]=rr
 Path('P1087.json').write_text(json.dumps(r))
