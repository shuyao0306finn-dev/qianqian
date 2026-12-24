import bpy
from pathlib import Path
folder=Path(__file__).resolve().parent
bpy.ops.wm.save_as_mainfile(filepath=str(folder/'Crab79_PTK_DrawingStudy.blend'))
bpy.context.scene.blendermcp_port=9876
bpy.ops.blendermcp.start_server()
