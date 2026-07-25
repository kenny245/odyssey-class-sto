# -*- coding: utf-8 -*-
import sys, json
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from unity_mcp import UnityMCP

m = UnityMCP()
r = m.call('manage_camera', {'action': 'list_cameras'})
print("CAMS:", json.dumps(r, ensure_ascii=False)[:2500])
r = m.call('manage_camera', {'action': '__bogus__'})
print("PROBE:", json.dumps(r, ensure_ascii=False)[:1200])
m.close()
