import bpy,bmesh
from mathutils.bvhtree import BVHTree
for i in [2,3]:
 o=bpy.data.objects['P316_Rear_'+str(i)];b=bmesh.new();b.from_mesh(o.data);b.transform(o.matrix_world);b.faces.ensure_lookup_table();b.faces.index_update()
 t=BVHTree.FromBMesh(b)
 for a,c in t.overlap(t):
  if a<c and not set(b.faces[a].verts)&set(b.faces[c].verts):print('hit',a,c,[tuple(round(v,2) for v in f.calc_center_median()) for f in (b.faces[a],b.faces[c])])
