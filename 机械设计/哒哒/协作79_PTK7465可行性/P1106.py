from pathlib import Path
import numpy as np
exec(Path('P850.py').read_text(encoding='utf-8-sig').replace('P801','P880').replace('assert len(mov)==21 and len(fixed)==65','assert len(mov)>21').split('hits={}')[0])
new=[o for o in obs if o.name.startswith('A82_')]
events={};checks=0
for n,xs in [('wave',[x for r in json.loads(Path('P348.json').read_text()) for x in (r['tilt']+[u['pose']for u in r['wave']])]),('lean',np.load('../../../动作研究/迈迈/协作82/lean_1047_1.npz')['X'][:313])]:
 for k,x in enumerate(xs):
  for j,o in enumerate(hs+ks):o.rotation_quaternion=qs[j]@Quaternion((0,0,1),x[j+6])
  bpy.context.view_layer.update();trees=cache.copy()
  for o in mov:bb[o]=box(o)
  for i,a in enumerate(mov):
   for b in fixed+mov[:i]:
    if a.parent==b.parent or not(a in new or b in new or 'P316' in a.name or 'P316' in b.name):continue
    if any(min(u[1],v[1])<max(u[0],v[0])for u,v in zip(bb[a],bb[b])):continue
    for o in (a,b):
     if o not in trees:trees[o]=tree(o)
    checks+=1
    if trees[a].overlap(trees[b]):events.setdefault(n+' '+a.name+'/'+b.name,[]).append(k)
  if k%10==0 or k==len(xs)-1:Path('P1106.json').write_text(json.dumps([n,k,checks,{k:[min(v),max(v),len(v)]for k,v in events.items()}]))
