import sys
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from blender_mcp import execute

code = r'''
import bpy, json, math
ob = bpy.data.objects["Odyssey_Class"]
me = ob.data
# restore band faces
saved = json.load(open(r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore\_ent_band_saved.json"))
for k, v in saved.items():
    me.polygons[int(k)].material_index = v
uv = me.uv_layers["UVMap"].data

def dump(p, tag):
    us = [uv[li].uv for li in p.loop_indices]
    cu = sum(u.x for u in us)/len(us); cv = sum(u.y for u in us)/len(us)
    c = p.center
    return {"poly": p.index, "tag": tag, "mat": p.material_index,
            "c": [round(c.x,1), round(c.y,1), round(c.z,1)],
            "n": [round(p.normal.x,2), round(p.normal.y,2), round(p.normal.z,2)],
            "uvc": [round(cu,3), round(cv,3)], "area": round(p.area,1)}

out = []
# hangar door zone: saucer aft center
for p in me.polygons:
    c = p.center
    if abs(c.x) <= 45 and -130 <= c.y <= -70 and 34 <= c.z <= 52:
        out.append(dump(p, "door"))
# nacelle decal zone (mat 2)
for p in me.polygons:
    if p.material_index != 2: continue
    c = p.center
    if 130 <= abs(c.x) <= 190 and 80 <= c.y <= 450 and 35 <= c.z <= 95:
        out.append(dump(p, "nacdecal"))
print(json.dumps(out, indent=0))
'''
print(execute(code, timeout=300))
