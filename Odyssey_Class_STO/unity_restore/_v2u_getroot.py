# -*- coding: utf-8 -*-
import sys, json
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from unity_mcp import UnityMCP

m = UnityMCP()
for name in ('Odyssey_Class_EnterpriseF', 'Odyssey_Class_EnterpriseF/Odyssey_Class_EnterpriseF'):
    r = m.call('manage_gameobject', {'action': 'modify', 'target': name, 'setActive': True})
    s = json.dumps(r, ensure_ascii=False)
    print("==", name, "==")
    print(s[:1500])
    print()
m.close()
