import json
import numpy as np
from PIL import Image

# OBJ UVs per face (mset indices)
vts = []
faces = []
with open(r"reverse\mset\extracted\_Ships_Fed_Odyssey_Class_01_Complete.obj", encoding="utf-8", errors="replace") as f:
    for line in f:
        if line.startswith("vt "):
            p = line.split(); vts.append((float(p[1]), float(p[2])))
        elif line.startswith("f "):
            ti = [int(x.split("/")[1]) for x in line.split()[1:]]
            faces.append(ti)
VTS = np.array(vts)

def load(path):
    im = Image.open(path)
    return np.array(im), im.size[0], im.size[1]

def sample(arr, W, H, u, v):
    # blender convention: v from bottom; wrap UV
    uu = u % 1.0; vv = v % 1.0
    x = min(int(uu*W), W-1); y = min(int((1-vv)*H), H-1)
    return arr[y, x]

def coverage(faces_idx, texpath, label, n=4000):
    arr, W, H = load(texpath)
    rgba_sum = np.zeros(4); rgba_n = 0
    alpha_pos = 0; luma_pos = 0; total = 0
    rng = np.random.default_rng(0)
    pick = rng.choice(faces_idx, size=min(n, len(faces_idx)), replace=False)
    for i in pick:
        uv = VTS[np.array(faces[i])-1]
        for p in uv:
            px = sample(arr, W, H, p[0], p[1]).astype(float)
            total += 1
            a = px[3] if arr.shape[2] == 4 else 255
            luma = px[:3].max()
            if a > 10: alpha_pos += 1
            if luma > 40: luma_pos += 1
            rgba_sum += px; rgba_n += 1
    mean = (rgba_sum/max(rgba_n,1)).round(1)
    print(f"{label}: sampled {total} UV pts | alpha>10: {alpha_pos/total:.1%} | RGBmax>40: {luma_pos/total:.1%} | meanRGBA={mean.tolist()}")

win_idx = list(range(18214, 20020))
dec_idx = list(range(20020, 21978))
# only spread decal faces (real decals)
dec_spread = [i for i in dec_idx if (VTS[np.array(faces[i])-1][:,0].max()-VTS[np.array(faces[i])-1][:,0].min() + VTS[np.array(faces[i])-1][:,1].max()-VTS[np.array(faces[i])-1][:,1].min()) > 0.001]
dec_point  = [i for i in dec_idx if i not in set(dec_spread)]
print("decal spread faces:", len(dec_spread), "point faces:", len(dec_point))

coverage(win_idx, r"reverse\materials\png\Ship_Fed_Winpods_Type4_D.png", "WINPODS faces on Type4_D")
coverage(win_idx, r"reverse\materials\png\Ship_Fed_Winpods_Type4_L.png", "WINPODS faces on Type4_L")
coverage(win_idx, r"reverse\materials\png_hi\Ship_Fed_Winpods_TypeOdyssey_D.png", "WINPODS faces on TypeOdyssey_D")
coverage(win_idx, r"reverse\materials\png_hi\Ship_Fed_Winpods_TypeOdyssey_L.png", "WINPODS faces on TypeOdyssey_L")
coverage(dec_spread, r"reverse\materials\png\Ship_Fed_Decalmap_01.png", "DECAL spread faces on Decalmap_01_D")
coverage(dec_point,  r"reverse\materials\png\Ship_Fed_Decalmap_01.png", "DECAL point faces on Decalmap_01_D")
coverage(dec_spread, r"reverse\materials\png\Ship_Fed_Decalmap_01_L.png", "DECAL spread faces on Decalmap_01_L")
