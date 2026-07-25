# -*- coding: utf-8 -*-
import os, time
from PIL import Image
import numpy as np

out = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore\tex_4k"
inter = os.path.join(out, "intermediate")

def show(p):
    st = os.stat(p)
    im = Image.open(p)
    a = np.asarray(im)
    print(os.path.basename(p), im.size, im.mode,
          f"{st.st_size/1e6:.2f}MB", time.strftime("%m-%d %H:%M", time.localtime(st.st_mtime)))
    if im.mode == "RGBA":
        alpha = a[..., 3]
        print(f"   alpha: min={alpha.min()} max={alpha.max()} zero_frac={(alpha==0).mean():.4f}")
    if a.ndim == 3:
        print(f"   RGB means: {a[...,0].mean():.1f} {a[...,1].mean():.1f} {a[...,2].mean():.1f}")

print("=== tex_4k files ===")
for f in sorted(os.listdir(out)):
    p = os.path.join(out, f)
    if os.path.isfile(p):
        try:
            show(p)
        except Exception as e:
            print(f, "ERR", e)

print("\n=== intermediate ===")
for root, dirs, files in os.walk(inter):
    for f in sorted(files):
        p = os.path.join(root, f)
        try:
            im = Image.open(p)
            rel = os.path.relpath(p, out)
            print(rel, im.size, im.mode, f"{os.path.getsize(p)/1e6:.2f}MB",
                  time.strftime("%m-%d %H:%M", time.localtime(os.path.getmtime(p))))
        except Exception as e:
            print(f, "ERR", e)

# normal map normalization check
print("\n=== hull_N_4k length check ===")
a = np.asarray(Image.open(os.path.join(out, "hull_N_4k.png"))).astype(np.float32)
xyz = a[..., :3] / 255.0 * 2.0 - 1.0
ln = np.sqrt((xyz ** 2).sum(-1))
print("len mean/min/max:", round(float(ln.mean()), 4), round(float(ln.min()), 4), round(float(ln.max()), 4))

# texwords alpha content check
print("\n=== texwords_4k alpha check ===")
a = np.asarray(Image.open(os.path.join(out, "texwords_4k.png")))
print("shape", a.shape, "RGB max", a[..., :3].max(), "A nonzero frac", round(float((a[...,3]>0).mean()), 4))
