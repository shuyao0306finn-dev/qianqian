from pathlib import Path
exec(Path('P915.py').read_text(encoding='utf-8-sig').split("move('motor'")[0].replace('P915','P980'))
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
for z in [0,.5,1,2,3,5,7,10,15,20]:
 res=[]
 for j in range(0,101):
  hit=transmove(m+([e]if z>0 else []),tf(z,j*.5))
  if hit:res=[j*.5,hit];break
 print(z,res)
for o in pick("P275"):
 a=json.loads(o["candidate"]);p=a.pop('centerline')
 print(o.name,a,p[0],p[-1])
Path("P980wire.json").write_text(json.dumps({o.name:json.loads(o["candidate"])for o in pick("P275")}))
