import sys
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from blender_mcp import execute

code = r'''
import bpy, json
ob = bpy.data.objects["Odyssey_Class"]
me = ob.data
uv = me.uv_layers["UVMap"].data

zones = {
 "blue_grid":  (0.60, 0.10, 0.78, 0.28),
 "white_rect": (0.18, 0.10, 0.34, 0.28),
 "red_big":    (0.74, 0.10, 0.90, 0.28),
 "blue_strip": (0.88, 0.10, 0.95, 0.28),
}
hits = {k: [] for k in zones}
for p in me.polygons:
    us = [uv[li].uv for li in p.loop_indices]
    cu = sum(u.x for u in us)/len(us); cv = sum(u.y for u in us)/len(us)
    for k,(u0,v0,u1,v1) in zones.items():
        if u0 <= cu <= u1 and v0 <= cv <= v1:
            c = p.center
            hits[k].append({"poly": p.index, "mat": p.material_index,
                            "c": [round(c.x,1), round(c.y,1), round(c.z,1)],
                            "n": [round(p.normal.x,2), round(p.normal.y,2), round(p.normal.z,2)],
                            "uvc": [round(cu,3), round(cv,3)], "area": round(p.area,1)})
# summarize clusters by rounded 3D position
import collections
out = {}
for k, lst in hits.items():
    out[k] = {"count": len(lst)}
    # cluster by x sign and rough y,z bands
    cl = collections.Counter()
    samples = {}
    for h in lst:
        key = (round(h["c"][0]/40)*40, round(h["c"][1]/80)*80, round(h["c"][2]/20)*20)
        cl[key] += 1
        samples.setdefault(key, h)
    out[k]["clusters"] = [{"band": kk, "n": vv, "sample": samples[kk]} for kk, vv in cl.most_common(15)]
print(json.dumps(out, indent=1))
'''
print(execute(code, timeout=300))
