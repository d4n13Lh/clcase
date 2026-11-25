"""Concept D-open assembly: frame + component envelopes, checks and exports.

Run:  uv run python -m cad.assembly
Writes build/case_assembly.step (Fusion), build/case_assembly.glb (Blender)
and build/report.md (cut list, clearances, collisions).
"""

from pathlib import Path

from build123d import Compound, export_gltf, export_step, export_stl

from . import params as P
from .frame import build_frame
from .parts import block, fan
from .printed import coupon_inserts, coupon_sleeves, lay_flat, motherboard_tray

OUT = Path(__file__).resolve().parent.parent / "build"

GREY = (0.55, 0.57, 0.6)
DARK = (0.2, 0.2, 0.22)
GPU_C = (0.1, 0.75, 0.3)


def components():
    c = {}
    board_y = P.TRAY_Y + P.TRAY_T + P.STANDOFF
    board_x0 = P.BOARD_REAR_X - P.BOARD_W

    c["motherboard"] = block("motherboard", (P.BOARD_W, P.BOARD_T, P.BOARD_L),
                             (board_x0, board_y, P.BOARD_Z0), (0.15, 0.3, 0.2))
    c["io_shield"] = block("io_shield", (8, P.IO_H, P.IO_L),
                           (P.BOARD_REAR_X - 8, board_y + P.BOARD_T, P.BOARD_Z0), GREY)

    sx = P.BOARD_REAR_X - P.SOCKET_FROM_REAR
    sz = P.BOARD_Z0 + P.SOCKET_FROM_IO_EDGE
    c["pump"] = block("pump", (P.PUMP_SIZE, P.PUMP_H, P.PUMP_SIZE),
                      (sx - P.PUMP_SIZE / 2, board_y + P.BOARD_T, sz - P.PUMP_SIZE / 2), DARK)

    gpu_y0 = board_y + P.BOARD_T + P.GPU_GAP_TO_BOARD
    gpu_x0 = P.FRAME_D - P.GPU_MAX_L
    c["gpu_envelope"] = block("gpu_envelope", (P.GPU_MAX_L, P.GPU_MAX_T, P.GPU_MAX_H),
                              (gpu_x0, gpu_y0, P.GPU_Z0), GPU_C)
    c["gpu_cable_zone"] = block("gpu_cable_zone", (P.GPU_MAX_L - 40, P.GPU_MAX_T, P.GPU_CABLE_CLEAR),
                                (gpu_x0 + 20, gpu_y0, P.GPU_Z0 + P.GPU_MAX_H), (0.9, 0.6, 0.2))

    # radiator: vertical on the left wall, core outside, fans inside (pull, exhaust left)
    c["radiator"] = block("radiator", (P.RAD_W, P.RAD_T, P.RAD_L),
                          (P.RAD_X0, 0, P.RAD_Z0), GREY)
    pitch = (P.RAD_L - 3 * 120) / 2 + 120
    for i in range(3):
        c[f"rad_fan_{i+1}"] = fan(f"rad_fan_{i+1}", 120, P.FAN120_T, "y",
                                  (P.RAD_X0, P.RAD_T, P.RAD_Z0 + i * pitch))

    # PSU: rear chamber, rear bottom, fan to the left panel
    c["psu"] = block("psu", (P.PSU_L, P.PSU_H, P.PSU_W),
                     (P.PSU_REAR_X - P.PSU_L, P.PROFILE, P.PROFILE), DARK)
    c["psu_cable_zone"] = block("psu_cable_zone", (P.PSU_CABLE_CLEAR, P.PSU_H - 20, P.PSU_W),
                                (P.PSU_REAR_X - P.PSU_L - P.PSU_CABLE_CLEAR, P.PROFILE, P.PROFILE), (0.9, 0.6, 0.2))

    # front intake: 3 x 140 stacked
    for i in range(3):
        c[f"front_fan_{i+1}"] = fan(f"front_fan_{i+1}", P.FAN140, P.FAN140_T, "x",
                                    (0, P.FAN_Y0, P.PROFILE + 5 + i * P.FAN140))
    # floor intake and top exhaust: 2 x 140 each
    for i, x in enumerate((130.0, 270.0)):
        c[f"floor_fan_{i+1}"] = fan(f"floor_fan_{i+1}", P.FAN140, P.FAN140_T, "z", (x, P.FAN_Y0, 2))
        c[f"top_fan_{i+1}"] = fan(f"top_fan_{i+1}", P.FAN140, P.FAN140_T, "z",
                                  (x, P.FAN_Y0, P.FRAME_H - P.PROFILE - P.FAN140_T))
    return c


def overlap(a, b):
    ba, bb = a.bounding_box(), b.bounding_box()
    if (ba.max.X <= bb.min.X or bb.max.X <= ba.min.X or ba.max.Y <= bb.min.Y
            or bb.max.Y <= ba.min.Y or ba.max.Z <= bb.min.Z or bb.max.Z <= ba.min.Z):
        return 0.0
    r = a & b
    return r.volume if r is not None else 0.0


# pairs that touch by design
EXPECTED = {
    frozenset(("motherboard", "io_shield")), frozenset(("motherboard", "pump")),
    frozenset(("gpu_envelope", "gpu_cable_zone")), frozenset(("psu", "psu_cable_zone")),
    frozenset(("io_shield", "pump")),
}


def main():
    OUT.mkdir(exist_ok=True)
    frame, cut = build_frame()
    comps = components()
    tray = motherboard_tray()
    comps.update(tray)

    lines = ["# Assembly report (concept D-open)", "",
             f"Case outer: {P.CASE_D:.0f} × {P.CASE_W:.0f} × {P.CASE_H:.0f} mm (D × W × H), "
             f"≈ {P.CASE_D * P.CASE_W * P.CASE_H / 1e6:.1f} L", "",
             "## 2020 cut list", "", "| Length (mm) | Qty |", "|---|---|"]
    total = 0.0
    for length, qty in sorted(cut.items(), reverse=True):
        lines.append(f"| {length:.1f} | {qty} |")
        total += length * qty
    lines += ["", f"Total: {total / 1000:.2f} m", ""]

    # clearances
    gpu = comps["gpu_envelope"].bounding_box()
    window_gap = P.FRAME_W - gpu.max.Y
    top_fan_z = P.FRAME_H - P.PROFILE - P.FAN140_T
    cable_top = gpu.max.Z + P.GPU_CABLE_CLEAR
    lines += ["## Clearances", "",
              f"- GPU fans to window (frame edge): {window_gap:.1f} mm (min {P.WINDOW_GAP_MIN:.0f})"
              + ("" if window_gap >= P.WINDOW_GAP_MIN else "  **TOO SMALL**"),
              f"- GPU cable zone top to top fans: {top_fan_z - cable_top:.1f} mm",
              f"- Radiator top to top rail: {P.FRAME_H - P.PROFILE - (P.RAD_Z0 + P.RAD_L):.1f} mm",
              f"- Main-chamber fan rows: {P.FRAME_W - P.PROFILE - P.COVER_T - (P.TRAY_Y + P.TRAY_T):.1f} mm wide for 140 mm fans (after post covers)", ""]

    # collisions
    lines += ["## Collisions", ""]
    names = list(comps)
    hits = []
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if frozenset((a, b)) in EXPECTED:
                continue
            v = overlap(comps[a], comps[b])
            if v > 1.0:
                hits.append(f"- {a} × {b}: {v:.0f} mm³")
        for f in frame:
            v = overlap(comps[a], f)
            if v > 1.0:
                hits.append(f"- {a} × {f.label}: {v:.0f} mm³")
    lines += hits or ["None."]

    report = "\n".join(lines) + "\n"
    (OUT / "report.md").write_text(report)
    print(report)

    # print files: printed parts laid flat, plus test coupons
    stl = OUT / "stl"
    stl.mkdir(exist_ok=True)
    for name, part in tray.items():
        # tiles: standoffs up; strips: lap flange up
        export_stl(lay_flat(part, "-y" if "strip" in name else "y"), str(stl / f"{name}.stl"))
    for name, part in {**coupon_inserts(), **coupon_sleeves()}.items():
        export_stl(lay_flat(part, "z"), str(stl / f"{name}.stl"))
    print(f"STL files in {stl}")

    asm = Compound(children=frame + list(comps.values()), label="pc_case_D_open")
    export_step(asm, str(OUT / "case_assembly.step"))
    export_gltf(asm, str(OUT / "case_assembly.glb"), binary=True)
    print(f"Exported {OUT / 'case_assembly.step'} and .glb")


if __name__ == "__main__":
    main()
