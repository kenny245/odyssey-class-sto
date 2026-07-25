import sys
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from blender_mcp import execute

code = r'''
import bpy, math, json
from mathutils import Vector
BASE = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore"
s = bpy.context.scene
cam = bpy.data.objects["RenderCam"]
bpy.data.objects["BellyFill"].data.energy = 4.0e6
cam.data.lens = 50
s.render.resolution_x = 1920; s.render.resolution_y = 1080

def shot(name, pos, tgt, euler=None):
    cam.location = Vector(pos)
    if euler is None:
        cam.rotation_euler = (Vector(tgt) - Vector(pos)).to_track_quat('-Z','Y').to_euler()
    else:
        cam.rotation_euler = euler
    s.render.filepath = BASE + "\\" + name + ".png"
    bpy.ops.render.render(write_still=True)
    print("rendered", name)

shot("blender_ent_p2_45", (935, -1105, 850), (0, 20, 5))
shot("blender_ent_p2_top", (0, 38.5, 1656), None, (0, 0, -math.pi/2))
shot("blender_ent_p2_bottom", (0, 38.5, -1623.7), None, (math.pi, 0, -math.pi/2))
shot("blender_ent_p2_side", (1750, 38.5, 30), (0, 38.5, 16.3))
shot("blender_ent_p2_fore", (0, -1750, 16.3), (0, 0, 16.3))
shot("blender_ent_p2_aft", (0, 1750, 30), (0, 0, 16.3))
shot("blender_ent_p2_decal_closeup", (150, -480, 330), (90, -250, 45))
shot("blender_ent_p2_deflector_closeup", (0, -320, -200), (0, 62, -45))
print("ALL DONE")
'''
print(execute(code, timeout=900))
