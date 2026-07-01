import bpy
try:
    bpy.ops.preferences.addon_enable(module="blender_mcp")
    bpy.ops.wm.save_userpref()
    print("BLENDER_MCP_ENABLE_OK")
except Exception as exc:
    print("BLENDER_MCP_ENABLE_FAILED", repr(exc))
