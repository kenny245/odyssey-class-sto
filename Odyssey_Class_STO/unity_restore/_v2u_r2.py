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

# --- aim helper ---
show("TARGET-CREATE", m.call('manage_gameobject', {'action': 'create', 'name': 'CamTarget'}))
show("TARGET-POS", m.call('manage_components', {'action': 'set_property', 'target': 'CamTarget',
    'componentType': 'Transform', 'property': 'position', 'value': [0, 140, 0]}))

def set_light(name, color=None, intensity=None):
    props = {}
    if color is not None: props['color'] = color
    if intensity is not None: props['intensity'] = intensity
    show("LIGHT-" + name, m.call('manage_components', {'action': 'set_property', 'target': name,
        'componentType': 'Light', 'properties': props}), 260)

def shoot45(fname):
    m.call('manage_components', {'action': 'set_property', 'target': 'Main Camera',
        'componentType': 'Transform', 'property': 'position', 'value': [-837, 599, 960]})
    m.call('manage_gameobject', {'action': 'look_at', 'target': 'Main Camera',
        'lookAtTarget': 'CamTarget'})
    time.sleep(2.0)
    # first shot warms the repaint, second is authoritative
    m.call('manage_camera', {'action': 'screenshot', 'camera': 'Main Camera',
        'fileName': fname + '_warm.png', 'superSize': 2, 'outputFolder': 'Assets/Odyssey/Screenshots'})
    time.sleep(1.0)
    show("SHOT-" + fname, m.call('manage_camera', {'action': 'screenshot', 'camera': 'Main Camera',
        'fileName': fname, 'superSize': 4, 'outputFolder': 'Assets/Odyssey/Screenshots'}), 260)

# --- common lighting changes: whiter key, dimmer blue rim, brighter neutral ambient ---
set_light('Directional Light', color=[0.93, 0.96, 1.0, 1.0])
set_light('Fill Light', intensity=0.5)
set_light('Rim Light', intensity=0.65)
show("AMB", m.call('manage_graphics', {'action': 'skybox_set_ambient', 'ambient_mode': 'Flat',
    'color': [0.075, 0.078, 0.088, 1.0]}), 260)

for inten, tag in ((1.30, 'r2a'), (1.45, 'r2b'), (1.60, 'r2c')):
    set_light('Directional Light', intensity=inten)
    shoot45('unity_v2_%s_45.png' % tag)

m.close()
for tag in ('r2a', 'r2b', 'r2c'):
    postprocess('unity_v2_%s_45.png' % tag, 'unity_v2_%s_45.png' % tag)
print("R2 DONE")
