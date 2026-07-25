import sys, json, os
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from unity_mcp import UnityMCP
from PIL import Image

OUT = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore"
SHOTS = r"D:\unity\MCPSandbox\Assets\Odyssey\Screenshots"

m = UnityMCP()
# diagnostic: paint RegistryR hull-gray RED
r = m.call('manage_material', {'action': 'set_material_shader_property',
    'materialPath': 'Assets/Odyssey/Materials/Odyssey_RegistryR.mat',
    'property': '_HullGray', 'value': {'r': 1.0, 'g': 0.0, 'b': 0.0, 'a': 1.0}})
print("SET-RED", json.dumps(r, ensure_ascii=False)[:300])
m.call('manage_components', {'action': 'set_property', 'target': 'Main Camera',
    'componentType': 'Transform', 'property': 'position', 'value': [0, 1200, -150]})
m.call('manage_components', {'action': 'set_property', 'target': 'Main Camera',
    'componentType': 'Transform', 'property': 'localEulerAngles', 'value': [90, 180, 0]})
r = m.call('manage_camera', {'action': 'screenshot', 'camera': 'Main Camera',
    'fileName': 'unity_diag_red.png', 'superSize': 4, 'outputFolder': 'Assets/Odyssey/Screenshots'})
print("SHOT", json.dumps(r)[:200])
m.close()

import glob
src = sorted(glob.glob(os.path.join(SHOTS, 'unity_diag_red*.png')), key=os.path.getmtime)[-1]
im = Image.open(src)
w, h = im.size
top = (h - w * 9 // 16) // 2
im = im.crop((0, top, w, top + w * 9 // 16)).resize((1920, 1080), Image.LANCZOS)
im.save(os.path.join(OUT, 'unity_diag_red.png'))
print("saved diag")
