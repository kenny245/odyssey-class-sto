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

def lset(name, prop, value):
    show("SET-%s.%s" % (name, prop), m.call('manage_components', {'action': 'set_property',
        'target': name, 'componentType': 'Light', 'property': prop, 'value': value}))

# KEY: near-white, 1.35 (direction already camera-side from r3)
lset('Directional Light', 'color', {'r': 0.97, 'g': 0.98, 'b': 1.0, 'a': 1.0})
lset('Directional Light', 'intensity', 1.35)
# FILL: warm, from front-left-low, 0.45
show("FILL-ROT", m.call('manage_components', {'action': 'set_property', 'target': 'Fill Light',
    'componentType': 'Transform', 'property': 'localEulerAngles', 'value': [6.4, 145.6, 0.0]}))
lset('Fill Light', 'color', {'r': 1.0, 'g': 0.85, 'b': 0.68, 'a': 1.0})
lset('Fill Light', 'intensity', 0.45)
# RIM: blue edge accent only
lset('Rim Light', 'intensity', 0.45)
# AMBIENT: slightly lower, more neutral
show("AMB", m.call('manage_graphics', {'action': 'skybox_set_ambient', 'ambient_mode': 'Flat',
    'color': [0.060, 0.062, 0.070, 1.0]}), 260)

# shoot 45
m.call('manage_components', {'action': 'set_property', 'target': 'Main Camera',
    'componentType': 'Transform', 'property': 'position', 'value': [-837, 599, 960]})
m.call('manage_gameobject', {'action': 'look_at', 'target': 'Main Camera',
    'lookAtTarget': 'CamTarget'})
time.sleep(2.0)
m.call('manage_camera', {'action': 'screenshot', 'camera': 'Main Camera',
    'fileName': 'unity_v2_r4_45_warm.png', 'superSize': 2, 'outputFolder': 'Assets/Odyssey/Screenshots'})
time.sleep(1.0)
show("SHOT", m.call('manage_camera', {'action': 'screenshot', 'camera': 'Main Camera',
    'fileName': 'unity_v2_r4_45.png', 'superSize': 4, 'outputFolder': 'Assets/Odyssey/Screenshots'}), 260)
m.close()

postprocess('unity_v2_r4_45.png', 'unity_v2_r4_45.png')
print("R4 DONE")
