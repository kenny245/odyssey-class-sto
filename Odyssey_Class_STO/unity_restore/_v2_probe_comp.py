# -*- coding: utf-8 -*-
import bpy
s = bpy.context.scene
print("use_nodes:", getattr(s, "use_nodes", "N/A"))
attrs = [a for a in dir(s) if "comp" in a.lower() or "node" in a.lower() or "tree" in a.lower()]
print("scene attrs:", attrs)
ng = getattr(s, "compositing_node_group", "N/A")
print("compositing_node_group:", ng)
print("node_groups:", [(g.name, g.bl_idname) for g in bpy.data.node_groups])
