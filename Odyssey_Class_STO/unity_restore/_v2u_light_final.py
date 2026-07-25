# -*- coding: utf-8 -*-
"""Final v2 light rig: key from +X (camera side for all three views), warm fill, blue rim."""
import sys, json
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from unity_mcp import UnityMCP

def show(tag, r, n=260):
    s = json.dumps(r, ensure_ascii=False)
    ok = '"success": true' in s
    print(f"[{'OK' if ok else 'FAIL'}] {tag}: {s[:n]}")

m = UnityMCP()
# KEY: from (+1400,+2200,+1500) i.e. forward (-1400,-2200,-1500) -> euler [47,223,0]
show("KEY-ROT", m.call('manage_components', {'action': 'set_property', 'target': 'Directional Light',
    'componentType': 'Transform', 'property': 'localEulerAngles', 'value': [47.0, 223.0, 0.0]}))
show("KEY-COL", m.call('manage_components', {'action': 'set_property', 'target': 'Directional Light',
    'componentType': 'Light', 'property': 'color', 'value': {'r': 0.97, 'g': 0.98, 'b': 1.0, 'a': 1.0}}))
show("KEY-INT", m.call('manage_components', {'action': 'set_property', 'target': 'Directional Light',
    'componentType': 'Light', 'property': 'intensity', 'value': 1.30}))
# FILL: warm from front-left-low (euler unchanged from r4), intensity keep 0.45
show("FILL-INT", m.call('manage_components', {'action': 'set_property', 'target': 'Fill Light',
    'componentType': 'Light', 'property': 'intensity', 'value': 0.45}))
# RIM: 0.45
show("RIM-INT", m.call('manage_components', {'action': 'set_property', 'target': 'Rim Light',
    'componentType': 'Light', 'property': 'intensity', 'value': 0.45}))
# AMBIENT stays (0.06,0.062,0.07) from r4; reassert
show("AMB", m.call('manage_graphics', {'action': 'skybox_set_ambient', 'ambient_mode': 'Flat',
    'color': [0.060, 0.062, 0.070, 1.0]}), 260)
m.close()
print("LIGHT RIG DONE")
