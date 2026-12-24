import bpy,bmesh
o=bpy.data.objects['P300_Joined'];b=bmesh.new();b.from_mesh(o.data);b.transform(o.matrix_world)
for e in b.edges:
 if not e.is_manifold:print(len(e.link_faces),[list(v.co)for v in e.verts])
for f in b.faces:
 if f.calc_area()<1e-10:print('F',len(f.verts),[list(v.co)for v in f.verts][:4])
