import sys
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from blender_mcp import execute

code = r'''
import bpy, json
ob = bpy.data.objects["Odyssey_Class"]
me = ob.data
out = {}
out["uv_layers"] = [u.name for u in me.uv_layers]
out["mat_by_index"] = {}
for i, p in enumerate(me.polygons):
    out["mat_by_index"].setdefault(p.material_index, 0)
    out["mat_by_index"][p.material_index] += 1
out["mat_names"] = [ms.material.name if ms.material else None for ms in ob.material_slots]

def dump_nodes(m):
    if not m or not m.use_nodes: return None
    nodes = []
    for n in m.node_tree.nodes:
        d = {"name": n.name, "type": n.type}
        if n.type == "TEX_IMAGE":
            d["image"] = n.image.name if n.image else None
            d["interp"] = n.interpolation
        if n.type == "BSDF_PRINCIPLED":
            for key in ["Base Color", "Metallic", "Roughness", "Emission Color", "Emission Strength", "Alpha", "Normal", "Coat Weight"]:
                inp = n.inputs.get(key)
                if inp is not None:
                    d[key] = [round(v,4) for v in inp.default_value] if hasattr(inp.default_value, "__len__") else round(inp.default_value,4)
            d["links"] = []
            for inp in n.inputs:
                for lk in inp.links:
                    d["links"].append({"to": inp.name, "from_node": lk.from_node.name, "from_socket": lk.from_socket.name})
        nodes.append(d)
    links = [{"from": (l.from_node.name, l.from_socket.name), "to": (l.to_node.name, l.to_socket.name)} for l in m.node_tree.links]
    return {"nodes": nodes, "links": links}

for mn in ["Hull", "Winpods", "Decals"]:
    out["MAT_" + mn] = dump_nodes(bpy.data.materials.get(mn))

# texture coordinate / uvmap nodes per material
for mn in ["Hull", "Winpods", "Decals"]:
    m = bpy.data.materials.get(mn)
    uv = []
    for n in m.node_tree.nodes:
        if n.type == "UVMAP":
            uv.append({"node": n.name, "uv_map": n.uv_map})
    out["UVMAP_" + mn] = uv
print(json.dumps(out, indent=1, default=str))
'''
print(execute(code, timeout=300))
