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

X=np.load('../../../动作研究/迈迈/协作82/lean_1047_1.npz')['X']
r={}
for mm in [0,.5,1,1.5,2,2.5]:
 s.frame_set(1)
 for j,o in enumerate(hs+ks):o.rotation_quaternion=qs[j]
 bpy.context.view_layer.update()
 old=[D['P316_Rear_'+str(i)].data.copy() for i in [2,3]]
 if mm:relieve(mm)
 res=[]
 for k in [68,102,222,241,253]:
  for j,o in enumerate(hs+ks):o.rotation_quaternion=qs[j]@Quaternion((0,0,1),X[k,j+6])
  bpy.context.view_layer.update()
  res.append([len(tree(D["P316_Rear_"+str(i)]).overlap(cache[D["P300_Joined"]])) for i in [2,3]])
 r[mm]=res
 for i in [2,3]:D["P316_Rear_"+str(i)].data=old[i-2]
Path("P1079.json").write_text(json.dumps(r))
