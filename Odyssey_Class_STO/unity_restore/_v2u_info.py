# -*- coding: utf-8 -*-
import sys, json
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from unity_mcp import UnityMCP

def show(tag, r, n=900):
    s = json.dumps(r, ensure_ascii=False)
    ok = '"success": true' in s
    print(f"[{'OK' if ok else 'FAIL'}] {tag}: {s[:n]}")

m = UnityMCP()
for p in [
    "Assets/Odyssey/Textures/Ship_Mat_Fed_Odyssey_Type1_D_4K.png",
    "Assets/Odyssey/Textures/Ship_Mat_Fed_Odyssey_Type1_N_4K.png",
    "Assets/Odyssey/Textures/Ship_Mat_Fed_Odyssey_Type1_MetalSmooth_4K.png",
    "Assets/Odyssey/Textures/Ship_Mat_Fed_Odyssey_Type1_L_4K.png",
    "Assets/Odyssey/Textures/Ship_Fed_TexWords_type1_Odyssey_4K.png",
    "Assets/Odyssey/Textures/Ship_Fed_TexWords_type1_Odyssey_Flipped_4K.png",
    "Assets/Odyssey/Textures/Ship_Fed_TexWords_type1_1701F_4K.png",
    "Assets/Odyssey/Textures/Ship_Fed_TexWords_type1_1701F_Flipped_4K.png",
]:
    show(p.split('/')[-1], m.call('manage_asset', {'action': 'get_info', 'path': p}), 700)
m.close()
print("DONE info")
