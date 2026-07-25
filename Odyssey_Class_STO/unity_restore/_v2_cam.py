# -*- coding: utf-8 -*-
import bpy
from mathutils import Vector
cam = bpy.data.objects.get("RenderCam")
print("CAM lens:", cam.data.lens, "sensor:", cam.data.sensor_width)
print("CAM rot(euler deg):", tuple(round(v*57.2958,2) for v in cam.rotation_euler))
print("CAM constraints:", [c.type for c in cam.constraints])
print("CAM clip:", cam.data.clip_start, cam.data.clip_end)
mesh = bpy.data.objects.get("Odyssey_Class")
bb = [mesh.matrix_world @ Vector(c) for c in mesh.bound_box]
xs=[v.x for v in bb]; ys=[v.y for v in bb]; zs=[v.z for v in bb]
print("SHIP bbox X:", round(min(xs),1), round(max(xs),1))
print("SHIP bbox Y:", round(min(ys),1), round(max(ys),1))
print("SHIP bbox Z:", round(min(zs),1), round(max(zs),1))
print("SHIP dims:", tuple(round(v,1) for v in mesh.dimensions))
print("slots:", [ms.material.name if ms.material else None for ms in mesh.material_slots])
