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
    us = [uv[li].uv for li in p.loop_indices]
    cu = sum(u.x for u in us)/len(us); cv = sum(u.y for u in us)/len(us)
    uw = (cu % 1.0); vw = (cv % 1.0)
    if 0.48 <= uw <= 0.58 and 0.18 <= vw <= 0.34:
        c = p.center
        res.append({"poly": p.index, "mat": p.material_index,
                    "c": [round(c.x,1), round(c.y,1), round(c.z,1)],
                    "n": [round(p.normal.x,2), round(p.normal.y,2), round(p.normal.z,2)],
                    "uvc": [round(cu,3), round(cv,3)], "area": round(p.area,1)})
print("COUNT", len(res))
import collections
cl = collections.Counter()
smp = {}
for r in res:
    key = (round(r["c"][0]/60)*60, round(r["c"][1]/80)*80, round(r["c"][2]/20)*20)
    cl[key]+=1; smp.setdefault(key, r)
for k, v in cl.most_common(20):
    print(k, v, json.dumps(smp[k]))
print("--- aft ones (y -140..-30) ---")
for r in res:
    if -140 <= r["c"][1] <= -30:
        print(json.dumps(r))
'''
print(execute(code, timeout=300))
