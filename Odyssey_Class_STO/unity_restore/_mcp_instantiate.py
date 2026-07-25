import sys, json
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from unity_mcp import UnityMCP

def show(tag, r, n=3000):
    s = json.dumps(r, ensure_ascii=False)
    print(f"== {tag} ==", s[:n])

m = UnityMCP()
show("CREATE", m.call('manage_gameobject', {
    'action': 'create',
    'prefabPath': 'Assets/Odyssey/Odyssey_Class_EnterpriseF.fbx',
    'name': 'Odyssey_Class_EnterpriseF'
}), 1500)
show("HIER", m.call('manage_scene', {'action': 'get_hierarchy', 'maxDepth': 3, 'maxNodes': 40, 'includeTransform': True}), 6000)
m.close()
