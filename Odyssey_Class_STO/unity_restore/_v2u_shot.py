# -*- coding: utf-8 -*-
"""One view per MCP connection (deterministic pose application).
Usage: python _v2u_shot.py <tag> <mode> <px> <py> <pz> [rx] [ry] [rz]
  mode 'look'  -> look_at CamTarget(0,250,0) ; extra args ignored
  mode 'euler' -> localEulerAngles [rx,ry,rz]
Output: unity_restore/unity_v2_r6_<tag>.png (1920x1080) + bbox stats."""
import sys, json, os, glob, time
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from unity_mcp import UnityMCP
from PIL import Image
import numpy as np

OUT = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore"
SHOTS = r"D:\unity\MCPSandbox\Assets\Odyssey\Screenshots"

tag, mode = sys.argv[1], sys.argv[2]
pos = [float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])]
euler = [float(sys.argv[6]), float(sys.argv[7]), float(sys.argv[8])] if mode == 'euler' else None

def show(t, r, n=260):
    s = json.dumps(r, ensure_ascii=False)
    ok = '"success": true' in s
    print(f"[{'OK' if ok else 'FAIL'}] {t}: {s[:n]}")
    return ok

m = UnityMCP()
show("POS", m.call('manage_components', {'action': 'set_property', 'target': 'Main Camera',
    'componentType': 'Transform', 'property': 'position', 'value': pos}))
if mode == 'look':
    show("LOOK", m.call('manage_gameobject', {'action': 'look_at', 'target': 'Main Camera',
        'lookAtTarget': 'CamTarget'}))
else:
    show("EULER", m.call('manage_components', {'action': 'set_property', 'target': 'Main Camera',
        'componentType': 'Transform', 'property': 'localEulerAngles', 'value': euler}))
time.sleep(3.0)
fname = 'unity_v2_r6_%s.png' % tag
show("SHOT", m.call('manage_camera', {'action': 'screenshot', 'camera': 'Main Camera',
    'fileName': fname, 'superSize': 4, 'outputFolder': 'Assets/Odyssey/Screenshots'}), 300)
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
px = a[mask]
print("STAT %s bbox=(%d,%d)-(%d,%d) %dx%d fill=%.2f center=(%d,%d) mean=(%.3f,%.3f,%.3f) B-R=%+.3f" % (
    tag, xs.min(), ys.min(), xs.max(), ys.max(), xs.max()-xs.min(), ys.max()-ys.min(),
    (xs.max()-xs.min())/1920, (xs.min()+xs.max())/2, (ys.min()+ys.max())/2,
    px.mean(axis=0)[0], px.mean(axis=0)[1], px.mean(axis=0)[2], px.mean(axis=0)[2]-px.mean(axis=0)[0]))
print("SHOT DONE", tag)
