from pathlib import Path
exec(Path('P1071.py').read_text(encoding='utf-8-sig').split('r={}')[0])
from mathutils import Quaternion
res={}
for i in (2,3):
 h=D[f'P20_Hip_{i}'];q=h.rotation_quaternion.copy();h.animation_data_clear()
 rod=BVHTree.FromBMesh(cyl((*slot(i,-1),85),2.002,56.8))
 for a in range(-45,46):
  h.rotation_quaternion=q@Quaternion((0,0,1),math.radians(a));bpy.context.view_layer.update()
  bad=[]
  for o in obs:
   if o.parent!=h or 'PTK' in o.name:continue
   t=tree(o)
   if rod.overlap(t):bad.append('tool/'+o.name)
   for k,v in ts.items():
    if k.startswith(('P300','A82_Post','A82_Hip','A82_Bolt')) and t.overlap(v) and not k.endswith('_3'):bad.append(o.name+'/'+k)
  res[str((i,a))]=bad
 h.rotation_quaternion=q
 print(i,[a for a in range(-45,46)if not res[str((i,a))]],res[str((i,20))])
put('P1153',res)
for o in obs:
 if o.name.startswith('A82_Post'):print(o.name, bool(ts[o.name].overlap(ts['P300_Joined'])))
 if o.name.startswith(('A82_Drive2','A82_Tie2','A82_Bridge2')):
  p=np.array([tuple(o.matrix_world@v.co) for v in o.data.vertices]);print(o.name,p.min(0),p.max(0))
