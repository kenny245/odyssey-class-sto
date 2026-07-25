# -*- coding: utf-8 -*-
import sys, json
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from unity_mcp import UnityMCP

def show(tag, r, n=1200):
    s = json.dumps(r, ensure_ascii=False)
    ok = '"success": true' in s
    print(f"[{'OK' if ok else 'FAIL'}] {tag}: {s[:n]}")

m = UnityMCP()
show("REFRESH", m.call('refresh_unity', {}), 800)
import time; time.sleep(6)
show("CONSOLE-ERR", m.call('read_console', {'action': 'get', 'count': 20, 'types': ['Error']}), 2000)
show("CONSOLE-WARN", m.call('read_console', {'action': 'get', 'count': 10, 'types': ['Warning']}), 1500)
m.close()
print("DONE refresh+check")
