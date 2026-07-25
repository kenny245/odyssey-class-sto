import json
import numpy as np

vts = []; verts = []; faces = []
with open(r"reverse\mset\extracted\_Ships_Fed_Odyssey_Class_01_Complete.obj", encoding="utf-8", errors="replace") as f:
    for line in f:
        if line.startswith("v "):
            p = line.split(); verts.append((float(p[1]), float(p[2]), float(p[3])))
        elif line.startswith("vt "):
            p = line.split(); vts.append((float(p[1]), float(p[2])))
        elif line.startswith("f "):
            parts = line.split()[1:]
            faces.append(([int(x.split("/")[0]) for x in parts], [int(x.split("/")[1]) for x in parts]))
V = np.array(verts); VTS = np.array(vts)

s = 0.3048
def to_blender(o):  # centroid transform
    return np.array([-s*o[0], -s*o[2], s*o[1]])

dec_idx = list(range(20020, 21978))
spread, point = [], []
for i in dec_idx:
    vi, ti = faces[i]
    uv = VTS[np.array(ti)-1]
    sp = uv[:,0].max()-uv[:,0].min() + uv[:,1].max()-uv[:,1].min()
    c = to_blender(V[np.array(vi)-1].mean(axis=0))
    (spread if sp > 0.001 else point).append((i, c, uv))

print("=== 176 spread decal faces: 3D clusters (blender coords x=横向 y=船长前+ z=上+) ===")
cs = np.array([c for _, c, _ in spread])
print("x range", cs[:,0].min().round(1), cs[:,0].max().round(1))
print("y range", cs[:,1].min().round(1), cs[:,1].max().round(1))
print("z range", cs[:,2].min().round(1), cs[:,2].max().round(1))
# simple clustering by rounding
from collections import Counter
cl = Counter((round(c[0]/20)*20, round(c[1]/20)*20, round(c[2]/10)*10) for _, c, _ in spread)
for k, v in sorted(cl.items(), key=lambda x:-x[1])[:20]:
    print("cluster", k, "n=", v)

print("=== point decal faces (1782) 3D bbox ===")
cp = np.array([c for _, c, _ in point])
print("x", cp[:,0].min().round(1), cp[:,0].max().round(1), "y", cp[:,1].min().round(1), cp[:,1].max().round(1), "z", cp[:,2].min().round(1), cp[:,2].max().round(1))

# UV area of spread faces: which decalmap regions
print("=== spread faces UV regions ===")
for i, c, uv in spread[:0]:
    pass
regions = Counter()
for i, c, uv in spread:
    um = uv[:,0].mean() % 1.0; vm = uv[:,1].mean() % 1.0
    regions[(round(um*8)/8, round(vm*8)/8)] += 1
for k, v in sorted(regions.items(), key=lambda x:-x[1]):
    print("UVregion(u,v)", k, "n=", v)

# save spread face info for later
json.dump({"spread_mset": [i for i,_,_ in spread],
           "spread_centroid_bl": [list(map(float,c)) for _,c,_ in spread],
           "point_mset": [i for i,_,_ in point]},
          open("_off_decal_faces.json","w"))
