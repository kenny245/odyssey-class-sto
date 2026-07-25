import sys
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from blender_mcp import execute

code = r'''
import bpy
BASE = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore"

restore = []
for mn in ("Hull","Winpods","Decals"):
    m = bpy.data.materials[mn]; nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    # 找该材质的漫反射 D 图节点(非 texwords / 非 _N/_Nx/_L/_S)
    dnode = None
    for n in nt.nodes:
        if n.type=='TEX_IMAGE' and n.image:
            fn = n.image.filepath.lower().replace("/","\\")
            if "idtextwords" in fn or "idnametextwords" in fn: continue
            if fn.endswith("_n.png") or fn.endswith("_nx.png") or fn.endswith("_l.png") or fn.endswith("_s.png"): continue
            dnode = n; break
    print(mn, "D node:", dnode.image.name if dnode else None)
    bc_in = bsdf.inputs["Base Color"]
    al_in = bsdf.inputs["Alpha"]
    rec = {"nt": nt, "bc_in": bc_in, "al_in": al_in,
           "bc_src": bc_in.links[0].from_socket if bc_in.is_linked else None,
           "al_src": al_in.links[0].from_socket if al_in.is_linked else None}
    for l in list(bc_in.links): nt.links.remove(l)
    for l in list(al_in.links): nt.links.remove(l)
    nt.links.new(dnode.outputs["Color"], bc_in)
    if mn in ("Winpods","Decals"):
        nt.links.new(dnode.outputs["Alpha"], al_in)
    else:
        al_in.default_value = 1.0
    restore.append(rec)

bpy.ops.export_scene.fbx(
    filepath = BASE + r"\Odyssey_Class_EnterpriseF.fbx",
    bake_space_transform = True,
    axis_forward = '-Z',
    axis_up = 'Y',
    path_mode = 'COPY',
)
print("FBX exported with direct D wiring")

# 恢复叠加连线(内存态, 不写盘)
for rec in restore:
    nt = rec["nt"]
    for l in list(rec["bc_in"].links): nt.links.remove(l)
    for l in list(rec["al_in"].links): nt.links.remove(l)
    if rec["bc_src"]: nt.links.new(rec["bc_src"], rec["bc_in"])
    if rec["al_src"]: nt.links.new(rec["al_src"], rec["al_in"])
print("overlay links restored in memory (blend on disk untouched)")
'''
print(execute(code))
