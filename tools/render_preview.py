"""Render preview PNGs of build/case_assembly.glb with Blender (workbench engine).

Run:  blender -b --python tools/render_preview.py
Writes build/preview_*.png (iso from the window side, front, top).
"""
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
GLB = ROOT / "build" / "case_assembly.glb"
# optional: blender -b --python tools/render_preview.py -- part.stl  (renders one STL)
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []

bpy.ops.wm.read_factory_settings(use_empty=True)
if ARGS:
    bpy.ops.wm.stl_import(filepath=str(Path(ARGS[0]).resolve()))
else:
    bpy.ops.import_scene.gltf(filepath=str(GLB))

objs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
centre = (lo + hi) / 2
size = max(hi - lo)

scene = bpy.context.scene
scene.render.engine = "BLENDER_WORKBENCH"
scene.display.shading.light = "STUDIO"
scene.display.shading.color_type = "MATERIAL"
scene.display.shading.show_object_outline = True
scene.display.shading.show_xray = False
scene.render.resolution_x = 1200
scene.render.resolution_y = 1000
scene.render.film_transparent = False
world = bpy.data.worlds.new("w")
scene.world = world

cam_data = bpy.data.cameras.new("cam")
cam_data.type = "ORTHO"
cam_data.ortho_scale = size * 1.5
cam = bpy.data.objects.new("cam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam

def shoot(name, direction):
    d = Vector(direction).normalized()
    cam.location = centre + d * size * 3
    cam.rotation_euler = (centre - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = str(ROOT / "build" / f"preview_{name}.png")
    bpy.ops.render.render(write_still=True)

if ARGS:
    shoot(Path(ARGS[0]).stem, (0.5, -0.8, 1.0))
else:
    shoot("iso_window_side", (-0.8, 1.0, 0.6))
    shoot("front", (-1.0, 0.0, 0.0))
    shoot("window_side", (0.0, 1.0, 0.0))
