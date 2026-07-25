import sys
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from blender_mcp import execute

code = r'''
import bpy, json

BASE = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore"
o = [ob for ob in bpy.data.objects if ob.type=='MESH'][0]
me = o.data

# ---------- 1. 备份当前 material_index ----------
backup = [p.material_index for p in me.polygons]
with open(BASE + r"\official_rebuild_matindex_backup.json","w") as f:
    json.dump({"slots":["Hull","Registry","RegistryR"], "material_index":backup}, f)
print("backup saved:", len(backup))

# ---------- 2. 恢复官方 UV ----------
data = json.load(open(BASE + r"\_b3_uv_restore.json"))
vts = data["vts"]; faces_vt = data["faces_vt"]
groups = json.load(open(BASE + r"\_b3_blend_face_groups.json"))
assign = groups["blend_face_to_obj_face"]; grp = groups["blend_face_group"]
uv = me.uv_layers.active.data
nloop = 0
for p in me.polygons:
    f = assign[p.index]
    fv = faces_vt[f]
    lis = p.loop_indices
    if len(lis) != len(fv):
        print("MISMATCH face", p.index, len(lis), len(fv)); continue
    for j, li in enumerate(lis):
        uv[li].uv = vts[fv[j]]
        nloop += 1
print("uv restored loops:", nloop)

# ---------- 3. 材质槽重建 ----------
mat_hull = bpy.data.materials["Hull"]

def new_principled(name):
    m = bpy.data.materials.get(name)
    if m: bpy.data.materials.remove(m)
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    outn = nt.nodes.new("ShaderNodeOutputMaterial"); outn.location=(600,0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location=(300,0)
    nt.links.new(bsdf.outputs["BSDF"], outn.inputs["Surface"])
    try: m.surface_render_method = 'DITHERED'
    except Exception:
        try: m.blend_method = 'HASHED'
        except Exception: pass
    return m, nt, bsdf

def img_node(nt, path, x, y, colorspace='sRGB'):
    img = bpy.data.images.load(path, check_existing=True)
    img.colorspace_settings.name = colorspace
    n = nt.nodes.new("ShaderNodeTexImage"); n.image = img; n.location=(x,y)
    return n

# --- Winpods (先按 Type4 构建, 两版对比渲染后可换) ---
mw, ntw, bw = new_principled("Winpods")
TD = BASE + r"\reverse\materials\png\Ship_Fed_Winpods_Type4_D.png"
TL = BASE + r"\reverse\materials\png\Ship_Fed_Winpods_Type4_L.png"
TN = BASE + r"\reverse\materials\png\Ship_Fed_Winpods_Type4_N.png"
nd = img_node(ntw, TD, -600, 300)
nl = img_node(ntw, TL, -600, 0)
nn = img_node(ntw, TN, -600, -300, 'Non-Color')
nm = ntw.nodes.new("ShaderNodeNormalMap"); nm.location=(-250,-300)
ntw.links.new(nn.outputs["Color"], nm.inputs["Color"])
ntw.links.new(nm.outputs["Normal"], bw.inputs["Normal"])
ntw.links.new(nd.outputs["Color"], bw.inputs["Base Color"])
ntw.links.new(nd.outputs["Alpha"], bw.inputs["Alpha"])
ntw.links.new(nl.outputs["Color"], bw.inputs["Emission Color"])
bw.inputs["Emission Strength"].default_value = 3.0
bw.inputs["Roughness"].default_value = 0.5
print("Winpods material built (Type4)")

# --- Decals ---
md, ntd, bd = new_principled("Decals")
DD = BASE + r"\reverse\materials\png\Ship_Fed_Decalmap_01.png"
DN = BASE + r"\reverse\materials\png\Ship_Fed_Decalmap_01_N.png"
ndd = img_node(ntd, DD, -600, 300)
ndn = img_node(ntd, DN, -600, -300, 'Non-Color')
nmd = ntd.nodes.new("ShaderNodeNormalMap"); nmd.location=(-250,-300)
ntd.links.new(ndn.outputs["Color"], nmd.inputs["Color"])
ntd.links.new(nmd.outputs["Normal"], bd.inputs["Normal"])
ntd.links.new(ndd.outputs["Color"], bd.inputs["Base Color"])
ntd.links.new(ndd.outputs["Alpha"], bd.inputs["Alpha"])
bd.inputs["Roughness"].default_value = 0.55
print("Decals material built")

# --- 槽位: 清到只剩 Hull, 再追加 ---
while len(me.materials) > 1:
    me.materials.pop(index=1)
me.materials.append(mw)
me.materials.append(md)
for p in me.polygons:
    p.material_index = grp[p.index]
print("slots:", [m.name if m else None for m in me.materials])
from collections import Counter
print("assign:", Counter(p.material_index for p in me.polygons))

# --- 删除 Registry/RegistryR ---
for name in ("Registry","RegistryR"):
    m = bpy.data.materials.get(name)
    if m:
        bpy.data.materials.remove(m, do_unlink=True)
        print("removed", name)
print("materials now:", [m.name for m in bpy.data.materials])

bpy.ops.wm.save_mainfile()
print("SAVED blend")
'''
print(execute(code))
