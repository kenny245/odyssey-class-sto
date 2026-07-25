import sys, json
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from blender_mcp import execute

code = r'''
import bpy, json
bpy.ops.wm.open_mainfile(filepath=r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore\Odyssey_Class_EnterpriseF.blend")
print("OPEN OK")
scn = bpy.context.scene
print("render engine:", scn.render.engine, "res:", scn.render.resolution_x, scn.render.resolution_y)
objs = [o for o in bpy.data.objects if o.type=='MESH']
print("mesh objs:", [(o.name, len(o.data.polygons), len(o.data.vertices)) for o in objs])
for o in objs:
    me = o.data
    print("OBJ", o.name, "slots:", [m.name if m else None for m in me.materials])
    print("uv layers:", [u.name for u in me.uv_layers])
    # material_index stats
    from collections import Counter
    c = Counter(p.material_index for p in me.polygons)
    print("mat_index counter:", dict(c))
    # check contiguous ranges per slot
    for slot in sorted(c):
        idxs = [i for i,p in enumerate(me.polygons) if p.material_index==slot]
        print(f"slot {slot}: n={len(idxs)} min={min(idxs)} max={max(idxs)} contiguous={idxs==list(range(min(idxs),max(idxs)+1))}")
    # UV probe of winpods range faces
    uv = me.uv_layers.active.data
    def probe(faces):
        us=[]; vs=[]
        for fi in faces:
            p = me.polygons[fi]
            for li in p.loop_indices:
                us.append(uv[li].uv.x); vs.append(uv[li].uv.y)
        return (min(us),max(us),min(vs),max(vs))
    print("UV hull[0,100]:", probe(range(0,100)))
    print("UV winpods[18214,18314]:", probe(range(18214,18314)))
    print("UV winpods[19000,19100]:", probe(range(19000,19100)))
    print("UV decals[20020,20120]:", probe(range(20020,20120)))
    print("UV decals[21000,21100]:", probe(range(21000,21100)))
print("materials:", [m.name for m in bpy.data.materials])
print("images:", [(i.name, i.filepath) for i in bpy.data.images])
print("cameras:", [o.name for o in bpy.data.objects if o.type=='CAMERA'])
print("lights:", [o.name for o in bpy.data.objects if o.type=='LIGHT'])
'''
print(execute(code))
