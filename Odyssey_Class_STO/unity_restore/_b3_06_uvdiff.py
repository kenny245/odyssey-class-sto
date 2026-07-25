import sys, json
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from blender_mcp import execute

# 先在 Blender 里导出逐面逐 loop UV
code = r'''
import bpy, json
me = [o for o in bpy.data.objects if o.type=='MESH'][0].data
uv = me.uv_layers.active.data
data = []
for p in me.polygons:
    data.append([[round(uv[li].uv.x,6), round(uv[li].uv.y,6)] for li in p.loop_indices])
with open(r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore\_b3_blend_uvs.json","w") as f:
    json.dump(data, f)
print("saved", len(data))
'''
print(execute(code))

base = r"D:\zhuo mian chong wu\Odyssey_Class_STO"
blend_uvs = json.load(open(base + r"\unity_restore\_b3_blend_uvs.json"))
groups = json.load(open(base + r"\unity_restore\_b3_blend_face_groups.json"))
assign = groups["blend_face_to_obj_face"]; grp = groups["blend_face_group"]

vt_of = []
with open(base + r"\models\obj\Odyssey_Class_LOD0_high_mirrorX.obj", errors="replace") as f:
    for line in f:
        if line.startswith("vt "):
            p = line.split(); vt_of.append((float(p[1]), float(p[2])))

faces_vt = []
with open(base + r"\models\obj\Odyssey_Class_LOD0_high_mirrorX.obj", errors="replace") as f:
    for line in f:
        if line.startswith("f "):
            faces_vt.append([int(x.split("/")[1]) - 1 for x in line.split()[1:]])

diff_count = [0, 0, 0]
max_diff = [0.0, 0.0, 0.0]
examples = {0: [], 1: [], 2: []}
for b, ouv in enumerate(blend_uvs):
    of = assign[b]
    if of < 0: continue
    objuv = faces_vt[of]
    if len(objuv) != len(ouv):
        diff_count[grp[b]] += 1
        continue
    d = max(max(abs(ouv[j][0] - vt_of[t][0]), abs(ouv[j][1] - vt_of[t][1])) for j, t in enumerate(objuv))
    if d > 0.001:
        diff_count[grp[b]] += 1
        max_diff[grp[b]] = max(max_diff[grp[b]], d)
        if len(examples[grp[b]]) < 3:
            examples[grp[b]].append((b, of, round(d, 4)))
print("UV 被改动的面数 [Hull, Winpods, Decals]:", diff_count)
print("最大偏差:", max_diff)
print("示例:", examples)
