import bpy
from pathlib import Path
folder=Path(__file__).resolve().parent
bpy.context.scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(folder/'P11_四膝续修工作副本.blend'))
bpy.context.scene.blendermcp_port=9876
bpy.ops.blendermcp.start_server()
