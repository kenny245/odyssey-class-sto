# -*- coding: utf-8 -*-
"""Reset corrupted child transform and verify via ShotCam screenshot."""
import sys, json, os, glob
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from unity_mcp import UnityMCP
from PIL import Image
import numpy as np

OUT = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore"
SHOTS = r"D:\unity\MCPSandbox\Assets\Odyssey\Screenshots"

m = UnityMCP()
mode = sys.argv[1] if len(sys.argv) > 1 else 'identity'
if mode == 'identity':
    pos, eul = [0, 0, 0], [0, 0, 0]
elif mode == 'x-90':
    pos, eul = [0, 0, 0], [-90, 0, 0]
elif mode == 'pos_only':
    pos, eul = [8.390501, 175.604736, 49.389595], [0, 0, 0]
else:
    raise SystemExit('bad mode')

batch = {"commands": [
    {"tool": "manage_components", "params": {"action": "set_property", "target": "Odyssey_Class",
        "componentType": "Transform", "property": "localPosition", "value": pos}},
    {"tool": "manage_components", "params": {"action": "set_property", "target": "Odyssey_Class",
        "componentType": "Transform", "property": "localEulerAngles", "value": eul}},
    {"tool": "manage_components", "params": {"action": "set_property", "target": "ShotCam",
        "componentType": "Transform", "property": "position", "value": [804, 874, 923]}},
    {"tool": "manage_gameobject", "params": {"action": "look_at", "target": "ShotCam",
        "lookAtTarget": "CamTarget"}},
    {"tool": "manage_camera", "params": {"action": "screenshot", "camera": "ShotCam",
        "fileName": "unity_fix_%s.png" % mode, "superSize": 4, "outputFolder": "Assets/Odyssey/Screenshots"}},
]}
r = m.call('batch_execute', batch)
s = json.dumps(r, ensure_ascii=False)
import re
for mm in re.finditer(r'"callSucceeded": (true|false)', s):
    pass
print("BATCH ok:", s.count('"callSucceeded": true'), "of 5")
m.close()

fname = 'unity_fix_%s.png' % mode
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
print("STAT %s bbox=(%d,%d)-(%d,%d) %dx%d fill=%.2f center=(%d,%d)" % (
    mode, xs.min(), ys.min(), xs.max(), ys.max(), xs.max()-xs.min(), ys.max()-ys.min(),
    (xs.max()-xs.min())/1920, (xs.min()+xs.max())/2, (ys.min()+ys.max())/2))
print("FIX TEST DONE", os.path.basename(src))
