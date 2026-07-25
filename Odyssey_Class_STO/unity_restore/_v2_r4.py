# -*- coding: utf-8 -*-
"""V2 Round-4: tame grill blowout - emission 4.8, bloom thr 1.2 size 0.6."""
import bpy, math
from mathutils import Vector

OUT = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore"
s = bpy.context.scene

ng = bpy.data.node_groups.get("BloomComp")
glare = ng.nodes.get("GlareBloom")
glare.inputs["Threshold"].default_value = 1.2
glare.inputs["Size"].default_value = 0.6
print("bloom thr=1.2 size=0.6")

hull = bpy.data.materials["Hull"].node_tree
bsdf = hull.nodes.get("Principled BSDF")
bsdf.inputs["Emission Strength"].default_value = 4.8
print("emission strength:", bsdf.inputs["Emission Strength"].default_value)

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
    s.render.filepath = OUT + ("\\blender_v2_r4_%s.png" % v)
    bpy.ops.render.render(write_still=True)
    print("rendered", v)
print("DONE R4")
