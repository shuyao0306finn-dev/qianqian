from pathlib import Path
import json,bpy,bmesh,math,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
s=bpy.context.scene;s.frame_set(1)
def tree(o):
 b=bmesh.new();b.from_mesh(o.data);b.transform(o.matrix_world);t=BVHTree.FromBMesh(b);b.free();return t
names=[''];out=np.zeros((481,401,191),np.uint8);log={}
obs=[o for o in s.objects if o.type=='MESH' and not o.name.startswith(('Studio','Visual'))]
for i,o in enumerate(obs,1):
 names.append(o.name);t=tree(o)
 p=np.array([list(o.matrix_world@Vector(v))for v in o.bound_box])
 lo=np.ceil((p.min(0)+[120,100,0])*2).astype(int);hi=np.floor((p.max(0)+[120,100,0])*2).astype(int)
 for x in range(max(0,lo[0]),min(481,hi[0]+1)):
  for y in range(max(0,lo[1]),min(401,hi[1]+1)):
   z=-1.;last=None
   for k in range(70):
    a,b,idx,dist=t.ray_cast((x*.5-119.99983,y*.5-99.99961,z),(0,0,1),100.)
    if a is None:break
    if b.z<0:last=a.z
    if b.z>0 and last!=None:
     out[x,y,max(0,math.ceil(last*2)):math.floor(a.z*2)+1]=i;last=None
    z=a.z+.0004
 log[o.name]=i
np.savez_compressed('P1064.npz',vol=out,names=names)
Path("P1064.json").write_text(json.dumps(log))
