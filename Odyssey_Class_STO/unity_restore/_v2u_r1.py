# -*- coding: utf-8 -*-
import sys, json, os, glob
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from unity_mcp import UnityMCP
from PIL import Image

OUT = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore"
SHOTS = r"D:\unity\MCPSandbox\Assets\Odyssey\Screenshots"

def show(tag, r, n=300):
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

def shoot(cam_pos, look_euler, fname, look_target=None):
    r1 = m.call('manage_components', {'action': 'set_property', 'target': 'Main Camera',
        'componentType': 'Transform', 'property': 'position', 'value': cam_pos})
    assert '"success": true' in json.dumps(r1), r1
    if look_target:
        r2 = m.call('manage_gameobject', {'action': 'look_at', 'target': 'Main Camera',
            'lookAtTarget': look_target})
    else:
        r2 = m.call('manage_components', {'action': 'set_property', 'target': 'Main Camera',
            'componentType': 'Transform', 'property': 'localEulerAngles', 'value': look_euler})
    assert '"success": true' in json.dumps(r2), r2
    show("SHOT-" + fname, m.call('manage_camera', {'action': 'screenshot', 'camera': 'Main Camera',
        'fileName': fname, 'superSize': 4, 'outputFolder': 'Assets/Odyssey/Screenshots'}), 300)

# round-1 redo: closer framing matched to blender_v2 fill ratios
shoot([-837, 599, 960], None, 'unity_v2_r1_45.png', look_target='Odyssey_Class_EnterpriseF')
shoot([0, 1530, 0], [90, 0, 0], 'unity_v2_r1_top.png')
shoot([1325, 43, 0], None, 'unity_v2_r1_side.png', look_target='Odyssey_Class_EnterpriseF')
m.close()

postprocess('unity_v2_r1_45.png', 'unity_v2_r1_45.png')
postprocess('unity_v2_r1_top.png', 'unity_v2_r1_top.png')
postprocess('unity_v2_r1_side.png', 'unity_v2_r1_side.png')
print("R1-REDO DONE")
