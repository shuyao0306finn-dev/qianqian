from pathlib import Path
exec(Path('P915.py').read_text(encoding='utf-8-sig').split("move('motor'")[0].replace('P915','P981'))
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
from mathutils.bvhtree import BVHTree
pack=m+[e];orig={o:o.matrix_world.copy()for o in pack};start=set(removed)
for z,angle in [(1,35),(1,42),(1,48),(1,55),(1,60),(1,65),(1,70),(2,75),(3,80)]:
 removed=set(start);out={}
 for o in pack:o.matrix_world=tf(z,angle)@orig[o]
 bpy.context.view_layer.update()
 for o in pack:base[o]=geo(o);bb[o]=box(o)
 probe('DFR_logic');drop('F71_DFR_logic')
 move('cap',pick('C71_DFR_logic'),(0,0,42),.4)
 drop('C71_DFR_logic');l=pick('E16_DFR0753_logic')
 move('L1',l,(0,0,10),.5)
 move('L2',l,(0,2,0),.25,(0,0,10))
 move('L3',l,(0,0,52),.5,(0,2,10))
 print(z,angle,[o for o in out.items() if o[1]])
