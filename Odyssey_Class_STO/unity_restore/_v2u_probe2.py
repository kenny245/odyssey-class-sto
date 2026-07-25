# -*- coding: utf-8 -*-
import sys, json, time
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from unity_mcp import UnityMCP

def show(tag, r, n=700):
    s = json.dumps(r, ensure_ascii=False)
    ok = '"success": true' in s
    print(f"[{'OK' if ok else 'FAIL'}] {tag}: {s[:n]}")

m = UnityMCP()
show("GET-POS", m.call('manage_components', {'action': 'get_property', 'target': 'Main Camera',
    'componentType': 'Transform', 'property': 'position'}))
show("GET-ROT", m.call('manage_components', {'action': 'get_property', 'target': 'Main Camera',
    'componentType': 'Transform', 'property': 'localEulerAngles'}))
# try moving to top pose and read back
show("SET-POS", m.call('manage_components', {'action': 'set_property', 'target': 'Main Camera',
    'componentType': 'Transform', 'property': 'position', 'value': [0, 3000, 0]}))
show("SET-ROT", m.call('manage_components', {'action': 'set_property', 'target': 'Main Camera',
    'componentType': 'Transform', 'property': 'localEulerAngles', 'value': [90, 0, 0]}))
time.sleep(2)
show("GET-POS2", m.call('manage_components', {'action': 'get_property', 'target': 'Main Camera',
    'componentType': 'Transform', 'property': 'position'}))
show("GET-ROT2", m.call('manage_components', {'action': 'get_property', 'target': 'Main Camera',
    'componentType': 'Transform', 'property': 'localEulerAngles'}))
show("SHOT-testtop", m.call('manage_camera', {'action': 'screenshot', 'camera': 'Main Camera',
    'fileName': 'unity_test_top.png', 'superSize': 2, 'outputFolder': 'Assets/Odyssey/Screenshots'}), 400)
m.close()
print("DONE probe2")
