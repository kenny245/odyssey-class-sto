# -*- coding: utf-8 -*-
import sys, json
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from unity_mcp import UnityMCP

m = UnityMCP()
r = m.call('manage_gameobject', {'action': 'modify', 'target': 'Odyssey_Class', 'setActive': True})
s = json.dumps(r, ensure_ascii=False)
print("CHILD:", s[:1300])
m.close()
