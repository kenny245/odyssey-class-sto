import sys
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from blender_mcp import execute

code = r'''
import bpy
from mathutils import Vector
sc = bpy.context.scene
dg = bpy.context.evaluated_depsgraph_get()
ship = bpy.data.objects["Odyssey_Class"]
res = []
for nm, x in (("Emblem_R", 117.0), ("Emblem_L", -117.0)):
    origin = Vector((x, -216.0, 200.0))
    hit, loc, norm, idx, obj, mat = sc.ray_cast(dg, origin, Vector((0,0,-1)))
    res.append((nm, hit, tuple(round(v,2) for v in loc) if hit else None, tuple(round(v,2) for v in norm) if hit else None))
    if hit:
        o = bpy.data.objects[nm]
        o.location = loc + norm * 0.45 - Vector((x, -216.0, o.location.z))
        # 直接重设中心
        o.location = loc + norm * 0.45
print(res)
bpy.ops.wm.save_mainfile()
# 复检
cam = bpy.data.objects["RenderCam"]
s = sc
s.render.resolution_x = 1600; s.render.resolution_y = 900
cam.location = Vector((150, -330, 210))
cam.rotation_euler = (Vector((120, -214, 55)) - cam.location).to_track_quat('-Z','Y').to_euler()
s.render.filepath = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore\_emblem_chk_R3.png"
bpy.ops.render.render(write_still=True)
print("DONE")
'''
print(execute(code, timeout=600))
