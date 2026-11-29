"""Render every front cover design for comparison: front view and a 3/4 view from the window side.

Run:  blender -b --python tools/render_covers.py   (after uv run python -m cad.assembly)
Writes build/front_covers/<design>_front.png and <design>_window.png.
"""
import json
from pathlib import Path
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "build" / "front_covers"
info = json.loads((ROOT / "build/front_covers/designs.json").read_text())


def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.display.shading.light = "STUDIO"
    sc.display.shading.color_type = "SINGLE"
    sc.display.shading.single_color = (0.12, 0.12, 0.13)
    sc.display.shading.show_cavity = True
    sc.display.shading.cavity_type = "BOTH"
    sc.display.shading.show_object_outline = False
    sc.render.resolution_x, sc.render.resolution_y = 700, 1000
    w = bpy.data.worlds.new("w"); sc.world = w
    sc.display.shading.background_type = "VIEWPORT"
    sc.view_settings.view_transform = "Standard"
    return sc


def shoot(sc, objs, path, direction, lens_ortho=True):
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    c, size = (lo + hi) / 2, max(hi - lo)
    cd = bpy.data.cameras.new("c"); cd.type = "ORTHO"; cd.ortho_scale = size * 1.08
    cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); sc.camera = cam
    d = Vector(direction).normalized()
    cam.location = c + d * size * 3
    cam.rotation_euler = (c - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


for d in info["designs"]:
    sc = setup()
    if d == info["selected"]:
        bpy.ops.import_scene.gltf(filepath=str(ROOT / "build/case_assembly.glb"))
        keep = lambda n: n.startswith(("front_cover_", "light_power_button", "power_button", "light_button"))
    else:
        bpy.ops.import_scene.gltf(filepath=str(ROOT / f"build/front_covers/{d}.glb"))
        keep = lambda n: not n.startswith("button_retainer")
    objs = []
    for o in list(sc.objects):
        if o.type == "MESH" and keep(o.name):
            objs.append(o)
            if o.name.startswith("light_"):
                m = bpy.data.materials.new("g"); m.diffuse_color = (0.2, 1.0, 0.3, 1); o.data.materials.clear(); o.data.materials.append(m)
        elif o.type == "MESH":
            o.hide_render = True
    sc.display.shading.color_type = "MATERIAL"
    for o in objs:
        if not o.name.startswith("light_"):
            m = bpy.data.materials.new("b"); m.diffuse_color = (0.13, 0.13, 0.14, 1); o.data.materials.clear(); o.data.materials.append(m)
    shoot(sc, objs, OUT / f"{d}_front.png", (-1.0, 0.0, 0.0))
    shoot(sc, objs, OUT / f"{d}_window.png", (-1.0, -0.75, 0.35))   # window = world -y (design +y, mirrored)
