import sys
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from blender_mcp import execute

code = r'''
import bpy, json, math
from mathutils import Vector
sc = bpy.context.scene
ob = bpy.data.objects["Odyssey_Class"]
me = ob.data

# debug material
dbg = bpy.data.materials.get("DEBUG_PINK")
if not dbg:
    dbg = bpy.data.materials.new("DEBUG_PINK")
    dbg.use_nodes = True
    bsdf = dbg.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (1, 0, 0.5, 1)
    bsdf.inputs["Emission Color"].default_value = (1, 0, 0.5, 1)
    bsdf.inputs["Emission Strength"].default_value = 8.0
if ob.material_slots.get("DEBUG_PINK") is None:
    ob.data.materials.append(dbg)
slot = list(ob.material_slots).index(ob.material_slots["DEBUG_PINK"])

cands = [46, 109, 137, 185, 3740, 3741, 3742, 5833, 5834, 5835, 17509, 17695, 3221, 5504]
saved = {}
for pi in cands:
    saved[pi] = me.polygons[pi].material_index
    me.polygons[pi].material_index = slot
import json as j
open(r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore\_ent_debug_saved.json","w").write(j.dumps(saved))

# aft camera
cam = bpy.data.objects["RenderCam"]
tgt = Vector((0, -90, 30))
pos = Vector((0, 480, 55))
d = tgt - pos
cam.location = pos
cam.rotation_euler = d.to_track_quat('-Z','Y').to_euler()
cam.data.lens = 50
sc.render.resolution_x = 1280; sc.render.resolution_y = 800
sc.render.filepath = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore\_ent_debug_impulse.png"
bpy.ops.render.render(write_still=True)
print("DONE", len(cands))
'''
print(execute(code, timeout=600))
