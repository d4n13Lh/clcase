"""Quick style mockups (not to scale): faceted cyber, clean premium, mecha.

Run:  blender -b --python tools/style_mockups.py
Writes build/style_1_faceted_cyber.png, style_2_clean_premium.png, style_3_mecha.png
Axes like the CAD model: +x rear, +y window side, +z up (metres).
"""
import math
from pathlib import Path

import bmesh
import bpy
from mathutils import Euler, Vector

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "build"
D, W, H, Z0 = 0.46, 0.29, 0.50, 0.025
GREEN = (0.02, 1.0, 0.08)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def mat(name, color, metal=0.0, rough=0.5, emit=0.0, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*color, 1)
        b.inputs["Emission Strength"].default_value = emit
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
        try:
            m.surface_render_method = "BLENDED"
        except (AttributeError, TypeError):
            pass
    return m


def box(name, x0, y0, z0, x1, y1, z1, m, bevel=0.0, seg=1, rot=None, pivot=None):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    sx, sy, sz = x1 - x0, y1 - y0, z1 - z0
    for v in me.vertices:
        v.co = Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz))
    o.location = ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
    if rot:
        o.rotation_euler = Euler([math.radians(a) for a in rot])
    o.data.materials.append(m)
    if bevel:
        b = o.modifiers.new("bev", "BEVEL")
        b.width = bevel
        b.segments = seg
        b.limit_method = "ANGLE"
        if seg > 1:
            o.data.shade_smooth()
    return o


def cut(target, cutter, solver="EXACT"):
    mod = target.modifiers.new("cut", "BOOLEAN")
    mod.operation = "DIFFERENCE"
    mod.object = cutter
    mod.solver = solver
    cutter.hide_render = True
    cutter.hide_viewport = True


def grid_mesh(name, axis, centres, shape, size, depth):
    """One mesh with many prisms (hex or round) for boolean cutting."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    verts_n = 6 if shape == "hex" else 12
    for c in centres:
        ring = []
        for k in range(verts_n):
            a = 2 * math.pi * k / verts_n + (math.pi / 6 if shape == "hex" else 0)
            u, v = size * math.cos(a), size * math.sin(a)
            ring.append((u, v))
        for side in (-depth / 2, depth / 2):
            pass
        vs = []
        for side in (-depth / 2, depth / 2):
            for u, v in ring:
                if axis == "x":
                    p = (c[0] + side, c[1] + u, c[2] + v)
                elif axis == "z":
                    p = (c[0] + u, c[1] + v, c[2] + side)
                else:
                    p = (c[0] + u, c[1] + side, c[2] + v)
                vs.append(bm.verts.new(p))
        n = verts_n
        bm.faces.new(vs[:n][::-1])
        bm.faces.new(vs[n:])
        for k in range(n):
            bm.faces.new((vs[k], vs[(k + 1) % n], vs[n + (k + 1) % n], vs[n + k]))
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def torus(name, centre, axis, r, m, thick=0.006):
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=thick, location=centre)
    o = bpy.context.active_object
    o.name = name
    if axis == "x":
        o.rotation_euler = (0, math.radians(90), 0)
    elif axis == "y":
        o.rotation_euler = (math.radians(90), 0, 0)
    o.data.materials.append(m)
    return o


def interior(M, front_glow=True):
    """Simplified internals: tray, board, GPU, glowing fans."""
    box("tray", 0.16, 0.10, Z0 + 0.03, D - 0.02, 0.105, Z0 + H - 0.04, M["dark"])
    box("board", 0.19, 0.105, Z0 + 0.06, D - 0.03, 0.11, Z0 + 0.36, M["pcb"])
    box("pump", 0.27, 0.11, Z0 + 0.11, 0.34, 0.17, Z0 + 0.18, M["dark"], bevel=0.008, seg=3)
    g = box("gpu", 0.11, 0.15, Z0 + 0.21, D - 0.02, 0.21, Z0 + 0.35, M["gpu"], bevel=0.006, seg=2)
    box("gpu_line", 0.12, 0.2101, Z0 + 0.338, D - 0.04, 0.2112, Z0 + 0.342, M["glow"])
    for i in range(3):
        torus(f"rad_fan_{i}", (0.11, 0.06, Z0 + 0.10 + i * 0.135), "y", 0.052, M["glow"])
    for i in range(2):
        torus(f"floor_fan_{i}", (0.20 + i * 0.14, 0.185, Z0 + 0.025), "z", 0.06, M["glow"])
        torus(f"top_fan_{i}", (0.20 + i * 0.14, 0.185, Z0 + H - 0.03), "z", 0.06, M["glow"])
    if front_glow:
        for i in range(3):
            torus(f"front_fan_{i}", (0.03, 0.185, Z0 + 0.09 + i * 0.15), "x", 0.06, M["glow"])
    box("glow_plane", 0.02, 0.12, Z0 + 0.02, 0.025, W - 0.02, Z0 + H - 0.02, M["glowdim"])


def materials(body_color, body_rough):
    return {
        "body": mat("body", body_color, rough=body_rough),
        "body2": mat("body2", tuple(c * 1.6 + 0.01 for c in body_color), rough=body_rough * 0.8),
        "glow": mat("glow", GREEN, emit=3.0),
        "glowdim": mat("glowdim", GREEN, emit=0.6),
        "accent": mat("accent", GREEN, rough=0.35, emit=1.5),
        "glass": mat("glass", (0.6, 0.7, 0.8), rough=0.0, alpha=0.04),
        "frit": mat("frit", (0.01, 0.01, 0.01), rough=0.2),
        "dark": mat("dark", (0.015, 0.015, 0.018), rough=0.6),
        "pcb": mat("pcb", (0.02, 0.02, 0.02), rough=0.5),
        "gpu": mat("gpu", (0.08, 0.08, 0.085), metal=0.7, rough=0.35),
        "floor": mat("floor", (0.05, 0.05, 0.055), rough=0.6),
        "metal": mat("metal", (0.2, 0.2, 0.21), metal=1.0, rough=0.3),
    }


def stage(name, M):
    box("floor", -2, -2, -0.01, 2, 2, 0, M["floor"])
    centre = Vector((D / 2, W / 2, Z0 + H / 2))
    size = 0.8
    sc = bpy.context.scene

    def light(n, d, e, s):
        ld = bpy.data.lights.new(n, "AREA")
        ld.energy, ld.size = e, s
        o = bpy.data.objects.new(n, ld)
        o.location = centre + Vector(d).normalized() * 1.5
        o.rotation_euler = (centre - o.location).to_track_quat("-Z", "Y").to_euler()
        sc.collection.objects.link(o)

    light("key", (-0.6, 1.0, 1.0), 60, 0.8)
    light("fill", (-1.0, -0.5, 0.4), 15, 0.8)
    light("rim", (1.0, 0.4, 0.9), 45, 0.5)
    light("inner_fill", (-0.2, 1.0, 0.1), 20, 0.6)
    cd = bpy.data.cameras.new("cam")
    cd.lens = 50
    cam = bpy.data.objects.new("cam", cd)
    cam.location = centre + Vector((-0.75, 1.0, 0.5)).normalized() * size * 2.0
    cam.rotation_euler = (centre - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(cam)
    sc.camera = cam
    w = bpy.data.worlds.new("w")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.01, 0.01, 0.012, 1)
    sc.world = w
    for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try:
            sc.render.engine = eng
            break
        except TypeError:
            pass
    try:
        sc.eevee.use_raytracing = True
    except AttributeError:
        pass
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - Punchy"
    except TypeError:
        pass
    sc.render.resolution_x, sc.render.resolution_y = 1400, 1050
    sc.render.filepath = str(OUT / f"{name}.png")
    bpy.ops.render.render(write_still=True)


def shell(M, bevel, seg, frame):
    """Hollow shell open on the window side, with a glass pane."""
    s = box("shell", 0, 0, Z0, D, W, Z0 + H, M["body"], bevel=bevel, seg=seg)
    inner = box("inner", 0.012, 0.012, Z0 + 0.012, D - 0.012, W - 0.012, Z0 + H - 0.012, M["body"])
    cut(s, inner)
    win = box("win", frame, W - 0.03, Z0 + frame, D - frame, W + 0.05, Z0 + H - frame, M["body"])
    cut(s, win)
    return s


# --- 1: faceted cyber ---------------------------------------------------------
def style_cyber():
    reset()
    M = materials((0.012, 0.012, 0.014), 0.55)
    interior(M)
    s = shell(M, 0.03, 1, 0.022)
    box("glass", 0.012, W - 0.004, Z0 + 0.012, D - 0.012, W, Z0 + H - 0.012, M["glass"])
    # front: angled layered plate with hex mesh
    fp = box("front_plate", -0.03, 0.10, Z0 + 0.03, -0.005, W + 0.004, Z0 + H - 0.04, M["body2"], bevel=0.008, rot=(0, 0, -4))
    cs = []
    r = 0.011
    for iz in range(30):
        for iy in range(9):
            y = 0.12 + iy * 0.019 + (0.0095 if iz % 2 else 0)
            z = Z0 + 0.05 + iz * 0.0145
            if y < W - 0.01:
                cs.append((-0.017, y, z))
    hexes = grid_mesh("hexes", "x", cs, "hex", r * 0.62, 0.06)
    hexes.rotation_euler = (0, 0, math.radians(-4))
    cut(fp, hexes, "FLOAT")
    # control column with angled facet
    box("column", -0.035, -0.004, Z0 + 0.0, 0.0, 0.10, Z0 + H, M["body"], bevel=0.012)
    box("power", -0.037, 0.045, Z0 + H - 0.05, -0.034, 0.06, Z0 + H - 0.035, M["accent"])
    # light lines along facets
    box("line_col", -0.0365, 0.088, Z0 + 0.04, -0.0345, 0.094, Z0 + H - 0.08, M["glow"])
    box("line_diag", -0.034, 0.10, Z0 + 0.02, -0.03, W, Z0 + 0.026, M["glow"], rot=(8, 0, 0))
    box("line_top", 0.03, W - 0.006, Z0 + H + 0.0005, D - 0.03, W - 0.002, Z0 + H + 0.003, M["glow"])
    box("line_bezel", D - 0.03, W + 0.0005, Z0 + 0.03, D - 0.026, W + 0.003, Z0 + H * 0.45, M["glow"])
    # top: recessed handle slot
    slot = box("slot", 0.17, 0.10, Z0 + H - 0.02, 0.31, 0.15, Z0 + H + 0.02, M["body"])
    cut(s, slot)
    box("slot_glow", 0.175, 0.105, Z0 + H - 0.014, 0.305, 0.145, Z0 + H - 0.012, M["glow"])
    # angled feet
    for x in (0.03, D - 0.08):
        for y in (0.02, W - 0.06):
            box("foot", x, y, 0, x + 0.05, y + 0.04, Z0, M["body2"], bevel=0.008)
    stage("style_1_faceted_cyber", M)


# --- 2: clean premium ---------------------------------------------------------
def style_premium():
    reset()
    M = materials((0.03, 0.03, 0.034), 0.45)
    interior(M)
    s = shell(M, 0.035, 10, 0.008)
    g = box("glass", 0.004, W - 0.004, Z0 + 0.004, D - 0.004, W + 0.001, Z0 + H - 0.004, M["glass"], bevel=0.03, seg=10)
    box("frit_top", 0.01, W - 0.0035, Z0 + H - 0.03, D - 0.01, W + 0.0012, Z0 + H - 0.006, M["frit"])
    box("frit_bot", 0.01, W - 0.0035, Z0 + 0.006, D - 0.01, W + 0.0012, Z0 + 0.03, M["frit"])
    # front: flush panel with fine perforation
    fp = box("front", -0.012, -0.0, Z0 + 0.0, 0.0, W, Z0 + H, M["body"], bevel=0.035, seg=10)
    cs = []
    for iz in range(52):
        for iy in range(26):
            y = 0.10 + iy * 0.0068 + (0.0034 if iz % 2 else 0)
            z = Z0 + 0.04 + iz * 0.0082
            if y < W - 0.025:
                cs.append((-0.006, y, z))
    holes = grid_mesh("perf", "x", cs, "round", 0.0022, 0.05)
    cut(fp, holes, "FLOAT")
    box("light", -0.0125, 0.06, Z0 + 0.06, -0.011, 0.063, Z0 + H - 0.06, M["glow"])
    box("power", -0.013, 0.045, Z0 + H - 0.045, -0.011, 0.06, Z0 + H - 0.03, M["metal"])
    # flush grip slot at the top rear
    slot = box("grip", D - 0.07, 0.08, Z0 + H - 0.03, D - 0.03, W - 0.08, Z0 + H + 0.03, M["body"])
    cut(s, slot)
    # floating plinth
    box("plinth", 0.03, 0.03, 0.0, D - 0.03, W - 0.03, Z0, M["frit"], bevel=0.01, seg=6)
    stage("style_2_clean_premium", M)


# --- 3: mecha ---------------------------------------------------------------
def style_mecha():
    reset()
    M = materials((0.02, 0.02, 0.022), 0.5)
    interior(M)
    s = shell(M, 0.01, 1, 0.03)
    box("glass", 0.012, W - 0.004, Z0 + 0.012, D - 0.012, W, Z0 + H - 0.012, M["glass"])
    # armour plates on the front, stepped and angled
    for i, (z0, z1, ang) in enumerate(((0.0, 0.17, 6), (0.16, 0.34, -5), (0.33, 0.50, 6))):
        box(f"plate_{i}", -0.04, -0.01, Z0 + z0, -0.008, W + 0.01, Z0 + z1, M["body2"], bevel=0.01, rot=(ang, 0, 0))
        box(f"inlay_{i}", -0.042, 0.03, Z0 + z1 - 0.012, -0.039, W - 0.03, Z0 + z1 - 0.006, M["glow"], rot=(ang, 0, 0))
    for i in range(6):
        box(f"vent_{i}", -0.045, 0.05 + i * 0.035, Z0 + 0.20, -0.041, 0.065 + i * 0.035, Z0 + 0.30, M["frit"])
    # armour bars across the window
    box("bar_1", 0.05, W + 0.0, Z0 + 0.12, D - 0.05, W + 0.012, Z0 + 0.15, M["body2"], bevel=0.004, rot=(0, -14, 0))
    box("bar_2", 0.25, W + 0.0, Z0 + 0.02, 0.29, W + 0.012, Z0 + H - 0.02, M["body2"], bevel=0.004)
    box("bar_glow", 0.262, W + 0.012, Z0 + 0.05, 0.278, W + 0.0135, Z0 + H - 0.05, M["glow"])
    # side ribs on the rear edge
    for i in range(5):
        box(f"rib_{i}", D - 0.005, 0.03 + i * 0.05, Z0 + 0.04, D + 0.02, 0.045 + i * 0.05, Z0 + H - 0.04, M["body2"])
    # roll-cage handle
    for y in (0.07, W - 0.07):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.012, depth=D + 0.02, location=(D / 2, y, Z0 + H + 0.045),
                                            rotation=(0, math.radians(90), 0))
        bpy.context.active_object.data.materials.append(M["metal"])
        for x in (0.04, D - 0.04):
            box("post", x - 0.015, y - 0.015, Z0 + H, x + 0.015, y + 0.015, Z0 + H + 0.05, M["body2"], bevel=0.005)
    box("grip_glow", 0.18, 0.07 - 0.013, Z0 + H + 0.057, 0.28, 0.07 + 0.013, Z0 + H + 0.059, M["glow"])
    # chunky feet
    for x in (0.0, D - 0.09):
        for y in (-0.01, W - 0.07):
            box("foot", x - 0.01, y, 0, x + 0.1, y + 0.08, Z0 + 0.02, M["body2"], bevel=0.01)
    stage("style_3_mecha", M)


style_cyber()
style_premium()
style_mecha()
print("done")
