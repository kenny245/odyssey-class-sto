# -*- coding: utf-8 -*-
import sys, json
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from unity_mcp import UnityMCP

m = UnityMCP()
r = m.call('manage_scene', {'action': 'get_loaded_scenes'})
print("LOADED:", json.dumps(r, ensure_ascii=False)[:1500])
r = m.call('manage_scene', {'action': 'get_active'})
print("ACTIVE:", json.dumps(r, ensure_ascii=False)[:600])
m.close()
