import sys, json
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from unity_mcp import UnityMCP

m = UnityMCP()
r = m.call('manage_prefabs', {'action': 'create_from_gameobject',
    'target': 'Odyssey_Class_EnterpriseF',
    'prefabPath': 'Assets/Odyssey/Odyssey_Class_EnterpriseF.prefab',
    'unlinkIfInstance': True, 'replaceExisting': True})
print("PREFAB:", json.dumps(r, ensure_ascii=False)[:900])
# re-save scene so it references the new prefab state
r = m.call('manage_scene', {'action': 'save'})
print("RESAVE:", json.dumps(r, ensure_ascii=False)[:400])
m.close()
