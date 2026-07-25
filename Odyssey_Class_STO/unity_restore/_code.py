import bpy
bpy.ops.export_scene.fbx(
    filepath="D:/zhuo mian chong wu/Odyssey_Class_STO/unity_restore/Odyssey_Class_EnterpriseF.fbx",
    use_space_transform=True,
    bake_space_transform=True,
    axis_forward='-Z',
    axis_up='Y',
    path_mode='COPY',
    embed_textures=False,
    use_selection=False,
    use_mesh_modifiers=True,
    mesh_smooth_type='FACE',
)
print("fbx exported")
