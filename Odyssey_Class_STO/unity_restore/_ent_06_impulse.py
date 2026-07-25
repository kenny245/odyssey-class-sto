import sys
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from blender_mcp import execute

code = r'''
import bpy, json
ob = bpy.data.objects["Odyssey_Class"]
me = ob.data
uv = me.uv_layers["UVMap"].data
res = []
for p in me.polygons:
    c = p.center
    n = p.normal
    # saucer aft trailing edge vertical faces
    if -130 <= c.y <= -40 and 28 <= c.z <= 52 and 8 <= abs(c.x) <= 85 and n.y > 0.35:
        us = [uv[li].uv for li in p.loop_indices]
        cu = sum(u.x for u in us)/len(us); cv = sum(u.y for u in us)/len(us)
        res.append({"poly": p.index, "mat": p.material_index,
                    "c": [round(c.x,1), round(c.y,1), round(c.z,1)],
                    "n": [round(n.x,2), round(n.y,2), round(n.z,2)],
                    "uvc": [round(cu,3), round(cv,3)], "area": round(p.area,1)})
res.sort(key=lambda r: (round(r["c"][0]/10), round(r["c"][2]/5)))
print("COUNT", len(res))
for r in res:
    print(json.dumps(r))
'''
print(execute(code, timeout=300))
