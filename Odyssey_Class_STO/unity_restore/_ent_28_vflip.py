import sys
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from blender_mcp import execute

code = r'''
import bpy, json
ob = bpy.data.objects["Odyssey_Class"]
me = ob.data

cond = lambda p: (p.center.y < -150 and p.center.z > 30)
for ln in ("UVTextR", "UVTextN"):
    uv = me.uv_layers[ln].data
    groups = {"R": [], "L": []}
    for p in me.polygons:
        if not cond(p): continue
        us = [uv[li].uv for li in p.loop_indices]
        if all(abs(u.x) < 0.005 and abs(u.y) < 0.005 for u in us):
            continue
        groups["R" if p.center.x > 0 else "L"].append(p.index)
    for side, polys in groups.items():
        # 1) undo u-flip (restore original u): flip u around current union center again
        u0 = 1e9; u1 = -1e9
        for pi in polys:
            for li in me.polygons[pi].loop_indices:
                u = uv[li].uv; u0 = min(u0, u.x); u1 = max(u1, u.x)
        uc = 0.5*(u0+u1)
        for pi in polys:
            for li in me.polygons[pi].loop_indices:
                uv[li].uv.x = 2*uc - uv[li].uv.x
        # 2) flip v around union v center
        v0 = 1e9; v1 = -1e9
        for pi in polys:
            for li in me.polygons[pi].loop_indices:
                u = uv[li].uv; v0 = min(v0, u.y); v1 = max(v1, u.y)
        vc = 0.5*(v0+v1)
        for pi in polys:
            for li in me.polygons[pi].loop_indices:
                uv[li].uv.y = 2*vc - uv[li].uv.y
        print("U-RESTORED + V-FLIPPED", ln, side, len(polys), "uc", round(uc,3), "vc", round(vc,3))

bpy.ops.wm.save_mainfile()
print("SAVED")

from mathutils import Vector
sc = bpy.context.scene
cam = bpy.data.objects["RenderCam"]
sc.render.resolution_x = 1600; sc.render.resolution_y = 900
cam.data.lens = 50
tgt = Vector((90, -250, 45))
cam.location = Vector((150, -480, 330))
cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z','Y').to_euler()
sc.render.filepath = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore\_text_pattern_R2.png"
bpy.ops.render.render(write_still=True)
print("DONE")
'''
print(execute(code, timeout=600))
