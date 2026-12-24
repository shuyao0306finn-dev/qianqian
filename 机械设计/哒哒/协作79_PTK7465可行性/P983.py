from pathlib import Path
exec(Path('P915.py').read_text(encoding='utf-8-sig').split("move('motor'")[0].replace('P915','P983'))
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
def tf(a,L=7.95):
 c=Vector((0,-18.44122,52.45))
 w=math.radians(a)
 d=Vector((0,math.sin(w),1-math.cos(w)))*L/w if w else Vector((0,L,0))
 return Matrix.Translation(c+d)@Matrix.Rotation(w,4,'X')@Matrix.Translation(-c-Vector((0,L,0)))
for a in [j*.5 for j in range(141)]:
 q=tf(a)
 h=transmove(m,q)
 if h:print(a,h)
