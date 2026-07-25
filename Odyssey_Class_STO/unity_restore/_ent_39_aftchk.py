import sys
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from blender_mcp import execute

code = r'''
import bpy, math
from mathutils import Vector
BASE = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore"
s = bpy.context.scene
cam = bpy.data.objects["RenderCam"]
s.render.resolution_x = 1920; s.render.resolution_y = 1080
cam.data.lens = 55
# 碟尾近景：机库门+脉冲引擎
cam.location = Vector((0, 330, 120))
cam.rotation_euler = (Vector((0, -95, 38)) - cam.location).to_track_quat('-Z','Y').to_euler()
s.render.filepath = BASE + r"\blender_ent_p1_hangar_closeup.png"
bpy.ops.render.render(write_still=True)
print("DONE")
'''
print(execute(code, timeout=600))
