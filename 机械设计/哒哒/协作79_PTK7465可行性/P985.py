from pathlib import Path
exec(Path('P915.py').read_text(encoding='utf-8-sig').split("move('motor'")[0].replace('P915','P985'))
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
import numpy as np
wire=json.loads(Path('P980wire.json').read_text())
def traj(a,b,L=7.95):
 c=Vector((0,-18.44122,52.45));t=np.linspace(0,1,65)
 w=np.radians(a)*t+b*np.sin(t*np.pi)
 wm=(w[:-1]+w[1:])*.5
 y=np.r_[0,np.cumsum(np.cos(wm))*L/64];z=np.r_[0,np.cumsum(np.sin(wm))*L/64]
 d=Vector((0,y[-1],z[-1]))
 q=Matrix.Translation(c+d)@Matrix.Rotation(math.radians(a),4,'X')@Matrix.Translation(-c-Vector((0,L,0)))
 return q,y,z,w
for o in pick("P275"):
 a=np.array([list(o.matrix_world@v.co)for v in o.data.vertices]).reshape(-1,32,3)
 print(o.name,a.mean(1)[[0,15,16,-1]],a[15,:2])
drop("P275")
for a in [0,1,2,2.5,3,3.5,4,4.5,5,6,7,8,10,15,20,30,40,50,60,65,70]:
 vals=[]
 for b in np.arange(0,.51,.05):
  if (np.radians(a)+np.pi*b)/7.95>.2:continue
  if not transmove(pick('E16_DFR0753_motor'),traj(a,b)[0]):vals.append(round(float(b),2))
 print(a,vals)
