import bpy,numpy as np,json
from mathutils import Vector
from pathlib import Path
B=bpy.data.objects['P20_BodyPose'].matrix_world.inverted()
a={}
for o in bpy.context.scene.objects:
 if o.type not in ('MESH','CURVE') or o.hide_render:continue
 v=np.array([B@o.matrix_world@Vector(p) for p in o.bound_box])
 if v[:,2].max()<65 or v[:,2].min()>85:continue
 a[o.name]=np.r_[v.min(0),v.max(0)].round(2).tolist()
Path('P1261.json').write_text(json.dumps(a,ensure_ascii=False,indent=1),encoding='utf8')
