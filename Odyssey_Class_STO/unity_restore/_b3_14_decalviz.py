import sys
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from blender_mcp import execute

code = r'''
import bpy, math
from mathutils import Vector
OUT = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore"
s = bpy.context.scene
cam = bpy.data.objects["RenderCam"]

# Hull/Winpods -> Transparent (记录 from_socket 而非 link 对象)
swaps = []
for mname in ("Hull","Winpods"):
    m = bpy.data.materials[mname]; nt = m.node_tree
    outn = next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL')
    srcs = [l.from_socket for l in nt.links if l.to_node==outn and l.to_socket.name=='Surface']
    for l in [l for l in nt.links if l.to_node==outn and l.to_socket.name=='Surface']:
        nt.links.remove(l)
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    nt.links.new(tr.outputs["BSDF"], outn.inputs["Surface"])
    swaps.append((nt, outn, tr, srcs))

# Decals 自发光: emission = base color, strength 1
md = bpy.data.materials["Decals"]; ntd = md.node_tree
bd = ntd.nodes.get("Principled BSDF")
base_link = [l for l in ntd.links if l.to_socket==bd.inputs["Base Color"]][0]
ntd.links.new(base_link.from_socket, bd.inputs["Emission Color"])
bd.inputs["Emission Strength"].default_value = 1.0

s.render.resolution_x=1920; s.render.resolution_y=1080
def aim(loc, tgt):
    cam.location = Vector(loc)
    d = Vector(tgt) - Vector(loc)
    cam.rotation_euler = d.to_track_quat('-Z','Y').to_euler()

# 碟顶前部特写(从正上方偏前)
aim((0.0, -370.0, 800.0), (0.0, -350.0, 40.0))
s.render.filepath = OUT + r"\debug_decals_saucerfront_top.png"
bpy.ops.render.render(write_still=True)
print("rendered saucerfront")
# 舱尾区
aim((0.0, 350.0, 700.0), (0.0, 220.0, 40.0))
s.render.filepath = OUT + r"\debug_decals_aft_top.png"
bpy.ops.render.render(write_still=True)
print("rendered aft")
# 碟底前部(从下方)
aim((0.0, -370.0, -700.0), (0.0, -350.0, -30.0))
s.render.filepath = OUT + r"\debug_decals_saucerfront_bottom.png"
bpy.ops.render.render(write_still=True)
print("rendered bottom")

# 恢复 Decals
for l in [l for l in ntd.links if l.to_socket==bd.inputs["Emission Color"]]:
    ntd.links.remove(l)
bd.inputs["Emission Strength"].default_value = 0.0
# 恢复 Hull/Winpods
for nt, outn, tr, srcs in swaps:
    for fs in srcs: nt.links.new(fs, outn.inputs["Surface"])
    nt.nodes.remove(tr)
print("restored")
print("DONE")
'''
print(execute(code))
