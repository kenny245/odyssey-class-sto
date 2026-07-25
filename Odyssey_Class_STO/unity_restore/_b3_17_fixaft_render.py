import sys
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from blender_mcp import execute

code = r'''
import bpy, json, math
import numpy as np
from mathutils import Vector
BASE = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore"
o = [ob for ob in bpy.data.objects if ob.type=='MESH'][0]
me = o.data
uvr = me.uv_layers["UVTextR"]
REG = (0.0273, 0.9727, 0.4697, 0.5586)
aspect = (REG[1]-REG[0])/(REG[3]-REG[2])

for faces in ([21712,21713,21714,21715,21716,21717,21718,21719,21720,21721,21722,21723],
              [21796,21797,21798,21799,21800,21801,21802,21803,21804,21805,21806,21807]):
    pts = []
    for f in faces:
        for li in me.polygons[f].loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            pts.append([co.x, co.y, co.z])
    P = np.array(pts); c0 = P.mean(axis=0)
    U,S,Vt = np.linalg.svd(P-c0, full_matrices=False)
    e1 = Vt[0].copy(); e2 = Vt[1].copy()
    if e1[1] < 0: e1 = -e1
    if e2[2] < 0: e2 = -e2
    p1 = (P-c0)@e1; p2 = (P-c0)@e2
    L1 = float(p1.max()-p1.min())
    H = L1/aspect   # 字高 = 宽/纵横比
    u0,u1,v0,v1 = REG
    for f in faces:
        for li in me.polygons[f].loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            d = np.array([co.x,co.y,co.z])-c0
            a = float(d@e1); b = float(d@e2)
            u = u0 + (a/L1 + 0.5)*(u1-u0)
            v = v0 + (b/H + 0.5)*(v1-v0)
            uvr.data[li].uv = (u,v)
    print("aft fixed, L1=%.2f H=%.2f" % (L1,H))

bpy.ops.wm.save_mainfile()
print("saved")

# ---------- 渲染 r2 ----------
s = bpy.context.scene
cam = bpy.data.objects["RenderCam"]
center = Vector((0.0,38.5,16.3))
def point_at(loc):
    d = center - Vector(loc)
    cam.rotation_euler = d.to_track_quat('-Z','Y').to_euler()
def set_view(v):
    if v=="45":
        d = Vector((2100.0,-2400.0,1500.0)); d.normalize()
        cam.location = center + d*1650.0; point_at(cam.location)
    elif v=="top":
        cam.location=(0.0,38.5,16.3+1640.0); cam.rotation_euler=(0.0,0.0,-math.pi/2.0)
    elif v=="bottom":
        cam.location=(0.0,38.5,16.3-1640.0); cam.rotation_euler=(math.pi,0.0,-math.pi/2.0)
def aim(loc,tgt):
    cam.location=Vector(loc); d=Vector(tgt)-Vector(loc)
    cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
s.render.resolution_x=1920; s.render.resolution_y=1080
for v in ("45","top","bottom"):
    set_view(v)
    s.render.filepath = BASE + ("\\blender_official_r2_%s.png" % v)
    bpy.ops.render.render(write_still=True)
    print("rendered",v)
# 特写: 碟顶贴花区(port 文字带) + 舷窗区
aim((-430.0,-520.0,330.0), (-150.0,-260.0,42.0))
s.render.filepath = BASE + r"\blender_official_r2_decal_closeup.png"
bpy.ops.render.render(write_still=True); print("rendered decal closeup")
# 舱尾文字特写
aim((420.0,120.0,240.0), (160.0,196.0,58.0))
s.render.filepath = BASE + r"\blender_official_r2_aft_closeup.png"
bpy.ops.render.render(write_still=True); print("rendered aft closeup")
print("DONE")
'''
print(execute(code))
