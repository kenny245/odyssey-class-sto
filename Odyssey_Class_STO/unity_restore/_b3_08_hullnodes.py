import sys
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from blender_mcp import execute

code = r'''
import bpy
for mname in ("Hull","Registry","RegistryR"):
    m = bpy.data.materials.get(mname)
    if not m: continue
    print("=== MAT", mname, "blend_method:", getattr(m,'blend_method',None), "surface_render_method:", getattr(m,'surface_render_method',None))
    nt = m.node_tree
    for n in nt.nodes:
        info = f"  {n.type} '{n.name}'"
        if n.type=='TEX_IMAGE':
            info += " img=" + (n.image.name if n.image else "None")
        if n.type=='BSDF_PRINCIPLED':
            pass
        print(info)
    for l in nt.links:
        print("  LINK", l.from_node.name, l.from_socket.name, "->", l.to_node.name, l.to_socket.name)
    bsdf = nt.nodes.get("Principled BSDF")
    if bsdf:
        for inp in bsdf.inputs:
            try:
                v = inp.default_value
                if hasattr(v,'__len__'): v = [round(x,3) for x in v]
                elif isinstance(v,float): v = round(v,3)
                print("   IN", inp.name, "=", v, "linked" if inp.is_linked else "")
            except Exception as e:
                print("   IN", inp.name, "?")
'''
print(execute(code))
