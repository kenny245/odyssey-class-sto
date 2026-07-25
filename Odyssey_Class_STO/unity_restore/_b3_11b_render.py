import sys
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from blender_mcp import execute

code = r'''
import bpy, math
from mathutils import Vector
OUT = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore"
bpy.ops.wm.open_mainfile(filepath=OUT + r"\Odyssey_Class_EnterpriseF.blend")
print("reopened, materials:", [m.name for m in bpy.data.materials])
s = bpy.context.scene
cam = bpy.data.objects["RenderCam"]
center = Vector((0.0, 38.5, 16.3))

def point_at(loc):
    d = center - Vector(loc)
    cam.rotation_euler = d.to_track_quat('-Z','Y').to_euler()

def set_view(v):
    if v == "45":
        d = Vector((2100.0,-2400.0,1500.0)); d.normalize()
        cam.location = center + d*1650.0; point_at(cam.location)
    elif v == "top":
        cam.location = (0.0, 38.5, 16.3+1640.0)
        cam.rotation_euler = (0.0,0.0,-math.pi/2.0)
    elif v == "bottom":
        cam.location = (0.0, 38.5, 16.3-1640.0)
        cam.rotation_euler = (math.pi, 0.0, -math.pi/2.0)

s.render.resolution_x=1920; s.render.resolution_y=1080
s.render.image_settings.file_format='PNG'
for v in ("45","top","bottom"):
    set_view(v)
    s.render.filepath = OUT + ("\\blender_official_r1_%s.png" % v)
    bpy.ops.render.render(write_still=True)
    print("rendered", v)
print("DONE")
'''
print(execute(code))
