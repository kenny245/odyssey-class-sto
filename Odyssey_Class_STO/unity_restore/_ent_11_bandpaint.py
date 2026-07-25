import sys
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from blender_mcp import execute

code = r'''
import bpy, json, math
from mathutils import Vector
ob = bpy.data.objects["Odyssey_Class"]
me = ob.data
dbg = bpy.data.materials["DEBUG_PINK"]
slot = list(ob.material_slots).index(ob.material_slots["DEBUG_PINK"])

sel = []
for p in me.polygons:
    if p.material_index != 0:
        continue
    c = p.center
    if not (-500 <= c.y <= -50):
        continue
    r = math.hypot(c.x/186.0, (c.y+275.0)/215.0)
    lim = 0.90 if c.y < -380 else 0.94
    if r > lim and 26 <= c.z <= 52:
        sel.append(p.index)
print("SELECTED", len(sel))
saved = {}
for pi in sel:
    saved[pi] = me.polygons[pi].material_index
    me.polygons[pi].material_index = slot
json.dump(saved, open(r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore\_ent_band_saved.json","w"))

sc = bpy.context.scene
cam = bpy.data.objects["RenderCam"]
sc.render.resolution_x = 1280; sc.render.resolution_y = 800
# top view of saucer
cam.location = Vector((0, -275, 700))
cam.rotation_euler = (Vector((0,-275,30)) - cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens = 50
sc.render.filepath = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore\_ent_band_top.png"
bpy.ops.render.render(write_still=True)
# 45-ish side
cam.location = Vector((450, 150, 350))
cam.rotation_euler = (Vector((0,-250,20)) - cam.location).to_track_quat('-Z','Y').to_euler()
sc.render.filepath = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore\_ent_band_45.png"
bpy.ops.render.render(write_still=True)
print("DONE")
'''
print(execute(code, timeout=600))
