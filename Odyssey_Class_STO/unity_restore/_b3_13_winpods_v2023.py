import sys
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from blender_mcp import execute

code = r'''
import bpy
from mathutils import Vector
OUT = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore"
s = bpy.context.scene
cam = bpy.data.objects["RenderCam"]

# 换 2023 TypeOdyssey 贴图 (png_hi 1024)
m = bpy.data.materials["Winpods"]; nt = m.node_tree
paths = {
 "Ship_Fed_Winpods_Type4_D.png": (OUT + r"\reverse\materials\png_hi\Ship_Fed_Winpods_TypeOdyssey_D.png", 'sRGB'),
 "Ship_Fed_Winpods_Type4_L.png": (OUT + r"\reverse\materials\png_hi\Ship_Fed_Winpods_TypeOdyssey_L.png", 'sRGB'),
 "Ship_Fed_Winpods_Type4_N.png": (OUT + r"\reverse\materials\png_hi\Ship_Fed_Winpods_TypeOdyssey_Nx.png", 'Non-Color'),
}
for n in nt.nodes:
    if n.type=='TEX_IMAGE' and n.image:
        for k,(p,cs) in paths.items():
            if n.image.filepath.endswith(k):
                img = bpy.data.images.load(p, check_existing=True)
                img.colorspace_settings.name = cs
                n.image = img
                print("swapped", k, "->", p.split("\\")[-1])
bsdf = nt.nodes.get("Principled BSDF")
print("emission strength:", bsdf.inputs["Emission Strength"].default_value)

def aim(loc, tgt):
    cam.location = Vector(loc)
    d = Vector(tgt) - Vector(loc)
    cam.rotation_euler = d.to_track_quat('-Z','Y').to_euler()
s.render.resolution_x=1920; s.render.resolution_y=1080
aim((-420.0, -480.0, 260.0), (-150.0, -230.0, 40.0))
s.render.filepath = OUT + r"\blender_official_r1_winpods_closeup_v2023.png"
bpy.ops.render.render(write_still=True)
print("rendered closeup v2023")
aim((2100.0-2400.0,0,0)[:3], (0,0,0))
import math
d = Vector((2100.0,-2400.0,1500.0)); d.normalize()
cam.location = Vector((0.0,38.5,16.3)) + d*1650.0
dd = Vector((0.0,38.5,16.3)) - cam.location
cam.rotation_euler = dd.to_track_quat('-Z','Y').to_euler()
s.render.filepath = OUT + r"\blender_official_r1_45_v2023.png"
bpy.ops.render.render(write_still=True)
print("rendered 45 v2023")
print("DONE")
'''
print(execute(code))
