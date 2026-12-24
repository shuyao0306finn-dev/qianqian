import bpy,bmesh,json
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector
s=bpy.context.scene;s.frame_set(1)
out={}
for o in s.objects:
 if not o.visible_get() or o.type!='MESH' or not o.name.startswith(('P289','P170','P340','P316','P297','P300','S71','P278','C71')):continue
 b=bmesh.new();b.from_mesh(o.data);b.transform(o.matrix_world)
 b.verts.index_update();b.faces.index_update();b.faces.ensure_lookup_table()
 pending=set(b.verts);sizes=[]
 while pending:
  first=pending.pop();front=[first];verts=[first]
  while front:
   w=front.pop()
   for e in w.link_edges:
    v=e.other_vert(w)
    if v in pending:pending.remove(v);front.append(v);verts.append(v)
  sizes.append([len(verts),[round(max(v.co[j] for v in verts)-min(v.co[j] for v in verts),2)for j in range(3)]])
 tree=BVHTree.FromBMesh(b);hit=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(b.faces[i].verts).intersection(b.faces[j].verts)]
 out[o.name]=dict(islands=sizes,open_edges=sum(not e.is_manifold for e in b.edges),winding=sum(not e.is_contiguous for e in b.edges),self_hits=len(hit),volume_mm3=b.calc_volume(signed=True),mods=[m.name for m in o.modifiers])
 b.free()
 Path('P528.json').write_text(json.dumps(out))

