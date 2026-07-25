from PIL import Image
import numpy as np

def probe(path, points, label):
    im = Image.open(path)
    arr = np.array(im)
    H, W = arr.shape[:2]
    print(f"{label}: {path.split(chr(92))[-1]} size={W}x{H} mode={im.mode}")
    for (u, v) in points:
        x = min(max(int(u*W), 0), W-1)
        y = min(max(int((1-v)*H), 0), H-1)  # blender v from bottom
        print(f"   UV({u},{v}) -> px({x},{y}) = {arr[y,x].tolist()}")

# Decalmap diffuse
probe(r"reverse\materials\png\Ship_Fed_Decalmap_01.png",
      [(0.039,0.602),(0.039,0.588),(0.223,0.931),(0.1,0.7),(0.5,0.5)], "DECALMAP_01")
# Decalmap L
probe(r"reverse\materials\png\Ship_Fed_Decalmap_01_L.png",
      [(0.039,0.602),(0.039,0.588),(0.223,0.931)], "DECALMAP_01_L")
# hull_L 4k at remap point
probe(r"tex_4k\hull_L_4k.png", [(0.2442,0.1958)], "HULL_L_4K")
probe(r"tex_4k\hull_L_4k_winwhite.png", [(0.2442,0.1958)], "HULL_L_WINWHITE")
# winpods type4 D and L at some points
probe(r"reverse\materials\png\Ship_Fed_Winpods_Type4_D.png",
      [(0.5,0.5),(0.25,0.75),(0.04,0.6)], "WINPODS_T4_D")
probe(r"reverse\materials\png\Ship_Fed_Winpods_Type4_L.png",
      [(0.5,0.5),(0.25,0.75),(0.04,0.6),(0.04,0.588),(0.223,0.931)], "WINPODS_T4_L")
probe(r"reverse\materials\png_hi\Ship_Fed_Winpods_TypeOdyssey_D.png",
      [(0.5,0.5),(0.25,0.75),(0.04,0.6)], "WINPODS_ODY_D")
probe(r"reverse\materials\png_hi\Ship_Fed_Winpods_TypeOdyssey_L.png",
      [(0.5,0.5),(0.25,0.75),(0.04,0.6),(0.5,0.32),(0.5,0.4)], "WINPODS_ODY_L")
