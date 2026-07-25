# -*- coding: utf-8 -*-
"""Crop reference poster regions to <=1600px JPEGs for ReadMediaFile comparison."""
from PIL import Image
import os

SRC = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore\reference_poster_official_quality.jpg"
OUT = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore\_poster_crops"
os.makedirs(OUT, exist_ok=True)

img = Image.open(SRC)
print("poster size:", img.size)
W, H = img.size  # expect 4096x2732
scale = W / 2000.0  # display->original factor (~2.048)

# display-coordinate boxes from task: (left, top, right, bottom)
regions = {
    "top":   (80, 60, 1030, 480),    # 俯视区 dorsal view
    "bottom":(80, 560, 1030, 1010),  # 仰视区 ventral view
    "side":  (80, 1100, 1010, 1330), # 侧视区 side view
}
for name, (l, t, r, b) in regions.items():
    box = (int(l*scale), int(t*scale), int(r*scale), int(b*scale))
    crop = img.crop(box)
    if crop.width > 1600:
        nh = int(crop.height * 1600 / crop.width)
        crop = crop.resize((1600, nh), Image.LANCZOS)
    p = os.path.join(OUT, "poster_%s.jpg" % name)
    crop.save(p, quality=88)
    print(name, box, "->", crop.size, os.path.getsize(p)//1024, "KB")

# full-poster overview at 1400px for overall layout reference
ov = img.copy()
ov.thumbnail((1400, 1400), Image.LANCZOS)
p = os.path.join(OUT, "poster_overview.jpg")
ov.save(p, quality=85)
print("overview ->", ov.size, os.path.getsize(p)//1024, "KB")
