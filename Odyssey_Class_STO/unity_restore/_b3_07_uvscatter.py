import json
from PIL import Image, ImageDraw

base = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore"
groups = json.load(open(base + r"\_b3_blend_face_groups.json"))
assign = groups["blend_face_to_obj_face"]; grp = groups["blend_face_group"]

obj = r"D:\zhuo mian chong wu\Odyssey_Class_STO\models\obj\Odyssey_Class_LOD0_high_mirrorX.obj"
vts = []
faces_vt = []
with open(obj, errors="replace") as f:
    for line in f:
        if line.startswith("vt "):
            p = line.split(); vts.append((float(p[1]), float(p[2])))
        elif line.startswith("f "):
            faces_vt.append([int(x.split("/")[1]) - 1 for x in line.split()[1:]])

def collect(g):
    pts = []
    for b in range(len(assign)):
        if grp[b] == g:
            for t in faces_vt[assign[b]]:
                u, v = vts[t]
                pts.append((u % 1.0, v % 1.0))
    return pts

win = collect(1); dec = collect(2)
print("winpods uv pts:", len(win), "decals uv pts:", len(dec))

def scatter(tex, pts, out, color=(255, 0, 0, 255)):
    im = Image.open(tex).convert("RGBA")
    W, H = im.size
    d = ImageDraw.Draw(im)
    for u, v in pts:
        x = u * W; y = (1 - v) * H
        d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=color)
    im.convert("RGB").save(out, quality=90)
    print("saved", out)

scatter(base + r"\reverse\materials\png\Ship_Fed_Winpods_Type4_D.png", win, base + r"\_b3_uv_win_over_Type4D.jpg")
scatter(base + r"\reverse\materials\png_hi\Ship_Fed_Winpods_TypeOdyssey_D.png", win, base + r"\_b3_uv_win_over_TypeOdysseyD.jpg")
scatter(base + r"\reverse\materials\png\Ship_Fed_Winpods_Type4_L.png", win, base + r"\_b3_uv_win_over_Type4L.jpg")
scatter(base + r"\reverse\materials\png_hi\Ship_Fed_Winpods_TypeOdyssey_L.png", win, base + r"\_b3_uv_win_over_TypeOdysseyL.jpg")
scatter(base + r"\reverse\materials\png\Ship_Fed_Decalmap_01.png", dec, base + r"\_b3_uv_dec_over_Decalmap.jpg")
