import sys, json
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from unity_mcp import UnityMCP

m = UnityMCP()
print("REFRESH:", json.dumps(m.call('refresh_unity', {'mode': 'force', 'wait_for_ready': True}), ensure_ascii=False)[:500])
print("CONSOLE:", json.dumps(m.call('read_console', {'action': 'get', 'count': 40, 'types': ['Error', 'Warning', 'Log']}), ensure_ascii=False)[:6000])
m.close()
