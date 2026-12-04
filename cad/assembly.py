"""Concept D-open: full case assembly, checks and exports.

Run:  uv run python -m cad.assembly
Writes to build/:
  case_assembly.step   open in Fusion
  case_assembly.glb    open in Blender (or run tools/blender_scene.py)
  report.md            cut list, clearances, collisions, hull / frame checks,
                       print sizes and support area per part
  stl/                 every printed part in its print orientation (+ mesh
                       modifier STLs, fit-test coupons)
  front_covers/        the other front cover designs, one GLB each (Blender)
"""

from pathlib import Path

from build123d import Color, Compound, Plane, Pos, Rot, export_gltf, export_step, export_stl, mirror

from . import params as P
from . import board, bom, brackets, cooler, coupons, covers, exterior, shell
from . import printed as printed_mod
from .frame import build_frame
from .parts import block, fan, fan_ring, place_min
from .printed import coupon_inserts, coupon_magnets, coupon_mx_cutouts, coupon_sleeves, motherboard_tray, sled_hardware

OUT = Path(__file__).resolve().parent.parent / "build"
BED = 256.0
BED_Z = 250.0                                 # printable height in Bambu Studio's X1C profile (the spec volume is 256)

GREY = (0.55, 0.57, 0.6)
DARK = (0.2, 0.2, 0.22)
GPU_C = (0.75, 0.75, 0.78)
ZONE = (0.9, 0.6, 0.2)


def components():
    """Bought hardware: the board (cad/board.py) and the AIO (cad/cooler.py) in
    simplified detail; GPU, PSU and fans as envelopes."""
    c = {}
    board_y = P.TRAY_Y + P.TRAY_T + P.STANDOFF
    c.update(board.motherboard())                                 # simplified TUF X670E-Plus, several bodies
    c["io_shield"] = board.io_shield()
    body, elbows = cooler.pump()                                  # Silent Loop 2: block, radiator, tubes
    for name, part, col in (("pump", body, DARK), ("pump_fittings", elbows, DARK)):
        part.label, part.color = name, Color(*col)
        c[name] = part

    gpu_y0 = shell.GPU_BAY_Y0
    gpu_x0 = P.GPU_BRACKET_X - P.GPU_MAX_L
    now_l, now_h, now_t = P.GPU_NOW
    c["gpu_now"] = block("gpu_now", (now_l, now_t, now_h),           # backplate at the bracket's back edge, contacts up
                         (P.GPU_BRACKET_X - now_l, shell.gpu_pcb_y() - P.CEM_BR_T[0], P.GPU_EDGE_Z - now_h), GPU_C)
    c["gpu_space_360"] = block("gpu_space_360", (P.GPU_MAX_L - 1, P.GPU_MAX_T, P.GPU_MAX_H),   # up to the bracket's inner face
                               (gpu_x0, gpu_y0, P.GPU_Z0), (0.3, 0.6, 1.0, 0.12))
    cz_x0 = 140.0                                                  # power connectors: bottom edge, behind the front support
    c["gpu_cable_zone"] = block("gpu_cable_zone", (P.GPU_BRACKET_X - 20 - cz_x0, P.GPU_MAX_T, P.GPU_CABLE_CLEAR),
                                (cz_x0, gpu_y0, P.GPU_Z0 - P.GPU_CABLE_CLEAR), ZONE + (0.25,))

    rad, rad_fit = cooler.radiator()
    for name, part, col in (("radiator", rad, GREY), ("radiator_fittings", rad_fit, DARK)):
        part.label, part.color = name, Color(*col)
        c[name] = part
    for i, t in enumerate(cooler.tubes()):
        t.label, t.color = f"aio_tube_{i + 1}", Color(*DARK)
        c[t.label] = t
    for i in range(3):                                             # side by side over the core, above the tube tank
        _fan(c, f"rad_fan_{i+1}", 120, P.FAN120_T, "y", (P.RAD_X0, brackets.RAD_FAN_Y0, cooler.rad_fan_z0(i)), -1)   # push through the radiator

    c["psu"] = block("psu", (P.PSU_L, P.PSU_H, P.PSU_W), (P.PSU_REAR_X - P.PSU_L, P.PSU_Y0, P.PROFILE), DARK)
    c["psu_cable_zone"] = block("psu_cable_zone", (P.PSU_CABLE_CLEAR, P.PSU_H - 20, P.PSU_W),
                                (P.PSU_REAR_X - P.PSU_L - P.PSU_CABLE_CLEAR, P.PSU_Y0, P.PROFILE), ZONE + (0.25,))
    c["psu_max_zone"] = block("psu_max_zone", (P.PSU_MAX_L, P.PSU_H, P.PSU_W),      # the longest PSU the bay must take
                              (P.PSU_REAR_X - P.PSU_MAX_L, P.PSU_Y0, P.PROFILE), ZONE + (0.15,))

    for i in range(3):
        _fan(c, f"front_fan_{i+1}", P.FAN140, P.FAN140_T, "x",
             (brackets.FRONT_FAN_X0, P.FAN_Y0, P.PROFILE + 5 + i * P.FAN140))
    for i, (xf, xt) in enumerate(zip(brackets.FLOOR_FAN_X0, brackets.TOP_FAN_X0)):
        _fan(c, f"floor_fan_{i+1}", P.FAN140, P.FAN140_T, "z", (xf, shell.SIDE_FAN_Y0, brackets.FLOOR_FAN_Z0))   # in, blowing up
        _fan(c, f"top_fan_{i+1}", P.FAN140, P.FAN140_T, "z", (xt, shell.SIDE_FAN_Y0, brackets.TOP_FAN_Z0))       # out, blowing up
    return c


def _fan(c, name, size, thick, normal, at, outlet=1):
    c[name] = fan(name, size, thick, normal, at, outlet)
    c[f"{name}_ring"] = fan_ring(name, size, thick, normal, at)


def printed_parts(frame):
    parts = {}
    parts.update(motherboard_tray())
    for builder in (exterior.floor_plate, exterior.floor_covers, exterior.base_parts,
                    exterior.top_fan_plate, exterior.top_cover,
                    exterior.front_plate, covers.front_cover, exterior.left_panel, exterior.grip, exterior.window, exterior.rear_panel,
                    shell.psu_supports, shell.gpu_rest, shell.cable_board):
        parts.update(builder())
    parts.update(brackets.brackets())
    parts.update(shell.rail_covers())
    parts.update(shell.sleeves(frame))
    return parts


def bbox_overlap(a, b):
    ba, bb = a.bounding_box(), b.bounding_box()
    return not (ba.max.X <= bb.min.X + 0.01 or bb.max.X <= ba.min.X + 0.01
                or ba.max.Y <= bb.min.Y + 0.01 or bb.max.Y <= ba.min.Y + 0.01
                or ba.max.Z <= bb.min.Z + 0.01 or bb.max.Z <= ba.min.Z + 0.01)


def overlap(a, b):
    if not bbox_overlap(a, b):
        return 0.0
    r = a & b
    return r.volume if r is not None else 0.0


# envelopes and keep-out zones: only checked against real parts
SOFT = {"gpu_space_360", "gpu_cable_zone", "psu_cable_zone", "psu_max_zone", "riser_path_zone"}
BOARD_GROUP = ("motherboard", "io_shield", "pump")   # the board's bodies, its I/O and the pump on it: not checked against each other
EXPECTED = {
    frozenset(("riser_male", "motherboard_metal")),      # the riser plugs into the board's x16 slot
    frozenset(("riser_male", "motherboard_trim")),       # ... next to its latch
    # the board's I/O cover (34 mm tall, estimate) ends at the bottom corner of the
    # 4-slot 150 mm card space and the rear end of the cable zone: see Clearances
    frozenset(("gpu_space_360", "motherboard_heatsinks")), frozenset(("gpu_cable_zone", "motherboard_heatsinks")),
    frozenset(("gpu_cable_zone", "motherboard_trim")),
    frozenset(("gpu_now", "gpu_space_360")),
    frozenset(("gpu_now", "gpu_cable_zone")), frozenset(("gpu_space_360", "gpu_cable_zone")),
    frozenset(("psu", "psu_cable_zone")),
    frozenset(("psu", "psu_max_zone")), frozenset(("psu_cable_zone", "psu_max_zone")),   # the current PSU and its cables inside the longest one
    # the cradle and its side liners hold the current card, inside the 4-slot envelope
    # the GPU rest's saddle and liner carry the current card's bottom edge, inside the 150 mm space; its arm
    # crosses the cable space under the card near the front (the power plugs sit further back on most cards)
    frozenset(("gpu_space_360", "gpu_rest_saddle")), frozenset(("gpu_space_360", "gpu_rest_liner")),
    frozenset(("gpu_cable_zone", "gpu_rest")), frozenset(("gpu_cable_zone", "gpu_rest_saddle")),
    frozenset(("gpu_space_360", "gpu_slot_cover_1")),   # blank in bay position 0, only with cards of <= 3 slots
    frozenset(("gpu_cable_zone", "pump")),              # GPU power cables turn sideways above the pump
    frozenset(("radiator", "radiator_fittings")),       # fittings sit on the tube tank
    frozenset(("gpu_space_360", "riser_path_zone")),    # the riser runs where a 4-slot card's backplate would be (<= 3 slots)
}

NOT_PRINTED = ("acrylic_window",)            # filters are printed lattices now
# light-line inserts are printed in translucent PETG

# Print orientation (STL export). Printed parts are mirrored by to_world first,
# so "which face is down" is chosen by geometry, not by the design's y sign.
STAND_X = ("left_panel_", "window_bezel_")   # stand on the front / rear edge: layer lines run like the front cover's
OUTER_DOWN = ("top_cover_", "gpu_rest_saddle")   # flat on the outer (top) face
SUPPORT_WARN = 30.0                          # cm²: listed in the report


def support_area(flat):
    """cm² of faces pointing down steeper than 45° above the bed (need support)."""
    import numpy as np
    verts, tris = flat.tessellate(0.3)
    if not tris:
        return 0.0
    v = np.array([(q.X, q.Y, q.Z) for q in verts])
    t = np.array(tris)
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    cr = np.cross(b - a, c - a)
    n = np.linalg.norm(cr, axis=1)
    nz = cr[:, 2] / np.maximum(n, 1e-12)
    zmin = np.minimum(np.minimum(a[:, 2], b[:, 2]), c[:, 2])
    down = (nz < -0.707) & (zmin > v[:, 2].min() + 0.3)
    return float(n[down].sum() / 2 / 100)


def print_orientation(name, part):
    """(flat part, support cm², rotation): side panels stand on an x end, top covers lie
    on their outer face, everything else lies flat on whichever of its two
    large faces needs less support."""
    if name.startswith(STAND_X):
        options = [Rot(Y=-90), Rot(Y=90)]                     # x-min / x-max end on the bed
    elif name.startswith(OUTER_DOWN):
        options = [Rot(X=180)]
    else:
        s = part.bounding_box().size
        thin = min((s.X, "x"), (s.Y, "y"), (s.Z, "z"))[1]
        options = {"x": [Rot(Y=90), Rot(Y=-90)], "y": [Rot(X=90), Rot(X=-90)], "z": [Rot(), Rot(X=180)]}[thin]
    best = None
    for r in options:
        flat = place_min(r * part, 0, 0, 0)
        a = support_area(flat)
        if best is None or a < best[1] - 0.5:
            best = (flat, a, r)
    return best


def bezel_pair(p1, p3, gap=11.0, pitch=25.0):
    """The two bottom window-bezel pieces stand on their front / rear end; their
    bottom bands (190 mm tall, 3.5-8 mm thin fins in print) stand back to back,
    joined by breakaway ties (1 x 0.6 mm) every 25 mm. The gap clears the snap pegs."""
    from build123d import Align, Box
    big = Pos(0, 0, 30) * Box(2000, 2000, 2000, align=(Align.CENTER, Align.CENTER, Align.MIN))
    f1 = place_min(Rot(Y=-90) * p1, 0, 0, 0)                  # front end on the bed
    f3 = place_min(Rot(Z=180) * (Rot(Y=90) * p3), 0, 0, 0)    # rear end on the bed, turned back to back
    b1, b3 = (f1 & big).bounding_box(), (f3 & big).bounding_box()
    f3 = Pos(b1.max.X - b3.max.X, b1.max.Y + gap - b3.min.Y, 0) * f3
    pair = f1 + f3
    for xc in (b1.max.X - 4.0, b1.min.X + 6.0):              # bottom rim / band of the fin
        z = 35.0
        while z < b1.max.Z - 5:
            pair += Pos(xc, b1.max.Y - 0.4, z) * Box(1.0, gap + 0.8, 0.6, align=(Align.CENTER, Align.MIN, Align.MIN))
            z += pitch
    return pair


HULL_EXEMPT = ("foot_", "light_power_button", "power_button")   # meant to stand proud of the outline


def button_check(printed, hw, design=None):
    """Power button (design coordinates) of a front cover design (default the
    built-in one; `printed` holds its parts): moves the plunger in the model to
    check its rest seat, free travel and retention, checks the tail on the
    stem and that the light openings sit inside the island and the flange."""
    E = exterior
    shape = covers.COVER_DESIGNS[design or covers.FRONT_COVER].button
    core = printed["light_power_button" if "light_power_button" in printed else "power_button"]
    plunger = core + printed["power_button_sleeve"] if "power_button_sleeve" in printed else core
    ret = printed["button_retainer"]
    cover = [p for n, p in printed.items() if n.startswith("front_cover_") and bbox_overlap(p, plunger)]

    def hit(dx, parts):
        moved = Pos(dx, 0, 0) * plunger
        return sum(overlap(moved, p) for p in parts)

    seated = hit(-0.05, cover) > 0.01 and hit(0, cover + [ret]) < 0.01
    free = hit(E.BUTTON_TRAVEL - 0.05, cover + [ret]) < 0.01
    captive = hit(E.BUTTON_TRAVEL + 0.1, [ret]) > 0.01
    on_stem = abs(core.bounding_box().max.X - hw["power_switch"].bounding_box().min.X) < 0.01
    from build123d import Vector
    yf, zc = E.button_centre()
    holes = [(yf, zc, E.TAIL_HOLE_D / 2)] + [(yf, zc + s * E.LED_DZ, E.LED_D / 2 + 0.1) for s in (-1, 1)]
    screws = [(y, z, 2.05) for y, z in E.button_screws(shape)]               # the retainer's countersunk M2 heads

    def ok(b):
        return "ok" if b else "**FAIL**"

    def margin(outline, y, z, r):                         # how far a circle (y, z, r) lies inside an outline face
        f = outline.face()
        p = Vector(y, z, 0)
        d = f.outer_wire().distance_to(p)
        return (d if f.is_inside(p) else -d) - r

    m_screws = min((margin(shape.island(-1.2), *q) for q in screws), default=None)
    if shape.windows:                                     # the LEDs light fixed windows; the tail runs in the flange pocket
        m_led = min(max(margin(w(0), *q) for w in shape.windows) for q in holes[1:])
        m_tail = margin(shape.plunger(shape.grow + E.GUIDE_CLEAR), *holes[0])
        light = (f"LED openings in the plate's front face {m_led:.1f} mm inside the lit windows (min 0.3): {ok(m_led >= 0.3)}; "
                 f"tail opening {m_tail:.1f} mm inside the flange pocket: {ok(m_tail >= 0)}")
    else:
        m_island = min(margin(shape.island(0), *q) for q in holes)
        m_flange = min(margin(shape.plunger(shape.grow), *q) for q in holes[1:])
        light = (f"Light / tail openings in the plate's front face {m_island:.1f} mm inside the island (min 3): {ok(m_island >= 3)}; "
                 f"LED windows {m_flange:.1f} mm inside the plunger's flange: {ok(m_flange >= 0)}")
    click, bottom = E.MX_PRETRAVEL - E.MX_PRELOAD, E.MX_TRAVEL - E.MX_PRELOAD
    play = (E.TAIL_HOLE_D - E.TAIL_D) / 2                 # the tail in the plate's hole: the only fit between cover and plate
    housing = (E.MX_MOUNT_X - E.MX_HOUSING_H) - (E.X_TAIL_END + E.PLUNGER_PROUD)   # tail end to the housing at the finger stop

    rest = (f"pressed in {E.MX_PRELOAD:.1f} mm" if E.MX_PRELOAD > 0
            else "just touching it (no press: the click resets, T05)")
    front = E.PLUNGER_PROUD - click
    front = f"front still {front:.1f} mm proud" if front >= 0 else f"front {-front:.1f} mm below the island face, as in T05"
    spring = []
    if shape.spring:                                      # return spring: lengths at rest, at the finger stop, at the retainer
        l_rest = E.X_RETAINER - (E.X_FLANGE_BACK - E.SPRING_GROOVE)
        l_stop, l_min = l_rest - E.PLUNGER_PROUD, l_rest - E.BUTTON_TRAVEL
        spring = [f"- Return spring (wire {E.SPRING_WIRE:.1f}, outer {E.SPRING_OD:.1f}, free {E.SPRING_L0:.0f} mm): "
                  f"{l_rest:.1f} mm at rest (holds the button on its seat: {ok(l_rest < E.SPRING_L0)}), {l_stop:.1f} at the "
                  f"finger stop, {l_min:.1f} at the retainer with the cover off (solid <= {E.SPRING_SOLID:.0f}: "
                  f"{ok(l_min > E.SPRING_SOLID)})"]
    return ["## Power button", "",
            f"- Plunger {E.PLUNGER_PROUD:.1f} mm proud of the island; its tail rests on the MX switch's stem, {rest}: {ok(on_stem)}",
            f"- Clicks after {click:.1f} mm ({front}); the switch bottoms out at {bottom:.1f} mm; the flange would reach the "
            f"retainer at {E.BUTTON_TRAVEL:.1f} mm",
            f"- Seated on its taper at rest: {ok(seated)}; free over the whole travel: {ok(free)}; held by the retainer "
            f"with the cover off: {ok(captive)}",
            f"- {light}; " + (f"retainer screw heads {m_screws:.1f} mm inside the retainer: {ok(m_screws >= 0)}" if screws
                              else "retainer cap, friction fit (no screws)" if shape.plug else "retainer glued (no screws)"),
            f"- Lateral play: the tail has {play:.1f} mm all round in the plate's hole (cover on its rim: {E.PLATE_GAP:.1f} mm + "
            f"print error, min 1): {ok(play >= 1.0)}; at the finger stop its end is still {housing:.1f} mm in front of the "
            f"switch housing (min 0.3): {ok(housing >= 0.3)}",
            f"- Switch measured: stem tip {E.MX_STEM_H:.1f} mm above the mounting face, housing {E.MX_HOUSING_H:.1f} mm",
            *spring, ""]


def hull_check(printed):
    """Every printed part (and the acrylic) must stay inside the faceted hull."""
    h = exterior.hull()
    hb = h.bounding_box()
    out = []
    for name, part in printed.items():
        if name.startswith(HULL_EXEMPT):
            continue
        b = part.bounding_box()
        m = 30.0                                  # deep inside: cannot cross the chamfers
        if (b.min.X > hb.min.X + m and b.max.X < hb.max.X - m and b.min.Y > hb.min.Y + m
                and b.max.Y < hb.max.Y - m and b.min.Z > hb.min.Z + m and b.max.Z < hb.max.Z - m):
            continue
        r = part - h
        v = r.volume if r is not None else 0.0
        if v > 1.0:
            out.append(f"- {name}: {v:.0f} mm³ outside")
    return out


def frame_check(frame):
    """Every 2020 member must touch at least two others (no floating members)."""
    def touch(a, b, tol=0.05):
        ba, bb = a.bounding_box(), b.bounding_box()
        return (ba.min.X <= bb.max.X + tol and bb.min.X <= ba.max.X + tol and
                ba.min.Y <= bb.max.Y + tol and bb.min.Y <= ba.max.Y + tol and
                ba.min.Z <= bb.max.Z + tol and bb.min.Z <= ba.max.Z + tol)
    out = []
    for f in frame:
        n = sum(1 for g in frame if g is not f and touch(f, g))
        if n < 2:
            out.append(f"- {f.label}: touches {n} member(s)")
    return out


def to_world(part):
    """Design coordinates -> real handedness.

    The modules are written with Y measured from the case's left (rear-chamber
    side) to the window. With +X to the rear and +Z up that is a left-handed
    frame, so mirror about the frame's mid-width plane: in the exported model
    the window is on the case's right, as planned (y' = FRAME_W - y)."""
    m = Pos(0, P.FRAME_W, 0) * mirror(part, Plane.XZ)
    m.label, m.color = part.label, part.color
    return m


COVER_PARTS = ("front_cover_", "light_power_button", "power_button", "button_retainer", "light_button")


def cover_variants(printed):
    """{design: its front cover parts (design coordinates)}: the built-in one
    from `printed`, the others built."""
    return {name: ({n: p for n, p in printed.items() if n.startswith(COVER_PARTS)} if name == covers.FRONT_COVER
                   else covers.front_cover(name)) for name in covers.COVER_DESIGNS}


def cover_designs(variants):
    """Front cover designs for the Blender scene (tools/blender_scene.py): every
    design except the one built into the case goes into build/front_covers/
    <design>.glb (its tiles and button parts, named front_cover_<design>_N /
    <part>_<design>, in place), with designs.json naming the built-in one."""
    import json
    d = OUT / "front_covers"
    d.mkdir(exist_ok=True)
    for old in d.glob("*.glb"):
        old.unlink()
    for name, parts in variants.items():
        if name == covers.FRONT_COVER:
            continue
        tiles = []
        for n, p in parts.items():
            q = to_world(p)
            q.label = n.replace("front_cover_", f"front_cover_{name}_") if n.startswith("front_cover_") else f"{n}_{name}"
            tiles.append(q)
        export_gltf(Compound(children=tiles, label=f"front_cover_{name}"), str(d / f"{name}.glb"), binary=True)
    (d / "designs.json").write_text(json.dumps({"selected": covers.FRONT_COVER, "shown": covers.SHOWN_COVER,
                                                "designs": list(covers.COVER_DESIGNS)}, indent=1) + "\n")


def cover_table(variants, hw):
    """Report: the front cover designs side by side. Open = share of the fans'
    openings in the front plate left open by the cover (averaged through its
    depth); tiles in their print orientation; button = the power button checks."""
    from functools import reduce
    zone = reduce(lambda a, b: a + b, [shell.cyl("x", ((exterior.X_F + exterior.COVER_BACK) / 2, exterior.FAN_YC, zc), P.FAN140 / 2 - 4,
                                           exterior.FIN_DEPTH) for zc in brackets.FRONT_ZC])
    lines = ["## Front cover designs", "",
             f"Built in: **{covers.FRONT_COVER}**. The others are in build/front_covers/ (Blender: Case > Front cover). "
             "Open = the fans' openings left open by the cover.", "",
             "| Design | Open over the fans | Biggest tile (mm) | Support (cm², all tiles) | Power button |", "|---|---|---|---|---|"]
    for name, parts in variants.items():
        tiles = {n: p for n, p in parts.items() if n.startswith("front_cover_")}
        solid = sum(overlap(p, zone) for p in tiles.values())
        sizes, support = [], 0.0
        for n, p in tiles.items():
            flat, a, _ = print_orientation(n, to_world(p))
            sizes.append(flat.bounding_box().size)
            support += a
        big = max(sizes, key=lambda s: s.X * s.Y)
        fails = [ln for ln in button_check(parts, hw, name) if "**FAIL**" in ln]
        lines.append(f"| {name} | {100 * (1 - solid / zone.volume):.0f} % | {big.X:.0f} × {big.Y:.0f} × {big.Z:.0f} "
                     f"| {support:.0f} | {'ok' if not fails else 'FAIL: ' + '; '.join(f.lstrip('- ') for f in fails)} |")
    return lines + [""]


def main():
    OUT.mkdir(exist_ok=True)
    frame, cut = build_frame()
    comps = components()
    printed = printed_parts(frame)
    hw = shell.hardware()
    hw.update(sled_hardware())
    outside = hull_check(printed)
    floating = frame_check(frame)
    button = button_check(printed, hw)
    variants = cover_variants(printed)
    cover_lines = cover_table(variants, hw)
    cut_coupons = coupons.cut_coupons(printed)                  # design coordinates, exported after the parts
    bill, bill_rows, _ = bom.build(printed, frame, cut)          # BOM.md, written after the export (print sizes)
    bill_check = bom.bom_check(bill, hw)
    frame = [to_world(f) for f in frame]
    comps, printed, hw = ({k: to_world(v) for k, v in d.items()} for d in (comps, printed, hw))

    lines = ["# Assembly report (concept D-open)", "",
             f"Case outer: {P.CASE_D:.0f} × {P.CASE_W:.0f} × {P.CASE_H:.0f} mm (D × W × H), "
             f"≈ {P.CASE_D * P.CASE_W * P.CASE_H / 1e6:.1f} L", "",
             "## 2020 cut list", "", "| Length (mm) | Qty |", "|---|---|"]
    total = 0.0
    for length, qty in sorted(cut.items(), reverse=True):
        lines.append(f"| {length:.1f} | {qty} |")
        total += length * qty
    lines += ["", f"Total: {total / 1000:.2f} m", ""]

    gpu = comps["gpu_space_360"].bounding_box()       # world coords: window frame face at y = 0
    gpu_gap = gpu.min.Y
    lines += ["## Clearances", "",
              f"- GPU (360 mm space) fans to window frame face: {gpu_gap:.1f} mm (min {P.WINDOW_GAP_MIN:.0f})",
              f"- GPU riser arm to top fans: {brackets.TOP_FAN_Z0 - exterior.GPU_ARM[2]:.1f} mm",
              f"- PSU: {P.PSU_Y0:.1f} mm of air for its fan behind the left panel; cable channel to the sled's ribs "
              f"{P.TRAY_Y - printed_mod.RIB_D_PSU - (P.PSU_Y0 + P.PSU_H):.1f} mm (CPU power route behind the sled)",
              f"- GPU (current card) bottom edge to pump top: {P.GPU_EDGE_Z - P.GPU_NOW[1] - comps['pump'].bounding_box().max.Z:.1f} mm",
              f"- Radiator top to top rail: {P.FRAME_H - P.PROFILE - (P.RAD_Z0 + P.RAD_L):.1f} mm",
              "- AIO tubes: " + ", ".join(f"{L:.0f}" for L in cooler.tube_lengths()) + f" mm of the {P.AIO_TUBE_L:.0f} mm tubes "
              "(routed from photos; check the fittings' positions on the real cooler)",
              f"- Board I/O cover (top {board.H_IO:.0f} mm above the board, estimate) to the current card's bottom edge: "
              f"{P.GPU_EDGE_Z - P.GPU_NOW[1] - (P.BOARD_Z0 + board.IO_COVER_W):.1f} mm; a 4-slot card 150 mm tall would "
              f"overlap it by {board.SURF_Y + board.H_IO - shell.GPU_BAY_Y0:.0f} mm at its bracket end",
              f"- Sled: {printed_mod.SLED_Z1 - printed_mod.SLED_Z0:.0f} mm tall in a {P.FRAME_H - 2 * P.PROFILE:.0f} mm window opening; "
              f"lifted {printed_mod.SLED_LIFT:.0f} mm it clears the floor fans by {printed_mod.SLED_Z0 + printed_mod.SLED_LIFT - P.FAN140_T:.0f} "
              f"and the top fans by {brackets.TOP_FAN_Z0 - printed_mod.SLED_Z1 - printed_mod.SLED_LIFT:.0f} mm (path: tools/sled_path.py)", ""]

    # collisions: everything against everything except frame-frame
    allp = {**comps, **printed, **hw}
    names = list(allp)
    hits = []
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if frozenset((a, b)) in EXPECTED or (a.startswith(BOARD_GROUP) and b.startswith(BOARD_GROUP)):
                continue
            v = overlap(allp[a], allp[b])
            if v > 1.0:
                hits.append(f"- {a} × {b}: {v:.0f} mm³")
        if a in SOFT:
            continue
        for f in frame:
            v = overlap(allp[a], f)
            if v > 1.0:
                hits.append(f"- {a} × {f.label}: {v:.0f} mm³")
    lines += ["## Collisions", ""] + (hits or ["None."]) + [""]
    lines += ["## Outside the hull", ""] + (outside or ["None."]) + [""]
    lines += ["## Frame members touching fewer than 2 others", ""] + (floating or ["None."]) + [""]
    lines += button
    lines += cover_lines
    lines += bill_check

    # print files
    stl = OUT / "stl"
    stl.mkdir(exist_ok=True)
    for old in stl.glob("*.stl"):
        old.unlink()
    rows, too_big, supported = [], [], []
    sizes = {}                                            # print size per exported part (BOM.md)
    rots = {}                                             # print rotation per part (the cut coupons use them)

    def emit(name, flat, label=None, mesh=False, extra=()):
        """extra: bodies printed with the part (overlapping, merged by the slicer)."""
        s = flat.bounding_box().size
        sizes[name] = s
        a = None if mesh else support_area(flat)
        rows.append(f"| {label or name} | {s.X:.0f} × {s.Y:.0f} × {s.Z:.0f} | {'mesh' if a is None else f'{a:.0f}'} |")
        if max(s.X, s.Y) > BED or s.Z > BED_Z + 0.01:
            too_big.append(name)
        if a is not None and a > SUPPORT_WARN:
            supported.append(f"{name} ({a:.0f})")
        export_stl(Compound(children=[flat, *extra]) if extra else flat, str(stl / f"{name}.stl"))

    for name, part in sorted(printed.items()):
        if name in NOT_PRINTED:
            continue
        if name.startswith(("mesh_front", "mesh_bottom", "mesh_top")):   # printed with their tile / plate / cover
            continue
        if name in ("window_bezel_3", "power_button_sleeve"):   # printed with window_bezel_1 / the plunger
            continue
        if name == "light_power_button":                  # front face on the bed; core + black sleeve, 2 materials
            r = rots[name] = Rot(Y=-90)
            sleeve = printed["power_button_sleeve"]
            whole = r * (part + sleeve)
            mn = whole.bounding_box().min
            shift = Pos(-mn.X, -mn.Y, -mn.Z)
            emit(name, shift * whole, "light_power_button (+ power_button_sleeve: 2 materials, front face down)")
            export_stl(shift * (r * part), str(stl / f"{name}.stl"))            # the core alone (emit wrote both)
            export_stl(shift * (r * sleeve), str(stl / "power_button_sleeve.stl"))
            continue
        if name == "window_bezel_1":
            rots[name] = Rot(Y=-90)                           # as bezel_pair stands it
            emit("window_bezel_bottom_pair", bezel_pair(part, printed["window_bezel_3"]),
                 "window_bezel_bottom_pair (window_bezel_1 + 3, back to back, breakaway ties)")
            continue
        if name.startswith("bottom_plate"):               # frame + mesh volume, outer (mesh) face on the bed
            slab = printed[name.replace("bottom_plate", "mesh_bottom")]
            whole = part + slab
            rots[name] = Rot()
            mn = whole.bounding_box().min
            shift = Pos(-mn.X, -mn.Y, -mn.Z)
            export_stl(shift * slab, str(stl / f"{name}_mesh_modifier.stl"))
            emit(name, shift * whole, f"{name} (+ mesh modifier)")
            continue
        if name.startswith("mesh_cover_front"):           # tile incl. the mesh volume, mesh face on the bed
            slab = printed[name.replace("mesh_cover_front", "mesh_front")]
            rots[name] = Rot(Y=-90)
            whole = Rot(Y=-90) * (part + slab)
            mn = whole.bounding_box().min
            shift = Pos(-mn.X, -mn.Y, -mn.Z)
            export_stl(shift * (Rot(Y=-90) * slab), str(stl / f"{name}_mesh_modifier.stl"))
            emit(name, shift * whole, f"{name} (+ mesh modifier)")
            continue
        if name.startswith("top_cover_"):                 # outer face on the bed, mesh bars printed into it
            seam = exterior.TOP_SEAM_X
            lo, hi = (-1e4, seam) if name.endswith("_1") else (seam, 1e4)
            r = rots[name] = Rot(X=180)
            mn = (r * part).bounding_box().min
            shift = Pos(-mn.X, -mn.Y, -mn.Z)
            bars = [shift * (r * to_world(b)) for b in exterior.top_mesh_bars(lo, hi)]
            emit(name, shift * (r * part), f"{name} (+ mesh bars; support without them)", extra=bars)
            continue
        if name.startswith("bracket_front"):              # fan plate's front face on the bed, supports under the flanges
            r = Rot(Y=-90)
        elif name.startswith("bracket_rad"):              # radiator variant of the hat bracket: plate's outer face on the bed
            r = Rot(X=90)
        elif name == "gpu_carrier":                       # rear face on the bed, the arm straight up
            r = Rot(Y=90)
        elif name.startswith(("floor_plate", "floor_beam", "floor_cover_1", "floor_cover_2", "floor_cover_left")):
            r = Rot(X=180)                                # upside down: ribs / skirt / webs grow up from the flat top
        else:
            r = print_orientation(name, part)[2]
        rots[name] = r
        emit(name, place_min(r * part, 0, 0, 0))
    # fit-test coupons (not part of the case): front mesh (+ modifier), insert holes, profile sleeves
    from build123d import Align, Box
    export_stl(Box(64, 64, exterior.FRONT_MESH_T, align=(Align.MIN,) * 3), str(stl / "coupon_mesh.stl"))
    export_stl(Box(64, 64, exterior.FRONT_MESH_T, align=(Align.MIN,) * 3), str(stl / "coupon_mesh_modifier.stl"))   # mesh to the edges, as on the tiles
    crow = [("coupon_mesh (+ modifier)", 1, Box(64, 64, exterior.FRONT_MESH_T).bounding_box().size)]
    for name, part in {**coupon_inserts(), **coupon_sleeves(), **coupon_mx_cutouts(), **coupon_magnets()}.items():
        flat = place_min(part, 0, 0, 0)
        export_stl(flat, str(stl / f"{name}.stl"))
        crow.append((name, 1, flat.bounding_box().size))
    for name, pieces in cut_coupons.items():              # cut from the parts, each piece printed like its part
        bodies, x = [], 0.0
        for rot, part, extra in pieces:
            r = rots[rot] if isinstance(rot, str) else rot
            body = r * to_world(part)
            ex = [r * to_world(e) for e in extra]
            mn = (Compound(children=[body, *ex]) if ex else body).bounding_box().min
            shift = Pos(x - mn.X, -mn.Y, -mn.Z)
            body, ex = shift * body, [shift * e for e in ex]
            bodies += [body, *ex]
            x = Compound(children=bodies).bounding_box().max.X + 5.0      # pieces side by side, 5 mm apart
        flat = Compound(children=bodies)
        export_stl(flat, str(stl / f"{name}.stl"))
        crow.append((name, len(pieces), flat.bounding_box().size))
    ctoo = [n for n, _, s in crow if max(s.X, s.Y) > BED or s.Z > BED_Z + 0.01]
    lines += [f"## Printed parts ({len(rows)})", "",
              "Support = faces pointing down steeper than 45° above the bed, in the exported orientation.", "",
              "| Part | Print size (mm) | Support (cm²) |", "|---|---|---|"] + rows
    lines += ["", "Too big for the printer: " + (", ".join(too_big) if too_big else "none"),
              f"Over {SUPPORT_WARN:.0f} cm² of support: " + (", ".join(supported) if supported else "none"), ""]
    lines += ["## Test coupons", "", "Not part of the case; see TESTPRINTS.md. Cut coupons print like the part they come from.", "",
              "| Coupon | Pieces | Print size (mm) |", "|---|---|---|"]
    lines += [f"| {n} | {k} | {s.X:.0f} × {s.Y:.0f} × {s.Z:.0f} |" for n, k, s in sorted(crow)]
    lines += ["", "Too big for the printer: " + (", ".join(ctoo) if ctoo else "none"), ""]

    report = "\n".join(lines) + "\n"
    bom.write(OUT.parent / "BOM.md", bill, bill_rows, None, printed, sizes)
    (OUT / "report.md").write_text(report)
    print(report)

    asm = Compound(children=frame + list(allp.values()), label="pc_case_D_open")
    export_step(asm, str(OUT / "case_assembly.step"))
    export_gltf(asm, str(OUT / "case_assembly.glb"), binary=True)
    cover_designs(variants)
    print(f"Exported {OUT / 'case_assembly.step'} and .glb, STLs in {stl}")
    blender_scene()


def blender_scene():
    """Refresh the Blender review scene (build/case.blend, tools/blender_scene.py)
    from the fresh export, so it always matches the model. Skipped when Blender
    is not installed or with --no-blender."""
    import shutil
    import subprocess
    import sys
    exe = shutil.which("blender")
    if "--no-blender" in sys.argv or exe is None:
        print("build/case.blend not refreshed" + ("" if exe else " (Blender not found)"))
        return
    r = subprocess.run([exe, "-b", "--python", str(OUT.parent / "tools" / "blender_scene.py")], capture_output=True, text=True)
    if r.returncode != 0 or not (OUT / "case.blend").exists():
        print(f"Blender scene failed (exit {r.returncode}):\n{r.stdout[-3000:]}\n{r.stderr[-3000:]}")
    else:
        print(f"Refreshed {OUT / 'case.blend'}")


if __name__ == "__main__":
    main()
