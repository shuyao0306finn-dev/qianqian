from pathlib import Path
import bpy,json,numpy as np
s=bpy.context.scene;s.frame_set(1);r={}
for o in s.objects:
 if not o.name.startswith(('A82_Post','A82_Bridge','P316_Rear')):continue
 o.data.calc_loop_triangles()
 p=np.array([list(o.matrix_world@v.co) for v in o.data.vertices])
 t=p[np.array([list(k.vertices) for k in o.data.loop_triangles])]
 v=np.linalg.det(t)/6
 r[o.name]=[float(v.sum()),np.average(t.sum(1)/4,axis=0,weights=v).tolist()]
Path("P1096.json").write_text(json.dumps(r))
