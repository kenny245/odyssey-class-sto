import json, itertools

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

# transform: b = (-s*ox, -s*oz, s*oy) + t ; fit s,t by least squares over ALL pairs assuming same index
perm = (0, 2, 1); signs = (-1, -1, 1)
N = min(len(oc), len(bc))
# least squares for s and t per axis: b_j = signs_j * s * o_perm + t_j
# closed form: s = sum((b - tb)*(sgn*o - to)) ... solve jointly: let u = sgn*o_perm
# b = s*u + t  =>  s = cov(u,b)/var(u), t = mean(b) - s*mean(u)
ss = []
tt = []
for j in range(3):
    u = [signs[j]*oc[i][perm[j]] for i in range(N)]
    b = [bc[i][j] for i in range(N)]
    mu = sum(u)/N; mb = sum(b)/N
    cov = sum((u[i]-mu)*(b[i]-mb) for i in range(N))
    var = sum((u[i]-mu)**2 for i in range(N))
    s = cov/var
    ss.append(s); tt.append(mb - s*mu)
print("fitted s per axis:", [round(x,6) for x in ss], "t:", [round(x,4) for x in tt])
s = sum(ss)/3
t = tt
def mapped(o):
    return [signs[j]*s*o[perm[j]] + t[j] for j in range(3)]

res = []
for i in range(N):
    m = mapped(oc[i]); b = bc[i]
    d = sum(abs(m[j]-b[j]) for j in range(3))
    res.append(d)
import statistics
print("median residual:", round(statistics.median(res),4), "mean:", round(statistics.mean(res),4))
# find spikes (dropped faces shift => big residuals from that point on until re-sync)
spikes = [(i, round(d,2)) for i, d in enumerate(res) if d > 2.0]
print("num residuals>2:", len(spikes))
print("first 40 spikes:", spikes[:40])
# check where long runs of big residuals start/end
runs = []
start = None
for i, d in enumerate(res):
    if d > 2.0 and start is None:
        start = i
    elif d <= 2.0 and start is not None:
        runs.append((start, i-1)); start = None
if start is not None:
    runs.append((start, N-1))
print("big-residual runs:", runs[:20])
