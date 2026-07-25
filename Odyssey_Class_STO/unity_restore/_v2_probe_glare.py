# -*- coding: utf-8 -*-
import bpy
ng = bpy.data.node_groups.new("ProbeGlare", "CompositorNodeTree")
gl = ng.nodes.new("CompositorNodeGlare")
props = [p.identifier for p in gl.bl_rna.properties if not p.identifier.startswith("bl_")]
print("glare props:", props)
for p in ("glare_type", "quality", "threshold", "size", "streaks", "angle_offset", "fade", "mix", "color_modulation"):
    print(p, "=", getattr(gl, p, "N/A"))
print("inputs:", [(i.name, i.bl_idname) for i in gl.inputs])
bpy.data.node_groups.remove(ng)
print("done")
