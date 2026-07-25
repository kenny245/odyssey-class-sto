import sys
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from blender_mcp import execute

code = r'''
import bpy
from mathutils import Vector
sc = bpy.context.scene
cam = bpy.data.objects["RenderCam"]
sc.render.resolution_x = 1600; sc.render.resolution_y = 900
cam.data.lens = 50
# closeup of right-front saucer top (text block)
tgt = Vector((90, -250, 45))
cam.location = Vector((150, -480, 330))
cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z','Y').to_euler()
sc.render.filepath = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore\blender_ent_p1_text_right.png"
bpy.ops.render.render(write_still=True)
# left-front
tgt = Vector((-90, -250, 45))
cam.location = Vector((-150, -480, 330))
cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z','Y').to_euler()
sc.render.filepath = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore\blender_ent_p1_text_left.png"
bpy.ops.render.render(write_still=True)
print("DONE")
'''
print(execute(code, timeout=600))
