import json

bc = json.load(open("_blender_centroids.json"))
verts, faces = [], []
with open(r"reverse\mset\extracted\_Ships_Fed_Odyssey_Class_01_Complete.obj", encoding="utf-8", errors="replace") as f:
    for line in f:
        if line.startswith("v "):
            p = line.split(); verts.append((float(p[1]), float(p[2]), float(p[3])))
        elif line.startswith("f "):
            faces.append([int(x.split("/")[0]) for x in line.split()[1:]])
oc = []
for f in faces:
    c = [0.0, 0.0, 0.0]
    for vi in f:
        v = verts[vi-1]
        c[0] += v[0]; c[1] += v[1]; c[2] += v[2]
    n = len(f)
    oc.append([c[0]/n, c[1]/n, c[2]/n])

perm = (0, 2, 1); signs = (-1, -1, 1)
N = min(len(oc), len(bc))

# robust per-axis affine fit: iterate LS on first 3000, drop worst 30%, x3
def fit(idxs):
    ss, tt = [], []
    for j in range(3):
        u = [signs[j]*oc[i][perm[j]] for i in idxs]
        b = [bc[i][j] for i in idxs]
        n = len(idxs)
        mu = sum(u)/n; mb = sum(b)/n
        cov = sum((u[k]-mu)*(b[k]-mb) for k in range(n))
        var = sum((u[k]-mu)**2 for k in range(n))
        s = cov/var
        ss.append(s); tt.append(mb - s*mu)
    return ss, tt

idxs = list(range(3000))
for it in range(4):
    ss, tt = fit(idxs)
    res = []
    for k, i in enumerate(idxs):
        d = sum(abs(signs[j]*ss[j]*oc[i][perm[j]] + tt[j] - bc[i][j]) for j in range(3))
        res.append((d, i))
    res.sort()
    keep = int(len(res)*0.7)
    idxs = sorted(i for _, i in res[:keep])
import statistics
allres = []
for i in range(N):
    d = sum(abs(signs[j]*ss[j]*oc[i][perm[j]] + tt[j] - bc[i][j]) for j in range(3))
    allres.append(d)
print("per-axis s:", [round(x,6) for x in ss], "t:", [round(x,4) for x in tt])
print("median res:", round(statistics.median(allres),4), "p90:", round(sorted(allres)[int(N*0.9)],3), "max:", round(max(allres),2))
runs = []
start = None
for i, d in enumerate(allres):
    if d > 1.0 and start is None:
        start = i
    elif d <= 1.0 and start is not None:
        runs.append((start, i-1)); start = None
if start is not None: runs.append((start, N-1))
print("runs res>1:", runs[:25])
json.dump({"s": ss, "t": tt, "perm": perm, "signs": signs}, open("_off_transform.json","w"))
