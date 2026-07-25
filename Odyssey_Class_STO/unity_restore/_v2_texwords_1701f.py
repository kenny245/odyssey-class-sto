# -*- coding: utf-8 -*-
"""Draw NCC-1701-F registry texture matching texwords_4k alpha layout."""
from PIL import Image, ImageDraw, ImageFont
import numpy as np

TEXDIR = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore\tex_4k"
SIZE = 4096
# original alpha bbox: x 327-3788 (w 3461), y 1814-2159 (h 345)
TARGET_H = 345
CY = (1814 + 2159) // 2  # 1986

font_path = r"C:\Windows\Fonts\verdanab.ttf"
# find size giving cap height ~345: use text bbox of 'N' as cap reference
txt = "NCC-1701-F"
size = 470
while True:
    f = ImageFont.truetype(font_path, size)
    tmp = Image.new("L", (100, 100))
    d = ImageDraw.Draw(tmp)
    asc, desc = f.getmetrics()
    bb = d.textbbox((0, 0), "N", font=f)
    cap = bb[3] - bb[1]
    if abs(cap - TARGET_H) <= 6 or size > 1200:
        break
    size += 10
print("font size:", size, "cap:", cap)

img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
d = ImageDraw.Draw(img)
f = ImageFont.truetype(font_path, size)
tb = d.textbbox((0, 0), txt, font=f, stroke_width=10)
tw, th = tb[2] - tb[0], tb[3] - tb[1]
x = (SIZE - tw) // 2 - tb[0]
y = CY - th // 2 - tb[1]
d.text((x, y), txt, font=f, fill=(0, 0, 0, 255), stroke_width=10, stroke_fill=(0, 0, 0, 110))

a = np.array(img)[..., 3]
ys, xs = np.where(a > 100)
print("new alpha bbox: x", xs.min(), xs.max(), "y", ys.min(), ys.max())

out1 = TEXDIR + r"\texwords_1701f_4k.png"
out2 = TEXDIR + r"\texwords_1701f_4k_flip.png"
img.save(out1)
img.transpose(Image.FLIP_LEFT_RIGHT).save(out2)
print("saved:", out1)
print("saved:", out2)
