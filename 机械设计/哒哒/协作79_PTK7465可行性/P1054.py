from pathlib import Path
import bpy,bmesh,numpy as np,json
from mathutils import Vector,Quaternion,Matrix
from mathutils.bvhtree import BVHTree
s=bpy.context.scene;s.frame_set(1);D=bpy.data.objects
def build(o,m):
 b=bmesh.new();b.from_mesh(o.data);b.transform(m);t=BVHTree.FromBMesh(b);b.free();return t
base=D['P300_Joined'];t=build(base,base.matrix_world)
da=np.load('P1045_v.npz')['da']
data=np.array(json.loads(Path("P1045.json").read_text())['X'])
out={}
for ix in (2,3):
 a=D['P316_Rear_'+str(ix)];k=a.parent;h=k.parent
 qm=k.rotation_quaternion.copy();qh=h.rotation_quaternion.copy()
 assert h.name=='P20_Hip_'+str(ix)
 m0=a.matrix_world.copy()
 def rot(o,q,d):
  m=o.matrix_world;v=m.translation
  return Matrix.Translation(v)@Matrix.Rotation(d,4,m.to_quaternion()@Vector((0,0,1)))@Matrix.Translation(-v)
 xref=data[:313]
 frames=json.loads(Path("P1050time.json").read_text())["frames"]
 ms=[rot(h,qh,x[ix+6])@rot(k,qm,x[ix+10])@m0 for x in xref]
 for f in [60,110,215,284]:
  p=frames[f];s.frame_set(int(p),subframe=p-int(p))
  b=D["P20_BodyPose"].matrix_world.inverted()@a.matrix_world
  assert np.max(abs(np.array(b)-np.array(ms[f])))<.0002
 s.frame_set(1)
 vert=[v.co.copy() for v in a.data.vertices]
 nearest=[10,0,0];hits=[];n=0
 for j,x in enumerate(xref):
  near=[v for v in vert if t.find_nearest(ms[j]@v,2.5)[3] is not None]
  for i in range(5):
   m=rot(h,qh,x[ix+6])@rot(k,qm,x[ix+10]+da[i,j,ix])@m0
   if i:assert max(((m@v)-(ms[j]@v)).length for v in map(Vector,a.bound_box))<1.5
   for v in near:
    d=t.find_nearest(m@v,nearest[0])[3]
    if d is not None and d<nearest[0]:nearest=[d,j,i]
   if i==0 or near:
    n+=1
    if t.overlap(build(a,m)):hits.append([j,i])
 out[ix]=dict(hits=hits,nearest=nearest,checks=n)
 Path('P1054.json').write_text(json.dumps(out))
