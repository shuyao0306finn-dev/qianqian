import bpy,bmesh,json
from mathutils.bvhtree import BVHTree
from pathlib import Path
o=bpy.data.objects['P297_DoubleSpacer'];out=[]
for mode in ['local','world','knee']:
 b=bmesh.new();b.from_mesh(o.data)
 if mode=='world':b.transform(o.matrix_world)
 if mode=='knee':b.transform(o.parent.matrix_world.inverted()@o.matrix_world)
 b.faces.index_update();b.faces.ensure_lookup_table()
 tree=BVHTree.FromBMesh(b);hit=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(b.faces[i].verts).intersection(b.faces[j].verts)]
 out.append(dict(mode=mode,n=len(b.verts),bounds=[(min(v.co[i]for v in b.verts),max(v.co[i]for v in b.verts))for i in range(3)],hit=hit,coords=[[[list(v.co) for v in b.faces[k].verts] for k in q] for q in hit],edge=min(e.calc_length() for e in b.edges)))
Path('P529.json').write_text(json.dumps(out))
