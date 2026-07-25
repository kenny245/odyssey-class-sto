import json
import numpy as np

# parse OBJ with vt
vts = []
faces = []  # list of (v_idx_list, vt_idx_list)
with open(r"reverse\mset\extracted\_Ships_Fed_Odyssey_Class_01_Complete.obj", encoding="utf-8", errors="replace") as f:
    for line in f:
        if line.startswith("vt "):
            p = line.split()
            vts.append((float(p[1]), float(p[2])))
        elif line.startswith("f "):
            parts = line.split()[1:]
            vi, ti = [], []
            for x in parts:
                a = x.split("/")
                vi.append(int(a[0]))
                ti.append(int(a[1]) if len(a) > 1 and a[1] else 0)
            faces.append((vi, ti))
print("vts", len(vts), "faces", len(faces))
VTS = np.array(vts)

def face_uv_mean(ti):
    return VTS[np.array(ti)-1].mean(axis=0)

# analyze groups by mset face index
groups = {"hull": (0, 18213), "winpods": (18214, 20019), "decals": (20020, 21977)}
for name, (a, b) in groups.items():
    us, vs, spreads = [], [], []
    for i in range(a, b+1):
        vi, ti = faces[i]
        uv = VTS[np.array(ti)-1]
        us.append(uv[:,0].mean()); vs.append(uv[:,1].mean())
        spreads.append(uv[:,0].max()-uv[:,0].min() + uv[:,1].max()-uv[:,1].min())
    us = np.array(us); vs = np.array(vs); spreads = np.array(spreads)
    pt = (spreads < 0.001).sum()
    print(f"{name}: n={b-a+1}  u[{us.min():.3f},{us.max():.3f}] v[{vs.min():.3f},{vs.max():.3f}]  single-point faces={pt}  spread median={np.median(spreads):.4f}")

# decals: cluster single-point UV locations
a, b = groups["decals"]
pts = {}
for i in range(a, b+1):
    vi, ti = faces[i]
    uv = VTS[np.array(ti)-1]
    sp = uv[:,0].max()-uv[:,0].min() + uv[:,1].max()-uv[:,1].min()
    if sp < 0.001:
        key = (round(uv[:,0].mean(),3), round(uv[:,1].mean(),3))
        pts[key] = pts.get(key, 0) + 1
print("decals single-point clusters (top 15):", sorted(pts.items(), key=lambda x:-x[1])[:15])

# winpods single-point clusters
a, b = groups["winpods"]
pts = {}
for i in range(a, b+1):
    vi, ti = faces[i]
    uv = VTS[np.array(ti)-1]
    sp = uv[:,0].max()-uv[:,0].min() + uv[:,1].max()-uv[:,1].min()
    if sp < 0.001:
        key = (round(uv[:,0].mean(),3), round(uv[:,1].mean(),3))
        pts[key] = pts.get(key, 0) + 1
print("winpods single-point clusters (top 15):", sorted(pts.items(), key=lambda x:-x[1])[:15])
