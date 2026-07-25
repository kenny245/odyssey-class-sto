# -*- coding: utf-8 -*-
"""V2 Round-3: compositor fog-glow bloom + stronger emission."""
import bpy, math
from mathutils import Vector

OUT = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore"
s = bpy.context.scene

# --- compositor bloom (Blender 5.x: scene.compositing_node_group) ---
s.use_nodes = True
ng = bpy.data.node_groups.get("BloomComp")
if ng is None:
    ng = bpy.data.node_groups.new("BloomComp", "CompositorNodeTree")
s.compositing_node_group = ng
nt = ng
# clear and rebuild
for n in list(nt.nodes):
    nt.nodes.remove(n)
rl = nt.nodes.new("CompositorNodeRLayers")
comp = nt.nodes.new("NodeGroupOutput")
if not any(s.name == "Image" and s.in_out == 'OUTPUT' for s in ng.interface.items_tree):
    ng.interface.new_socket(name="Image", in_out='OUTPUT', socket_type='NodeSocketColor')
glare = nt.nodes.new("CompositorNodeGlare")
glare.name = "GlareBloom"
glare.inputs["Type"].default_value = 'Fog Glow'
glare.inputs["Quality"].default_value = 'High'
glare.inputs["Threshold"].default_value = 1.0
glare.inputs["Size"].default_value = 0.7
nt.links.new(rl.outputs["Image"], glare.inputs["Image"])
nt.links.new(glare.outputs["Image"], comp.inputs["Image"])
print("bloom: fog_glow thr=1.0 size=0.7 quality=HIGH (node_group compositor)")

# --- emission strength ---
hull = bpy.data.materials["Hull"].node_tree
bsdf = hull.nodes.get("Principled BSDF")
bsdf.inputs["Emission Strength"].default_value = 6.5
print("emission strength:", bsdf.inputs["Emission Strength"].default_value)

# --- camera ---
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
    s.render.filepath = OUT + ("\\blender_v2_r3_%s.png" % v)
    bpy.ops.render.render(write_still=True)
    print("rendered", v)
print("DONE R3")
