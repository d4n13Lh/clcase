"""Build a review scene from build/case_assembly.glb and save build/case.blend.

Run:  blender -b --python tools/blender_scene.py
Then open build/case.blend (or run this script from Blender / Blender MCP).

Collections:
  Case        printed parts, grouped by module (Front plate, Front cover, Top, Left
              panel, Window, Rear panel, Base, Sled, Interior): hide a whole module
              with its eye icon. Magnets and dowels sit in the module of the part
              they are in. Front cover holds one sub-collection per cover
              design (its tiles and power button; build/front_covers/): the shown
              one (covers.SHOWN_COVER) is ticked, the others are excluded; tick
              another (untick the first) to swap. Its magnets sit in Front cover
              itself, shared by every design
  Hardware    grouped: Motherboard, CPU cooler, GPU + riser, PSU, Front / Floor /
              Top fans, LED strips, Small parts (RGB fans glow green)
  Frame       2020 aluminium skeleton (visible in the main scene too; also
              in the "Frame + hardware" scene, pick it top right)
  Envelopes   GPU 360 mm space and cable keep-out zones (hidden by default)
"""
import json
import math
import re
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
GLB = ROOT / "build" / "case_assembly.glb"
BLEND = ROOT / "build" / "case.blend"

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(GLB))
scene = bpy.context.scene


# --- materials ---------------------------------------------------------------
def principled(name, color, metallic=0.0, rough=0.5, emission=None, strength=0.0,
               transmission=0.0, alpha=1.0, ior=1.45):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1.0)
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Roughness"].default_value = rough
    b.inputs["IOR"].default_value = ior
    if transmission:
        b.inputs["Transmission Weight"].default_value = transmission
    if alpha < 1.0:
        b.inputs["Alpha"].default_value = alpha
    if emission:
        b.inputs["Emission Color"].default_value = (*emission, 1.0)
        b.inputs["Emission Strength"].default_value = strength
    # viewport (Solid mode) colour: Solid shading ignores the node tree
    vc = emission if emission and strength >= 1.0 else color
    m.diffuse_color = (*[max(c, 0.03) for c in vc], alpha if alpha < 1.0 else 1.0)
    m.metallic = metallic
    m.roughness = rough
    for attr, val in (("surface_render_method", "BLENDED"), ("use_screen_refraction", True)):
        if alpha < 1.0 or transmission:
            try:
                setattr(m, attr, val)
            except (AttributeError, TypeError):
                pass
    return m


GREEN = (0.02, 1.0, 0.08)            # same saturated neon as the style mockup
MAT = {
    "body": principled("PETG-CF black", (0.012, 0.012, 0.014), rough=0.55),
    "body2": principled("PETG-CF black (front plate)", (0.03, 0.03, 0.033), rough=0.45),
    "accent": principled("PETG neon green", GREEN, rough=0.35, emission=GREEN, strength=1.5),
    "light": principled("Light strip", GREEN, rough=0.3, emission=GREEN, strength=3.0),
    "acrylic": principled("Acrylic clear", (0.6, 0.7, 0.8), rough=0.0, alpha=0.04, ior=1.49),
    "tpu": principled("TPU black", (0.03, 0.03, 0.03), rough=0.9),
    "mesh": principled("Filter mesh", (0.02, 0.02, 0.022), rough=0.8, alpha=0.55),   # fine mesh: fan glow shows through
    "alu": principled("Aluminium 2020 black", (0.16, 0.16, 0.17), metallic=1.0, rough=0.35),   # a bit lighter than real black anodising, to read in renders
    "steel": principled("Steel black", (0.03, 0.03, 0.035), metallic=0.8, rough=0.4),
    "pcb": principled("PCB", (0.006, 0.007, 0.006), rough=0.45),
    "gpu": principled("GPU shroud", (0.12, 0.12, 0.13), metallic=0.6, rough=0.35),
    "rad": principled("Radiator", (0.04, 0.04, 0.045), metallic=0.7, rough=0.5),
    "dark": principled("Hardware dark", (0.03, 0.03, 0.035), rough=0.5),
    "rgb": principled("RGB fan ring", GREEN, rough=0.4, emission=GREEN, strength=3.0),
    "fan": principled("Fan frame", (0.015, 0.015, 0.018), rough=0.6),
    "deco": principled("Decorative shell (white)", (0.7, 0.7, 0.68), rough=0.5),      # outer, mainly decorative parts
    "zone": principled("Keep-out zone", (1.0, 0.55, 0.1), alpha=0.15),
    "space": principled("GPU 360 space", (0.3, 0.6, 1.0), alpha=0.1),
    "riser": principled("Riser cable", (0.25, 0.2, 0.05), rough=0.6),
    # motherboard (TUF X670E-Plus): dark grey heatsinks, grey trim, silver metal
    "mb_heatsink": principled("Board heatsink", (0.025, 0.025, 0.028), metallic=0.5, rough=0.45),
    "mb_trim": principled("Board trim grey", (0.13, 0.135, 0.14), metallic=0.3, rough=0.5),
    "mb_metal": principled("Board metal", (0.7, 0.7, 0.72), metallic=1.0, rough=0.25),
    "mb_plastic": principled("Board connectors", (0.008, 0.008, 0.009), rough=0.6),
    "mb_gold": principled("Audio caps gold", (0.8, 0.58, 0.22), metallic=1.0, rough=0.3),
    "mb_led": principled("TUF light", (1.0, 0.35, 0.02), rough=0.4, emission=(1.0, 0.35, 0.02), strength=4.0),
    "brass": principled("Brass", (0.78, 0.6, 0.28), metallic=1.0, rough=0.3),
    "tube": principled("AIO tube, sleeved", (0.012, 0.012, 0.014), rough=0.85),
}
BOARD_MAT = {"motherboard_heatsinks": "mb_heatsink", "motherboard_trim": "mb_trim", "motherboard_metal": "mb_metal",
             "motherboard_connectors": "mb_plastic", "motherboard_caps": "mb_gold", "motherboard_led": "mb_led"}

ACCENT_NAMES = ("tray_strip",)


# outer, mainly decorative printed parts (shown white); structural/internal
# printed parts stay black (fan brackets too, in their own collection), light inserts green
DECO_NAMES = ("front_cover", "top_cover", "left_panel", "window_bezel", "rear_panel",
              "base_skirt", "bottom_plate", "bottom_strip", "floor_plate", "drawer_front")


def classify(name):
    n = name.lower()
    if n.startswith("bracket_"):
        return "Carriers", "body"
    if n.startswith(DECO_NAMES):
        return "Case", "deco"
    if n.startswith(("post_", "rail_")):
        return "Frame", "alu"
    if n.startswith(("gpu_space",)):
        return "Envelopes", "space"
    if "cable_zone" in n or n.startswith(("riser_path", "psu_max_zone")):
        return "Envelopes", "zone"
    if re.match(r"^(front|floor|top|rad)_fan_\d+(_ring)?(\.\d+)?$", n):     # fans only, not fan plates/tiles
        return "Hardware", "rgb" if "_ring" in n else "fan"
    if n.startswith("acrylic"):
        return "Case", "acrylic"
    if n.startswith(("front_light_strip", "light_")):
        return "Case", "light"
    if n.startswith(("led_strip", "power_led")):
        return "Hardware", "light"
    if n.startswith(ACCENT_NAMES):
        return "Case", "accent"
    if n.startswith(("foot_", "gpu_rest_liner", "floor_cover_pad")):
        return "Case", "tpu"
    if n.startswith(("mesh_top", "mesh_front", "mesh_bottom")):
        return "Case", "mesh"
    for prefix, mkey in BOARD_MAT.items():
        if n.startswith(prefix):
            return "Hardware", mkey
    if n.startswith("motherboard"):
        return "Hardware", "pcb"
    if n.startswith("io_shield"):
        return "Hardware", "dark"                         # black-painted shield, matte
    if n.startswith("standoff_screw"):
        return "Hardware", "steel"
    if n.startswith("standoff_"):
        return "Hardware", "brass"
    if n.startswith("gpu_now"):
        return "Hardware", "gpu"
    if n.startswith("radiator") and "frame" not in n:
        return "Hardware", "rad"
    if n.startswith(("pump", "power_switch", "fan_hub", "argb_hub")) or re.match(r"^psu(\.\d+)?$", n):         # the PSU itself, not its printed bracket / cradle
        return "Hardware", "dark"
    if n.startswith(("base_magnet", "front_magnet", "win_magnet", "power_button_spring")):   # with the parts they sit in (Case groups)
        return "Case", "steel"
    if n.endswith("_steel") or n.startswith(("front_io_module", "button_screw", "button_holder_screw", "gpu_screw")):
        return "Hardware", "steel"
    if n.startswith("riser_"):
        return "Hardware", "riser"
    if n.startswith("aio_tube"):
        return "Hardware", "tube"
    return "Case", "body"


cols = {}
for cname in ("Case", "Carriers", "Hardware", "Frame", "Envelopes"):
    c = bpy.data.collections.new(cname)
    scene.collection.children.link(c)
    cols[cname] = c

# Case sub-groups (child collections of "Case")
CASE_MODULES = [
    ("Front plate", ("mesh_cover_front", "mesh_front", "button_switch_holder", "dowel_front", "front_magnet_front_plate")),
    ("Front cover", ("front_cover", "light_power", "power_button", "button_retainer", "light_button",
                     "front_magnet_cover")),                     # its magnets stay outside the design sub-collections
    ("Top covers", ("top_cover", "mesh_top", "light_top")),        # the two magnetic covers with their mesh and light inserts
    ("Top fan plate", ("top_fan_plate", "front_magnet_top_fan_plate", "win_magnet_plate")),
    ("Left panel", ("left_panel", "dowel_left", "grip_cup", "light_grip")),
    ("Window", ("window_bezel", "acrylic", "light_window", "dowel_window", "win_magnet_bezel")),
    ("Rear panel", ("rear_panel", "psu_bracket", "gpu_carrier", "gpu_slot_cover")),
    ("Bottom plate", ("bottom_plate", "mesh_bottom", "bottom_strip", "base_magnet_plate")),   # the magnetic floor filter with its mesh and magnets, the end strips the feet clamp
    ("Floor plate", ("floor_plate", "dowel_base", "base_magnet_tile", "front_magnet_floor_plate")),   # the floor tiles with their dowels and magnets
    ("Feet", ("foot_",)),
    ("Inner floor", ("floor_cover", "floor_beam")),
    ("Sled", ("tray_", "dowel_tray")),
    ("Interior", ("sleeve_", "psu_", "gpu_rest", "cover_top_tray", "cover_left_bar", "cable_board")),
]


def case_module(name):
    n = name.lower()
    for mod, prefixes in CASE_MODULES:
        if n.startswith(prefixes):
            return mod
    return "Other"


_case_groups = {}


def case_group(mod):
    if mod not in _case_groups:
        c = bpy.data.collections.new(mod)
        cols["Case"].children.link(c)
        _case_groups[mod] = c
    return _case_groups[mod]


for mod, _ in CASE_MODULES:          # fixed order in the Outliner
    case_group(mod)

# Hardware sub-groups (child collections of "Hardware"): hide e.g. the GPU or the top fans at once
HARDWARE_GROUPS = [
    ("Motherboard", ("motherboard", "io_shield", "standoff")),
    ("CPU cooler", ("pump", "radiator", "rad_fan", "aio_tube")),
    ("GPU + riser", ("gpu_now", "gpu_screw", "riser_")),
    ("PSU", ("psu",)),
    ("Front fans", ("front_fan",)),
    ("Floor fans", ("floor_fan",)),
    ("Top fans", ("top_fan",)),
    ("LED strips", ("led_strip",)),
    ("Hubs", ("fan_hub", "argb_hub")),
    ("Small parts", ("power_switch", "power_led", "button_screw", "button_holder_screw", "front_io_module")),
]
_hw_groups = {}


def hw_group(name):
    n = name.lower()
    grp = next((g for g, prefixes in HARDWARE_GROUPS if n.startswith(prefixes)), "Other hardware")
    if grp not in _hw_groups:
        c = bpy.data.collections.new(grp)
        cols["Hardware"].children.link(c)
        _hw_groups[grp] = c
    return _hw_groups[grp]


for _, prefixes in HARDWARE_GROUPS:  # fixed order in the Outliner
    hw_group(prefixes[0])

for o in list(scene.objects):
    if o.type != "MESH":
        continue
    cname, mkey = classify(o.name)
    o.data.materials.clear()
    o.data.materials.append(MAT[mkey])
    for c in list(o.users_collection):
        c.objects.unlink(o)
    target = cols[cname]
    if cname == "Case":                                  # sub-group by module so each can be hidden at once
        target = case_group(case_module(o.name))
    elif cname == "Hardware":
        target = hw_group(o.name)
    target.objects.link(o)

# front cover designs: Case > Front cover > <design>. The built-in design's
# tiles come from the main export, the others from build/front_covers/*.glb.
# Only the shown design (designs.json "shown", else the built-in one) is
# ticked; the others are excluded, so one shows and renders. Each holds its
# tiles and its power button (plunger, sleeve, retainer, windows, spring).
COVERS = ROOT / "build" / "front_covers"
if (COVERS / "designs.json").exists():
    info = json.loads((COVERS / "designs.json").read_text())
    front = case_group("Front cover")

    def layer(coll, lc=None):
        lc = lc or bpy.context.view_layer.layer_collection
        if lc.collection == coll:
            return lc
        for ch in lc.children:
            hit = layer(coll, ch)
            if hit:
                return hit
        return None

    def design_group(d):
        c = bpy.data.collections.new(d)
        front.children.link(c)
        return c

    shown = info.get("shown", info["selected"])
    sel = design_group(info["selected"])
    for o in list(front.objects):
        if re.match(r"^(front_cover_\d+|light_power_button|power_button_sleeve|power_button|power_button_spring|button_retainer|light_button_\d+)(\.\d+)?$", o.name.lower()):
            front.objects.unlink(o)
            sel.objects.link(o)
    for d in info["designs"]:
        glb = COVERS / f"{d}.glb"
        if d == info["selected"] or not glb.exists():
            continue
        grp = design_group(d)
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=str(glb))
        for o in set(bpy.data.objects) - before:
            for c in list(o.users_collection):
                c.objects.unlink(o)
            grp.objects.link(o)
            if o.type == "MESH":
                o.data.materials.clear()
                o.data.materials.append(MAT[classify(o.name)[1]])
        layer(grp).exclude = d != shown
    if shown != info["selected"]:
        layer(sel).exclude = True

# board bodies: flat faces (imported smooth normals smear the I/O shield's ports)
for o in list(scene.objects):
    if o.type == "MESH" and o.name.lower().startswith(("io_shield", "motherboard")):
        try:
            with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o]):
                bpy.ops.mesh.customdata_custom_splitnormals_clear()
        except Exception:
            pass
        o.data.shade_flat()

# main scene: envelopes excluded (per view layer, so the "Frame + hardware"
# scene below can still show them); the frame stays visible
for cname in ("Envelopes",):
    bpy.context.view_layer.layer_collection.children[cname].exclude = True


# --- hardware dressing (render only, not part of the CAD) ---------------------
# The board and the AIO are modelled in CAD; the GPU and the pump are plain
# blocks: add their visible details (fans, light bar, pump ring) so the render
# reads like the finished build. Each detail is named after its part.
def world_bbox(o):
    pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return (Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))),
            Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))))


def add(obj_fn, mat, col="Hardware", name=None, **kw):
    """Render-only detail; `name` starts with its part's name, so hiding the part by
    name (e.g. gpu_now) hides its dressing too."""
    obj_fn(**kw)
    o = bpy.context.active_object
    if name:
        o.name = name
    o.data.materials.append(mat)
    for c in list(o.users_collection):
        c.objects.unlink(o)
    (hw_group(o.name) if col == "Hardware" else cols[col]).objects.link(o)
    return o


MAT["gpu_fan"] = principled("GPU fan", (0.01, 0.01, 0.012), rough=0.45)
MAT["hub"] = principled("GPU fan hub", (0.35, 0.36, 0.38), metallic=1.0, rough=0.3)
gpu = bpy.data.objects.get("gpu_now")
if gpu:
    lo_, hi_ = world_bbox(gpu)
    fy, zc, L = lo_.y, (lo_.z + hi_.z) / 2, hi_.x - lo_.x
    r = min(0.047, (hi_.z - lo_.z) / 2 - 0.01)
    for i in range(3):
        xc = lo_.x + L * (i + 0.5) / 3
        add(bpy.ops.mesh.primitive_cylinder_add, MAT["gpu_fan"], name=f"gpu_now_fan_{i + 1}", radius=r, depth=0.003,
            location=(xc, fy - 0.0015, zc), rotation=(math.radians(90), 0, 0), vertices=48)
        add(bpy.ops.mesh.primitive_cylinder_add, MAT["hub"], name=f"gpu_now_hub_{i + 1}", radius=r * 0.3, depth=0.002,
            location=(xc, fy - 0.0035, zc), rotation=(math.radians(90), 0, 0), vertices=32)
        add(bpy.ops.mesh.primitive_torus_add, MAT["hub"], name=f"gpu_now_rim_{i + 1}", major_radius=r, minor_radius=0.002,
            location=(xc, fy - 0.002, zc), rotation=(math.radians(90), 0, 0))
    # RGB light bar along the top edge of the shroud (like the TUF card)
    add(bpy.ops.mesh.primitive_cube_add, MAT["light"], name="gpu_now_light", size=1, location=((lo_.x + hi_.x) / 2, fy - 0.0005, hi_.z - 0.006),
        scale=(L - 0.04, 0.002, 0.004))

pump = bpy.data.objects.get("pump")
if pump:
    lo_, hi_ = world_bbox(pump)
    c_ = (lo_ + hi_) / 2
    rr = (hi_.x - lo_.x) * 0.38
    add(bpy.ops.mesh.primitive_torus_add, MAT["rgb"], name="pump_ring", major_radius=rr, minor_radius=0.0025,
        location=(c_.x, lo_.y - 0.002, c_.z), rotation=(math.radians(90), 0, 0))
    add(bpy.ops.mesh.primitive_cylinder_add, MAT["hub"], name="pump_cap", radius=rr * 0.75, depth=0.002,
        location=(c_.x, lo_.y - 0.001, c_.z), rotation=(math.radians(90), 0, 0), vertices=48)

# PSU rear face as on the be quiet! Dark Power 12 (review photos): at one end
# a column with the IEC C14 inlet next to the fan side and the rocker switch
# below it, both lying along the PSU's width; the rest of the face is a field
# of slots running across its height. Installed: rear = +x, the fan side at the
# left panel (here the bounding box's +y), the inlet end low (AC inlet low).
MAT["socket"] = principled("IEC socket", (0.004, 0.004, 0.005), rough=0.6)
MAT["pin"] = principled("Inlet pins", (0.75, 0.7, 0.55), metallic=1.0, rough=0.3)
MAT["mark"] = principled("Switch mark", (0.8, 0.8, 0.8), rough=0.5)
psu = bpy.data.objects.get("psu")
if psu:
    lo_, hi_ = world_bbox(psu)
    fx, fan, z0 = hi_.x, hi_.y, lo_.z
    zi = z0 + 0.019                                                       # the column, 19 mm from the inlet end
    yi, ys = fan - 0.022, fan - 0.050                                     # inlet / switch, from the fan side
    add(bpy.ops.mesh.primitive_cube_add, MAT["dark"], name="psu_inlet", size=1, location=(fx + 0.001, yi, zi), scale=(0.002, 0.021, 0.029))
    add(bpy.ops.mesh.primitive_cube_add, MAT["socket"], name="psu_inlet_socket", size=1, location=(fx + 0.00125, yi, zi),
        scale=(0.002, 0.0165, 0.0245))
    for dy, dz, sy, sz in ((-0.003, -0.007, 0.006, 0.0024), (-0.003, 0.007, 0.006, 0.0024), (0.004, 0.0, 0.0024, 0.004)):   # L, N, earth
        add(bpy.ops.mesh.primitive_cube_add, MAT["pin"], name="psu_inlet_pin", size=1, location=(fx + 0.003, yi + dy, zi + dz),
            scale=(0.004, sy, sz))
    add(bpy.ops.mesh.primitive_cube_add, MAT["dark"], name="psu_switch", size=1, location=(fx + 0.001, ys, zi), scale=(0.002, 0.016, 0.022))
    add(bpy.ops.mesh.primitive_cube_add, MAT["socket"], name="psu_switch_rocker", size=1, location=(fx + 0.0025, ys, zi),
        scale=(0.003, 0.0125, 0.0185))                                    # straight, its face 4 mm proud
    for dz, w in ((-0.0045, 0.0008), (0.0045, 0.003)):                    # "I" and "O" on the rocker's face
        add(bpy.ops.mesh.primitive_cube_add, MAT["mark"], name="psu_switch_mark", size=1, location=(fx + 0.0041, ys, zi + dz),
            scale=(0.0004, 0.005, w))
    zv = z0 + 0.040                                                       # vent slots across the height, from the column to the far end
    while zv < hi_.z - 0.006:
        add(bpy.ops.mesh.primitive_cube_add, MAT["socket"], name="psu_vent", size=1, location=(fx + 0.0002, (lo_.y + hi_.y) / 2, zv),
            scale=(0.0006, (hi_.y - lo_.y) - 0.014, 0.003))
        zv += 0.0055

# --- framing ---------------------------------------------------------------
meshes = list(cols["Case"].all_objects)
pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
centre = (lo + hi) / 2
size = (hi - lo).length

# scene setup (floor, cameras, lights) in one "Studio" collection: not
# selectable, their gizmos off in the viewport (overlay "Extras"), so they're
# never in the way; lights still light the rendered view, cameras still render
studio = bpy.data.collections.new("Studio")
scene.collection.children.link(studio)

floor = bpy.data.meshes.new("floor")
floor.from_pydata([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [], [(0, 1, 2, 3)])
fo = bpy.data.objects.new("Floor", floor)
fo.scale = (size * 4, size * 4, 1)
fo.location = (centre.x, centre.y, lo.z)
fo.data.materials.append(principled("Floor", (0.08, 0.08, 0.09), rough=0.7))
studio.objects.link(fo)
# hidden by default (viewport and render); toggle the eye / camera icon on "Floor" to show it
fo.hide_set(True)
fo.hide_render = True


def camera(name, direction, lens=50):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cam = bpy.data.objects.new(name, cd)
    d = Vector(direction).normalized()
    cam.location = centre + d * size * 2.1
    cam.rotation_euler = (centre - cam.location).to_track_quat("-Z", "Y").to_euler()
    studio.objects.link(cam)
    return cam


# exported coordinates: +x rear, +z up, window on the case's right = -y.
# Looking at the window, the front is on your left.
cam_main = camera("Cam window 3/4", (-0.75, -1.0, 0.55))
cam_front = camera("Cam front", (-1.0, -0.15, 0.25))
camera("Cam rear", (1.0, 0.4, 0.35))
camera("Cam top (desk)", (-0.3, -0.6, 1.4))
scene.camera = cam_main


def area_light(name, direction, energy, sz):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy = energy
    ld.size = sz
    lo_ = bpy.data.objects.new(name, ld)
    d = Vector(direction).normalized()
    lo_.location = centre + d * 1.5
    lo_.rotation_euler = (centre - lo_.location).to_track_quat("-Z", "Y").to_euler()
    studio.objects.link(lo_)


# same rig as the style mockups (scene in metres)
area_light("Key", (-0.6, -1.0, 1.0), 60, 0.8)
area_light("Fill", (-1.0, 0.5, 0.4), 15, 0.8)
area_light("Rim", (1.0, -0.4, 0.9), 45, 0.5)
area_light("Inner fill", (-0.2, -1.0, 0.1), 20, 0.6)

world = bpy.data.worlds.new("World")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.01, 0.01, 0.012, 1)
scene.world = world

for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
    try:
        scene.render.engine = eng
        break
    except TypeError:
        continue
scene.render.resolution_x = 1600
scene.render.resolution_y = 1200
try:
    scene.eevee.use_raytracing = True
except AttributeError:
    pass
# Standard keeps the neon green saturated (AgX bleaches bright emission to mint)
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "None"
scene.view_settings.exposure = -1.3

# bloom so light lines and fan rings glow like real LEDs
def add_bloom(sc):
    try:
        tree = bpy.data.node_groups.new(f"Compositor {sc.name}", "CompositorNodeTree")
        rl = tree.nodes.new("CompositorNodeRLayers")
        rl.scene = sc                       # each scene reads its own render
        gl = tree.nodes.new("CompositorNodeGlare")
        gl.inputs["Type"].default_value = "Bloom"
        gl.inputs["Threshold"].default_value = 2.5
        gl.inputs["Strength"].default_value = 0.4
        gl.inputs["Size"].default_value = 0.6
        out = tree.nodes.new("NodeGroupOutput")
        tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        tree.links.new(rl.outputs["Image"], gl.inputs["Image"])
        tree.links.new(gl.outputs["Image"], out.inputs[0])
        sc.compositing_node_group = tree
    except Exception as e:  # older Blender: skip bloom
        print("bloom skipped:", e)


add_bloom(scene)

# --- second scene: aluminium frame + hardware, no printed parts ------------
# Switch with the scene selector (top right). Shares objects with the main scene.
s2 = bpy.data.scenes.new("Frame + hardware")
for cname in ("Frame", "Carriers", "Hardware"):
    s2.collection.children.link(cols[cname])
s2.collection.children.link(studio)                 # lights (+ cameras, floor hidden)
s2.world = world
cd2 = bpy.data.cameras.new("Cam frame")
cd2.lens = 50
cam2 = bpy.data.objects.new("Cam frame", cd2)
cam2.location = centre + Vector((-0.75, -1.0, 0.55)).normalized() * size * 2.1
cam2.rotation_euler = (centre - cam2.location).to_track_quat("-Z", "Y").to_euler()
studio.objects.link(cam2)
s2.camera = cam2
for o in studio.objects:
    o.hide_select = True
s2.render.engine = scene.render.engine
s2.render.resolution_x, s2.render.resolution_y = scene.render.resolution_x, scene.render.resolution_y
s2.view_settings.view_transform = scene.view_settings.view_transform
s2.view_settings.look = scene.view_settings.look
s2.view_settings.exposure = scene.view_settings.exposure
try:
    s2.eevee.use_raytracing = True
except AttributeError:
    pass
add_bloom(s2)

# open the file looking through the camera in rendered shading
for scr in bpy.data.screens:
    for area in scr.areas:
        if area.type == "VIEW_3D":
            for sp in area.spaces:
                if sp.type == "VIEW_3D":
                    sp.shading.type = "RENDERED"
                    sp.shading.color_type = "MATERIAL"     # used if you switch to Solid
                    sp.overlay.show_extras = False         # no camera / light gizmos (Overlays > Extras to show)
                    sp.region_3d.view_perspective = "CAMERA"

bpy.ops.wm.save_as_mainfile(filepath=str(BLEND))
print(f"Saved {BLEND}")

if "--render" in __import__("sys").argv:
    scene.render.filepath = str(ROOT / "build" / "render_window.png")
    bpy.ops.render.render(write_still=True)
    s2.render.filepath = str(ROOT / "build" / "render_frame.png")
    with bpy.context.temp_override(scene=s2):
        bpy.ops.render.render(write_still=True)
