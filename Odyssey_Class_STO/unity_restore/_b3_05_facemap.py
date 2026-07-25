import json
import numpy as np

base = r"D:\zhuo mian chong wu\Odyssey_Class_STO"
bc = np.array(json.load(open(base + r"\unity_restore\_b3_blend_centroids.json")), dtype=np.float64)

def load_obj(path):
    vs = []; faces = []; uvs = []
    with open(path, "r", errors="replace") as f:
        for line in f:
            if line.startswith("v "):
                p = line.split(); vs.append((float(p[1]), float(p[2]), float(p[3])))
            elif line.startswith("vt "):
                p = line.split(); uvs.append((float(p[1]), float(p[2])))
            elif line.startswith("f "):
                idx = [int(x.split("/")[0]) - 1 for x in line.split()[1:]]
                faces.append(idx)
    return np.array(vs), faces, uvs

vs, faces, uvs = load_obj(base + r"\models\obj\Odyssey_Class_LOD0_high_mirrorX.obj")
oc = np.array([vs[f].mean(axis=0) for f in faces])  # obj 面心
print("obj faces:", len(oc), "blend faces:", len(bc))

# blend -> obj 空间: obj = (bx, bz, -by) / 0.3048
bc_obj = np.stack([bc[:, 0], bc[:, 2], -bc[:, 1]], axis=1) / 0.3048

# 最近邻匹配(网格哈希)
from collections import defaultdict
grid = defaultdict(list)
cell = 0.5
keys = np.floor(oc / cell).astype(int)
for i, k in enumerate(keys):
    grid[tuple(k)].append(i)

assign = np.full(len(bc_obj), -1, dtype=int)
dist = np.full(len(bc_obj), 1e9)
for i, p in enumerate(bc_obj):
    k = np.floor(p / cell).astype(int)
    best = -1; bd = 1e9
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                for j in grid.get((k[0]+dx, k[1]+dy, k[2]+dz), ()):
                    d = np.abs(oc[j] - p).max()
                    if d < bd:
                        bd = d; best = j
    assign[i] = best; dist[i] = bd

print("max dist:", dist.max(), "mean dist:", dist.mean())
print("dist>0.5:", int((dist > 0.5).sum()), " dist>1.0:", int((dist > 1.0).sum()))
used = np.unique(assign)
print("unique obj faces used:", len(used))
dup = len(assign) - len(used)
print("dup assignments:", dup)
unused = sorted(set(range(len(oc))) - set(used.tolist()))
print("obj faces not matched (expect ~4):", len(unused), unused[:20])

def group_of(fi):
    if fi <= 18213: return 0
    if fi <= 20019: return 1
    return 2
groups = np.array([group_of(f) for f in assign])
print("group counts (Hull/Winpods/Decals):", np.bincount(groups))

out = {
    "blend_face_to_obj_face": assign.tolist(),
    "blend_face_group": groups.tolist(),
    "match_max_dist": float(dist.max()),
    "unmatched_obj_faces": unused,
}
json.dump(out, open(base + r"\unity_restore\_b3_blend_face_groups.json", "w"))
print("saved _b3_blend_face_groups.json")

# 保存 OBJ UV(按 obj face index)供后续恢复核对
json.dump({"faces_vt": None}, open(base + r"\unity_restore\_b3_tmp.json", "w"))  # placeholder
