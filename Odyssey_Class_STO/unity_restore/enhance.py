# -*- coding: utf-8 -*-
"""Aztec 装甲板增强实验:双频段高反差保留(细节频+板块频),多组参数候选。"""
from PIL import Image, ImageFilter
import numpy as np
import os

BASE = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore\tex_4k"
INT = os.path.join(BASE, "intermediate")

img = Image.open(os.path.join(BASE, "hull_D_4k.png")).convert("RGB")
a = np.asarray(img).astype(np.float64)

# 频段分解(高斯低频,逐层相减得带通)
b2 = np.asarray(img.filter(ImageFilter.GaussianBlur(2))).astype(np.float64)
b24 = np.asarray(img.filter(ImageFilter.GaussianBlur(24))).astype(np.float64)
detail = a - b2          # 高频:装甲线、刻线
plate = b2 - b24         # 中频:板块间色差(aztec 棋盘)

CANDS = {
    # 名称: (细节强度, 板块强度)
    "candA_s02":  (0.20, 0.00),
    "candB_d25":  (0.25, 0.15),
    "candC_d30":  (0.30, 0.20),
}
for name, (s1, s2) in CANDS.items():
    out = np.clip(a + s1 * detail + s2 * plate, 0, 255).round().astype(np.uint8)
    Image.fromarray(out, "RGB").save(os.path.join(INT, f"D_enh_{name}.png"))
    print(f"D_enh_{name}.png (detail×{s1}, plate×{s2})")

# 同区对比条:2048原图 / 4k未增强 / A / B / C(取碟部装甲密集区)
REL = (0.28, 0.06, 0.53, 0.31)  # 与法线对比同区
def crop(im, rel, src_size):
    box = (int(rel[0]*src_size), int(rel[1]*src_size), int(rel[2]*src_size), int(rel[3]*src_size))
    return im.crop(box).resize((1000, 1000), Image.LANCZOS)

tiles = []
src2048 = Image.open(os.path.join(INT, "D_prep.png")).convert("RGB")
tiles.append(crop(src2048, REL, 2048))
tiles.append(crop(img, REL, 4096))
for name in CANDS:
    tiles.append(crop(Image.open(os.path.join(INT, f"D_enh_{name}.png")).convert("RGB"), REL, 4096))
W = len(tiles)
canvas = Image.new("RGB", (1000*W, 1040), (25, 25, 25))
for i, t in enumerate(tiles):
    canvas.paste(t, (i*1000, 20))
canvas.save(os.path.join(INT, "D_enh_compare.png"))
print("D_enh_compare.png: [2048原图 | 4k未增强 | A | B | C]")
