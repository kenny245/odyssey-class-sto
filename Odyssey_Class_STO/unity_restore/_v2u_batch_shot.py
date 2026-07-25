# -*- coding: utf-8 -*-
import sys, json, os, glob
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from unity_mcp import UnityMCP
from PIL import Image
import numpy as np

OUT = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore"
SHOTS = r"D:\unity\MCPSandbox\Assets\Odyssey\Screenshots"
fname = 'unity_v2_r6_45.png'

m = UnityMCP()
batch = {"commands": [
    {"tool": "manage_components", "params": {"action": "set_property", "target": "Main Camera",
        "componentType": "Transform", "property": "position", "value": [804, 874, 923]}},
    {"tool": "manage_gameobject", "params": {"action": "look_at", "target": "Main Camera",
        "lookAtTarget": "CamTarget"}},
    {"tool": "manage_camera", "params": {"action": "screenshot", "camera": "Main Camera",
        "fileName": fname, "superSize": 4, "outputFolder": "Assets/Odyssey/Screenshots"}},
]}
r = m.call('batch_execute', batch)
s = json.dumps(r, ensure_ascii=False)
print("BATCH:", s[:2000])
m.close()

cands = sorted(glob.glob(os.path.join(SHOTS, fname.replace('.png', '') + '*.png')), key=os.path.getmtime)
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
im2.save(os.path.join(OUT, fname))
a = np.asarray(im2.convert('RGB')).astype(np.float32) / 255.0
mask = a.max(axis=2) > 14 / 255.0
ys, xs = np.where(mask)
print("STAT bbox=(%d,%d)-(%d,%d) %dx%d fill=%.2f center=(%d,%d)" % (
    xs.min(), ys.min(), xs.max(), ys.max(), xs.max()-xs.min(), ys.max()-ys.min(),
    (xs.max()-xs.min())/1920, (xs.min()+xs.max())/2, (ys.min()+ys.max())/2))
print("BATCH-SHOT DONE", os.path.basename(src))
