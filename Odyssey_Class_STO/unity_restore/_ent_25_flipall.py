import sys
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from blender_mcp import execute

code = r'''
import bpy, json
ob = bpy.data.objects["Odyssey_Class"]
me = ob.data

# STEP 1: undo island flips (flip each dorsal island around its current own center)
def islands(layer_name, zmin, cond):
    uv = me.uv_layers[layer_name].data
    occ = set()
    for p in me.polygons:
        us = [uv[li].uv for li in p.loop_indices]
        if all(abs(u.x) < 0.005 and abs(u.y) < 0.005 for u in us):
            continue
        if not cond(p):
            continue
        occ.add(p.index)
    edge2faces = {}
    for pi in occ:
        for ek in me.polygons[pi].edge_keys:
            edge2faces.setdefault(ek, []).append(pi)
    adj = {pi: set() for pi in occ}
    for ek, fs in edge2faces.items():
        for a in fs:
            for b in fs:
                if a != b: adj[a].add(b)
    seen = set(); comps = []
    for pi in occ:
        if pi in seen: continue
        st = [pi]; comp = []
        while st:
            q = st.pop()
            if q in seen: continue
            seen.add(q); comp.append(q); st.extend(adj[q])
        comps.append(comp)
    return uv, comps

cond_dorsal = lambda p: (p.center.z > 38 and p.center.y < -150 and p.normal.z > 0.3)
for ln in ("UVTextR", "UVTextN"):
    uv, comps = islands(ln, 38, cond_dorsal)
    n = 0
    for comp in comps:
        u0 = 1e9; u1 = -1e9
        for pi in comp:
            for li in me.polygons[pi].loop_indices:
                u = uv[li].uv; u0 = min(u0, u.x); u1 = max(u1, u.x)
        uc = 0.5*(u0+u1)
        for pi in comp:
            for li in me.polygons[pi].loop_indices:
                uv[li].uv.x = 2*uc - uv[li].uv.x
        n += 1
    print("UNDO island", ln, n)

# STEP 2: flip ALL saucer text (y < -150, z > 30, any normal) around per-side-per-layer union center
cond_all = lambda p: (p.center.y < -150 and p.center.z > 30)
for ln in ("UVTextR", "UVTextN"):
    uv = me.uv_layers[ln].data
    groups = {"R": [], "L": []}
    for p in me.polygons:
        if not cond_all(p): continue
        us = [uv[li].uv for li in p.loop_indices]
        if all(abs(u.x) < 0.005 and abs(u.y) < 0.005 for u in us):
            continue
        groups["R" if p.center.x > 0 else "L"].append(p.index)
    for side, polys in groups.items():
        u0 = 1e9; u1 = -1e9
        for pi in polys:
            for li in me.polygons[pi].loop_indices:
                u = uv[li].uv; u0 = min(u0, u.x); u1 = max(u1, u.x)
        uc = 0.5*(u0+u1)
        for pi in polys:
            for li in me.polygons[pi].loop_indices:
                uv[li].uv.x = 2*uc - uv[li].uv.x
        print("FLIPALL", ln, side, len(polys), "uc", round(uc,3))

bpy.ops.wm.save_mainfile()
print("SAVED")
'''
print(execute(code, timeout=600))
