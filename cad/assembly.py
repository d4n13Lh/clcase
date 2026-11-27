"""Concept D-open: full case assembly, checks and exports.

Run:  uv run python -m cad.assembly
Writes to build/:
  case_assembly.step   open in Fusion
  case_assembly.glb    open in Blender (or run tools/blender_scene.py)
  report.md            cut list, clearances, collisions, print sizes
  stl/                 every printed part in a flat print orientation
"""

from pathlib import Path

from build123d import Compound, Plane, Pos, Rot, export_gltf, export_step, export_stl, mirror

from . import params as P
from . import brackets, exterior, shell
from .frame import build_frame
from .parts import block, fan, fan_ring, place_min
from .printed import coupon_inserts, coupon_sleeves, motherboard_tray

OUT = Path(__file__).resolve().parent.parent / "build"
BED = 256.0

GREY = (0.55, 0.57, 0.6)
DARK = (0.2, 0.2, 0.22)
GPU_C = (0.75, 0.75, 0.78)
ZONE = (0.9, 0.6, 0.2)


def components():
    """Bought hardware as envelopes."""
    c = {}
    board_y = P.TRAY_Y + P.TRAY_T + P.STANDOFF
    board_x0 = P.BOARD_REAR_X - P.BOARD_W
    c["motherboard"] = block("motherboard", (P.BOARD_W, P.BOARD_T, P.BOARD_L),
                             (board_x0, board_y, P.BOARD_Z0), (0.1, 0.1, 0.1))
    c["io_shield"] = block("io_shield", (8, P.IO_H, P.IO_L),
                           (P.BOARD_REAR_X - 8, board_y + P.BOARD_T, P.BOARD_Z0), GREY)
    sx = P.BOARD_REAR_X - P.SOCKET_FROM_REAR
    sz = P.BOARD_Z0 + P.SOCKET_FROM_IO_EDGE
    c["pump"] = block("pump", (P.PUMP_SIZE, P.PUMP_H, P.PUMP_SIZE),
                      (sx - P.PUMP_SIZE / 2, board_y + P.BOARD_T, sz - P.PUMP_SIZE / 2), DARK)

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

    ry = P.RAD_Y0
    c["radiator"] = block("radiator", (P.RAD_W, P.RAD_T, P.RAD_L), (P.RAD_X0, ry, P.RAD_Z0), GREY)
    pitch = (P.RAD_L - 3 * 120) / 2 + 120
    for i in range(3):
        _fan(c, f"rad_fan_{i+1}", 120, P.FAN120_T, "y", (P.RAD_X0, brackets.RAD_FAN_Y0, P.RAD_Z0 + i * pitch))

    c["psu"] = block("psu", (P.PSU_L, P.PSU_H, P.PSU_W), (P.PSU_REAR_X - P.PSU_L, P.PROFILE, P.PROFILE), DARK)
    c["psu_cable_zone"] = block("psu_cable_zone", (P.PSU_CABLE_CLEAR, P.PSU_H - 20, P.PSU_W),
                                (P.PSU_REAR_X - P.PSU_L - P.PSU_CABLE_CLEAR, P.PROFILE, P.PROFILE), ZONE + (0.25,))

    for i in range(3):
        _fan(c, f"front_fan_{i+1}", P.FAN140, P.FAN140_T, "x",
             (brackets.FRONT_FAN_X0, P.FAN_Y0, P.PROFILE + 5 + i * P.FAN140))
    for i, x in enumerate((130.0, 270.0)):
        _fan(c, f"floor_fan_{i+1}", P.FAN140, P.FAN140_T, "z", (x, shell.SIDE_FAN_Y0, brackets.FLOOR_FAN_Z0))
        _fan(c, f"top_fan_{i+1}", P.FAN140, P.FAN140_T, "z", (x, shell.SIDE_FAN_Y0, brackets.TOP_FAN_Z0))
    return c


def _fan(c, name, size, thick, normal, at):
    c[name] = fan(name, size, thick, normal, at)
    c[f"{name}_ring"] = fan_ring(name, size, thick, normal, at)


def printed_parts(frame):
    parts = {}
    parts.update(motherboard_tray())
    for builder in (exterior.floor_plate, exterior.floor_covers, exterior.base_parts,
                    exterior.top_fan_plate, exterior.top_cover,
                    exterior.front_panel, exterior.left_panel, exterior.window, exterior.rear_panel,
                    shell.psu_supports, shell.gpu_support):
        parts.update(builder())
    parts.update(brackets.brackets())
    parts.update(brackets.inlays())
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
SOFT = {"gpu_space_360", "gpu_cable_zone", "psu_cable_zone", "riser_path_zone"}
EXPECTED = {
    frozenset(("motherboard", "io_shield")), frozenset(("motherboard", "pump")),
    frozenset(("io_shield", "pump")), frozenset(("gpu_now", "gpu_space_360")),
    frozenset(("gpu_now", "gpu_cable_zone")), frozenset(("gpu_space_360", "gpu_cable_zone")),
    frozenset(("psu", "psu_cable_zone")),
    # the cradle and its side liners hold the current card, inside the 4-slot envelope
    frozenset(("gpu_space_360", "gpu_support_cradle")), frozenset(("gpu_space_360", "gpu_support_pad_2")),
    frozenset(("gpu_space_360", "gpu_support_pad_3")),
    frozenset(("gpu_space_360", "gpu_slot_cover_1")),   # blank in bay position 0, only with cards of <= 3 slots
    frozenset(("gpu_cable_zone", "pump")),              # pump envelope generous: cables turn sideways above it
    frozenset(("gpu_space_360", "gpu_support_pad_1")),  # support set for the current (140 mm) card, inside the 150 mm space
    frozenset(("gpu_space_360", "riser_path_zone")),    # the riser runs where a 4-slot card's backplate would be (<= 3 slots)
}

NOT_PRINTED = ("acrylic_window",)            # filters are printed lattices now
# light-line inserts are printed in translucent PETG; standoff caps in neon green


def print_orientation(part):
    """Lay the thinnest dimension on Z."""
    s = part.bounding_box().size
    dims = {"x": s.X, "y": s.Y, "z": s.Z}
    thin = min(dims, key=dims.get)
    if thin == "x":
        part = Rot(Y=90) * part
    elif thin == "y":
        part = Rot(X=90) * part
    return place_min(part, 0, 0, 0)


HULL_EXEMPT = ("foot_", "standoff_cap_")   # meant to stand proud of the outline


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


def main():
    OUT.mkdir(exist_ok=True)
    frame, cut = build_frame()
    comps = components()
    printed = printed_parts(frame)
    hw = shell.hardware()
    outside = hull_check(printed)
    floating = frame_check(frame)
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
              f"- GPU (current card) bottom edge to pump top: {P.GPU_EDGE_Z - P.GPU_NOW[1] - comps['pump'].bounding_box().max.Z:.1f} mm",
              f"- Radiator top to top rail: {P.FRAME_H - P.PROFILE - (P.RAD_Z0 + P.RAD_L):.1f} mm", ""]

    # collisions: everything against everything except frame-frame
    allp = {**comps, **printed, **hw}
    names = list(allp)
    hits = []
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if frozenset((a, b)) in EXPECTED:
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

    # print files
    stl = OUT / "stl"
    stl.mkdir(exist_ok=True)
    for old in stl.glob("*.stl"):
        old.unlink()
    rows, too_big = [], []
    inlay_prints = {}
    for name, part in sorted(printed.items()):
        if name in NOT_PRINTED:
            continue
        if name.startswith(("mesh_front", "mesh_bottom")):   # printed with their tile / plate
            continue
        if name.startswith("bottom_plate"):               # frame + mesh volume, outer (mesh) face on the bed
            slab = printed[name.replace("bottom_plate", "mesh_bottom")]
            whole = part + slab
            mn = whole.bounding_box().min
            shift = Pos(-mn.X, -mn.Y, -mn.Z)
            export_stl(shift * slab, str(stl / f"{name}_mesh_modifier.stl"))
            flat = shift * whole
            s = flat.bounding_box().size
            rows.append(f"| {name} (+ mesh modifier) | {s.X:.0f} × {s.Y:.0f} × {s.Z:.0f} |")
            if max(s.X, s.Y) > BED:
                too_big.append(name)
            export_stl(flat, str(stl / f"{name}.stl"))
            continue
        if name.startswith("mesh_cover_front"):           # tile incl. the mesh volume, mesh face on the bed
            slab = printed[name.replace("mesh_cover_front", "mesh_front")]
            whole = Rot(Y=-90) * (part + slab)
            mn = whole.bounding_box().min
            shift = Pos(-mn.X, -mn.Y, -mn.Z)
            flat = shift * whole
            export_stl(shift * (Rot(Y=-90) * slab), str(stl / f"{name}_mesh_modifier.stl"))
            s = flat.bounding_box().size
            rows.append(f"| {name} (+ mesh modifier) | {s.X:.0f} × {s.Y:.0f} × {s.Z:.0f} |")
            if max(s.X, s.Y) > BED:
                too_big.append(name)
            export_stl(flat, str(stl / f"{name}.stl"))
            continue
        if name.startswith("mesh_inlay"):                 # full printed mesh only in the STL
            size = brackets.inlay_size(name)
            if size not in inlay_prints:
                inlay_prints[size] = brackets.mesh_inlay_print(*size)
            part = inlay_prints[size]
        if name.startswith("bracket_front"):              # fan plate's front face on the bed, supports under the flanges
            flat = place_min(Rot(Y=-90) * part, 0, 0, 0)
        elif name.startswith("bracket_rad"):              # same hat bracket as the front: plate's outer face on the bed
            flat = place_min(Rot(X=90) * part, 0, 0, 0)
        elif name == "gpu_carrier":                       # rear face on the bed, the arm straight up
            flat = place_min(Rot(Y=90) * part, 0, 0, 0)
        elif name.startswith(("floor_plate", "floor_beam", "floor_cover_1", "floor_cover_2", "floor_cover_left", "psu_cradle")):
            flat = place_min(Rot(X=180) * part, 0, 0, 0)  # upside down: ribs / skirt / webs grow up from the flat top
        else:
            flat = print_orientation(part)
        s = flat.bounding_box().size
        rows.append(f"| {name} | {s.X:.0f} × {s.Y:.0f} × {s.Z:.0f} |")
        if max(s.X, s.Y) > BED:
            too_big.append(name)
        export_stl(flat, str(stl / f"{name}.stl"))
    from build123d import Box
    from build123d import Align
    export_stl(Box(64, 64, exterior.FRONT_MESH_T, align=(Align.MIN,) * 3), str(stl / "coupon_mesh.stl"))   # mesh test: 2 mm solid rim
    export_stl(Pos(2, 2, 0) * Box(60, 60, exterior.FRONT_MESH_T, align=(Align.MIN,) * 3), str(stl / "coupon_mesh_modifier.stl"))
    for name, part in {**coupon_inserts(), **coupon_sleeves()}.items():
        export_stl(place_min(part, 0, 0, 0), str(stl / f"{name}.stl"))
    lines += [f"## Printed parts ({len(rows)})", "", "| Part | Print size (mm) |", "|---|---|"] + rows
    lines += ["", "Too big for the bed: " + (", ".join(too_big) if too_big else "none"), ""]

    report = "\n".join(lines) + "\n"
    (OUT / "report.md").write_text(report)
    print(report)

    asm = Compound(children=frame + list(allp.values()), label="pc_case_D_open")
    export_step(asm, str(OUT / "case_assembly.step"))
    export_gltf(asm, str(OUT / "case_assembly.glb"), binary=True)
    print(f"Exported {OUT / 'case_assembly.step'} and .glb, STLs in {stl}")


if __name__ == "__main__":
    main()
