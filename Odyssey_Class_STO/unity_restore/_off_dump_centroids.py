from blender_mcp import execute

code = '''
import bpy, json
o = bpy.data.objects["Odyssey_Class"]
me = o.data
out = []
for p in me.polygons:
    c = [0.0, 0.0, 0.0]
    for vi in p.vertices:
        v = me.vertices[vi].co
        c[0] += v.x; c[1] += v.y; c[2] += v.z
    n = len(p.vertices)
    out.append([c[0]/n, c[1]/n, c[2]/n])
path = "D:/zhuo mian chong wu/Odyssey_Class_STO/unity_restore/_blender_centroids.json"
with open(path, "w") as f:
    json.dump(out, f)
print("dumped", len(out))
'''
print(execute(code))
