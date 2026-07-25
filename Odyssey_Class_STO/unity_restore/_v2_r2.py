# -*- coding: utf-8 -*-
"""V2 Round-2: contrast look, exposure, emission up, glossier, framing fix."""
import bpy, math
from mathutils import Vector

OUT = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore"
s = bpy.context.scene

# --- color management ---
vs = s.view_settings
print("look before:", vs.look)
try:
    vs.look = "AgX - Medium High Contrast"
except Exception as e:
    print("look set failed:", e)
    # list enum options
    items = vs.bl_rna.properties["look"].enum_items
    print("available:", [i.identifier for i in items])
vs.exposure = -0.15
print("look now:", vs.look, "exposure:", vs.exposure)

# --- emission strength up ---
hull = bpy.data.materials["Hull"].node_tree
bsdf = hull.nodes.get("Principled BSDF")
bsdf.inputs["Emission Strength"].default_value = 5.0
print("emission strength:", bsdf.inputs["Emission Strength"].default_value)

# --- glossier ---
mul = hull.nodes.get("RoughTune")
mul.inputs[1].default_value = 0.92
print("RoughTune:", mul.inputs[1].default_value)

# --- camera framing ---
cam = bpy.data.objects["RenderCam"]
center = Vector((0.0, 38.5, 16.3))

def point_at(loc):
    d = center - Vector(loc)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

def set_view(name):
    if name == "45":
        d = Vector((2100.0, -2400.0, 1500.0)); d.normalize()
        cam.location = center + d * 1650.0
        point_at(cam.location)
    elif name == "top":
        cam.location = (0.0, 38.5, 16.3 + 1640.0)
        cam.rotation_euler = (0.0, 0.0, -math.pi / 2.0)
    elif name == "side":
        cam.location = (1750.0, 38.5, 90.0)
        point_at(cam.location)

s.render.resolution_x = 1920; s.render.resolution_y = 1080
s.render.image_settings.file_format = 'PNG'

for v in ("45", "top", "side"):
    set_view(v)
    s.render.filepath = OUT + ("\\blender_v2_r2_%s.png" % v)
    bpy.ops.render.render(write_still=True)
    print("rendered", v, "cam:", tuple(round(x,1) for x in cam.location))
print("DONE R2")
