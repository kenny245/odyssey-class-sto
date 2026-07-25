# -*- coding: utf-8 -*-
"""预处理:D/S 垃圾区边缘扩张填色,Nx 解包为 RGB 切线法线,L 原样转 RGB。"""
from PIL import Image
import numpy as np
import os

BASE = r"D:\zhuo mian chong wu\Odyssey_Class_STO"
TEX = os.path.join(BASE, "textures")
OUT = os.path.join(BASE, "unity_restore", "tex_4k", "intermediate")
os.makedirs(OUT, exist_ok=True)


def inpaint_dilation(rgb: np.ndarray, unknown: np.ndarray) -> np.ndarray:
    """用已知区颜色向未知区逐层扩张填充(4邻域均值迭代)。"""
    img = rgb.astype(np.float64).copy()
    known = (~unknown).astype(np.float64)
    unk = unknown.copy()
    it = 0
    while unk.any():
        it += 1
        # 4邻域求和
        acc = np.zeros_like(img)
        cnt = np.zeros_like(known)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            sh_img = np.roll(img * known[..., None], (dy, dx), axis=(0, 1))
            sh_k = np.roll(known, (dy, dx), axis=0)
            acc += sh_img
            cnt += sh_k
        # 只更新“仍未知、但邻域有已知像素”的像素
        fill = unk & (cnt > 0)
        if not fill.any():
            break
        img[fill] = acc[fill] / cnt[fill, None]
        known[fill] = 1.0
        unk[fill] = False
    print(f"  inpaint 迭代 {it} 轮, 残余未填 {int(unk.sum())} px")
    return np.clip(img, 0, 255).astype(np.uint8)


def prep_color(name, out_name):
    im = Image.open(os.path.join(TEX, "hull", name))
    a = np.asarray(im)
    rgb, al = a[..., :3], a[..., 3]
    unknown = al == 0
    print(f"{name}: 垃圾区 {unknown.mean()*100:.2f}%")
    if unknown.any():
        # 填“用区平均色”(任务指定首选方案;避免暗斑/噪声作为色源扩散)
        mean_col = rgb[~unknown].reshape(-1, 3).mean(axis=0)
        print(f"  用区平均色 RGB = {mean_col.round(1)}")
        filled = rgb.copy()
        filled[unknown] = np.clip(mean_col, 0, 255).round().astype(np.uint8)
    else:
        filled = rgb
    Image.fromarray(filled, "RGB").save(os.path.join(OUT, out_name))
    print(f"  -> {out_name} 已存")


def prep_L():
    im = Image.open(os.path.join(TEX, "hull", "Ship_Mat_Fed_Odyssey_Type1_L.png"))
    a = np.asarray(im)
    Image.fromarray(a[..., :3], "RGB").save(os.path.join(OUT, "L_prep.png"))
    print("L_prep.png 已存(RGB 原样, alpha 忽略)")


def prep_N():
    im = Image.open(os.path.join(TEX, "hull", "Ship_Mat_Fed_Odyssey_Type1_Nx.png"))
    a = np.asarray(im).astype(np.float64)
    x = a[..., 3] / 127.5 - 1.0   # X <- 原 alpha
    y = a[..., 1] / 127.5 - 1.0   # Y <- 原 G
    z2 = 1.0 - x * x - y * y
    z = np.sqrt(np.clip(z2, 0.0, 1.0))
    # 归一化(防量化误差)
    n = np.sqrt(x * x + y * y + z * z)
    n[n == 0] = 1.0
    x, y, z = x / n, y / n, z / n
    rgb = np.stack([(x + 1) * 127.5, (y + 1) * 127.5, (z + 1) * 127.5], axis=-1)
    rgb = np.clip(rgb, 0, 255).round().astype(np.uint8)
    # D 图 alpha=0 的垃圾区 -> 填中性法线 (128,128,255)
    d = np.asarray(Image.open(os.path.join(TEX, "hull", "Ship_Mat_Fed_Odyssey_Type1_D.png")))
    garbage = d[..., 3] == 0
    rgb[garbage] = (128, 128, 255)
    Image.fromarray(rgb, "RGB").save(os.path.join(OUT, "N_prep.png"))
    # 2048 解包版可视化(供放大前后对比)
    Image.fromarray(rgb, "RGB").save(os.path.join(OUT, "N_unpacked_2k.png"))
    print(f"N_prep.png 已存(解包+垃圾区中性化, 垃圾区 {garbage.mean()*100:.2f}%)")


def prep_D_alpha():
    d = Image.open(os.path.join(TEX, "hull", "Ship_Mat_Fed_Odyssey_Type1_D.png"))
    al = np.asarray(d)[..., 3]
    Image.fromarray(al, "L").save(os.path.join(OUT, "D_alpha_2k.png"))
    print("D_alpha_2k.png 已存(遮罩留档)")


if __name__ == "__main__":
    prep_color("Ship_Mat_Fed_Odyssey_Type1_D.png", "D_prep.png")
    prep_color("Ship_Mat_Fed_Odyssey_Type1_S.png", "S_prep.png")
    prep_L()
    prep_N()
    prep_D_alpha()
    print("预处理完成 ->", OUT)
