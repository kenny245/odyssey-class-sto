import sys
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from blender_mcp import execute

code = r'''
import bpy, json

REG = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore\reverse\texwords\ent_png\Ship_Fed_Idtextwordsb__english_Ncc-1701-f.png"
NAME = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore\reverse\texwords\ent_png\Ship_Fed_Idnametextwords__english_U.S.S. Enterprisef.png"

img_reg = bpy.data.images.load(REG, check_existing=True)
img_name = bpy.data.images.load(NAME, check_existing=True)

swapped = []
for mn in ("Hull", "Winpods", "Decals"):
    m = bpy.data.materials[mn]
    for n in m.node_tree.nodes:
        if n.type == "TEX_IMAGE" and n.image:
            if "Ncc-97000" in n.image.name:
                n.image = img_reg
                swapped.append((mn, n.name, "reg"))
            elif "Odyssey" in n.image.name:
                n.image = img_name
                swapped.append((mn, n.name, "name"))

ob = bpy.data.objects["Odyssey_Class"]
me = ob.data

# flip U for dorsal text clusters (n.z > 0.3, saucer top area z>38, y<-150)
# cluster union bbox per (layer, side)
for layer_name in ("UVTextR", "UVTextN"):
    uv = me.uv_layers[layer_name].data
    clusters = {"R": [], "L": []}
    for p in me.polygons:
        c = p.center
        if not (c.z > 38 and c.y < -150 and p.normal.z > 0.3):
            continue
        us = [uv[li].uv for li in p.loop_indices]
        if all(abs(u.x) < 0.005 and abs(u.y) < 0.005 for u in us):
            continue
        clusters["R" if c.x > 0 else "L"].append(p.index)
    for side, polys in clusters.items():
        if not polys:
            continue
        u0 = 1e9; u1 = -1e9
        for pi in polys:
            p = me.polygons[pi]
            for li in p.loop_indices:
                u = uv[li].uv
                u0 = min(u0, u.x); u1 = max(u1, u.x)
        uc = 0.5*(u0+u1)
        for pi in polys:
            p = me.polygons[pi]
            for li in p.loop_indices:
                uv[li].uv.x = 2*uc - uv[li].uv.x
        print("FLIPPED", layer_name, side, len(polys), "uc", round(uc,3))

print("SWAPPED:", swapped)
bpy.ops.wm.save_mainfile()
print("SAVED")
'''
print(execute(code, timeout=600))
