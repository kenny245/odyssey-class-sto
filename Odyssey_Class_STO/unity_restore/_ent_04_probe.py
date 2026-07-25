import sys
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from blender_mcp import execute

code = r'''
import bpy, json
ob = bpy.data.objects["Odyssey_Class"]
me = ob.data
uv = me.uv_layers["UVMap"].data
uvL = uv  # main uv used by hull_L as well? emission uses default UV (Image Texture.003 has no explicit UVMap node -> uses active UV = UVMap)

def probe(name, x0,x1, y0,y1, z0,z1, limit=400):
    res = []
    for p in me.polygons:
        c = p.center
        if x0<=c.x<=x1 and y0<=c.y<=y1 and z0<=c.z<=z1:
            us = [uv[li].uv for li in p.loop_indices]
            cu = sum(u.x for u in us)/len(us); cv = sum(u.y for u in us)/len(us)
            res.append({"poly": p.index, "mat": p.material_index,
                        "c": [round(c.x,1), round(c.y,1), round(c.z,1)],
                        "n": [round(p.normal.x,2), round(p.normal.y,2), round(p.normal.z,2)],
                        "uvc": [round(cu,3), round(cv,3)], "area": round(p.area,2)})
    print("===", name, len(res))
    for r in res[:limit]:
        print(json.dumps(r))

# deflector candidate: engineering front
probe("ENG_FRONT", -45,45, 30,160, -60,20)
# belly wheel: saucer belly center
probe("BELLY_WHEEL", -35,35, -300,-230, 20,34)
# saucer aft center (hangar/impulse)
probe("SAUCER_AFT", -80,80, -120,-40, 20,50)
'''
print(execute(code, timeout=300))
