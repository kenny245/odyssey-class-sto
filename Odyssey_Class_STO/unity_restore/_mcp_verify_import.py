import sys, json
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from unity_mcp import UnityMCP

def show(tag, r, n=2500):
    s = json.dumps(r, ensure_ascii=False)
    print(f"== {tag} ==", s[:n])

m = UnityMCP()
show("CLEAR", m.call('read_console', {'action': 'clear'}), 300)
show("REFRESH", m.call('refresh_unity', {'mode': 'force', 'wait_for_ready': True}), 400)
show("CONSOLE-ODYSSEY", m.call('read_console', {'action': 'get', 'count': 30, 'filterText': 'Odyssey'}), 3000)
show("CONSOLE-ERR", m.call('read_console', {'action': 'get', 'count': 20, 'types': ['Error']}), 2000)
show("FBX-INFO", m.call('manage_asset', {'action': 'get_info', 'path': 'Assets/Odyssey/Odyssey_Class_EnterpriseF.fbx'}), 2500)
show("HULL-INFO", m.call('manage_material', {'action': 'get_material_info', 'materialPath': 'Assets/Odyssey/Materials/Odyssey_Hull.mat'}), 4000)
m.close()
