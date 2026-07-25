import sys
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from blender_mcp import execute

code = r'''
import bpy, math
from mathutils import Vector
BASE = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore"
s = bpy.context.scene
cam = bpy.data.objects["RenderCam"]
cam.data.lens = 50
s.render.resolution_x = 1600; s.render.resolution_y = 900

def shot(name, pos, tgt):
    cam.location = Vector(pos)
    cam.rotation_euler = (Vector(tgt) - Vector(pos)).to_track_quat('-Z','Y').to_euler()
    s.render.filepath = BASE + "\\" + name + ".png"
    bpy.ops.render.render(write_still=True)
    print("rendered", name)

# 国徽区域特写（右舷舰名块）
shot("_emblem_chk_R", (150, -330, 210), (120, -214, 55))
# 曲速舱外侧特写（右舱）
shot("_nacelle_chk_R", (420, -60, 120), (160, 230, 56))
# 舰名+国徽全景（顶视局部）
shot("_emblem_chk_top", (90, -220, 500), (100, -225, 50))
print("DONE")
'''
print(execute(code, timeout=600))
