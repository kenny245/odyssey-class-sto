import sys
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from blender_mcp import execute

code = r'''
import bpy, json
ob = bpy.data.objects["Odyssey_Class"]
me = ob.data
out = {"uv_layers": [u.name for u in me.uv_layers], "active": me.uv_layers.active.name if me.uv_layers.active else None}
uvR = me.uv_layers["UVTextR"].data
for pi in (7218, 7216, 6340, 12123, 18852, 18921):
    p = me.polygons[pi]
    us = [tuple(round(v,3) for v in uvR[li].uv) for li in p.loop_indices]
    out[pi] = us
# what the material UVMap nodes point to
for mn in ("Hull","Winpods","Decals"):
    for n in bpy.data.materials[mn].node_tree.nodes:
        if n.type == "UVMAP":
            out.setdefault("uvmap_nodes", []).append((mn, n.name, n.uv_map))
# current text image in Hull
for n in bpy.data.materials["Hull"].node_tree.nodes:
    if n.type == "TEX_IMAGE" and n.image and ("test" in n.image.name or "Ncc" in n.image.name):
        out.setdefault("hull_text_img", n.image.name)
print(json.dumps(out, indent=1))
'''
print(execute(code, timeout=300))
