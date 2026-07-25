# -*- coding: utf-8 -*-
import sys, json, time
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from unity_mcp import UnityMCP

def show(tag, r, n=800):
    s = json.dumps(r, ensure_ascii=False)
    ok = '"success": true' in s
    print(f"[{'OK' if ok else 'FAIL'}] {tag}: {s[:n]}")

m = UnityMCP()
show("LOAD-SCENE", m.call('manage_scene', {'action': 'load',
    'path': 'Assets/Odyssey/Odyssey_Class_EnterpriseF.unity'}), 900)
time.sleep(3)
r = m.call('manage_scene', {'action': 'get_hierarchy'})
s = json.dumps(r, ensure_ascii=False)
print("HIER:", s[:2500])
show("SET-POS-TEST", m.call('manage_components', {'action': 'set_property', 'target': 'Main Camera',
    'componentType': 'Transform', 'property': 'position', 'value': [-1300, 930, 1490]}))
m.close()
print("DONE load")
