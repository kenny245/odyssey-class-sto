# -*- coding: utf-8 -*-
"""Post prefab-fix: refresh, set exact hero euler, verify render, save scene."""
import sys, json, os, glob, time
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from unity_mcp import UnityMCP
from PIL import Image
import numpy as np

OUT = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore"
SHOTS = r"D:\unity\MCPSandbox\Assets\Odyssey\Screenshots"

def show(tag, r, n=350):
    s = json.dumps(r, ensure_ascii=False)
    ok = '"success": true' in s
    print(f"[{'OK' if ok else 'FAIL'}] {tag}: {s[:n]}")

m = UnityMCP()
show("REFRESH", m.call('refresh_unity', {}), 300)
time.sleep(3)
# exact hero pose on Main Camera
show("CAM-EULER", m.call('manage_components', {'action': 'set_property', 'target': 'Main Camera',
    'componentType': 'Transform', 'property': 'localEulerAngles', 'value': [37.9, 225.8, 0.0]}))
# verification screenshot through Main Camera
show("VERIFY-SHOT", m.call('manage_camera', {'action': 'screenshot', 'camera': 'Main Camera',
    'fileName': 'unity_v2_verify_45.png', 'superSize': 2, 'outputFolder': 'Assets/Odyssey/Screenshots'}), 300)
show("SAVE", m.call('manage_scene', {'action': 'save'}), 400)
show("CONSOLE-ERR", m.call('read_console', {'action': 'get', 'count': 8, 'types': ['Error']}), 400)
m.close()

cands = sorted(glob.glob(os.path.join(SHOTS, 'unity_v2_verify_45*.png')), key=os.path.getmtime)
src = cands[-1]
im = Image.open(src)
w, h = im.size
target = w * 9 // 16
if target <= h:
    top = (h - target) // 2
    im2 = im.crop((0, top, w, top + target))
else:
    tw = h * 16 // 9
    left = (w - tw) // 2
    im2 = im.crop((left, 0, left + tw, h))
im2 = im2.resize((1920, 1080), Image.LANCZOS)
im2.save(os.path.join(OUT, 'unity_v2_verify_45.png'))
a = np.asarray(im2.convert('RGB')).astype(np.float32) / 255.0
mask = a.max(axis=2) > 14 / 255.0
ys, xs = np.where(mask)
print("VERIFY bbox=(%d,%d)-(%d,%d) fill=%.2f center=(%d,%d)" % (
    xs.min(), ys.min(), xs.max(), ys.max(), (xs.max()-xs.min())/1920,
    (xs.min()+xs.max())/2, (ys.min()+ys.max())/2))
print("DONE")
