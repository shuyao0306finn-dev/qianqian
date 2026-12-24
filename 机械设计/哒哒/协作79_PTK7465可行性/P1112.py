import bpy,json,numpy as np
from pathlib import Path
s=bpy.context.scene;s.frame_set(1)
X=np.load('../../../动作研究/迈迈/协作82/lean_1047_1.npz')['X']
print("start",X[0])
Path("P1112.json").write_text(json.dumps({o.name:list(o.rotation_quaternion)for o in s.objects if o.type=="EMPTY"}))
