import sys, json
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from unity_mcp import UnityMCP

def show(tag, r, n=4000):
    s = json.dumps(r, ensure_ascii=False)
    print(f"== {tag} ==", s[:n])

m = UnityMCP()
show("CHILDREN", m.call('manage_scene', {'action': 'get_hierarchy', 'parent': 'Odyssey_Class_EnterpriseF', 'maxDepth': 2, 'maxNodes': 40, 'includeTransform': True}), 6000)
show("CONSOLE", m.call('read_console', {'action': 'get', 'count': 10, 'types': ['Error', 'Warning']}), 1000)
m.close()
