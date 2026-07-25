import sys
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from blender_mcp import execute

code = r'''
import bpy, json
ob = bpy.data.objects["Odyssey_Class"]
me = ob.data
uv = me.uv_layers["UVMap"].data

def dump(p, tag=""):
    us = [uv[li].uv for li in p.loop_indices]
    cu = sum(u.x for u in us)/len(us); cv = sum(u.y for u in us)/len(us)
    u0=min(u.x for u in us); u1=max(u.x for u in us)
    v0=min(u.y for u in us); v1=max(u.y for u in us)
    c = p.center
    return {"poly": p.index, "tag": tag, "mat": p.material_index,
            "c": [round(c.x,1), round(c.y,1), round(c.z,1)],
            "n": [round(p.normal.x,2), round(p.normal.y,2), round(p.normal.z,2)],
            "uvc": [round(cu,3), round(cv,3)], "uvbb": [round(u0,3),round(v0,3),round(u1,3),round(v1,3)],
            "area": round(p.area,2)}

out = []
for i in (3221, 5504, 3220, 5503, 3222, 5505):
    out.append(dump(me.polygons[i], "named"))
# dish bowl probe
for p in me.polygons:
    c = p.center
    if -20<=c.x<=20 and 40<=c.y<=110 and -58<=c.z<=-38:
        out.append(dump(p, "dish"))
# impulse neighborhood of 3221
tgt = me.polygons[3221].center
for p in me.polygons:
    c = p.center
    if abs(c.x-tgt.x)<25 and abs(c.y-tgt.y)<25 and abs(c.z-tgt.z)<15:
        out.append(dump(p, "imp3221"))
tgt = me.polygons[5504].center
for p in me.polygons:
    c = p.center
    if abs(c.x-tgt.x)<25 and abs(c.y-tgt.y)<25 and abs(c.z-tgt.z)<15:
        out.append(dump(p, "imp5504"))
print(json.dumps(out, indent=0))
'''
print(execute(code, timeout=300))
