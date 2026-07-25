import sys
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from blender_mcp import execute

code = r'''
import bpy
BASE = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore"
for o in bpy.data.objects:
    o.select_set(o.name in ("Odyssey_Class", "Emblem_R", "Emblem_L", "DoorStripe", "Orange_R", "Orange_L"))
bpy.context.view_layer.objects.active = bpy.data.objects["Odyssey_Class"]
bpy.ops.export_scene.fbx(
    filepath = BASE + r"\Odyssey_Class_EnterpriseF.fbx",
    use_selection = True,
    object_types = {'MESH'},
    bake_space_transform = True,
    axis_forward = '-Z',
    axis_up = 'Y',
    path_mode = 'COPY',
)
print("FBX EXPORTED")
'''
print(execute(code, timeout=900))
