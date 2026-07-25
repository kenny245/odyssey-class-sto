# -*- coding: utf-8 -*-
import bpy
ng = bpy.data.node_groups.new("ProbeComp", "CompositorNodeTree")
print("interface sockets:", [(s.name, s.in_out, s.socket_type) for s in ng.interface.items_tree])
try:
    go = ng.nodes.new("NodeGroupOutput")
    print("GroupOutput OK, inputs:", [i.name for i in go.inputs])
except Exception as e:
    print("GroupOutput fail:", e)
try:
    rl = ng.nodes.new("CompositorNodeRLayers")
    print("RLayers OK, outputs:", [o.name for o in rl.outputs])
except Exception as e:
    print("RLayers fail:", e)
try:
    gl = ng.nodes.new("CompositorNodeGlare")
    print("Glare OK")
except Exception as e:
    print("Glare fail:", e)
# what does scene accept
s = bpy.context.scene
s.compositing_node_group = ng
print("assigned group to scene")
# add output socket
try:
    sock = ng.interface.new_socket(name="Image", in_out='OUTPUT', socket_type='NodeSocketColor')
    print("added OUTPUT Image socket")
    print("GroupOutput inputs now:", [i.name for i in go.inputs])
except Exception as e:
    print("socket fail:", e)
bpy.data.node_groups.remove(ng)
s.compositing_node_group = None
print("probe done")
