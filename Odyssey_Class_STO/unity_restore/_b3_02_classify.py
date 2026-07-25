import sys
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from blender_mcp import execute

code = r'''
import bpy, json
from collections import Counter
me = [o for o in bpy.data.objects if o.type=='MESH'][0].data
uv = me.uv_layers.active.data
n = len(me.polygons)
print("total polys:", n)

# classify each face by UV signature
point_faces = []   # winpods signature: UV area ~ 0 (all loops same point)
decal_faces = []   # UV within [0,1] and small-ish quad in decalmap regions
hull_faces = []
info = []
for p in me.polygons:
    us = [uv[li].uv.x for li in p.loop_indices]
    vs = [uv[li].uv.y for li in p.loop_indices]
    du = max(us)-min(us); dv = max(vs)-min(vs)
    cu = sum(us)/len(us); cv = sum(vs)/len(vs)
    if du < 0.001 and dv < 0.001:
        point_faces.append((p.index, round(cu,5), round(cv,5)))
    elif -0.05 <= cu <= 1.05 and -0.05 <= cv <= 1.05 and du < 1.0 and dv < 1.0:
        decal_faces.append((p.index, round(cu,4), round(cv,4), round(du,4), round(dv,4)))
    else:
        hull_faces.append(p.index)

print("point(UV单点) faces:", len(point_faces))
if point_faces:
    idxs = [f[0] for f in point_faces]
    print("  idx range:", min(idxs), max(idxs))
    pts = Counter((f[1],f[2]) for f in point_faces)
    print("  distinct points:", len(pts), pts.most_common(8))
print("decal-candidate faces:", len(decal_faces))
if decal_faces:
    idxs = [f[0] for f in decal_faces]
    print("  idx range:", min(idxs), max(idxs))
    print("  sample:", decal_faces[:6])
print("hull faces:", len(hull_faces))

# index histogram in 1000-blocks for point + decal faces
def hist(idxs):
    h = Counter(i//1000 for i in idxs)
    return dict(sorted(h.items()))
print("point idx hist(千位):", hist([f[0] for f in point_faces]))
print("decal idx hist(千位):", hist([f[0] for f in decal_faces]))

# where are point faces NOT? check json ranges overlap
json_win = set(range(18214,20020)); json_dec = set(range(20020,21978))
ps = set(f[0] for f in point_faces); ds = set(f[0] for f in decal_faces)
print("point∩json_win:", len(ps & json_win), " point∩json_dec:", len(ps & json_dec), " point outside json(>21973):", len([i for i in ps if i>=21974]))
print("decal∩json_dec:", len(ds & json_dec), " decal∩json_win:", len(ds & json_win))
'''
print(execute(code))
