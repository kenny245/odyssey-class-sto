import json, itertools

# load blender centroids
bc = json.load(open("_blender_centroids.json"))
# load obj
verts, faces = [], []
with open(r"reverse\mset\extracted\_Ships_Fed_Odyssey_Class_01_Complete.obj", encoding="utf-8", errors="replace") as f:
    for line in f:
        if line.startswith("v "):
            p = line.split(); verts.append((float(p[1]), float(p[2]), float(p[3])))
        elif line.startswith("f "):
            faces.append([int(x.split("/")[0]) for x in line.split()[1:]])
print("obj verts", len(verts), "faces", len(faces), "blender polys", len(bc))

oc = []
for f in faces:
    c = [0.0, 0.0, 0.0]
    for vi in f:
        v = verts[vi-1]
        c[0] += v[0]; c[1] += v[1]; c[2] += v[2]
    n = len(f)
    oc.append([c[0]/n, c[1]/n, c[2]/n])

# bboxes
def bbox(pts):
    mn = [min(p[i] for p in pts) for i in range(3)]
    mx = [max(p[i] for p in pts) for i in range(3)]
    return mn, mx
omn, omx = bbox(verts)
bmn, bmx = bbox(bc)
print("obj bbox", [round(v,1) for v in omn], [round(v,1) for v in omx])
print("bl  bbox", [round(v,1) for v in bmn], [round(v,1) for v in bmx])

# try all 48 axis permutations/signs mapping obj->blender (pure axis swap + sign, no translation assumed but allow translation)
# score on first 200 faces
best = None
for perm in itertools.permutations(range(3)):
    for signs in itertools.product([1,-1], repeat=3):
        # blender[j] = signs[j]*obj[perm[j]] * s + t[j]; estimate s from extents
        # use extent ratios
        err = 0.0
        # estimate scale from x extents
        oe = [omx[i]-omn[i] for i in range(3)]
        be = [bmx[i]-bmn[i] for i in range(3)]
        s = be[0]/oe[perm[0]] if oe[perm[0]] else 0
        t = [bmn[j] + be[j]/2 - signs[j]*s*(omn[perm[j]]+oe[perm[j]]/2) for j in range(3)]
        for i in range(0, 400):
            o = oc[i]; b = bc[i]
            for j in range(3):
                err += abs(signs[j]*s*o[perm[j]] + t[j] - b[j])
        if best is None or err < best[0]:
            best = (err, perm, signs, s, t)
err, perm, signs, s, t = best
print("best transform: perm", perm, "signs", signs, "scale", round(s,5), "t", [round(x,2) for x in t], "err400", round(err,1))

def mapped(o):
    return [signs[j]*s*o[perm[j]] + t[j] for j in range(3)]

# sequence comparison: find where index alignment breaks
matches = 0
mismatch_at = []
for i in range(min(len(oc), len(bc))):
    m = mapped(oc[i]); b = bc[i]
    d = sum(abs(m[j]-b[j]) for j in range(3))
    if d < 1.0:
        matches += 1
    else:
        if len(mismatch_at) < 30:
            mismatch_at.append((i, round(d,2)))
print("direct index matches:", matches, "/", min(len(oc), len(bc)))
print("first mismatches:", mismatch_at[:30])
