from pathlib import Path
import numpy as np
exec(Path('P850.py').read_text(encoding='utf-8-sig').replace('P801','P880').split('hits={}')[0])
def relieve(mm):
 for i in [2,3]:
  o=D["P316_Rear_"+str(i)]
  m=o.matrix_world.copy();iv=m.inverted()
  for v in o.data.vertices:
   p=m@v.co
   x=abs(p.x)
   def sm(z):z=min(1,max(0,z));return z*z*(3-2*z)
   p.x+=(-1 if i==2 else 1)*(-mm)*sm((x-53)/6)*sm((70-x)/7)*sm((p.y-34)/8)*sm((p.z-19)/10)
   v.co=iv@p
  o.data.update()

relieve(1.15)
ts=cache[D['P300_Joined']]
r={}
for f in sorted(Path('../../../动作研究/迈迈/协作82').glob('lean*.npz')):
 X=np.load(f)['X']
 rr=[[],[]]
 for k,x in enumerate(X[:313]):
  for j in [2,3,6,7]:(hs+ks)[j].rotation_quaternion=qs[j]@Quaternion((0,0,1),x[j+6])
  bpy.context.view_layer.update()
  for i in [2,3]:
   a=D['P316_Rear_'+str(i)]
   if tree(a).overlap(ts):rr[i-2].append(k)
 r[f.stem]=rr
 Path('P1080.json').write_text(json.dumps(r))
