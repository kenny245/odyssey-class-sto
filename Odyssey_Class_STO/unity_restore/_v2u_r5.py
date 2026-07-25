# -*- coding: utf-8 -*-
import sys, json, os, glob, time
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from unity_mcp import UnityMCP
from PIL import Image

OUT = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore"
SHOTS = r"D:\unity\MCPSandbox\Assets\Odyssey\Screenshots"

def show(tag, r, n=260):
    s = json.dumps(r, ensure_ascii=False)
    ok = '"success": true' in s
    print(f"[{'OK' if ok else 'FAIL'}] {tag}: {s[:n]}")

def postprocess(unity_name, final_name):
    cands = sorted(glob.glob(os.path.join(SHOTS, unity_name.replace('.png', '') + '*.png')),
                   key=os.path.getmtime)
    src = cands[-1]
    im = Image.open(src)
    w, h = im.size
    target = w * 9 // 16
    if target <= h:
        top = (h - target) // 2
        im = im.crop((0, top, w, top + target))
    else:
        tw = h * 16 // 9
        left = (w - tw) // 2
        im = im.crop((left, 0, left + tw, h))
    im = im.resize((1920, 1080), Image.LANCZOS)
    im.save(os.path.join(OUT, final_name))
    print("saved", final_name, "from", os.path.basename(src), (w, h))

m = UnityMCP()
show("KEY-1.22", m.call('manage_components', {'action': 'set_property', 'target': 'Directional Light',
    'componentType': 'Light', 'property': 'intensity', 'value': 1.22}))

# side aim target
show("TARGET2-CREATE", m.call('manage_gameobject', {'action': 'create', 'name': 'CamTargetSide'}))
show("TARGET2-POS", m.call('manage_components', {'action': 'set_property', 'target': 'CamTargetSide',
    'componentType': 'Transform', 'property': 'position', 'value': [0, 90, -27]}))

def shoot(fname, pos, euler=None, target=None):
    m.call('manage_components', {'action': 'set_property', 'target': 'Main Camera',
        'componentType': 'Transform', 'property': 'position', 'value': pos})
    if target:
        m.call('manage_gameobject', {'action': 'look_at', 'target': 'Main Camera',
            'lookAtTarget': target})
    else:
        m.call('manage_components', {'action': 'set_property', 'target': 'Main Camera',
            'componentType': 'Transform', 'property': 'localEulerAngles', 'value': euler})
    time.sleep(2.0)
    m.call('manage_camera', {'action': 'screenshot', 'camera': 'Main Camera',
        'fileName': fname + '_warm.png', 'superSize': 2, 'outputFolder': 'Assets/Odyssey/Screenshots'})
    time.sleep(1.0)
    show("SHOT-" + fname, m.call('manage_camera', {'action': 'screenshot', 'camera': 'Main Camera',
        'fileName': fname, 'superSize': 4, 'outputFolder': 'Assets/Odyssey/Screenshots'}), 260)

shoot('unity_v2_r5_45.png',  [-773, 850, 887], target='CamTarget')
shoot('unity_v2_r5_top.png', [0, 865, 0], euler=[90, 270, 0])
shoot('unity_v2_r5_side.png', [1145, 37, 0], target='CamTargetSide')
m.close()

for t in ('45', 'top', 'side'):
    postprocess('unity_v2_r5_%s.png' % t, 'unity_v2_r5_%s.png' % t)
print("R5 DONE")
