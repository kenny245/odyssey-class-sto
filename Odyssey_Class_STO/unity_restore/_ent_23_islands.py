import sys
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from blender_mcp import execute

code = r'''
import bpy, json
ob = bpy.data.objects["Odyssey_Class"]
me = ob.data

# IMPORTANT: first UNDO the previous union-flip (flip back with same centers) to restore original,
# then regroup into islands and flip each island around its own center.
# Previous flip: u' = 2*uc - u with uc=0.413 (UVTextR) / 0.411 (UVTextN) on dorsal faces.
# Flipping again with the same center restores original exactly.
for layer_name, uc_prev in (("UVTextR", 0.413), ("UVTextN", 0.411)):
    uv = me.uv_layers[layer_name].data
    for p in me.polygons:
        c = p.center
        if not (c.z > 38 and c.y < -150 and p.normal.z > 0.3):
            continue
        us = [uv[li].uv for li in p.loop_indices]
        if all(abs(u.x) < 0.005 and abs(u.y) < 0.005 for u in us):
            continue
        for li in p.loop_indices:
            uv[li].uv.x = 2*uc_prev - uv[li].uv.x

report = []
for layer_name in ("UVTextR", "UVTextN"):
    uv = me.uv_layers[layer_name].data
    occ = set()
    for p in me.polygons:
        us = [uv[li].uv for li in p.loop_indices]
        if all(abs(u.x) < 0.005 and abs(u.y) < 0.005 for u in us):
            continue
        occ.add(p.index)
    # adjacency via shared edges
    edge2faces = {}
    for pi in occ:
        for ek in me.polygons[pi].edge_keys:
            edge2faces.setdefault(ek, []).append(pi)
    adj = {pi: set() for pi in occ}
    for ek, fs in edge2faces.items():
        for a in fs:
            for b in fs:
                if a != b:
                    adj[a].add(b)
    # connected components
    seen = set()
    islands = []
    for pi in occ:
        if pi in seen: continue
        stack = [pi]; comp = []
        while stack:
            q = stack.pop()
            if q in seen: continue
            seen.add(q); comp.append(q)
            stack.extend(adj[q])
        islands.append(comp)
    for comp in islands:
        # only dorsal saucer clusters
        cs = [me.polygons[i].center for i in comp]
        cx = sum(c.x for c in cs)/len(cs); cy = sum(c.y for c in cs)/len(cs); cz = sum(c.z for c in cs)/len(cs)
        if not (cz > 38 and cy < -150):
            # report but don't flip
            report.append({"layer": layer_name, "n": len(comp), "c": [round(cx,1), round(cy,1), round(cz,1)], "flip": False})
            continue
        u0 = 1e9; u1 = -1e9
        for pi in comp:
            for li in me.polygons[pi].loop_indices:
                u = uv[li].uv
                u0 = min(u0, u.x); u1 = max(u1, u.x)
        uc = 0.5*(u0+u1)
        for pi in comp:
            for li in me.polygons[pi].loop_indices:
                uv[li].uv.x = 2*uc - uv[li].uv.x
        report.append({"layer": layer_name, "n": len(comp), "c": [round(cx,1), round(cy,1), round(cz,1)], "flip": True, "uc": round(uc,3)})

print(json.dumps(report, indent=0))
bpy.ops.wm.save_mainfile()
print("SAVED")
'''
print(execute(code, timeout=600))
