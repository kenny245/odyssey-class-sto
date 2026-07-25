import sys
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from blender_mcp import execute

code = r'''
import bpy, math
from mathutils import Vector
BASE = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore"
s = bpy.context.scene
cam = bpy.data.objects["RenderCam"]

# ---- 腹视补光重试(强光, 不保存) ----
ld = bpy.data.lights.new("TempBottomFill2", type='AREA')
ld.energy = 8000
ld.shape = 'DISK'; ld.size = 600
lo = bpy.data.objects.new("TempBottomFill2", ld)
bpy.context.collection.objects.link(lo)
lo.location = (0.0, 38.5, -700.0)
lo.rotation_euler = (math.pi, 0.0, 0.0)
cam.location = (0.0, 38.5, 16.3-1640.0)
cam.rotation_euler = (math.pi, 0.0, -math.pi/2.0)
s.render.resolution_x=1920; s.render.resolution_y=1080
s.render.filepath = BASE + r"\blender_official_final_bottom.png"
bpy.ops.render.render(write_still=True)
print("bottom re-rendered")
bpy.data.objects.remove(lo, do_unlink=True)
bpy.data.lights.remove(ld)
print("temp light removed")

# ---- 确认场景灯光集合未变 ----
print("lights:", [o.name for o in bpy.data.objects if o.type=='LIGHT'])

# ---- FBX 导出 ----
bpy.ops.export_scene.fbx(
    filepath = BASE + r"\Odyssey_Class_EnterpriseF.fbx",
    bake_space_transform = True,
    axis_forward = '-Z',
    axis_up = 'Y',
    path_mode = 'COPY',
)
print("FBX exported")
'''
print(execute(code))
