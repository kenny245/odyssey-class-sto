# -*- coding: utf-8 -*-
"""生成所有成品的 JPEG 预览(<=1600px, q=85),供 ReadMediaFile 安全检查。"""
import os
from PIL import Image, ImageDraw
import numpy as np

OUT = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore\tex_4k"
SRC = r"D:\zhuo mian chong wu\Odyssey_Class_STO\textures"
POSTER = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore\reference_poster_official_quality.jpg"
PV = r"D:\zhuo mian chong wu\odyssey_tex_work\previews"
os.makedirs(PV, exist_ok=True)

def save_jpg(im, name, maxdim=1600, q=85):
    im = im.convert("RGB")
    w, h = im.size
    if max(w, h) > maxdim:
        r = maxdim / max(w, h)
        im = im.resize((max(1, int(w * r)), max(1, int(h * r))), Image.LANCZOS)
    p = os.path.join(PV, name)
    im.save(p, "JPEG", quality=q)
    print(name, im.size, f"{os.path.getsize(p)/1e6:.2f}MB")

def full(name, file= None, maxdim=1600):
    im = Image.open(os.path.join(OUT, file or name))
    save_jpg(im, name.replace(".png", ".jpg"), maxdim)

# 1) 整图预览
for f in ["hull_D_4k.png", "hull_D_4k_enh.png", "hull_N_4k.png", "hull_S_4k.png", "hull_L_4k.png"]:
    full(f)
# L 增亮版查杂点
a = np.asarray(Image.open(os.path.join(OUT, "hull_L_4k.png")).convert("RGB")).astype(np.float32)
save_jpg(Image.fromarray(np.clip(a * 6, 0, 255).astype(np.uint8)), "hull_L_4k_x6.jpg")

# texwords: alpha 当文字,白底预览
for f, n in [("texwords_4k.png", "texwords_4k_view.jpg"), ("texwords_4k_flip.png", "texwords_4k_flip_view.jpg")]:
    im = Image.open(os.path.join(OUT, f))
    alpha = np.asarray(im)[..., 3]
    view = 255 - alpha  # 文字黑,底白
    save_jpg(Image.fromarray(view), n)

# texwords 文字 bbox 100% 裁切
alpha = np.asarray(Image.open(os.path.join(OUT, "texwords_4k.png")))[..., 3]
ys, xs = np.where(alpha > 8)
y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
pad = 60
y0, x0 = max(0, y0 - pad), max(0, x0 - pad)
y1, x1 = min(alpha.shape[0], y1 + pad), min(alpha.shape[1], x1 + pad)
print("texwords text bbox:", x0, y0, x1, y1)
crop = 255 - alpha[y0:y1, x0:x1]
save_jpg(Image.fromarray(crop), "texwords_text_crop.jpg")

# 2) 对比图表预览
for f, n in [("upscale_compare.png", "upscale_compare.jpg"),
             (r"intermediate\D_enh_compare.png", "D_enh_compare.jpg"),
             (r"intermediate\D_enh_compare_zoom.png", "D_enh_compare_zoom.jpg"),
             (r"intermediate\N_compare.png", "N_compare.jpg"),
             (r"intermediate\texwords_preview.png", "texwords_strip.jpg")]:
    save_jpg(Image.open(os.path.join(OUT, f)), n)

# 3) 三联对比:原图2048 / hull_D_4k / hull_D_4k_enh
d_src = Image.open(os.path.join(SRC, r"hull\Ship_Mat_Fed_Odyssey_Type1_D.png")).convert("RGB")
d_4k = Image.open(os.path.join(OUT, "hull_D_4k.png"))
d_enh = Image.open(os.path.join(OUT, "hull_D_4k_enh.png"))

def triplet(cx, cy, half, name):
    """以(cx,cy)为中心,4096坐标系,half=半宽;原图按1/2坐标取再放大2倍。"""
    box4 = (cx - half, cy - half, cx + half, cy + half)
    b_4k = d_4k.crop(box4)
    b_enh = d_enh.crop(box4)
    s2 = half // 2
    b_src = d_src.crop((cx // 2 - s2, cy // 2 - s2, cx // 2 + s2, cy // 2 + s2)).resize((half * 2, half * 2), Image.LANCZOS)
    W, H = half * 2 * 3 + 20, half * 2 + 30
    canvas = Image.new("RGB", (W, H), 255)
    for i, (im, t) in enumerate([(b_src, "orig2048"), (b_4k, "up4k"), (b_enh, "enh4k")]):
        canvas.paste(im, (i * (half * 2 + 10), 30))
        ImageDraw.Draw(canvas).text((i * (half * 2 + 10) + 4, 6), t, fill=0)
    save_jpg(canvas, name)

triplet(3648, 400, 400, "tri_topright.jpg")   # 右上(垃圾区证据位置)
triplet(2048, 1024, 400, "tri_mid.jpg")       # 中上部细节区
triplet(1024, 3072, 400, "tri_leftlow.jpg")   # 左下细节区

# 4) 法线对比:原2048解包 vs 4k 同区域
n_unp = Image.open(os.path.join(OUT, r"intermediate\N_unpacked_2k.png")).convert("RGB")
n_4k = Image.open(os.path.join(OUT, "hull_N_4k.png"))
cx, cy, half = 2048, 2048, 400
b_new = n_4k.crop((cx - half, cy - half, cx + half, cy + half))
b_old = n_unp.crop((cx // 2 - 200, cy // 2 - 200, cx // 2 + 200, cy // 2 + 200)).resize((800, 800), Image.LANCZOS)
canvas = Image.new("RGB", (1610, 830), 255)
canvas.paste(b_old, (0, 30)); canvas.paste(b_new, (810, 30))
dr = ImageDraw.Draw(canvas)
dr.text((4, 6), "orig unpacked 2048", fill=0); dr.text((814, 6), "hull_N_4k", fill=0)
save_jpg(canvas, "N_dir_check.jpg")

# 5) 海报预览
save_jpg(Image.open(POSTER), "poster_full.jpg")

# 6) D 成品垃圾区复查:原 alpha=0 区域在成品上的表现
d_alpha = np.asarray(Image.open(os.path.join(SRC, r"hull\Ship_Mat_Fed_Odyssey_Type1_D.png")))[..., 3]
ys, xs = np.where(d_alpha == 0)
print("D alpha0 bbox:", xs.min(), ys.min(), xs.max(), ys.max(), "count:", len(xs))
# 找最大的 alpha=0 连通区域近似:取密度最高的 400x400 窗(2048坐标)
from numpy.lib.stride_tricks import sliding_window_view
m = (d_alpha == 0).astype(np.float32)
k = 400
sw = sliding_window_view(m, (k, k)).sum(axis=(-1, -2))
iy, ix = np.unravel_index(sw.argmax(), sw.shape)
print("densest alpha0 window @2048:", ix, iy, "fill frac:", sw[iy, ix] / k / k)
cx, cy = (ix + k // 2) * 2, (iy + k // 2) * 2
b_4k = d_4k.crop((cx - 800, cy - 800, cx + 800, cy + 800))
b_src = d_src.crop((ix, iy, ix + k, iy + k)).resize((1600, 1600), Image.LANCZOS)
canvas = Image.new("RGB", (3210, 1630), 255)
canvas.paste(b_src, (0, 30)); canvas.paste(b_4k, (1610, 30))
dr = ImageDraw.Draw(canvas)
dr.text((4, 6), "orig2048 alpha0 dense area", fill=0); dr.text((1614, 6), "hull_D_4k same area", fill=0)
save_jpg(canvas, "garbage_check.jpg")
print("done")
