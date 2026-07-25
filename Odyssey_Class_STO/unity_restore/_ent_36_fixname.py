import sys
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from blender_mcp import execute

code = r'''
import bpy
from mathutils import Vector
img = bpy.data.images.load(r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore\tex_4k\name_enterprisef_fit.png", check_existing=True)
for mn in ("Hull", "Winpods", "Decals"):
    for n in bpy.data.materials[mn].node_tree.nodes:
        if n.type == "TEX_IMAGE" and n.image and "Enterprisef" in n.image.name:
            n.image = img
# 国徽抬高
for nm in ("Emblem_R", "Emblem_L"):
    o = bpy.data.objects[nm]
    o.location.z += 1.6
bpy.ops.wm.save_mainfile()

# 复检渲染
s = bpy.context.scene
cam = bpy.data.objects["RenderCam"]
s.render.resolution_x = 1600; s.render.resolution_y = 900
cam.location = Vector((150, -330, 210))
cam.rotation_euler = (Vector((120, -214, 55)) - cam.location).to_track_quat('-Z','Y').to_euler()
s.render.filepath = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore\_emblem_chk_R2.png"
bpy.ops.render.render(write_still=True)
print("DONE")
'''
print(execute(code, timeout=600))
