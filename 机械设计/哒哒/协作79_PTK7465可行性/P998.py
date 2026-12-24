from pathlib import Path
import bpy,numpy as np,json
s=bpy.context.scene;s.frame_set(1)
geo=json.loads(next(Path.cwd().glob("P345*.json")).read_text(encoding='utf8'))
for p in geo['parts']:
 if p['kind']!='printed':continue
 o=bpy.data.objects[p['name']];m=o.data;m.calc_loop_triangles()
 pts=np.array([list(o.matrix_world@v.co)for v in m.vertices])
 t=pts[np.array([list(a.vertices)for a in m.loop_triangles])]
 u=np.einsum('ij,ij->i',np.cross(t[:,0],t[:,1]),t[:,2])/6
 v=u.sum();ctr=u@t.sum(1)/(4*v)
 assert v>0
 p.update(volume_mm3=float(v),center_mm=ctr.tolist(),bbox_mm=np.array([pts.min(0),pts.max(0)]).T.tolist())
geo["scope"]="P994 updated print solids. Hardware and sole records retained from P345."
Path('P998.json').write_text(json.dumps(geo,ensure_ascii=False),encoding="utf8")
