import sys
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from blender_mcp import execute

code = r'''
import bpy
from mathutils import Vector
img = bpy.data.images.load(r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore\tex_4k\test_text_pattern.png", check_existing=True)
for mn in ("Hull", "Winpods", "Decals"):
    m = bpy.data.materials[mn]
    for n in m.node_tree.nodes:
        if n.type == "TEX_IMAGE" and n.image and "Ncc-1701" in n.image.name:
            n.image = img
sc = bpy.context.scene
cam = bpy.data.objects["RenderCam"]
sc.render.resolution_x = 1600; sc.render.resolution_y = 900
cam.data.lens = 50
tgt = Vector((90, -250, 45))
cam.location = Vector((150, -480, 330))
cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z','Y').to_euler()
sc.render.filepath = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore\_text_pattern_R.png"
bpy.ops.render.render(write_still=True)
tgt = Vector((-90, -250, 45))
cam.location = Vector((-150, -480, 330))
cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z','Y').to_euler()
sc.render.filepath = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore\_text_pattern_L.png"
bpy.ops.render.render(write_still=True)
print("DONE")
'''
print(execute(code, timeout=600))
