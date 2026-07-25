import sys
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from blender_mcp import execute

code = r'''
import bpy, json
o = [o for o in bpy.data.objects if o.type=='MESH'][0]
me = o.data
print("obj:", o.name, "matrix_world:")
for r in o.matrix_world: print("  ", [round(v,6) for v in r])
print("scale:", [round(v,6) for v in o.scale], "loc:", [round(v,4) for v in o.location], "rot:", [round(v,4) for v in o.rotation_euler])
# local centroids
cs = []
for p in me.polygons:
    c = p.center
    cs.append([round(c.x,5), round(c.y,5), round(c.z,5)])
with open(r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore\_b3_blend_centroids.json","w") as f:
    json.dump(cs, f)
# 顶点数/loop 数
print("verts:", len(me.vertices), "loops:", len(me.loops), "polys:", len(me.polygons))
# 前3个顶点坐标
for i in range(3):
    v = me.vertices[i].co
    print("v",i,[round(v.x,5),round(v.y,5),round(v.z,5)])
print("saved centroids:", len(cs))
'''
print(execute(code))
