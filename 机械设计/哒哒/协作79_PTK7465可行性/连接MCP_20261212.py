import bpy
def connect():
    if not hasattr(bpy.ops,'blendermcp') or not hasattr(bpy.types.Scene,'blendermcp_port'):
        bpy.ops.preferences.addon_enable(module='blender_mcp')
    bpy.context.scene.blendermcp_port=9876
    bpy.ops.blendermcp.start_server()
    return None
bpy.app.timers.register(connect,first_interval=2.0)
