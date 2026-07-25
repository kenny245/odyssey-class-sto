# -*- coding: utf-8 -*-
import sys, json, os, glob
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from unity_mcp import UnityMCP
from PIL import Image
import numpy as np

OUT = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore"
SHOTS = r"D:\unity\MCPSandbox\Assets\Odyssey\Screenshots"
TAG = sys.argv[1] if len(sys.argv) > 1 else 'r1'

m = UnityMCP(timeout=90)
def batch(cmds, tag):
    r = m.call('batch_execute', {"commands": cmds})
    s = json.dumps(r, ensure_ascii=False)
    print(tag, 'ok:', s.count('"callSucceeded": true'), '/', len(cmds))

def aim_shot(name, cam, tgt, fov):
    cmds = [
        {"tool": "manage_components", "params": {"action": "set_property", "target": "CamTarget",
            "componentType": "Transform", "property": "position", "value": tgt}},
        {"tool": "manage_components", "params": {"action": "set_property", "target": "ShotCam",
            "componentType": "Transform", "property": "position", "value": cam}},
        {"tool": "manage_components", "params": {"action": "set_property", "target": "ShotCam",
            "componentType": "Camera", "property": "fieldOfView", "value": fov}},
        {"tool": "manage_gameobject", "params": {"action": "look_at", "target": "ShotCam",
            "lookAtTarget": "CamTarget"}},
        {"tool": "manage_camera", "params": {"action": "screenshot", "camera": "ShotCam",
            "fileName": "unity_ent_%s_%s.png" % (TAG, name), "superSize": 4, "outputFolder": "Assets/Odyssey/Screenshots"}},
    ]
    batch(cmds, name)

def euler_shot(name, cam, eul, fov):
    cmds = [
        {"tool": "manage_components", "params": {"action": "set_property", "target": "ShotCam",
            "componentType": "Transform", "property": "position", "value": cam}},
        {"tool": "manage_components", "params": {"action": "set_property", "target": "ShotCam",
            "componentType": "Transform", "property": "localEulerAngles", "value": eul}},
        {"tool": "manage_components", "params": {"action": "set_property", "target": "ShotCam",
            "componentType": "Camera", "property": "fieldOfView", "value": fov}},
        {"tool": "manage_camera", "params": {"action": "screenshot", "camera": "ShotCam",
            "fileName": "unity_ent_%s_%s.png" % (TAG, name), "superSize": 4, "outputFolder": "Assets/Odyssey/Screenshots"}},
    ]
    batch(cmds, name)

aim_shot('45', [-935, 850, 1105], [0, 5, -20], 23)
euler_shot('top', [0, 1656, -38.5], [90, 270, 0], 23)
euler_shot('bottom', [0, -1623.7, -38.5], [270, 270, 0], 23)
aim_shot('side', [1750, 30, -38.5], [0, 16.3, -38.5], 23)
aim_shot('aft', [0, 30, -1400], [0, 16.3, 0], 21)
aim_shot('decal', [-150, 330, 480], [-90, 45, 250], 23)
aim_shot('deflector', [0, -200, 320], [0, -45, -62], 23)
m.close()

def post(name):
    cands = sorted(glob.glob(os.path.join(SHOTS, 'unity_ent_%s_%s*.png' % (TAG, name))), key=os.path.getmtime)
    src = cands[-1]
    im = Image.open(src).convert('RGB')
    w, h = im.size
    t = w * 9 // 16
    if t <= h:
        im2 = im.crop((0, (h - t)//2, w, (h - t)//2 + t))
    else:
        tw = h * 16 // 9
        im2 = im.crop(((w - tw)//2, 0, (w - tw)//2 + tw, h))
    im2 = im2.resize((1920, 1080), Image.LANCZOS)
    im2.save(os.path.join(OUT, 'unity_ent_%s_%s.jpg' % (TAG, name)), quality=90)
    a = np.asarray(im2).astype(np.float32)/255.0
    mask = a.max(axis=2) > 14/255.0
    ys, xs = np.where(mask)
    px = a[mask]
    print('STAT %s fill=%.2f center=(%d,%d) mean=(%.3f,%.3f,%.3f)' % (
        name, (xs.max()-xs.min())/1920, (xs.min()+xs.max())//2, (ys.min()+ys.max())//2,
        px.mean(0)[0], px.mean(0)[1], px.mean(0)[2]))

for n in ('45','top','bottom','side','aft','decal','deflector'):
    post(n)
print('ROUND', TAG, 'DONE')
