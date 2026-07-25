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

d = json.load(open("_off_decal_faces.json"))
point = d["point_mset"]; spread = d["spread_mset"]

def tri_area(a, b, c):
    return 0.5*np.linalg.norm(np.cross(b-a, c-a))

areas_p = []
cs_p = []
for i in point:
    vi, ti = faces[i]
    pts = V[np.array(vi)-1]
    areas_p.append(tri_area(pts[0], pts[1], pts[2]))
    c = pts.mean(axis=0)
    cs_p.append([-s*c[0], -s*c[2], s*c[1]])
areas_p = np.array(areas_p); cs_p = np.array(cs_p)
print("point faces area(obj units^2): median", np.median(areas_p).round(3), "mean", areas_p.mean().round(3), "max", areas_p.max().round(2))
areas_s = []
for i in spread:
    vi, ti = faces[i]
    pts = V[np.array(vi)-1]
    areas_s.append(tri_area(pts[0], pts[1], pts[2]))
areas_s = np.array(areas_s)
print("spread faces area: median", np.median(areas_s).round(3), "mean", areas_s.mean().round(3), "max", areas_s.max().round(2))

# 3D clustering of point faces
from collections import Counter
cl = Counter((round(c[0]/40)*40, round(c[1]/40)*40, round(c[2]/20)*20) for c in cs_p)
print("point-face 3D clusters (x,y,z blender, 40/40/20 grid) top 25:")
for k, v in sorted(cl.items(), key=lambda x:-x[1])[:25]:
    print("  ", k, "n=", v)

# also: which UV cluster goes with which 3D area? split by uv cluster
uvgroups = {}
for i in point:
    vi, ti = faces[i]
    uv = VTS[np.array(ti)-1]
    key = (round(uv[:,0].mean(),2), round(uv[:,1].mean(),2))
    uvgroups.setdefault(key, []).append(i)
for key, lst in sorted(uvgroups.items(), key=lambda x:-len(x[1]))[:5]:
    cs = []
    for i in lst:
        vi, ti = faces[i]
        c = V[np.array(vi)-1].mean(axis=0)
        cs.append([-s*c[0], -s*c[2], s*c[1]])
    cs = np.array(cs)
    print(f"UV cluster {key}: n={len(lst)} 3D bbox x[{cs[:,0].min():.0f},{cs[:,0].max():.0f}] y[{cs[:,1].min():.0f},{cs[:,1].max():.0f}] z[{cs[:,2].min():.0f},{cs[:,2].max():.0f}]")
