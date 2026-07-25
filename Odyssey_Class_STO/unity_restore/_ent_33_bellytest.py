import sys
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from blender_mcp import execute

code = r'''
import bpy, math
BASE = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore"
s = bpy.context.scene
cam = bpy.data.objects["RenderCam"]
bf = bpy.data.objects["BellyFill"]
cam.location = (0.0, 38.5, 16.3-1640.0)
cam.rotation_euler = (math.pi, 0.0, -math.pi/2.0)
cam.data.lens = 50
s.render.resolution_x = 960; s.render.resolution_y = 540
for e in (4.0e6, 8.0e6):
    bf.data.energy = float(e)
    s.render.filepath = BASE + ("\\_belly_%d.png" % e)
    bpy.ops.render.render(write_still=True)
    print("rendered", e)
'''
print(execute(code, timeout=600))
