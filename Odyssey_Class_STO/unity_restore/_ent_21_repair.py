import sys
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from blender_mcp import execute

code = r'''
import bpy
m = bpy.data.materials["Winpods"]
base = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore\reverse\materials\png_hi\\"
fix = {
 "Image Texture":       ("Ship_Fed_Winpods_TypeOdyssey_D.png",  base + "Ship_Fed_Winpods_TypeOdyssey_D.png"),
 "Image Texture.001":   ("Ship_Fed_Winpods_TypeOdyssey_L.png",  base + "Ship_Fed_Winpods_TypeOdyssey_L.png"),
 "Image Texture.002":   ("Ship_Fed_Winpods_TypeOdyssey_Nx.png", base + "Ship_Fed_Winpods_TypeOdyssey_Nx.png"),
}
for n in m.node_tree.nodes:
    if n.type == "TEX_IMAGE" and n.name in fix:
        want_name, path = fix[n.name]
        img = bpy.data.images.get(want_name) or bpy.data.images.load(path)
        n.image = img
        print("REPAIRED", n.name, "->", img.name)
# verify all
for mn in ("Hull","Winpods","Decals"):
    for n in bpy.data.materials[mn].node_tree.nodes:
        if n.type == "TEX_IMAGE":
            print(mn, n.name, "=>", n.image.name if n.image else None)
bpy.ops.wm.save_mainfile()
print("SAVED")
'''
print(execute(code, timeout=300))
