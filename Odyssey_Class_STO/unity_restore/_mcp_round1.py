import sys, json, math, os
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from unity_mcp import UnityMCP
from PIL import Image

OUT = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore"
SHOTS = r"D:\unity\MCPSandbox\Assets\Odyssey\Screenshots"

def show(tag, r, n=400):
    s = json.dumps(r, ensure_ascii=False)
    ok = '"success": true' in s
    print(f"[{'OK' if ok else 'FAIL'}] {tag}: {s[:n]}")

def postprocess(unity_name, final_name):
    """center-crop latest capture to 16:9 then resize to 1920x1080 into unity_restore."""
    import glob
    cands = sorted(glob.glob(os.path.join(SHOTS, unity_name.replace('.png', '') + '*.png')),
                   key=os.path.getmtime)
    src = cands[-1]
    im = Image.open(src)
    w, h = im.size
    target = w * 9 // 16
    if target <= h:
        top = (h - target) // 2
        im = im.crop((0, top, w, top + target))
    else:
        tw = h * 16 // 9
        left = (w - tw) // 2
        im = im.crop((left, 0, left + tw, h))
    im = im.resize((1920, 1080), Image.LANCZOS)
    im.save(os.path.join(OUT, final_name))
    print("saved", final_name, "from", os.path.basename(src), (w, h))

m = UnityMCP()

# --- exposure tuning: darker, grayer hull ---
show("KEY-I", m.call('manage_components', {'action': 'set_property', 'target': 'Directional Light',
    'componentType': 'Light', 'property': 'intensity', 'value': 1.0}))
show("FILL-I", m.call('manage_components', {'action': 'set_property', 'target': 'Fill Light',
    'componentType': 'Light', 'property': 'intensity', 'value': 0.35}))
show("RIM-I", m.call('manage_components', {'action': 'set_property', 'target': 'Rim Light',
    'componentType': 'Light', 'property': 'intensity', 'value': 0.7}))
show("AMB", m.call('manage_graphics', {'action': 'skybox_set_ambient', 'ambient_mode': 'Flat',
    'color': {'r': 0.035, 'g': 0.038, 'b': 0.048, 'a': 1.0}}))

def shoot(cam_pos, look_euler, fname, look_target=None):
    show("POS-" + fname, m.call('manage_components', {'action': 'set_property', 'target': 'Main Camera',
        'componentType': 'Transform', 'property': 'position', 'value': cam_pos}))
    if look_target:
        show("LOOK-" + fname, m.call('manage_gameobject', {'action': 'look_at', 'target': 'Main Camera',
            'lookAtTarget': look_target}))
    else:
        show("ROT-" + fname, m.call('manage_components', {'action': 'set_property', 'target': 'Main Camera',
            'componentType': 'Transform', 'property': 'localEulerAngles', 'value': look_euler}))
    show("SHOT-" + fname, m.call('manage_camera', {'action': 'screenshot', 'camera': 'Main Camera',
        'fileName': fname, 'superSize': 4, 'outputFolder': 'Assets/Odyssey/Screenshots'}), 500)

# 45-degree (slightly further out for crop headroom)
shoot([-1300, 930, 1490], None, 'unity_shot_45.png', look_target='Odyssey_Class_EnterpriseF')
# top: bow (-Z) at image top -> euler (90,180,0)
shoot([0, 3000, 0], [90, 180, 0], 'unity_shot_top.png')
# side: from -X looking +X, bow to the right
shoot([-2480, 80, 0], None, 'unity_shot_side.png', look_target='Odyssey_Class_EnterpriseF')
# registry closeup: top of saucer
shoot([0, 1200, -150], [90, 180, 0], 'unity_shot_registry.png')

m.close()

postprocess('unity_shot_45.png', 'unity_shot_45.png')
postprocess('unity_shot_top.png', 'unity_shot_top.png')
postprocess('unity_shot_side.png', 'unity_shot_side.png')
postprocess('unity_shot_registry.png', 'unity_shot_registry.png')
print("ROUND1 DONE")
