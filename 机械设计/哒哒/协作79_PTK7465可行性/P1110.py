from pathlib import Path
import bpy,json,numpy as np
s=bpy.context.scene;s.frame_set(1);r={}
for o in s.objects:
 if not o.name.startswith(('P289_5','P289_6','A82_Post','A82_Bridge','P316_Rear')):continue
 o.data.calc_loop_triangles()
 p=np.array([list(o.matrix_world@v.co) for v in o.data.vertices])
 t=p[np.array([list(k.vertices) for k in o.data.loop_triangles])]
 v=np.linalg.det(t)/6
 r[o.name]=[float(v.sum()),np.average(t.sum(1)/4,axis=0,weights=v).tolist()]
Path("P1110mesh.json").write_text(json.dumps(r))
from pathlib import Path
exec(Path("P1071.py").read_text(encoding="utf-8-sig").split("r={}")[0])
frames=rd("P1050time")['frames']
s.render.resolution_x=940;s.render.resolution_y=670;s.render.resolution_percentage=100;s.render.image_settings.file_format="PNG"
def pic(n):
 s.render.filepath=bpy.path.abspath('//P1110_'+str(n)+'.png');bpy.ops.render.render(write_still=True)
f=frames[281];s.frame_set(int(f),subframe=f-int(f));pic(281)
s.frame_set(1)
for o in s.objects:
 if o.name.startswith(('S71','Visual','E08','E09','E17','E18')):o.hide_render=True
def point(p,d,w):
 s.camera.location=Vector(p)+Vector(d)*220;s.camera.rotation_euler=(-Vector(d)).to_track_quat('-Z','Y').to_euler();s.camera.data.ortho_scale=w
point((0,0,48),(.08,-.31,1),237);pic("wire")
point((58,-19,56),(-.3,-1,1.3),74);pic('hip')
test={}
for o in s.objects:
 if not o.name.startswith('A82_Post'):continue
 t=tree(o)
 p=np.mean(np.array([list(o.matrix_world@v.co)for v in o.data.vertices]),0)
 test[o.name]=[n for n,b in ts.items()if not n.startswith("A82_")and t.overlap(b)]
put('P1110post',test)

