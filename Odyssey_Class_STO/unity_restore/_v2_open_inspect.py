# -*- coding: utf-8 -*-
import bpy
bpy.ops.wm.open_mainfile(filepath=r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore\Odyssey_Class_EnterpriseF.blend")
print("opened:", bpy.data.filepath)
print("=== objects ===")
for o in bpy.data.objects:
    print(o.type, "|", o.name, "| loc:", tuple(round(v,2) for v in o.location))
print("=== materials ===")
for m in bpy.data.materials:
    nt = m.node_tree if m.use_nodes else None
    print("MAT", m.name)
    if nt:
        for n in nt.nodes:
            if n.type == 'TEX_IMAGE':
                img = n.image
                print("   TEX:", n.name, "->", (img.filepath if img else None), "colorspace:", (img.colorspace_settings.name if img else None))
s = bpy.context.scene
print("=== scene ===")
print("engine:", s.render.engine, "res:", s.render.resolution_x, "x", s.render.resolution_y)
print("camera:", s.camera.name if s.camera else None, "loc:", tuple(round(v,2) for v in s.camera.location) if s.camera else None)
print("view_transform:", s.view_settings.view_transform, "| look:", s.view_settings.look, "| exposure:", s.view_settings.exposure, "| gamma:", s.view_settings.gamma)
print("film_transparent:", s.render.film_transparent)
w = bpy.data.worlds[0] if bpy.data.worlds else None
print("world:", w.name if w else None)
print("=== lights ===")
for o in bpy.data.objects:
    if o.type == 'LIGHT':
        L = o.data
        print("LIGHT", o.name, L.type, "energy:", L.energy, "color:", tuple(round(c,3) for c in L.color), "loc:", tuple(round(v,2) for v in o.location))
