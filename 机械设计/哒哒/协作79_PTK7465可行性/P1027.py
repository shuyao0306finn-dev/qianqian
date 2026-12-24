import bpy,bmesh,json
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from pathlib import Path
s=bpy.context.scene;s.frame_set(1)
def tree(o,v):
 b=bmesh.new();b.from_mesh(o.data);b.transform(o.matrix_world);b.transform(__import__('mathutils').Matrix.Translation(Vector(v)))
 t=BVHTree.FromBMesh(b);b.free();return t
def bb(o):
 p=[o.matrix_world@Vector(v) for v in o.bound_box]
 return [[round(min(x),2),round(max(x),2)] for x in zip(*p)]
obs=[o for o in s.objects if o.type=='MESH']
a=next(o for o in obs if o.name.startswith("E02"));cache={o:tree(o,(0,0,0)) for o in obs if o!=a}
out={}
for y in [0,.25,.5,1,2,4,6,8,10,12,14,16]:
 t=tree(a,(y*.24,y,0));out[y]=[o.name for o in cache if t.overlap(cache[o])]
Path('P1027.json').write_text(json.dumps(dict(probe=out,bb={o.name:bb(o)for o in obs}),ensure_ascii=False))
