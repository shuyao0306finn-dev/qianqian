import bpy
from pathlib import Path
root=Path.cwd()
out=root/'机械设计/哒哒/协作75_B单腿工程'
# Dedicated new process, no existing user window changed.
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Crab75_SingleLeg.blend'))
bpy.context.scene.blendermcp_port=9876
bpy.ops.blendermcp.start_server()
