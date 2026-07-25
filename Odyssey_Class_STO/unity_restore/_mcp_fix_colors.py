import sys, json
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from unity_mcp import UnityMCP

def show(tag, r, n=700):
    s = json.dumps(r, ensure_ascii=False)
    ok = '"success": true' in s
    print(f"[{'OK' if ok else 'FAIL'}] {tag}: {s[:n]}")

m = UnityMCP()
show("KEY-COLOR", m.call('manage_components', {'action': 'set_property', 'target': 'Directional Light',
    'componentType': 'Light', 'property': 'color', 'value': {'r': 0.82, 'g': 0.88, 'b': 1.0, 'a': 1.0}}))
show("FILL-COLOR", m.call('manage_components', {'action': 'set_property', 'target': 'Fill Light',
    'componentType': 'Light', 'property': 'color', 'value': {'r': 1.0, 'g': 0.82, 'b': 0.62, 'a': 1.0}}))
show("RIM-COLOR", m.call('manage_components', {'action': 'set_property', 'target': 'Rim Light',
    'componentType': 'Light', 'property': 'color', 'value': {'r': 0.30, 'g': 0.50, 'b': 1.0, 'a': 1.0}}))
show("CAM-BG", m.call('manage_components', {'action': 'set_property', 'target': 'Main Camera',
    'componentType': 'Camera', 'property': 'backgroundColor', 'value': {'r': 0.008, 'g': 0.010, 'b': 0.018, 'a': 1.0}}))
show("SHOT", m.call('manage_camera', {'action': 'screenshot', 'camera': 'Main Camera',
    'fileName': 'unity_test_45.png', 'superSize': 1, 'outputFolder': 'Assets/Odyssey/Screenshots'}), 1000)
m.close()
