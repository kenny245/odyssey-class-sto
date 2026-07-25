import sys
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from blender_mcp import execute

code = r'''
import bpy, json
from bpy_extras.object_utils import world_to_camera_view
sc = bpy.context.scene
cam = bpy.data.objects["RenderCam"]
ob = bpy.data.objects["Odyssey_Class"]
me = ob.data
cands = [46, 109, 137, 185, 3740, 3741, 3742, 5833, 5834, 5835, 17509, 17695, 3221, 5504]
out = []
for pi in cands:
    p = me.polygons[pi]
    co = world_to_camera_view(sc, cam, p.center)
    out.append({"poly": pi, "c": [round(p.center.x,1), round(p.center.y,1), round(p.center.z,1)],
                "img": [round(co.x,3), round(co.y,3), round(co.z,1)]})
print(json.dumps(out, indent=0))
'''
print(execute(code, timeout=300))
