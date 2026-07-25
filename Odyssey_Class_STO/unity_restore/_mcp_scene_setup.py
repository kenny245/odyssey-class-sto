import sys, json, math
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from unity_mcp import UnityMCP

def show(tag, r, n=900):
    s = json.dumps(r, ensure_ascii=False)
    ok = '"success": true' in s
    print(f"[{'OK' if ok else 'FAIL'}] {tag}: {s[:n]}")

def euler_look(dx, dy, dz):
    """Unity euler (x=pitch, y=yaw, z=0) whose forward == normalized (dx,dy,dz)."""
    l = math.sqrt(dx*dx + dy*dy + dz*dz)
    dx, dy, dz = dx/l, dy/l, dz/l
    pitch = -math.degrees(math.asin(max(-1, min(1, dy))))
    yaw = math.degrees(math.atan2(dx, dz))
    return [round(pitch, 2), round(yaw, 2), 0.0]

m = UnityMCP()

# --- 1. delete Blender helper nodes ---
for name in ["Odyssey_Class_EnterpriseF/Fill", "Odyssey_Class_EnterpriseF/Key",
             "Odyssey_Class_EnterpriseF/RenderCam", "Odyssey_Class_EnterpriseF/Rim"]:
    show("DEL " + name, m.call('manage_gameobject', {'action': 'delete', 'target': name, 'searchMethod': 'by_path'}))

# --- 2. Key light (existing Directional Light) ---
show("KEY-ROT", m.call('manage_components', {'action': 'set_property', 'target': 'Directional Light',
    'componentType': 'Transform', 'property': 'localEulerAngles', 'value': euler_look(-1400, -2200, -1500)}))
show("KEY-LIGHT", m.call('manage_components', {'action': 'set_property', 'target': 'Directional Light',
    'componentType': 'Light', 'properties': {
        'color': [0.82, 0.88, 1.0, 1.0], 'intensity': 1.15, 'type': 'Directional',
        'shadows': 'Soft'}}))

# --- 3. Fill light (warm) ---
show("FILL-CREATE", m.call('manage_gameobject', {'action': 'create', 'name': 'Fill Light'}))
show("FILL-ADD", m.call('manage_components', {'action': 'add', 'target': 'Fill Light', 'componentType': 'Light'}))
show("FILL-ROT", m.call('manage_components', {'action': 'set_property', 'target': 'Fill Light',
    'componentType': 'Transform', 'property': 'localEulerAngles', 'value': euler_look(1900, -500, -600)}))
show("FILL-LIGHT", m.call('manage_components', {'action': 'set_property', 'target': 'Fill Light',
    'componentType': 'Light', 'properties': {
        'color': [1.0, 0.82, 0.62, 1.0], 'intensity': 0.45, 'type': 'Directional',
        'shadows': 'None'}}))

# --- 4. Rim light (blue, from behind-below) ---
show("RIM-CREATE", m.call('manage_gameobject', {'action': 'create', 'name': 'Rim Light'}))
show("RIM-ADD", m.call('manage_components', {'action': 'add', 'target': 'Rim Light', 'componentType': 'Light'}))
show("RIM-ROT", m.call('manage_components', {'action': 'set_property', 'target': 'Rim Light',
    'componentType': 'Transform', 'property': 'localEulerAngles', 'value': euler_look(0, 1500, -2500)}))
show("RIM-LIGHT", m.call('manage_components', {'action': 'set_property', 'target': 'Rim Light',
    'componentType': 'Light', 'properties': {
        'color': [0.30, 0.50, 1.0, 1.0], 'intensity': 0.9, 'type': 'Directional',
        'shadows': 'None'}}))

# --- 5. camera config ---
show("CAM", m.call('manage_components', {'action': 'set_property', 'target': 'Main Camera',
    'componentType': 'Camera', 'properties': {
        'farClipPlane': 20000, 'nearClipPlane': 0.5, 'fieldOfView': 30,
        'clearFlags': 'SolidColor', 'backgroundColor': [0.008, 0.010, 0.018, 1.0]}}))

# --- 6. ambient dark ---
show("AMB", m.call('manage_graphics', {'action': 'skybox_set_ambient', 'ambient_mode': 'Flat',
    'color': [0.050, 0.055, 0.070, 1.0]}))

# --- 7. camera to 45-deg position (Blender direction, closer) ---
show("CAM-POS", m.call('manage_components', {'action': 'set_property', 'target': 'Main Camera',
    'componentType': 'Transform', 'property': 'position', 'value': [-1132, 809, 1294]}))
show("CAM-LOOK", m.call('manage_gameobject', {'action': 'look_at', 'target': 'Main Camera',
    'lookAtTarget': 'Odyssey_Class_EnterpriseF'}))

# --- 8. test screenshot superSize=1 ---
show("SHOT", m.call('manage_camera', {'action': 'screenshot', 'camera': 'Main Camera',
    'fileName': 'unity_test_45.png', 'superSize': 1, 'outputFolder': 'Assets/Odyssey/Screenshots'}), 1200)
show("CONSOLE", m.call('read_console', {'action': 'get', 'count': 10, 'types': ['Error']}), 800)
m.close()
