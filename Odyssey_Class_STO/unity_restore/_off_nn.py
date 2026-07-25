import json
import numpy as np

bc = np.array(json.load(open("_blender_centroids.json")))
verts, faces = [], []
with open(r"reverse\mset\extracted\_Ships_Fed_Odyssey_Class_01_Complete.obj", encoding="utf-8", errors="replace") as f:
    for line in f:
        if line.startswith("v "):
            p = line.split(); verts.append((float(p[1]), float(p[2]), float(p[3])))
        elif line.startswith("f "):
            faces.append([int(x.split("/")[0]) for x in line.split()[1:]])
V = np.array(verts)
oc = np.array([V[np.array(f)-1].mean(axis=0) for f in faces])

# transform obj -> blender space: b = s*signs*o[perm]
s = 0.3048; perm = (0, 2, 1); signs = (-1, -1, 1)
ot = np.empty_like(oc)
for j in range(3):
    ot[:, j] = signs[j]*s*oc[:, perm[j]]

try:
    from scipy.spatial import cKDTree
    tree = cKDTree(ot)
    dist, idx = tree.query(bc, k=1)
    print("scipy NN done")
except ImportError:
    # chunked brute force
    idx = np.empty(len(bc), dtype=int)
    dist = np.empty(len(bc))
    for a in range(0, len(bc), 512):
        B = bc[a:a+512]
        d = ((B[:, None, :] - ot[None, :, :])**2).sum(axis=2)
        ii = d.argmin(axis=1)
        idx[a:a+512] = ii
        dist[a:a+512] = np.sqrt(d[np.arange(len(B)), ii])
    print("brute NN done")

dist = np.asarray(dist); idx = np.asarray(idx)
print("residual: median", float(np.median(dist)), "p99", float(np.percentile(dist, 99)), "max", float(dist.max()))
bad = np.where(dist > 0.5)[0]
print("blender polys with NN residual>0.5:", len(bad), bad[:20].tolist())
# uniqueness: how many obj faces are matched, collisions
uniq, counts = np.unique(idx, return_counts=True)
print("unique obj faces used:", len(uniq), "of", len(oc))
coll = uniq[counts > 1]
print("obj faces matched by >1 blender poly:", len(coll), coll[:20].tolist())
unmatched = np.setdiff1d(np.arange(len(oc)), uniq)
print("unmatched obj faces (expect ~4 dropped):", len(unmatched), unmatched.tolist())
# save mapping
json.dump({"poly_to_mset": idx.tolist(), "residual": dist.tolist(),
           "unmatched_mset": unmatched.tolist()},
          open("_off_poly_map.json", "w"))
print("saved _off_poly_map.json")
# where are the unmatched obj faces (group)?
groups = []
for u in unmatched:
    g = "hull" if u <= 18213 else ("winpods" if u <= 20019 else "decals")
    groups.append((int(u), g))
print("unmatched by group:", groups)
