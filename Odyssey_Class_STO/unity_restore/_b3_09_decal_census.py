import json
from PIL import Image
import numpy as np

base = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore"
g = json.load(open(base + r"\_b3_blend_face_groups.json"))
assign = g["blend_face_to_obj_face"]; grp = g["blend_face_group"]
bc = np.array(json.load(open(base + r"\_b3_blend_centroids.json")))

obj = r"D:\zhuo mian chong wu\Odyssey_Class_STO\models\obj\Odyssey_Class_LOD0_high_mirrorX.obj"
vts = []; faces_v = []; faces_vt = []
for line in open(obj, errors="replace"):
    if line.startswith("vt "):
        p = line.split(); vts.append((float(p[1]), float(p[2])))
    elif line.startswith("f "):
        faces_v.append([int(x.split("/")[0]) - 1 for x in line.split()[1:]])
        faces_vt.append([int(x.split("/")[1]) - 1 for x in line.split()[1:]])

im = Image.open(base + r"\reverse\materials\png\Ship_Fed_Decalmap_01.png").convert("RGBA")
A = np.asarray(im); W, H = im.size

# 收集 decal 面(blend 索引)
dec = [b for b in range(len(assign)) if grp[b] == 2]
decset = set(dec)

# 通过共享顶点(blend 顶点==obj 顶点)聚类
from collections import defaultdict
v2f = defaultdict(list)
for b in dec:
    for vi in faces_v[assign[b]]:
        v2f[vi].append(b)
seen = set(); clusters = []
for b in dec:
    if b in seen: continue
    stack = [b]; seen.add(b); cl = []
    while stack:
        x = stack.pop(); cl.append(x)
        for vi in faces_v[assign[x]]:
            for nb in v2f[vi]:
                if nb not in seen:
                    seen.add(nb); stack.append(nb)
    clusters.append(cl)

print("decal clusters:", len(clusters))
rows = []
for cl in clusters:
    pts = bc[cl]
    mn = pts.min(axis=0); mx = pts.max(axis=0)
    size = mx - mn
    cen = pts.mean(axis=0)
    # UV 区
    uvs = []
    for b in cl:
        uvs += [vts[t] for t in faces_vt[assign[b]]]
    uu = np.array([u % 1.0 for u, v in uvs]); vv = np.array([v % 1.0 for u, v in uvs])
    # 采样主色
    cu = float(uu.mean()); cv = float(vv.mean())
    x = int(cu * W) % W; y = int((1 - cv) * H) % H
    r, g_, b_, al = A[y, x]
    rows.append(dict(n=len(cl), cen=np.round(cen, 1).tolist(), size=np.round(size, 1).tolist(),
                     uv=[round(float(uu.min()), 3), round(float(uu.max()), 3), round(float(vv.min()), 3), round(float(vv.max()), 3)],
                     col=[int(r), int(g_), int(b_), int(al)], faces=sorted(cl)))
rows.sort(key=lambda r: -r["n"])
for i, r in enumerate(rows):
    if r["n"] >= 4 or r["col"][3] < 128:
        print(i, "n=", r["n"], "cen=", r["cen"], "size=", r["size"], "uv=", r["uv"], "col=", r["col"])
json.dump(rows, open(base + r"\_b3_decal_clusters.json", "w"))
print("saved _b3_decal_clusters.json, total clusters:", len(rows))
