import sys
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from blender_mcp import execute

code = r'''
import bpy, json
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
sc = bpy.context.scene
ob = bpy.data.objects["Odyssey_Class"]
me = ob.data
cam = bpy.data.objects["RenderCam"]
# camera same as _ent_22 right view
tgt = Vector((90, -250, 45))
cam.location = Vector((150, -480, 330))
cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens = 50

# find all faces whose projection lands in the text zone of the image (0.55-0.95, 0.50-0.75)
# and which use text textures (UVTextR/UVTextN occupied)
out = []
for layer_name in ("UVTextR", "UVTextN"):
    uv = me.uv_layers[layer_name].data
    for p in me.polygons:
        us = [uv[li].uv for li in p.loop_indices]
        if all(abs(u.x) < 0.005 and abs(u.y) < 0.005 for u in us):
            continue
        co = world_to_camera_view(sc, cam, p.center)
        if 0.5 < co.x < 1.0 and 0.2 < co.y < 0.55 and co.z > 0:
            c = p.center
            u0 = min(u.x for u in us); u1 = max(u.x for u in us)
            out.append({"layer": layer_name, "poly": p.index, "mat": p.material_index,
                        "c": [round(c.x,1), round(c.y,1), round(c.z,1)],
                        "img": [round(co.x,2), round(co.y,2)],
                        "u": [round(u0,3), round(u1,3)]})
out.sort(key=lambda r: -r["img"][0])
print(json.dumps(out, indent=0))
'''
print(execute(code, timeout=300))
