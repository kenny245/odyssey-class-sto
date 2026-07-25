import sys
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from blender_mcp import execute

code = r'''
import bpy, json, math
ob = bpy.data.objects["Odyssey_Class"]
me = ob.data
# restore debug-painted faces
saved = json.load(open(r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore\_ent_debug_saved.json"))
for k, v in saved.items():
    me.polygons[int(k)].material_index = v

# saucer rim analysis: ellipse center (0, -275), rx 186, ry 215
import collections
bands = collections.Counter()
samp = {}
for p in me.polygons:
    c = p.center
    if not (-500 <= c.y <= -50):
        continue
    r = math.hypot(c.x/186.0, (c.y+275.0)/215.0)
    if r < 0.88:
        continue
    # rim z range of saucer: top ~56, belly ~30, edge ~33-50
    key = (p.material_index, round(r,2))
    bands[key] += 1
    samp.setdefault(key, {"poly": p.index, "c":[round(c.x,1),round(c.y,1),round(c.z,1)],
                          "n":[round(p.normal.x,2),round(p.normal.y,2),round(p.normal.z,2)], "area": round(p.area,1)})
out = []
for k, v in sorted(bands.items()):
    out.append((k, v, samp[k]))
for o in out:
    print(o)
# z histogram of rim faces r>0.95 mat0
zh = collections.Counter()
for p in me.polygons:
    c = p.center
    if not (-500 <= c.y <= -50): continue
    r = math.hypot(c.x/186.0, (c.y+275.0)/215.0)
    if r > 0.95 and p.material_index == 0:
        zh[round(c.z/5)*5] += 1
print("ZHIST mat0 r>0.95:", sorted(zh.items()))
zh2 = collections.Counter()
for p in me.polygons:
    c = p.center
    if not (-500 <= c.y <= -50): continue
    r = math.hypot(c.x/186.0, (c.y+275.0)/215.0)
    if r > 0.95 and p.material_index == 1:
        zh2[round(c.z/5)*5] += 1
print("ZHIST mat1 r>0.95:", sorted(zh2.items()))
'''
print(execute(code, timeout=300))
