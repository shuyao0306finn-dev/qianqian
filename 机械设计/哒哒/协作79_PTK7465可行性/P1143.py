from pathlib import Path
exec(Path('P1071.py').read_text(encoding='utf-8-sig').split('r={}')[0])
for i,n in enumerate(['P289_0','P340_Arc','P289_5','P289_6']):
 o=D[n];x,y,z=hp[i]; print(i)
 tr=ts[n]
 for t in [0,1,2,3,4]:
  p=None; print(t,end=' ')
  for k in range(8):
   p=tr.ray_cast((x+t,y,20 if not k else p.z+.01),(0,0,1),75)[0]
   if p is None:break
   print(round(p.z,2),end=' ')
  print()
 for dz in [1,3,6,10,14,20,25,30,40,50]:
  b=bmesh.new();b.from_mesh(o.data);b.transform(Matrix.Translation((0,0,dz))@o.matrix_world);w=[k for k in hits(b) if k.startswith(('A82_Hip','A82_Post','P300','A82_Bolt'))];b.free()
  if w:print(dz,w)
print([o.name for o in s.objects if o.type=='CURVE'][:18])
