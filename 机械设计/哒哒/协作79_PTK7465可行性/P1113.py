from pathlib import Path
import bpy,math,json,numpy as np
from mathutils import Quaternion,Vector
def rd(n):return json.loads(Path(n+'.json').read_text(encoding='utf8'))
s=bpy.context.scene;D=bpy.data.objects
hs=[D["P20_Hip_"+str(i)]for i in range(4)]
ks=[D[('P20_Knee_'if i<2 else 'P59_Knee_')+str(i)]for i in range(4)]
body=D['P20_BodyPose']
q0=rd('P1112')
qs=[Quaternion(q0[o.name])for o in hs+ks]
X=np.load('../../../动作研究/迈迈/协作82/lean_1047_1.npz')['X']
def put(n,d):Path(n+'.json').write_text(json.dumps(d))
src=Path("P1105.py").read_text(encoding='utf-8-sig')
exec(src[src.index('for i,aa in enumerate'):src.index('s.frame_end=')].replace(' s.timeline_markers.new("挥钳 "+str(i),frame=start)',''))
s.name="P1113 | 协作82整机动作复核"
s.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(Path.cwd()/'P1113_行走与左右挥钳_复核.blend'),compress=True)
