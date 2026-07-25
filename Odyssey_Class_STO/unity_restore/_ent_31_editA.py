import sys
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from blender_mcp import execute

code = r'''
import bpy, json, math
TEX = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore\tex_4k"
ob = bpy.data.objects["Odyssey_Class"]
me = ob.data
log = []

# ---------- 0. 还原正式舷号贴图（测试图换回来） ----------
img_reg = bpy.data.images.get("Ship_Fed_Idtextwordsb__english_Ncc-1701-f.png") or bpy.data.images.load(
    r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore\reverse\texwords\ent_png\Ship_Fed_Idtextwordsb__english_Ncc-1701-f.png")
for mn in ("Hull","Winpods","Decals"):
    for n in bpy.data.materials[mn].node_tree.nodes:
        if n.type == "TEX_IMAGE" and n.image and "test_text_pattern" in n.image.name:
            n.image = img_reg
log.append("registry texture restored")

# ---------- 1. 新建材质 ----------
def new_mat(name, base=None, rough=0.45, metallic=0.0, emit=None, estr=0.0, img_base=None, img_emit=None, alpha_img=False):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (400, 0)
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled"); bs.location = (100, 0)
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"])
    if base: bs.inputs["Base Color"].default_value = (*base, 1)
    bs.inputs["Roughness"].default_value = rough
    bs.inputs["Metallic"].default_value = metallic
    if emit:
        bs.inputs["Emission Color"].default_value = (*emit, 1)
        bs.inputs["Emission Strength"].default_value = estr
    if img_base:
        t = nt.nodes.new("ShaderNodeTexImage"); t.location = (-400, 100)
        t.image = bpy.data.images.load(img_base)
        nt.links.new(t.outputs["Color"], bs.inputs["Base Color"])
        if alpha_img:
            nt.links.new(t.outputs["Alpha"], bs.inputs["Alpha"])
            m.blend_method = 'CLIP'
            m.surface_render_method = 'DITHERED'
    if img_emit:
        t2 = nt.nodes.new("ShaderNodeTexImage"); t2.location = (-400, -200)
        t2.image = bpy.data.images.load(img_emit)
        nt.links.new(t2.outputs["Color"], bs.inputs["Emission Color"])
        bs.inputs["Emission Strength"].default_value = estr
    return m

mat_band  = new_mat("ArmorBand", base=(0.045,0.05,0.058), rough=0.40, metallic=0.45)
mat_imp   = new_mat("ImpulseRed", base=(0.40,0.02,0.015), rough=0.5, emit=(1.0,0.05,0.02), estr=3.5)
mat_wheel = new_mat("WheelWhite", base=(0.72,0.75,0.78), rough=0.35, metallic=0.6, emit=(0.92,0.95,1.0), estr=1.3)
mat_defl  = new_mat("Deflector", rough=0.35, img_base=TEX+r"\deflector_base.png", img_emit=TEX+r"\deflector_emit.png", estr=6.0)
mat_embl  = new_mat("EmblemDecal", rough=0.55, img_base=TEX+r"\ufp_emblem.png", alpha_img=True)
mat_door  = new_mat("DoorDecal", rough=0.55, img_base=TEX+r"\door_stripes.png", alpha_img=True)
mat_orng  = new_mat("OrangeBlock", base=(0.80,0.40,0.05), rough=0.5, emit=(0.80,0.40,0.05), estr=0.5)
log.append("materials created")

for m in (mat_band, mat_imp, mat_wheel, mat_defl, mat_embl, mat_door, mat_orng):
    if ob.material_slots.get(m.name) is None:
        ob.data.materials.append(m)
slot = {m.name: list(ob.material_slots).index(ob.material_slots[m.name]) for m in (mat_band, mat_imp, mat_wheel, mat_defl, mat_embl, mat_door, mat_orng)}

# ---------- 2. 碟缘装甲带（排除文字面与脉冲面） ----------
uvR = me.uv_layers["UVTextR"].data
uvN = me.uv_layers["UVTextN"].data
impulse = {46,109,137,185,3740,3741,3742,5833,5834,5835,17509,17695}
nb = 0
for p in me.polygons:
    if p.material_index != 0: continue
    c = p.center
    if not (-500 <= c.y <= -50): continue
    r = math.hypot(c.x/186.0, (c.y+275.0)/215.0)
    lim = 0.90 if c.y < -380 else 0.94
    if not (r > lim and 26 <= c.z <= 52): continue
    if p.index in impulse: continue
    us = [uvR[li].uv for li in p.loop_indices]
    if not all(abs(u.x) < 0.005 and abs(u.y) < 0.005 for u in us): continue
    us = [uvN[li].uv for li in p.loop_indices]
    if not all(abs(u.x) < 0.005 and abs(u.y) < 0.005 for u in us): continue
    p.material_index = slot["ArmorBand"]; nb += 1
log.append(f"ArmorBand faces: {nb}")

# ---------- 3. 脉冲引擎红 ----------
for pi in impulse:
    me.polygons[pi].material_index = slot["ImpulseRed"]
log.append("ImpulseRed faces: 12")

# ---------- 4. 碟腹白轮 ----------
wheel = list(range(995,1005)) + list(range(1549,1559))
for pi in wheel:
    me.polygons[pi].material_index = slot["WheelWhite"]
log.append(f"WheelWhite faces: {len(wheel)}")

# ---------- 5. 偏导仪 ----------
cap = {1005,1006,1013,1014,1559,1560,1567,1568,3203,3204,3205,5486,5487,5488,
       10797,10798,10799,10800,10801,10802,10803,10804,10805,10806,10807,10808,
       10809,10810,10811,10812,
       17126,17127,17128,17129,17130,17131,17132,17133,17134,17135,17136,17137,
       16792,16793,16794,16795,16796,16797,16798,16799}
bowl = []
for p in me.polygons:
    if p.material_index != 0: continue
    c = p.center
    if abs(c.x) <= 22 and 38 <= c.y <= 105 and -56 <= c.z <= -36 and p.index not in cap:
        bowl.append(p.index)
for pi in bowl:
    me.polygons[pi].material_index = slot["Deflector"]
log.append(f"Deflector faces: {len(bowl)}")

# 偏导仪 UV 重映射（圆形平面投影到 UVMap）
uv = me.uv_layers["UVMap"].data
C = (0.0, 62.0, -47.0)
verts = set()
for pi in bowl:
    for li in me.polygons[pi].loop_indices:
        verts.add(me.loops[li].vertex_index)
rmax = 1e-6
proj = {}
for vi in verts:
    co = me.vertices[vi].co
    s1 = co.x - C[0]
    s2 = 0.962*(co.y - C[1]) + 0.275*(co.z - C[2])
    proj[vi] = (s1, s2)
    rmax = max(rmax, math.hypot(s1, s2))
for pi in bowl:
    for li in me.polygons[pi].loop_indices:
        s1, s2 = proj[me.loops[li].vertex_index]
        uv[li].uv = (0.5 + 0.485*s1/rmax, 0.5 + 0.485*s2/rmax)
log.append(f"Deflector UV remapped, rmax={rmax:.1f}")

# ---------- 6. 铜橙块 UV 修正 ----------
for pi in (1953, 2422):
    for li in me.polygons[pi].loop_indices:
        uv[li].uv.x += 0.055
        uv[li].uv.y += 0.187
log.append("copper UV fixed: 1953, 2422")

# ---------- 7. 曲速舱黄色飞镖 -> 透明点 ----------
darts = list(range(21712,21724)) + list(range(21796,21808))
for pi in darts:
    for li in me.polygons[pi].loop_indices:
        uv[li].uv = (0.65, 0.5)
log.append(f"dart faces cleared: {len(darts)}")

bpy.ops.wm.save_mainfile()
print(json.dumps(log, ensure_ascii=False))
'''
print(execute(code, timeout=600))
