import bpy,bmesh,json
from pathlib import Path
s=bpy.context.scene;s.frame_set(1);D=bpy.data.objects
r=json.loads(Path('P893.json').read_text())
out={}
for key in r['hits']:
 a,b=[D[n] for n in key.split(' / ')]
 if any(r['parts'][o.name]['open'] or r['parts'][o.name]['selfhits'] for o in [a,b]):
  out[key]=dict(skipped=True);continue
 if len(a.data.vertices)>len(b.data.vertices):a,b=b,a
 mod=a.modifiers.new('Check','BOOLEAN');mod.operation='INTERSECT';mod.solver='EXACT';mod.object=b
 dg=bpy.context.evaluated_depsgraph_get();m=bmesh.new();m.from_mesh(a.evaluated_get(dg).data);m.transform(a.matrix_world)
 out[key]=dict(volume=m.calc_volume() if m.faces else 0,edges=sum(not e.is_manifold for e in m.edges),bbox=[(min(x),max(x)) for x in zip(*[v.co for v in m.verts])])
 m.free();a.modifiers.remove(mod)
 Path('P896.json').write_text(json.dumps(out))
Path('P896.json').write_text(json.dumps(out))
