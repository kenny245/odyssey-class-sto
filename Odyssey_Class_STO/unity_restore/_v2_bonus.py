# -*- coding: utf-8 -*-
"""Bonus: apply NCC-1701-F texwords, render 45 closeup, revert, save."""
import bpy
from mathutils import Vector

TEX = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore\tex_4k"
OUT = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore"

w_new  = bpy.data.images.load(TEX + r"\texwords_1701f_4k.png", check_existing=True)
w_newf = bpy.data.images.load(TEX + r"\texwords_1701f_4k_flip.png", check_existing=True)
w_old  = bpy.data.images.load(TEX + r"\texwords_4k.png", check_existing=True)
w_oldf = bpy.data.images.load(TEX + r"\texwords_4k_flip.png", check_existing=True)

reg  = bpy.data.materials["Registry"].node_tree.nodes["Image Texture.001"]
regr = bpy.data.materials["RegistryR"].node_tree.nodes["Image Texture.001"]
reg.image = w_new
regr.image = w_newf

# camera: 45-ish closeup on saucer dorsal registry
cam = bpy.data.objects["RenderCam"]
target = Vector((0.0, -150.0, 55.0))
d = Vector((0.597, -0.684, 0.428)); d.normalize()
cam.location = target + d * 750.0
cam.rotation_euler = (target - cam.location).to_track_quat('-Z', 'Y').to_euler()

s = bpy.context.scene
s.render.resolution_x = 1920; s.render.resolution_y = 1080
s.render.image_settings.file_format = 'PNG'
s.render.filepath = OUT + r"\blender_v2_1701f_45.png"
bpy.ops.render.render(write_still=True)
print("rendered bonus 1701f closeup")

# revert to odyssey texwords and re-save blend
reg.image = w_old
regr.image = w_oldf
bpy.ops.wm.save_mainfile()
print("reverted + saved:", bpy.data.filepath)
