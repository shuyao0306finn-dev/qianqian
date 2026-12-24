import bpy,json
from pathlib import Path
out={}
for n in ['P289_5','P289_6','P300_Joined','P340_Arc']:
 o=bpy.data.objects[n];m=o.data;m.calc_loop_triangles()
 out[n]=dict(v=[list(v.co) for v in m.vertices],f=[list(f.vertices) for f in m.loop_triangles],mat=[f.material_index for f in m.loop_triangles],smooth=[m.polygons[f.polygon_index].use_smooth for f in m.loop_triangles])
Path('P536.json').write_text(json.dumps(out))
