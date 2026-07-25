# -*- coding: utf-8 -*-
"""后处理:8192 -> LANCZOS 4096;法线重归一化;texwords 合并 RGBA + 翻转版。"""
from PIL import Image
import numpy as np
import os

BASE = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore\tex_4k"
INT = os.path.join(BASE, "intermediate")
S = 4096


def down(name_in, name_out, mode="RGB"):
    im = Image.open(os.path.join(INT, name_in))
    im = im.convert(mode).resize((S, S), Image.LANCZOS)
    im.save(os.path.join(BASE, name_out))
    print(f"{name_out} 完成")


def normal_finalize():
    im = Image.open(os.path.join(INT, "N_8k.png")).convert("RGB")
    a = np.asarray(im.resize((S, S), Image.LANCZOS)).astype(np.float64)
    v = a / 127.5 - 1.0
    n = np.linalg.norm(v, axis=-1, keepdims=True)
    n[n == 0] = 1.0
    v = v / n
    # 切线空间 Z 必须朝外:若 Z<0 则翻正
    v[..., 2] = np.abs(v[..., 2])
    out = np.clip((v + 1.0) * 127.5, 0, 255).round().astype(np.uint8)
    Image.fromarray(out, "RGB").save(os.path.join(BASE, "hull_N_4k.png"))
    # 报告向量长度分布(重归一化前)
    ln = np.linalg.norm(a / 127.5 - 1.0, axis=-1)
    print(f"hull_N_4k.png 完成; 重归一化前向量长度 mean={ln.mean():.4f} "
          f"min={ln.min():.4f} max={ln.max():.4f}")


def texwords_finalize():
    im = Image.open(os.path.join(INT, "texwords_8k.png"))
    a = np.asarray(im.resize((S, S), Image.LANCZOS))
    if a.shape[-1] == 4:
        alpha = a[..., 3]
    else:
        alpha = a[..., 0]
    out = np.zeros((S, S, 4), dtype=np.uint8)  # RGB 强制纯黑
    out[..., 3] = alpha
    img = Image.fromarray(out, "RGBA")
    img.save(os.path.join(BASE, "texwords_4k.png"))
    img.transpose(Image.FLIP_LEFT_RIGHT).save(os.path.join(BASE, "texwords_4k_flip.png"))
    print("texwords_4k.png / texwords_4k_flip.png 完成")


def alpha_mask_4k():
    im = Image.open(os.path.join(INT, "D_alpha_2k.png")).convert("L")
    im.resize((S, S), Image.LANCZOS).save(os.path.join(INT, "hull_D_alpha_4k.png"))
    print("hull_D_alpha_4k.png(遮罩留档)完成")


if __name__ == "__main__":
    down("D_8k.png", "hull_D_4k.png")
    down("S_8k.png", "hull_S_4k.png")
    down("L_8k.png", "hull_L_4k.png")
    normal_finalize()
    texwords_finalize()
    alpha_mask_4k()
    print("后处理完成 ->", BASE)
