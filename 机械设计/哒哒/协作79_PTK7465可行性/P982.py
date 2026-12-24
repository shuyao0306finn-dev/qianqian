from pathlib import Path
exec(Path('P915.py').read_text(encoding='utf-8-sig').split("move('motor'")[0].replace('P915','P982'))
m=pick('E16_DFR0753_motor','P275')
e=pick('E15')[0]
def transmove(objects,trans):
 for o in objects:
  b=bmesh.new();b.from_mesh(o.data);b.transform(trans@o.matrix_world)
  bounds=[(min(a),max(a))for a in zip(*[trans@o.matrix_world@Vector(v)for v in o.bound_box])]
  t=None
  for j in obs:
   if j in objects or j in removed:continue
   if any(min(v[1],w[1])<=max(v[0],w[0])+.00005 for v,w in zip(bounds,bb[j])):continue
   if t is None:t=BVHTree.FromBMesh(b)
   if t.overlap(base[j]):b.free();return [o.name,j.name]
  b.free()
def tf(z,a):
 center=Vector((0,-22.85,50.25))
 return Matrix.Translation(center+Vector((0,0,z)))@Matrix.Rotation(math.radians(a),4,'X')@Matrix.Translation(-center)
for a in (1,2,3,4,5,6,7,8,10,12,16,20,30,45,55,60,65,70):
 valid=[]
 for y in [-.4,-.3,-.2,-.15,-.1,-.05,0,.05,.10,.15,.20,.3,.4]:
  q=Matrix.Translation((0,y,0))@tf(0,a)
  hit=transmove(m,q)
  if not hit:valid.append(y)
 print(a,valid)
