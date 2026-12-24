import bpy,bmesh,json,math
from mathutils.bvhtree import BVHTree
from pathlib import Path
s=bpy.context.scene;s.frame_set(1)
def measure(b):
 b.faces.ensure_lookup_table();b.faces.index_update()
 t=BVHTree.FromBMesh(b)
 return dict(verts=len(b.verts),minedge=min(e.calc_length()for e in b.edges),short=sum(e.calc_length()<1e-5 for e in b.edges),zero=sum(f.calc_area()<1e-10 for f in b.faces),open=sum(not e.is_manifold for e in b.edges),winding=sum(not e.is_contiguous for e in b.edges),vol=b.calc_volume(signed=True),selfhits=sum(i<j and not set(b.faces[i].verts).intersection(b.faces[j].verts)for i,j in t.overlap(t)))
out={}
for o in s.objects:
 if not o.visible_get() or o.type!='MESH' or not o.name.startswith(('P289','P170','P340','P316','P297','P300','S71','P278','C71')):continue
 b=bmesh.new();b.from_mesh(o.data)
 a=measure(b);out[o.name]=[a]
 if a['short'] or a['zero'] or o.name.startswith('P297'):
  bmesh.ops.remove_doubles(b,verts=list(b.verts),dist=0.00002)
  b.normal_update();c=measure(b);out[o.name].append(c)
  if not any(c[k] for k in ['short','zero','open','winding','selfhits']) and abs(c['vol']-a['vol'])<.001:
   o.data=o.data.copy();b.to_mesh(o.data);o.data.update()
   b.transform(o.matrix_world);out[o.name].append(measure(b))
 b.free()
 Path('P530.json').write_text(json.dumps(out))
bpy.ops.wm.save_as_mainfile(filepath=bpy.path.abspath('//P530_先抬再迈与垫片修正.blend'),compress=True)
