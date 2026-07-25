import sys
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from blender_mcp import execute

code = r'''
import bpy, math
from mathutils import Vector
OUT = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore"
s = bpy.context.scene
cam = bpy.data.objects["RenderCam"]
center = Vector((0.0, 38.5, 16.3))

def point_at(loc, c=None):
    d = (c or center) - Vector(loc)
    cam.rotation_euler = d.to_track_quat('-Z','Y').to_euler()

def set_view(name):
    if name == "45":
        d = Vector((2100.0,-2400.0,1500.0)); d.normalize()
        cam.location = center + d*1650.0; point_at(cam.location)
    elif name == "top":
        cam.location = (0.0, 38.5, 16.3+1640.0)
        cam.rotation_euler = (0.0,0.0,-math.pi/2.0)
    elif name == "bottom":
        cam.location = (0.0, 38.5, 16.3-1640.0)
        cam.rotation_euler = (math.pi, 0.0, -math.pi/2.0)
    elif name == "side":
        cam.location = (1750.0, 38.5, 90.0); point_at(cam.location)

s.render.resolution_x=1920; s.render.resolution_y=1080
s.render.image_settings.file_format='PNG'

def shot(name):
    set_view(name.split("_")[0] if name.startswith("win") else name)
    s.render.filepath = OUT + "\\" + name + ".png"
    bpy.ops.render.render(write_still=True)
    print("rendered", name)

for v in ("45","top","bottom"):
    shot("blender_official_r1_%s" % v)

# ---- debug: decals only ----
# 保存 Hull/Winpods 输出链接, 换成 Transparent
swaps = []
for mname in ("Hull","Winpods"):
    m = bpy.data.materials[mname]; nt = m.node_tree
    outn = next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL')
    old = [l for l in nt.links if l.to_node==outn and l.to_socket.name=='Surface']
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    for l in old: nt.links.remove(l)
    nt.links.new(tr.outputs["BSDF"], outn.inputs["Surface"])
    swaps.append((nt, outn, tr, old))
set_view("top")
s.render.filepath = OUT + "\\debug_decals_only_top.png"
bpy.ops.render.render(write_still=True)
print("rendered debug_decals_only_top")
# 45 too
set_view("45")
s.render.filepath = OUT + "\\debug_decals_only_45.png"
bpy.ops.render.render(write_still=True)
print("rendered debug_decals_only_45")
# 恢复
for nt, outn, tr, old in swaps:
    for l in old:
        nt.links.new(l.from_socket, outn.inputs["Surface"])
    nt.nodes.remove(tr)
print("restored hull/winpods")
bpy.ops.wm.save_mainfile()
print("DONE")
'''
print(execute(code))
