import sys
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from blender_mcp import execute

code = r'''
import bpy, json
ob = bpy.data.objects["Odyssey_Class"]
me = ob.data
info = []
for name in ("UVTextR","UVTextN"):
    uvdata = me.uv_layers[name].data
    for p in me.polygons:
        us = [uvdata[li].uv for li in p.loop_indices]
        if all(abs(u.x) < 0.005 and abs(u.y) < 0.005 for u in us):
            continue
        u0 = min(u.x for u in us); u1 = max(u.x for u in us)
        v0 = min(u.y for u in us); v1 = max(u.y for u in us)
        c = p.center
        info.append({"layer": name, "poly": p.index, "mat": p.material_index,
                     "c": [round(c.x,1), round(c.y,1), round(c.z,1)],
                     "n": [round(p.normal.x,2), round(p.normal.y,2), round(p.normal.z,2)],
                     "uv": [round(u0,3), round(v0,3), round(u1,3), round(v1,3)],
                     "area": round(p.area,1)})
print(json.dumps(info, indent=0))
'''
print(execute(code, timeout=300))
