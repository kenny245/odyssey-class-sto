# -*- coding: utf-8 -*-
"""生成自制贴图：偏导仪同心环(底色+发光)、UFP 国徽、机库门警示条纹"""
import math
from PIL import Image, ImageDraw, ImageFilter, ImageFont

TEX = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore\tex_4k"

# ---------- 1. 偏导仪同心环 ----------
S = 1024
cx = cy = S // 2

# 底色：橙铜同心环（非发光态）
base = Image.new("RGB", (S, S), (30, 18, 12))
d = ImageDraw.Draw(base)
rings = [
    (0.985, (58, 38, 26)), (0.955, (96, 62, 40)), (0.90, (62, 40, 28)),
    (0.855, (120, 78, 48)), (0.80, (70, 45, 30)), (0.745, (132, 88, 55)),
    (0.69, (78, 50, 33)), (0.635, (140, 95, 60)), (0.58, (85, 55, 36)),
    (0.525, (146, 100, 64)), (0.47, (90, 60, 40)), (0.415, (150, 105, 68)),
    (0.36, (95, 64, 42)), (0.305, (150, 108, 72)), (0.25, (100, 68, 45)),
    (0.20, (140, 100, 70)), (0.15, (110, 80, 55)), (0.10, (120, 88, 60)),
]
R = S * 0.5
prev = 1.0
for rr, col in rings:
    d.ellipse([cx - rr * R, cy - rr * R, cx + rr * R, cy + rr * R], fill=col)
# 径向分隔细纹（扇叶感）
spoke = Image.new("RGB", (S, S), (0, 0, 0))
ds = ImageDraw.Draw(spoke)
for i in range(72):
    a = math.radians(i * 5)
    ds.line([cx + 0.15 * R * math.cos(a), cy + 0.15 * R * math.sin(a),
             cx + 0.99 * R * math.cos(a), cy + 0.99 * R * math.sin(a)], fill=(38, 24, 16), width=3)
base = Image.blend(base, Image.composite(spoke, base, spoke.convert("L").point(lambda v: 60 if v > 0 else 0)), 0.0)
base = Image.composite(spoke, base, spoke.convert("L").point(lambda v: 70 if v > 0 else 0))
base = base.filter(ImageFilter.GaussianBlur(1.2))
base.save(TEX + r"\deflector_base.png")

# 发光：蓝白同心环 + 中心亮斑
emit = Image.new("RGB", (S, S), (0, 0, 0))
de = ImageDraw.Draw(emit)
glow_rings = [
    (0.98, (8, 20, 40)), (0.93, (20, 60, 120)), (0.88, (40, 110, 200)),
    (0.82, (25, 70, 130)), (0.76, (60, 150, 235)), (0.70, (35, 90, 160)),
    (0.63, (80, 180, 250)), (0.56, (45, 105, 185)), (0.49, (110, 210, 255)),
    (0.42, (60, 130, 210)), (0.35, (140, 225, 255)), (0.28, (80, 160, 230)),
    (0.21, (170, 235, 255)), (0.14, (200, 245, 255)), (0.07, (230, 250, 255)),
]
prev = 1.0
for rr, col in glow_rings:
    de.ellipse([cx - rr * R, cy - rr * R, cx + rr * R, cy + rr * R], fill=col)
# 环间暗缝，形成同心环结构
for rr in (0.955, 0.85, 0.79, 0.73, 0.665, 0.595, 0.525, 0.455, 0.385, 0.315, 0.245, 0.175):
    de.ellipse([cx - rr * R, cy - rr * R, cx + rr * R, cy + rr * R], outline=(2, 6, 14), width=4)
# 径向细缝
for i in range(48):
    a = math.radians(i * 7.5)
    de.line([cx + 0.1 * R * math.cos(a), cy + 0.1 * R * math.sin(a),
             cx + 0.99 * R * math.cos(a), cy + 0.99 * R * math.sin(a)], fill=(4, 12, 26), width=2)
# 中心亮斑
for rr, col in [(0.16, (120, 210, 255)), (0.10, (190, 240, 255)), (0.05, (255, 255, 255))]:
    de.ellipse([cx - rr * R, cy - rr * R, cx + rr * R, cy + rr * R], fill=col)
emit = emit.filter(ImageFilter.GaussianBlur(1.5))
emit.save(TEX + r"\deflector_emit.png")

# ---------- 2. UFP 国徽 ----------
src = Image.open(r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore\refs360\model_photos\fanhome_trekcore_fh-entf-06.jpg")
W, H = src.size
crop = src.crop((int(0.425 * W), int(0.345 * H), int(0.495 * W), int(0.425 * H))).convert("RGB")
crop = crop.resize((crop.width * 3, crop.height * 3), Image.LANCZOS)
px = crop.load()
em = Image.new("RGBA", crop.size, (0, 0, 0, 0))
ep = em.load()
for y in range(crop.size[1]):
    for x in range(crop.size[0]):
        r, g, b = px[x, y]
        # 蓝色判定：b 显著高于 r/g
        if b > 110 and b > r + 25 and b > g + 15:
            ep[x, y] = (90, 140, 235, 255)
        elif b > 90 and b > r + 10 and b > g + 8:
            ep[x, y] = (110, 160, 245, 200)
# 裁掉边缘杂点：取中心 86% 圆内
mask = Image.new("L", em.size, 0)
dm = ImageDraw.Draw(mask)
w2, h2 = em.size
dm.ellipse([w2 * 0.06, h2 * 0.06, w2 * 0.94, h2 * 0.94], fill=255)
em.putalpha(Image.composite(em.getchannel("A"), Image.new("L", em.size, 0), mask))
bbox = em.getchannel("A").getbbox()
if bbox:
    em = em.crop(bbox)
em = em.resize((256, 256), Image.LANCZOS)
em.save(TEX + r"\ufp_emblem.png")

# ---------- 3. 机库门警示条纹 ----------
DW, DH = 1024, 512
door = Image.new("RGBA", (DW, DH), (0, 0, 0, 0))
dd = ImageDraw.Draw(door)
# 黄黑斜纹边框（上下两条）
def hazard(y0, hgt):
    dd.rectangle([0, y0, DW, y0 + hgt], fill=(20, 20, 20, 255))
    step = 28
    for i in range(-DH, DW + DH, step * 2):
        dd.polygon([(i, y0 + hgt), (i + hgt, y0), (i + hgt + step, y0), (i + step, y0 + hgt)],
                   fill=(225, 175, 30, 255))
hazard(8, 26)
hazard(DH - 34, 26)
# 左右两条
def hazard_v(x0, wid):
    dd.rectangle([x0, 0, x0 + wid, DH], fill=(20, 20, 20, 255))
    step = 28
    for j in range(-wid, DH + wid, step * 2):
        dd.polygon([(x0, j), (x0 + wid, j + wid), (x0 + wid, j + wid + step), (x0, j + step)],
                   fill=(225, 175, 30, 255))
hazard_v(8, 26)
hazard_v(DW - 34, 26)
# 小字 NCC-1701-F（顶部中央，深灰）
try:
    f = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 44)
except Exception:
    f = ImageFont.load_default()
txt = "NCC-1701-F"
tb = dd.textbbox((0, 0), txt, font=f)
dd.text(((DW - (tb[2] - tb[0])) / 2, 44), txt, fill=(45, 45, 48, 255), font=f)
door.save(TEX + r"\door_stripes.png")

print("ALL TEXTURES DONE")
for fn in ("deflector_base.png", "deflector_emit.png", "ufp_emblem.png", "door_stripes.png"):
    im = Image.open(TEX + "\\" + fn)
    print(fn, im.size, im.mode)
