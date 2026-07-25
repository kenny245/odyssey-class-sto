# -*- coding: utf-8 -*-
"""V2 Round-1: swap 4K textures, near-black world, closer camera framing, render 45/top/side."""
import bpy, math
from mathutils import Vector

TEX = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore\tex_4k"
OUT = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore"

def load(path, cs):
    img = bpy.data.images.load(path, check_existing=True)
    img.colorspace_settings.name = cs
    return img

# --- load 4K images ---
D   = load(TEX + r"\hull_D_4k_enh.png", "sRGB")
S   = load(TEX + r"\hull_S_4k.png", "Non-Color")
N   = load(TEX + r"\hull_N_4k.png", "Non-Color")
L   = load(TEX + r"\hull_L_4k.png", "Non-Color")   # task: all Non-Color except D
W1  = load(TEX + r"\texwords_4k.png", "sRGB")
W2  = load(TEX + r"\texwords_4k_flip.png", "sRGB")

def set_tex(matname, nodename, img):
    m = bpy.data.materials[matname]
    n = m.node_tree.nodes.get(nodename)
    n.image = img

# Hull: D / S / N / L
set_tex("Hull", "Image Texture", D)
set_tex("Hull", "Image Texture.001", S)
set_tex("Hull", "Image Texture.002", N)
set_tex("Hull", "Image Texture.003", L)
# Registry: D / words / S / N
for reg, words in (("Registry", W1), ("RegistryR", W2)):
    set_tex(reg, "Image Texture", D)
    set_tex(reg, "Image Texture.001", words)
    set_tex(reg, "Image Texture.002", S)
    set_tex(reg, "Image Texture.003", N)

# --- roughness tune multiplier after (1-S)^2 on Hull ---
hull = bpy.data.materials["Hull"].node_tree
pow_node = hull.nodes.get("Math")
bsdf = hull.nodes.get("Principled BSDF")
mul = hull.nodes.get("RoughTune")
if not mul:
    mul = hull.nodes.new("ShaderNodeMath")
    mul.name = "RoughTune"
    mul.operation = 'MULTIPLY'
    mul.inputs[1].default_value = 1.0
# rewire: pow -> mul -> roughness (re-find links after each mutation)
while True:
    found = None
    for lk in hull.links:
        if (lk.to_node == bsdf and lk.to_socket.name == "Roughness") or lk.from_node == mul:
            found = lk
            break
    if found is None:
        break
    hull.links.remove(found)
hull.links.new(pow_node.outputs[0], mul.inputs[0])
hull.links.new(mul.outputs[0], bsdf.inputs["Roughness"])
print("Hull RoughTune multiply =", mul.inputs[1].default_value)

# --- world near-black ---
w = bpy.data.worlds[0]
bg = w.node_tree.nodes.get("Background")
bg.inputs["Color"].default_value = (0.006, 0.007, 0.011, 1.0)
bg.inputs["Strength"].default_value = 1.0
print("world bg:", tuple(bg.inputs["Color"].default_value))

# --- camera framing ---
cam = bpy.data.objects["RenderCam"]
center = Vector((0.0, 38.5, 16.3))

def point_at(loc):
    d = center - Vector(loc)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

def set_view(name):
    if name == "45":
        d = Vector((2100.0, -2400.0, 1500.0))
        d.normalize()
        cam.location = center + d * 1650.0
        point_at(cam.location)
    elif name == "top":
        cam.location = (0.0, 38.5, 16.3 + 1500.0)
        cam.rotation_euler = (0.0, 0.0, -math.pi / 2.0)  # bow (-Y) to frame right
    elif name == "side":
        cam.location = (1600.0, 38.5, 90.0)
        point_at(cam.location)

s = bpy.context.scene
s.render.resolution_x = 1920
s.render.resolution_y = 1080
s.render.image_settings.file_format = 'PNG'

for v in ("45", "top", "side"):
    set_view(v)
    s.render.filepath = OUT + ("\\blender_v2_r1_%s.png" % v)
    bpy.ops.render.render(write_still=True)
    print("rendered", v, "cam:", tuple(round(x,1) for x in cam.location))

print("DONE R1")
