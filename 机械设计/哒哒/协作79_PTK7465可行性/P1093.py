from pathlib import Path
exec(Path("P1071.py").read_text(encoding="utf-8-sig").split("r={}")[0])
rdframes=rd('P1050time')['frames'];r={}
for i in [2,3]:
 x,y=slot(i,1);trials=[]
 for dx in np.arange(3.5,9.1,.5):
  for dy in [-5,-3,-1,0,2]:
   xx=x+dx*np.sign(x);yy=y+dy
   p=ts["P300_Joined"].ray_cast((xx,yy,51),(0,0,-1),32)[0]
   if not p:continue
   b=cyl((xx,yy,(p.z+51)/2),1.6,51-p.z+.8)
   v=Vector((xx-x,dy,0))
   c=box(((xx+x)/2,(yy+y)/2,50.4),(v.length+3.1,3.35,3.75),math.atan2(dy,xx-x))
   if any(not k.startswith(('P300','A82_Bolt','A82_Post'))for k in hits(b)+hits(c)):continue
   trials.append((dx,dy,BVHTree.FromBMesh(b),BVHTree.FromBMesh(c)))
 for k in range(0,313,3):
  f=rdframes[k];s.frame_set(int(f),subframe=f-int(f))
  o=D['P316_Rear_'+str(i)];b=bmesh.new();b.from_mesh(o.data);b.transform(D['P20_BodyPose'].matrix_world.inverted()@o.matrix_world);t=BVHTree.FromBMesh(b);b.free()
  trials=[a for a in trials if not (a[2].overlap(t) or a[3].overlap(t))]
 r[i]=[a[:2]for a in trials]
 s.frame_set(1)
put('P1093',r)
