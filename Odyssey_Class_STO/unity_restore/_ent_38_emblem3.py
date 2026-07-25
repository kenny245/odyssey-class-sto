import sys
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from blender_mcp import execute

code = r'''
import bpy
from mathutils import Vector
sc = bpy.context.scene
ship = bpy.data.objects["Odyssey_Class"]
coll = ship.users_collection[0]

# 删除旧国徽对象
for nm in ("Emblem_R", "Emblem_L"):
    o = bpy.data.objects.get(nm)
    if o:
        bpy.data.objects.remove(o, do_unlink=True)

mat = bpy.data.materials["EmblemDecal"]
def make_quad(name, center, u_dir, n, size):
    c = Vector(center); u = Vector(u_dir).normalized()*(size/2)
    v = Vector(n).cross(Vector(u_dir)).normalized()*(size/2)
    verts = [c-u-v, c+u-v, c+u+v, c-u+v]
    m = bpy.data.meshes.new(name)
    m.from_pydata([tuple(x) for x in verts], [], [[0,1,2,3]])
    o = bpy.data.objects.new(name, m)
    coll.objects.link(o)
    m.materials.append(mat)
    uvl = m.uv_layers.new(name="UVMap")
    for i, li in enumerate(m.polygons[0].loop_indices):
        uvl.data[li].uv = [(0,0),(1,0),(1,1),(0,1)][i]
    return o

# 实测表面 (117,-216,58.66) n(±0.17,-0.04,0.98)
for nm, x, nx in (("Emblem_R", 117.0, 0.17), ("Emblem_L", -117.0, -0.17)):
    n = Vector((nx, -0.04, 0.98)).normalized()
    c = Vector((x, -216.0, 58.66)) + n*0.35
    # 国徽"上"方向沿 -y(朝舰艏)，u_dir 沿局部x
    u_dir = Vector((1.0 if x>0 else -1.0, 0.0, -nx)).normalized()
    o = make_quad(nm, c, u_dir, n, 9.0)
    o.location = (0,0,0)
    print(nm, "verts_center", tuple(round(v,2) for v in c))

bpy.ops.wm.save_mainfile()
cam = bpy.data.objects["RenderCam"]
s = sc
s.render.resolution_x = 1600; s.render.resolution_y = 900
cam.location = Vector((150, -330, 210))
cam.rotation_euler = (Vector((120, -214, 55)) - cam.location).to_track_quat('-Z','Y').to_euler()
s.render.filepath = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore\_emblem_chk_R4.png"
bpy.ops.render.render(write_still=True)
print("DONE")
'''
print(execute(code, timeout=600))
