# -*- coding: utf-8 -*-
import bpy

def dump_mat(name):
    m = bpy.data.materials.get(name)
    if not m:
        print("NO MAT", name); return
    nt = m.node_tree
    print("=" * 60)
    print("MATERIAL:", name)
    for n in nt.nodes:
        info = "NODE %s | %s | %s" % (n.name, n.type, n.label)
        print(info)
        if n.type == 'BSDF_PRINCIPLED':
            for inp in n.inputs:
                if inp.type == 'VALUE' and not inp.is_linked:
                    print("    bsdf.%s = %s" % (inp.name, round(inp.default_value, 4)))
        if n.type == 'VALTORGB':
            cr = n.color_ramp
            for el in cr.elements:
                print("    ramp pos=%.4f val=%.4f" % (el.position, el.color[0]))
        if n.type == 'MATH':
            print("    math op:", n.operation, "inputs:", [round(i.default_value,4) for i in n.inputs if i.type=='VALUE' and not i.is_linked])
        if n.type == 'TEX_IMAGE' and n.image:
            print("    img:", n.image.filepath, "| size:", tuple(n.image.size), "| cs:", n.image.colorspace_settings.name)
    print("  --- links ---")
    for lk in nt.links:
        print("    %s.%s -> %s.%s" % (lk.from_node.name, lk.from_socket.name, lk.to_node.name, lk.to_socket.name))

for nm in ["Hull", "Registry", "RegistryR"]:
    dump_mat(nm)

# world
w = bpy.data.worlds[0]
print("=" * 60)
print("WORLD:", w.name, "use_nodes:", w.use_nodes)
if w.use_nodes:
    for n in w.node_tree.nodes:
        print("  WNODE", n.name, n.type)
        if n.type == 'BACKGROUND':
            print("    color:", tuple(round(c,4) for c in n.inputs['Color'].default_value), "strength:", n.inputs['Strength'].default_value)
