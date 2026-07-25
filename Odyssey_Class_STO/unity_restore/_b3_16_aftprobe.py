import sys
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from blender_mcp import execute

code = r'''
import bpy, json
import numpy as np
BASE = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore"
o = [ob for ob in bpy.data.objects if ob.type=='MESH'][0]
me = o.data
faces = [21712,21713,21714,21715,21716,21717,21718,21719,21720,21721,21722,21723]
pts = []
for f in faces:
    for li in me.polygons[f].loop_indices:
        co = me.vertices[me.loops[li].vertex_index].co
        pts.append([co.x, co.y, co.z])
P = np.array(pts)
print("verts span min:", P.min(axis=0).round(2).tolist(), "max:", P.max(axis=0).round(2).tolist())
c0 = P.mean(axis=0)
U, S, Vt = np.linalg.svd(P - c0, full_matrices=False)
print("S:", S.round(2).tolist())
print("Vt:", Vt.round(3).tolist())
p1 = (P-c0) @ Vt[0]; p2 = (P-c0) @ Vt[1]
print("span1:", round(float(p1.max()-p1.min()),2), "span2:", round(float(p2.max()-p2.min()),2))
'''
print(execute(code))
