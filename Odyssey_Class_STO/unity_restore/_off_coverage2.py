import json
import numpy as np
from PIL import Image

vts = []
faces = []
with open(r"reverse\mset\extracted\_Ships_Fed_Odyssey_Class_01_Complete.obj", encoding="utf-8", errors="replace") as f:
    for line in f:
        if line.startswith("vt "):
            p = line.split(); vts.append((float(p[1]), float(p[2])))
        elif line.startswith("f "):
            faces.append([int(x.split("/")[1]) for x in line.split()[1:]])
VTS = np.array(vts)

def load(path):
    im = Image.open(path)
    return np.array(im), im.size[0], im.size[1]

def coverage(faces_idx, texpath, label, flip, n=3000):
    arr, W, H = load(texpath)
    alpha_pos = 0; luma_pos = 0; total = 0
    rgba_sum = np.zeros(4); 
    rng = np.random.default_rng(0)
    pick = rng.choice(faces_idx, size=min(n, len(faces_idx)), replace=False)
    for i in pick:
        uv = VTS[np.array(faces[i])-1]
        for p in uv:
            u = p[0] % 1.0
            v = p[1] % 1.0
            if flip: v = 1.0 - v
            x = min(int(u*W), W-1); y = min(int((1-v)*H), H-1)
            px = arr[y, x].astype(float)
            total += 1
            a = px[3] if arr.shape[2] == 4 else 255
            if a > 10: alpha_pos += 1
            if px[:3].max() > 40: luma_pos += 1
            rgba_sum += px
    mean = (rgba_sum/max(total,1)).round(1)
    print(f"{label} flip={flip}: alpha>10 {alpha_pos/total:.1%} | RGBmax>40 {luma_pos/total:.1%} | mean={mean.tolist()}")

win_idx = list(range(18214, 20020))
dec_idx = list(range(20020, 21978))
dec_spread = [i for i in dec_idx if (VTS[np.array(faces[i])-1][:,0].max()-VTS[np.array(faces[i])-1][:,0].min() + VTS[np.array(faces[i])-1][:,1].max()-VTS[np.array(faces[i])-1][:,1].min()) > 0.001]
dec_point  = [i for i in dec_idx if i not in set(dec_spread)]

for flip in (False, True):
    coverage(win_idx, r"reverse\materials\png\Ship_Fed_Winpods_Type4_D.png", "WIN on T4_D", flip)
    coverage(win_idx, r"reverse\materials\png\Ship_Fed_Winpods_Type4_L.png", "WIN on T4_L", flip)
    coverage(win_idx, r"reverse\materials\png_hi\Ship_Fed_Winpods_TypeOdyssey_D.png", "WIN on ODY_D", flip)
    coverage(win_idx, r"reverse\materials\png_hi\Ship_Fed_Winpods_TypeOdyssey_L.png", "WIN on ODY_L", flip)
    coverage(dec_spread, r"reverse\materials\png\Ship_Fed_Decalmap_01.png", "DECspr on DEC_D", flip)
    coverage(dec_point,  r"reverse\materials\png\Ship_Fed_Decalmap_01.png", "DECpt on DEC_D", flip)
    print()
