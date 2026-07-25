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

# raise aim target so the ship sits lower in frame (Blender top margin ~140px)
show("TARGET-POS", m.call('manage_components', {'action': 'set_property', 'target': 'CamTarget',
    'componentType': 'Transform', 'property': 'position', 'value': [0, 250, 0]}))

# KEY: re-aim to camera side (light from -X,+Y,+Z), whiter color, retry color with intensity
show("KEY-ROT", m.call('manage_components', {'action': 'set_property', 'target': 'Directional Light',
    'componentType': 'Transform', 'property': 'localEulerAngles', 'value': [47.0, 137.0, 0.0]}))
show("KEY-LIGHT", m.call('manage_components', {'action': 'set_property', 'target': 'Directional Light',
    'componentType': 'Light', 'properties': {
        'color': [0.93, 0.96, 1.0, 1.0], 'intensity': 1.35, 'type': 'Directional', 'shadows': 'Soft'}}))

# FILL: move to the far side (from +X), keep warm 0.5
show("FILL-ROT", m.call('manage_components', {'action': 'set_property', 'target': 'Fill Light',
    'componentType': 'Transform', 'property': 'localEulerAngles', 'value': [14.1, 252.5, 0.0]}))
show("FILL-LIGHT", m.call('manage_components', {'action': 'set_property', 'target': 'Fill Light',
    'componentType': 'Light', 'properties': {'color': [1.0, 0.82, 0.62, 1.0], 'intensity': 0.5}}))

def shoot45(fname):
    m.call('manage_components', {'action': 'set_property', 'target': 'Main Camera',
        'componentType': 'Transform', 'property': 'position', 'value': [-837, 599, 960]})
    m.call('manage_gameobject', {'action': 'look_at', 'target': 'Main Camera',
        'lookAtTarget': 'CamTarget'})
    time.sleep(2.0)
    m.call('manage_camera', {'action': 'screenshot', 'camera': 'Main Camera',
        'fileName': fname + '_warm.png', 'superSize': 2, 'outputFolder': 'Assets/Odyssey/Screenshots'})
    time.sleep(1.0)
    show("SHOT-" + fname, m.call('manage_camera', {'action': 'screenshot', 'camera': 'Main Camera',
        'fileName': fname, 'superSize': 4, 'outputFolder': 'Assets/Odyssey/Screenshots'}), 260)

shoot45('unity_v2_r3a_45.png')
# variant with slightly lower key
show("KEY-1.2", m.call('manage_components', {'action': 'set_property', 'target': 'Directional Light',
    'componentType': 'Light', 'properties': {'intensity': 1.2}}))
shoot45('unity_v2_r3b_45.png')
m.close()

for t in ('r3a', 'r3b'):
    postprocess('unity_v2_%s_45.png' % t, 'unity_v2_%s_45.png' % t)
print("R3 DONE")
