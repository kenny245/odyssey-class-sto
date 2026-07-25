from blender_mcp import execute
import json

idx = json.load(open("_off_poly_map.json"))["poly_to_mset"]
def grp(m): return 0 if m <= 18213 else (1 if m <= 20019 else 2)
win_polys = [i for i, m in enumerate(idx) if grp(m) == 1][:6]
dec_polys = [i for i, m in enumerate(idx) if grp(m) == 2][:6]
hull_win = [1267, 1268]
print("sample winpods polys:", win_polys)
print("sample decals polys:", dec_polys)

code = '''
import bpy, json
me = bpy.data.objects["Odyssey_Class"].data
uv = me.uv_layers["UVMap"].data
def face_uv(pi):
    p = me.polygons[pi]
    return [[round(uv[l].uv[0], 4), round(uv[l].uv[1], 4)] for l in p.loop_indices]
targets = %s + %s + %s
out = {}
for t in targets:
    out[t] = face_uv(t)
print(json.dumps(out))
''' % (win_polys, dec_polys, hull_win)
print(execute(code))
