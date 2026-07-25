import sys
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from blender_mcp import execute

code = r'''
import bpy, math
from mathutils import Vector
BASE = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore"
s = bpy.context.scene
cam = bpy.data.objects["RenderCam"]
s.render.resolution_x = 1920; s.render.resolution_y = 1080

def shot(name, pos, tgt, euler=None, lens=50):
    cam.data.lens = lens
    cam.location = Vector(pos)
    if euler is None:
        cam.rotation_euler = (Vector(tgt) - Vector(pos)).to_track_quat('-Z','Y').to_euler()
    else:
        cam.rotation_euler = euler
    s.render.filepath = BASE + "\\" + name + ".png"
    bpy.ops.render.render(write_still=True)
    print("rendered", name)

shot("blender_ent_final_45", (935, -1105, 850), (0, 20, 5))
shot("blender_ent_final_top", (0, 38.5, 1656), None, (0, 0, -math.pi/2))
shot("blender_ent_final_bottom", (0, 38.5, -1623.7), None, (math.pi, 0, -math.pi/2))
shot("blender_ent_final_side", (-1750, 38.5, 30), (0, 38.5, 16.3))
shot("blender_ent_final_fore", (0, -1400, 16.3), (0, 0, 16.3), None, 55)
shot("blender_ent_final_aft", (0, 1400, 30), (0, 0, 16.3), None, 55)
shot("blender_ent_final_decal_closeup", (150, -480, 330), (90, -250, 45))
shot("blender_ent_final_deflector_closeup", (0, -320, -200), (0, 62, -45))

# ---- 保存 ----
bpy.ops.wm.save_mainfile()
print("BLEND SAVED")

# ---- FBX 导出（同前参数，含新增贴花件） ----
bpy.ops.object.select_all(action='DESELECT')
for nm in ("Odyssey_Class", "Emblem_R", "Emblem_L", "DoorStripe", "Orange_R", "Orange_L"):
    o = bpy.data.objects.get(nm)
    if o: o.select_set(True)
bpy.context.view_layer.objects.active = bpy.data.objects["Odyssey_Class"]
bpy.ops.export_scene.fbx(
    filepath = BASE + r"\Odyssey_Class_EnterpriseF.fbx",
    use_selection = True,
    object_types = {'MESH'},
    bake_space_transform = True,
    axis_forward = '-Z',
    axis_up = 'Y',
    path_mode = 'COPY',
)
print("FBX EXPORTED")
'''
print(execute(code, timeout=1200))
