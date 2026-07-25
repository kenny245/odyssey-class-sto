import sys, json
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from unity_mcp import UnityMCP

m = UnityMCP()
print("HANDSHAKE:", m.handshake)
print("PING:", json.dumps(m.ping())[:200])
print("SCENE:", json.dumps(m.call('manage_scene', {'action': 'get_active'}), ensure_ascii=False)[:800])
print("HIER:", json.dumps(m.call('manage_scene', {'action': 'get_hierarchy', 'maxDepth': 2, 'maxNodes': 60}), ensure_ascii=False)[:3000])
print("CONSOLE:", json.dumps(m.call('read_console', {'action': 'get', 'count': 10, 'types': ['Error', 'Warning']}), ensure_ascii=False)[:1500])
m.close()
