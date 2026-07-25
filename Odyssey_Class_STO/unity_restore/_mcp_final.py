import sys, json, os
sys.path.insert(0, r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore")
from unity_mcp import UnityMCP
from PIL import Image

OUT = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore"
SHOTS = r"D:\unity\MCPSandbox\Assets\Odyssey\Screenshots"

def show(tag, r, n=500):
    s = json.dumps(r, ensure_ascii=False)
    ok = '"success": true' in s
    print(f"[{'OK' if ok else 'FAIL'}] {tag}: {s[:n]}")

def postprocess(unity_name, final_name):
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

def shoot(cam_pos, look_euler, fname, look_target=None):
    m.call('manage_components', {'action': 'set_property', 'target': 'Main Camera',
        'componentType': 'Transform', 'property': 'position', 'value': cam_pos})
    if look_target:
        m.call('manage_gameobject', {'action': 'look_at', 'target': 'Main Camera',
            'lookAtTarget': look_target})
    else:
        m.call('manage_components', {'action': 'set_property', 'target': 'Main Camera',
            'componentType': 'Transform', 'property': 'localEulerAngles', 'value': look_euler})
    show("SHOT-" + fname, m.call('manage_camera', {'action': 'screenshot', 'camera': 'Main Camera',
        'fileName': fname, 'superSize': 4, 'outputFolder': 'Assets/Odyssey/Screenshots'}), 300)

# final three angles with final materials
shoot([-1300, 930, 1490], None, 'unity_final_45.png', look_target='Odyssey_Class_EnterpriseF')
shoot([0, 3000, 0], [90, 0, 0], 'unity_final_top.png')
shoot([2480, 80, 0], None, 'unity_final_side.png', look_target='Odyssey_Class_EnterpriseF')

# restore camera to the 45 pose for the saved scene
m.call('manage_components', {'action': 'set_property', 'target': 'Main Camera',
    'componentType': 'Transform', 'property': 'position', 'value': [-1300, 930, 1490]})
m.call('manage_gameobject', {'action': 'look_at', 'target': 'Main Camera',
    'lookAtTarget': 'Odyssey_Class_EnterpriseF'})

# save scene
show("SAVE-SCENE", m.call('manage_scene', {'action': 'save', 'path': 'Odyssey',
    'name': 'Odyssey_Class_EnterpriseF'}), 700)

# create prefab from the ship object
show("PREFAB", m.call('manage_prefabs', {'action': 'create_from_gameobject',
    'target': 'Odyssey_Class_EnterpriseF',
    'prefabPath': 'Assets/Odyssey/Odyssey_Class_EnterpriseF.prefab'}), 900)

show("CONSOLE-ERR", m.call('read_console', {'action': 'get', 'count': 10, 'types': ['Error']}), 600)
m.close()

postprocess('unity_final_45.png', 'unity_shot_45.png')
postprocess('unity_final_top.png', 'unity_shot_top.png')
postprocess('unity_final_side.png', 'unity_shot_side.png')
print("FINAL DONE")
