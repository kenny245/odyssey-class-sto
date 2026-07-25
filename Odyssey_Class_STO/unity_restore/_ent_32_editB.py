import sys
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from blender_mcp import execute

code = r'''
import bpy, json, math
from mathutils import Vector
ob = bpy.data.objects["Odyssey_Class"]
me = ob.data
sc = bpy.context.scene
log = []
coll = ob.users_collection[0] if ob.users_collection else sc.collection

def make_quad(name, center, u_dir, v_dir, w, h, matname):
    c = Vector(center)
    u = Vector(u_dir).normalized() * (w/2)
    v = Vector(v_dir).normalized() * (h/2)
    verts = [c - u - v, c + u - v, c + u + v, c - u + v]
    m = bpy.data.meshes.new(name)
    m.from_pydata([tuple(x) for x in verts], [], [[0,1,2,3]])
    o = bpy.data.objects.new(name, m)
    coll.objects.link(o)
    mat = bpy.data.materials[matname]
    m.materials.append(mat)
    # UV 全幅
    uvl = m.uv_layers.new(name="UVMap")
    for i, li in enumerate(m.polygons[0].loop_indices):
        uvl.data[li].uv = [(0,0),(1,0),(1,1),(0,1)][i]
    # 平滑着色 + 法向沿 v×u
    n = Vector(u_dir).cross(Vector(v_dir)).normalized()
    for p in m.polygons:
        p.use_smooth = False
    return o

# ---- UFP 国徽 ×2（舰名块靠舰桥一侧） ----
# 右舷(x+)：舰名块内缘 x≈118；左舷镜像
for sx in (1, -1):
    center = (sx*117.0, -216.0, 56.15)
    n = Vector((sx*0.20, -0.04, 0.98)).normalized()
    # quad 法向 = n；文字沿 -y 方向读（从舰艏看）
    u_dir = Vector((sx*0.98, 0.0, -sx*0.20)).normalized()   # 沿 x
    v_dir = n.cross(u_dir).normalized()
    o = make_quad(f"Emblem_{'R' if sx>0 else 'L'}", center, u_dir, v_dir, 9.0, 9.0, "EmblemDecal")
    log.append(o.name)

# ---- 机库门警示条纹 ----
center = (0.0, -115.4, 45.75)
u_dir = (1.0, 0.0, 0.0)
v_dir = (0.0, 1.0, 0.1)
o = make_quad("DoorStripe", center, u_dir, v_dir, 88.0, 52.0, "DoorDecal")
log.append(o.name)

# ---- 碟腹白轮两侧橙块 ----
for sx in (1, -1):
    center = (sx*30.0, -262.0, 21.85)
    # 面朝下 (-z)
    o = make_quad(f"Orange_{'R' if sx>0 else 'L'}", center, (1,0,0), (0,-1,0), 12.0, 6.0, "OrangeBlock")
    log.append(o.name)

# ---- 碟腹补光 ----
if not bpy.data.objects.get("BellyFill"):
    ld = bpy.data.lights.new("BellyFill", type='AREA')
    ld.energy = 2.0e7
    ld.color = (0.72, 0.82, 1.0)
    ld.shape = 'DISK'
    ld.size = 600.0
    lo = bpy.data.objects.new("BellyFill", ld)
    coll.objects.link(lo)
    lo.location = (0.0, -150.0, -600.0)
    lo.rotation_euler = (0.0, 0.0, 0.0)  # area 默认照向 -Z 本地轴 -> 指向下方? 需朝上
    # area light 照射本地 -Z；要向上照，绕 X 转 180°
    lo.rotation_euler = (math.pi, 0.0, 0.0)
    log.append("BellyFill added")

bpy.ops.wm.save_mainfile()
print(json.dumps(log, ensure_ascii=False))
'''
print(execute(code, timeout=600))
