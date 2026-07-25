import sys
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from blender_mcp import execute

code = r'''
import bpy, math
from mathutils import Vector
OUT = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore"
s = bpy.context.scene
cam = bpy.data.objects["RenderCam"]
s.render.resolution_x=1920; s.render.resolution_y=1080

def aim(loc, tgt):
    cam.location = Vector(loc)
    d = Vector(tgt) - Vector(loc)
    cam.rotation_euler = d.to_track_quat('-Z','Y').to_euler()

def shot(name):
    s.render.filepath = OUT + "\\" + name + ".png"
    bpy.ops.render.render(write_still=True)
    print("rendered", name)

# 舷窗特写: 碟部左前缘 (舷窗密集区)
aim((-420.0, -480.0, 260.0), (-150.0, -230.0, 40.0))
shot("blender_official_r1_winpods_closeup")
# 贴花特写: 碟顶右前文字区 (starboard text arc ~ (55,-410)..(105,-338))
aim((250.0, -650.0, 420.0), (60.0, -370.0, 45.0))
shot("blender_official_r1_decal_closeup")
print("DONE")
'''
print(execute(code))
