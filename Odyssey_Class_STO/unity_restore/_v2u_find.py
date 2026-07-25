# -*- coding: utf-8 -*-
import sys, json
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from unity_mcp import UnityMCP

m = UnityMCP()
for name in ('Odyssey_Class_EnterpriseF', 'Main Camera', 'ShotCam'):
    r = m.call('find_gameobjects', {'action': 'find', 'target': name, 'searchMethod': 'by_name'})
    s = json.dumps(r, ensure_ascii=False)
    print("==", name, "==")
    print(s[:1600])
    print()
m.close()
