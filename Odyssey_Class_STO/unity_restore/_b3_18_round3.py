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
uvr = me.uv_layers["UVTextR"]; uvn = me.uv_layers["UVTextN"]
for l in (uvr, uvn):
    for i in range(len(l.data)):
        l.data[i].uv = (0.001, 0.001)

REG = (0.0273, 0.9727, 0.4697, 0.5586)
NAME = (0.1016, 0.8975, 0.4932, 0.5469)

def paint_band(C2, t2, w2, L, W, band, layer, normal_dir, catch=12.0):
    C = Vector((C2[0], C2[1], 0.0))
    t = Vector((t2[0], t2[1], 0.0)).normalized()
    w = Vector((w2[0], w2[1], 0.0)).normalized()
    u0,u1,v0,v1 = band
    n = 0
    for p in me.polygons:
        if p.normal.z * normal_dir < 0.3: continue
        c = p.center
        d = Vector((c.x-C.x, c.y-C.y, 0.0))
        if abs(d.dot(t)) > L/2 or abs(d.dot(w)) > catch: continue
        for li in p.loop_indices:
            vv = me.vertices[me.loops[li].vertex_index].co
            dd = Vector((vv.x-C.x, vv.y-C.y, 0.0))
            u = u0 + (dd.dot(t)/L + 0.5)*(u1-u0)
            v = v0 + (dd.dot(w)/W + 0.5)*(v1-v0)
            layer.data[li].uv = (u,v)
        n += 1
    return n

TP = (-0.881,0.473); WP = (-0.473,-0.881)
TS = (0.881,0.473);  WS = (0.473,-0.881)
r1 = paint_band((-160,-260), TP, WP, 60, 5.7, REG, uvr, +1)
r2 = paint_band((160,-260), TS, WS, 60, 5.7, REG, uvr, +1)
r3 = paint_band((-160,-260), TP, [-x for x in WP], 60, 5.7, REG, uvr, -1)
r4 = paint_band((160,-260), TS, [-x for x in WS], 60, 5.7, REG, uvr, -1)
r5 = paint_band((-136,-218), TP, WP, 44, 3.0, NAME, uvn, +1)
r6 = paint_band((136,-218), TS, WS, 44, 3.0, NAME, uvn, +1)
print("bands:", r1,r2,r3,r4,r5,r6)

# 舱尾(等比公式)
aspect = (REG[1]-REG[0])/(REG[3]-REG[2])
for faces in ([21712,21713,21714,21715,21716,21717,21718,21719,21720,21721,21722,21723],
              [21796,21797,21798,21799,21800,21801,21802,21803,21804,21805,21806,21807]):
    pts=[]
    for f in faces:
        for li in me.polygons[f].loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            pts.append([co.x,co.y,co.z])
    P=np.array(pts); c0=P.mean(axis=0)
    U,S,Vt=np.linalg.svd(P-c0, full_matrices=False)
    e1=Vt[0].copy(); e2=Vt[1].copy()
    if e1[1]<0: e1=-e1
    if e2[2]<0: e2=-e2
    p1=(P-c0)@e1
    L1=float(p1.max()-p1.min()); H=L1/aspect
    u0,u1,v0,v1=REG
    for f in faces:
        for li in me.polygons[f].loop_indices:
            co=me.vertices[me.loops[li].vertex_index].co
            d=np.array([co.x,co.y,co.z])-c0
            u=u0+(float(d@e1)/L1+0.5)*(u1-u0)
            v=v0+(float(d@e2)/H+0.5)*(v1-v0)
            uvr.data[li].uv=(u,v)
print("aft repainted")

bpy.ops.wm.save_mainfile()
print("SAVED round3")

# ---- 渲染: 45/top/closeups ----
s = bpy.context.scene
cam = bpy.data.objects["RenderCam"]
center = Vector((0.0,38.5,16.3))
def point_at(loc):
    d = center - Vector(loc)
    cam.rotation_euler = d.to_track_quat('-Z','Y').to_euler()
def aim(loc,tgt):
    cam.location=Vector(loc); d=Vector(tgt)-Vector(loc)
    cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
s.render.resolution_x=1920; s.render.resolution_y=1080

d = Vector((2100.0,-2400.0,1500.0)); d.normalize()
cam.location = center + d*1650.0; point_at(cam.location)
s.render.filepath = BASE + r"\blender_official_final_45.png"
bpy.ops.render.render(write_still=True); print("45")
cam.location=(0.0,38.5,16.3+1640.0); cam.rotation_euler=(0.0,0.0,-math.pi/2.0)
s.render.filepath = BASE + r"\blender_official_final_top.png"
bpy.ops.render.render(write_still=True); print("top")
aim((-430.0,-520.0,330.0), (-150.0,-260.0,42.0))
s.render.filepath = BASE + r"\blender_official_final_decal_closeup.png"
bpy.ops.render.render(write_still=True); print("decal closeup")
aim((-420.0,-480.0,260.0), (-150.0,-230.0,40.0))
s.render.filepath = BASE + r"\blender_official_final_winpods_closeup.png"
bpy.ops.render.render(write_still=True); print("winpods closeup")
aim((420.0,120.0,240.0), (160.0,196.0,58.0))
s.render.filepath = BASE + r"\blender_official_final_aft_closeup.png"
bpy.ops.render.render(write_still=True); print("aft closeup")

# ---- 腹视: 临时底部补光(不保存) ----
ld = bpy.data.lights.new("TempBottomFill", type='AREA')
ld.energy = 800
ld.shape = 'DISK'; ld.size = 700
lo = bpy.data.objects.new("TempBottomFill", ld)
bpy.context.collection.objects.link(lo)
lo.location = (0.0, 38.5, -900.0)
lo.rotation_euler = (0.0, 0.0, 0.0)  # area 默认朝 -Z, 需要朝 +Z
lo.rotation_euler = (math.pi, 0.0, 0.0)
cam.location=(0.0,38.5,16.3-1640.0); cam.rotation_euler=(math.pi,0.0,-math.pi/2.0)
s.render.filepath = BASE + r"\blender_official_final_bottom.png"
bpy.ops.render.render(write_still=True); print("bottom with temp fill")
# 移除临时灯
bpy.data.objects.remove(lo, do_unlink=True)
bpy.data.lights.remove(ld)
print("temp light removed (not saved)")
print("DONE")
'''
print(execute(code))
