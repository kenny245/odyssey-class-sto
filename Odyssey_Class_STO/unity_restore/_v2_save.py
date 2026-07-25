# -*- coding: utf-8 -*-
import bpy
bpy.ops.wm.save_mainfile()
print("saved:", bpy.data.filepath)
# verify key params persisted
hull = bpy.data.materials["Hull"].node_tree
print("D img:", hull.nodes["Image Texture"].image.filepath)
print("emission:", hull.nodes["Principled BSDF"].inputs["Emission Strength"].default_value)
print("roughtune:", hull.nodes["RoughTune"].inputs[1].default_value)
s = bpy.context.scene
print("look:", s.view_settings.look, "exp:", s.view_settings.exposure)
print("comp group:", s.compositing_node_group.name if s.compositing_node_group else None)
