import sys
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from blender_mcp import execute

code = r'''
import bpy, json
bpy.ops.wm.open_mainfile(filepath=r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore\Odyssey_Class_EnterpriseF.blend")
sc = bpy.context.scene
out = {"scene": sc.name, "engine": sc.render.engine, "res": [sc.render.resolution_x, sc.render.resolution_y]}
out["objects"] = []
for o in bpy.data.objects:
    out["objects"].append({"name": o.name, "type": o.type, "parent": o.parent.name if o.parent else None,
                           "hide_render": o.hide_render,
                           "npoly": len(o.data.polygons) if o.type=="MESH" else 0,
                           "mats": [ms.material.name if ms.material else None for ms in o.material_slots] if o.type=="MESH" else []})
out["collections"] = [c.name for c in bpy.data.collections]
out["materials"] = [m.name for m in bpy.data.materials]
out["images"] = [(i.name, i.size[:], i.filepath) for i in bpy.data.images]
out["cameras"] = [o.name for o in bpy.data.objects if o.type=="CAMERA"]
out["lights"] = [(o.name, o.data.type, o.data.energy, tuple(round(v,3) for v in o.data.color)) for o in bpy.data.objects if o.type=="LIGHT"]
print(json.dumps(out, ensure_ascii=False, indent=1))
'''
print(execute(code, timeout=600))
