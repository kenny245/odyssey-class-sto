import sys
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from blender_mcp import execute

code = r'''
import bpy, json, math
from mathutils import Vector

BASE = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore"
o = [ob for ob in bpy.data.objects if ob.type=='MESH'][0]
me = o.data

# ---------- 1. UV 层 ----------
def get_layer(name):
    l = me.uv_layers.get(name)
    if not l:
        l = me.uv_layers.new(name=name)
    return l
uvr = get_layer("UVTextR"); uvn = get_layer("UVTextN")
for l in (uvr, uvn):
    for i in range(len(l.data)):
        l.data[i].uv = (0.001, 0.001)
print("uv layers ready:", [u.name for u in me.uv_layers])

REG = (0.0273, 0.9727, 0.4697, 0.5586)   # u0,u1,v0,v1
NAME = (0.1016, 0.8975, 0.4932, 0.5469)

# ---------- 2. 波段选择 ----------
groups = json.load(open(BASE + r"\_b3_blend_face_groups.json"))
grp = groups["blend_face_group"]

def paint_band(C2, t2, w2, L, W, band, layer, normal_dir):
    C = Vector((C2[0], C2[1], 0.0))
    t = Vector((t2[0], t2[1], 0.0)).normalized()
    w = Vector((w2[0], w2[1], 0.0)).normalized()
    u0,u1,v0,v1 = band
    n = 0
    for p in me.polygons:
        if p.normal.z * normal_dir < 0.3:
            continue
        c = p.center
        d = Vector((c.x - C.x, c.y - C.y, 0.0))
        dt = d.dot(t); dw = d.dot(w)
        if abs(dt) > L/2 or abs(dw) > W/2:
            continue
        for li in p.loop_indices:
            vv = me.vertices[me.loops[li].vertex_index].co
            dd = Vector((vv.x - C.x, vv.y - C.y, 0.0))
            u = u0 + (dd.dot(t)/L + 0.5) * (u1 - u0)
            v = v0 + (dd.dot(w)/W + 0.5) * (v1 - v0)
            layer.data[li].uv = (u, v)
        n += 1
    return n

TP = (-0.881, 0.473); WP = (-0.473, -0.881)   # port 切向/外法向
TS = (0.881, 0.473);  WS = (0.473, -0.881)    # stbd
n1 = paint_band((-160,-260), TP, WP, 60, 5.7, REG, uvr, +1)
n2 = paint_band((160,-260), TS, WS, 60, 5.7, REG, uvr, +1)
n3 = paint_band((-160,-260), TP, [-x for x in WP], 60, 5.7, REG, uvr, -1)
n4 = paint_band((160,-260), TS, [-x for x in WS], 60, 5.7, REG, uvr, -1)
n5 = paint_band((-136,-218), TP, WP, 44, 3.0, NAME, uvn, +1)
n6 = paint_band((136,-218), TS, WS, 44, 3.0, NAME, uvn, +1)
print("band faces: dorsal reg P/S:", n1, n2, " ventral reg P/S:", n3, n4, " name P/S:", n5, n6)

# ---------- 3. 舱尾官方贴花簇 -> UVTextR ----------
clusters = json.load(open(BASE + r"\_b3_decal_clusters.json"))
import numpy as np
for r in clusters:
    cx, cy, cz = r["cen"]
    if abs(abs(cx) - 160.6) > 0.2 or abs(cy - 196.0) > 0.2 or abs(cz - 58.6) > 0.2:
        continue
    faces = r["faces"]
    pts = []
    for f in faces:
        for li in me.polygons[f].loop_indices:
            pts.append(me.vertices[me.loops[li].vertex_index].co.copy())
    P = np.array([[p.x, p.y, p.z] for p in pts])
    c0 = P.mean(axis=0)
    U, S, Vt = np.linalg.svd(P - c0, full_matrices=False)
    e1 = Vt[0]; e2 = Vt[1]
    # e1 沿 +y(读向), e2 沿 +z(字高)
    if e1[1] < 0: e1 = -e1
    if e2[2] < 0: e2 = -e2
    loc = (P - c0)
    p1 = loc @ e1; p2 = loc @ e2
    L1 = p1.max() - p1.min(); L2 = p2.max() - p2.min()
    u0,u1,v0,v1 = REG
    # 按文字纵横比用满较短方向
    aspect = (u1-u0)/(v1-v0)  # 10.6
    if L1/L2 > aspect:
        Wuse = L1/aspect
    else:
        L1 = L2*aspect; Wuse = L2
    i = 0
    for f in faces:
        for li in me.polygons[f].loop_indices:
            vv = me.vertices[me.loops[li].vertex_index].co
            d = np.array([vv.x, vv.y, vv.z]) - c0
            a = float(d @ e1); b = float(d @ e2)
            u = u0 + (a/L1 + 0.5) * (u1 - u0)
            v = v0 + (b/Wuse + 0.5) * (v1 - v0)
            uvr.data[li].uv = (u, v)
            i += 1
    print("aft cluster painted:", r["cen"], "loops:", i, "L1=%.1f W=%.1f" % (L1, Wuse))

# ---------- 4. 材质叠加分支 ----------
TEXR = BASE + r"\reverse\texwords\png\Ship_Fed_Idtextwordsb__english_Ncc-97000.png"
TEXN = BASE + r"\reverse\texwords\png\Ship_Fed_Idnametextwords_White__english_U.S.S. Odyssey.png"

def add_overlay(mat):
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    base_in = bsdf.inputs["Base Color"]
    cur = base_in.links[0].from_socket if base_in.is_linked else None
    def mk_img(path, uvname, y):
        img = bpy.data.images.load(path, check_existing=True)
        img.colorspace_settings.name = 'sRGB'
        tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = img; tex.location = (-900, y)
        uvm = nt.nodes.new("ShaderNodeUVMap"); uvm.uv_map = uvname; uvm.location = (-1100, y)
        nt.links.new(uvm.outputs["UV"], tex.inputs["Vector"])
        return tex
    tr = mk_img(TEXR, "UVTextR", 900)
    tn = mk_img(TEXN, "UVTextN", 500)
    mix1 = nt.nodes.new("ShaderNodeMixRGB"); mix1.blend_type='MIX'; mix1.location=(-300, 700)
    mix2 = nt.nodes.new("ShaderNodeMixRGB"); mix2.blend_type='MIX'; mix2.location=(-100, 500)
    nt.links.new(tr.outputs["Alpha"], mix1.inputs["Fac"])
    nt.links.new(tn.outputs["Alpha"], mix2.inputs["Fac"])
    if cur: nt.links.new(cur, mix1.inputs[1])
    else: mix1.inputs[1].default_value = (0.8,0.8,0.8,1)
    nt.links.new(tr.outputs["Color"], mix1.inputs[2])
    nt.links.new(mix1.outputs["Color"], mix2.inputs[1])
    nt.links.new(tn.outputs["Color"], mix2.inputs[2])
    for l in list(base_in.links): nt.links.remove(l)
    nt.links.new(mix2.outputs["Color"], base_in)
    # alpha: max(orig, tr.a, tn.a)
    ain = bsdf.inputs["Alpha"]
    mx1 = nt.nodes.new("ShaderNodeMath"); mx1.operation='MAXIMUM'; mx1.location=(-100, 200)
    mx2 = nt.nodes.new("ShaderNodeMath"); mx2.operation='MAXIMUM'; mx2.location=(50, 150)
    if ain.is_linked:
        src = ain.links[0].from_socket
        for l in list(ain.links): nt.links.remove(l)
        nt.links.new(src, mx1.inputs[0])
    else:
        mx1.inputs[0].default_value = 1.0
    nt.links.new(tr.outputs["Alpha"], mx1.inputs[1])
    nt.links.new(mx1.outputs[0], mx2.inputs[0])
    nt.links.new(tn.outputs["Alpha"], mx2.inputs[1])
    nt.links.new(mx2.outputs[0], ain)
    print("overlay added:", mat.name)

for mn in ("Hull","Winpods","Decals"):
    add_overlay(bpy.data.materials[mn])

bpy.ops.wm.save_mainfile()
print("SAVED with text overlay")
'''
print(execute(code))
