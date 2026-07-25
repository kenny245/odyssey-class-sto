# -*- coding: utf-8 -*-
import sys, json, time
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from unity_mcp import UnityMCP

def show(tag, r, n=1500):
    s = json.dumps(r, ensure_ascii=False)
    ok = '"success": true' in s
    print(f"[{'OK' if ok else 'FAIL'}] {tag}: {s[:n]}")

m = UnityMCP()
time.sleep(25)
show("STATE", m.call('editor_state', {}), 600)
show("PROBE-ASSET", m.call('manage_asset', {'action': '__bogus__'}), 1500)
show("CONSOLE-ERR", m.call('read_console', {'action': 'get', 'count': 20, 'types': ['Error']}), 1500)
m.close()
print("DONE probe")
