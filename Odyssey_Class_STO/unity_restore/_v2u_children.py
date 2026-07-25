# -*- coding: utf-8 -*-
import sys, json
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from unity_mcp import UnityMCP

m = UnityMCP()
r = m.call('manage_scene', {'action': 'get_hierarchy', 'parent': 'Odyssey_Class_EnterpriseF'})
s = json.dumps(r, ensure_ascii=False)
print("CHILDREN:", s[:2500])
m.close()
