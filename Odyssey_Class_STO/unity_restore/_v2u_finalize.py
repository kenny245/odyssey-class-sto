# -*- coding: utf-8 -*-
"""Finalize: restore Main Camera hero pose, remove helpers, rebuild prefab, save scene."""
import sys, json
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from unity_mcp import UnityMCP

def show(tag, r, n=400):
    s = json.dumps(r, ensure_ascii=False)
    ok = '"success": true' in s
    print(f"[{'OK' if ok else 'FAIL'}] {tag}: {s[:n]}")

m = UnityMCP()
# 1. Main Camera to hero 45 pose (position + look at the 45 aim point)
show("CAM-POS", m.call('manage_components', {'action': 'set_property', 'target': 'Main Camera',
    'componentType': 'Transform', 'property': 'position', 'value': [651, 722, 748]}))
show("CAM-LOOK", m.call('manage_gameobject', {'action': 'look_at', 'target': 'Main Camera',
    'lookAtTarget': 'CamTarget'}))
# 2. delete helper objects
for name in ('ShotCam', 'CamTarget', 'CamTargetSide'):
    show("DEL-" + name, m.call('manage_gameobject', {'action': 'delete', 'target': name}))
# 3. rebuild prefab from the fixed ship GameObject
show("PREFAB", m.call('manage_prefabs', {'action': 'create_from_gameobject',
    'target': 'Odyssey_Class_EnterpriseF',
    'prefabPath': 'Assets/Odyssey/Odyssey_Class_EnterpriseF.prefab'}), 600)
# 4. save scene
show("SAVE", m.call('manage_scene', {'action': 'save', 'path': 'Odyssey',
    'name': 'Odyssey_Class_EnterpriseF'}), 500)
# 5. console check
show("CONSOLE-ERR", m.call('read_console', {'action': 'get', 'count': 10, 'types': ['Error']}), 500)
m.close()
print("FINALIZE DONE")
