import sys, json
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from unity_mcp import UnityMCP

m = UnityMCP()
for p in ['Assets/Odyssey/Materials/Odyssey_Registry.mat', 'Assets/Odyssey/Materials/Odyssey_RegistryR.mat']:
    r = m.call('manage_material', {'action': 'get_material_info', 'materialPath': p})
    props = r['result']['data']['properties']
    tex = [x for x in props if x['name'] == '_MainTex']
    print(p.split('/')[-1], 'shader=', r['result']['data']['shader'], 'MainTex=', tex)
m.close()
