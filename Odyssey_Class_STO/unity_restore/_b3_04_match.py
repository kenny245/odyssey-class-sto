import json

base = r"D:\zhuo mian chong wu\Odyssey_Class_STO"
bc = json.load(open(base + r"\unity_restore\_b3_blend_centroids.json"))
print("blend faces:", len(bc))

def load_obj(path):
    vs = []; faces = []
    with open(path, "r", errors="replace") as f:
        for line in f:
            if line.startswith("v "):
                p = line.split(); vs.append((float(p[1]), float(p[2]), float(p[3])))
            elif line.startswith("f "):
                idx = [int(x.split("/")[0]) - 1 for x in line.split()[1:]]
                faces.append(idx)
    cs = []
    for idx in faces:
        xs = [vs[i][0] for i in idx]; ys = [vs[i][1] for i in idx]; zs = [vs[i][2] for i in idx]
        cs.append((sum(xs)/len(xs), sum(ys)/len(ys), sum(zs)/len(zs)))
    return vs, faces, cs

# Blender 导入 OBJ 的轴转换: -Z forward +Y up (OBJ) -> Blender: x=x, z=y_obj, y=-z_obj
# 即 blender (x,y,z) = (obj_x, -obj_z, obj_y)
def conv(c):
    return (c[0], -c[2], c[1])

for name in ["Odyssey_Class_LOD0_high.obj", "Odyssey_Class_LOD0_high_mirrorX.obj"]:
    vs, faces, cs = load_obj(base + r"\models\obj\\" + name)
    print(name, "faces:", len(cs), "v0:", [round(v,3) for v in vs[0]])
    for i in range(3):
        print("   obj_c", i, [round(v,3) for v in conv(cs[i])], " blend_c", i, bc[i])
