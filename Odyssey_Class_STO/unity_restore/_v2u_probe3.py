# -*- coding: utf-8 -*-
import sys, json
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from unity_mcp import UnityMCP

def show(tag, r, n=1200):
    s = json.dumps(r, ensure_ascii=False)
    ok = '"success": true' in s
    print(f"[{'OK' if ok else 'FAIL'}] {tag}: {s[:n]}")

m = UnityMCP()
show("PROBE-GO", m.call('manage_gameobject', {'action': '__bogus__'}), 1000)
show("PROBE-SCENE", m.call('manage_scene', {'action': '__bogus__'}), 1000)
show("SCENE-ACTIVE", m.call('manage_scene', {'action': 'get_active'}), 600)
m.close()
print("DONE probe3")
