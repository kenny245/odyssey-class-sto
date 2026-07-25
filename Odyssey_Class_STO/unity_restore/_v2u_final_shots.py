# -*- coding: utf-8 -*-
"""Final three views with the fixed upright ship, via ShotCam (batch per shot)."""
import sys, json, os, glob
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from unity_mcp import UnityMCP
from PIL import Image
import numpy as np

OUT = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore"
SHOTS = r"D:\unity\MCPSandbox\Assets\Odyssey\Screenshots"

def post(fname):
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
    px = a[mask]
    print("STAT %s bbox=(%d,%d)-(%d,%d) %dx%d fill=%.2f center=(%d,%d) mean=(%.3f,%.3f,%.3f) B-R=%+.3f" % (
        fname, xs.min(), ys.min(), xs.max(), ys.max(), xs.max()-xs.min(), ys.max()-ys.min(),
        (xs.max()-xs.min())/1920, (xs.min()+xs.max())/2, (ys.min()+ys.max())/2,
        px.mean(axis=0)[0], px.mean(axis=0)[1], px.mean(axis=0)[2], px.mean(axis=0)[2]-px.mean(axis=0)[0]))

m = UnityMCP()

def batch(cmds):
    r = m.call('batch_execute', {"commands": cmds})
    s = json.dumps(r, ensure_ascii=False)
    n_ok = s.count('"callSucceeded": true')
    print("batch %d/%d ok" % (n_ok, len(cmds)))
    return '"success": false' not in s

# aim point for the now-centered ship
batch([{"tool": "manage_components", "params": {"action": "set_property", "target": "CamTarget",
    "componentType": "Transform", "property": "position", "value": [0, 72, 0]}}])

# --- 45 hero ---
batch([
    {"tool": "manage_components", "params": {"action": "set_property", "target": "ShotCam",
        "componentType": "Transform", "property": "position", "value": [804, 874, 923]}},
    {"tool": "manage_gameobject", "params": {"action": "look_at", "target": "ShotCam",
        "lookAtTarget": "CamTarget"}},
    {"tool": "manage_camera", "params": {"action": "screenshot", "camera": "ShotCam",
        "fileName": "unity_v2_shot_45.png", "superSize": 4, "outputFolder": "Assets/Odyssey/Screenshots"}},
])
# --- top ---
batch([
    {"tool": "manage_components", "params": {"action": "set_property", "target": "ShotCam",
        "componentType": "Transform", "property": "position", "value": [0, 1100, 0]}},
    {"tool": "manage_components", "params": {"action": "set_property", "target": "ShotCam",
        "componentType": "Transform", "property": "localEulerAngles", "value": [90, 270, 0]}},
    {"tool": "manage_camera", "params": {"action": "screenshot", "camera": "ShotCam",
        "fileName": "unity_v2_shot_top.png", "superSize": 4, "outputFolder": "Assets/Odyssey/Screenshots"}},
])
# --- side ---
batch([
    {"tool": "manage_components", "params": {"action": "set_property", "target": "ShotCam",
        "componentType": "Transform", "property": "position", "value": [1145, 37, 0]}},
    {"tool": "manage_gameobject", "params": {"action": "look_at", "target": "ShotCam",
        "lookAtTarget": "CamTarget"}},
    {"tool": "manage_camera", "params": {"action": "screenshot", "camera": "ShotCam",
        "fileName": "unity_v2_shot_side.png", "superSize": 4, "outputFolder": "Assets/Odyssey/Screenshots"}},
])
m.close()

for f in ('unity_v2_shot_45.png', 'unity_v2_shot_top.png', 'unity_v2_shot_side.png'):
    post(f)
print("FINAL SHOTS DONE")
