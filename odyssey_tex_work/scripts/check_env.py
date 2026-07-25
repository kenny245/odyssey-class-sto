# -*- coding: utf-8 -*-
import os, shutil
from PIL import Image
import numpy as np

base = r"D:\zhuo mian chong wu\Odyssey_Class_STO"
tex = os.path.join(base, "textures")
out = os.path.join(base, r"unity_restore\tex_4k")
exe = os.path.join(base, r"unity_restore\realesrgan\realesrgan-ncnn-vulkan.exe")
poster = os.path.join(base, r"unity_restore\reference_poster_official_quality.jpg")

def stats(p):
    im = Image.open(p)
    a = np.asarray(im)
    print(os.path.basename(p), im.size, im.mode, a.shape, a.dtype)
    if a.ndim == 3 and a.shape[2] == 4:
        alpha = a[..., 3]
        zero = (alpha == 0).mean()
        print(f"  alpha==0 fraction: {zero:.4f}, alpha min/max: {alpha.min()}/{alpha.max()}")
        used = alpha > 0
        if used.any():
            for c, name in enumerate("RGB"):
                v = a[..., c][used]
                print(f"  used {name}: mean={v.mean():.1f} min={v.min()} max={v.max()}")
        if (~used).any():
            for c, name in enumerate("RGB"):
                v = a[..., c][~used]
                print(f"  unused {name}: mean={v.mean():.1f} min={v.min()} max={v.max()}")

for p in [
    os.path.join(tex, r"hull\Ship_Mat_Fed_Odyssey_Type1_D.png"),
    os.path.join(tex, r"hull\Ship_Mat_Fed_Odyssey_Type1_S.png"),
    os.path.join(tex, r"hull\Ship_Mat_Fed_Odyssey_Type1_L.png"),
    os.path.join(tex, r"hull\Ship_Mat_Fed_Odyssey_Type1_Nx.png"),
    os.path.join(tex, r"texwords\Ship_Fed_TexWords_type1_Odyssey.png"),
]:
    stats(p)

print("\n=== tex_4k current ===")
if os.path.isdir(out):
    for f in sorted(os.listdir(out)):
        p = os.path.join(out, f)
        if os.path.isfile(p):
            print(f, f"{os.path.getsize(p)/1e6:.2f}MB")
        else:
            print(f, "<dir>")
else:
    print("(missing)")

print("\n=== poster ===")
im = Image.open(poster)
print("poster", im.size, im.mode, f"{os.path.getsize(poster)/1e6:.2f}MB")

print("\n=== env ===")
print("exe exists:", os.path.exists(exe))
print("realesrgan dir files:", sorted(os.listdir(os.path.dirname(exe))))
print("disk free GB:", round(shutil.disk_usage("D:\\").free / 1e9, 1))
