"""Bill of materials, generated from the model: cad/assembly.py writes BOM.md.

Every count comes from the constants and geometry that place the holes,
pockets and parts, so a change in the model changes the BOM. bom_check()
(report.md) lists modelled hardware that has no BOM line, and modelled
counts that differ from the BOM.

Screw lengths into the frame: the clamp (material under the head) + 4 to
5.5 mm into a drop-in T-nut; the 2020 slot is about 6 mm deep from the face.
"""

from collections import defaultdict

from . import brackets as BR
from . import exterior as E
from . import params as P
from . import printed as PR
from . import shell

S = P.PROFILE
M5_LENGTHS = (6, 8, 10, 12, 14, 16, 20, 25, 30, 35, 40)
DENSITY = {"PETG-CF black": 1.30, "PETG black": 1.27, "PETG neon green": 1.27, "PETG translucent green": 1.27, "TPU black": 1.21}
MESH_FILL = 0.35          # the printed-in dust meshes are sparse infill: gyroid 35 % (T03)
BOSS = P.PANEL_REAR + P.FRAME_D - (P.TRAY_POST_REAR_X + S)    # rear plates on a boss onto post_tray_rear / the PSU rail


def m5_len(clamp):
    fits = [L for L in M5_LENGTHS if clamp + 4.0 <= L <= clamp + 5.5]
    return fits[0] if fits else min(L for L in M5_LENGTHS if L >= clamp + 4.0)


class Bom:
    """Lines grouped by section; a line is (item, unit, where[(text, qty, model prefix, modelled count)], note)."""

    def __init__(self):
        self.sections = defaultdict(dict)

    def add(self, section, item, qty, where, model=None, modelled=None, unit="", note=""):
        line = self.sections[section].setdefault(item, {"unit": unit, "where": [], "note": ""})
        line["where"].append((where, qty, model, modelled))
        if note:
            line["note"] = note

    @staticmethod
    def qty(line):
        return sum(q for _, q, _, _ in line["where"])


def _frame_joints(frame):
    """Profile ends that butt against another member: each needs an M5 tap and a joint screw."""
    def axis(f):
        s = f.bounding_box().size
        return max((s.X, "X"), (s.Y, "Y"), (s.Z, "Z"))[1]
    ends = []
    for f in frame:
        bb, ax = f.bounding_box(), axis(f)
        for end in ("min", "max"):
            v = getattr(getattr(bb, end), ax)
            for g in frame:
                if g is f:
                    continue
                gb = g.bounding_box()
                lo, hi = getattr(gb.min, ax), getattr(gb.max, ax)
                if not (lo - 0.05 <= v <= hi + 0.05) or abs(v - lo) > 0.05 and abs(v - hi) > 0.05:
                    continue
                others = [a for a in "XYZ" if a != ax]
                if all(getattr(bb.min, a) < getattr(gb.max, a) - 0.05 and getattr(gb.min, a) < getattr(bb.max, a) - 0.05 for a in others):
                    ends.append(f.label)
                    break
    return ends


def material(name):
    if name.startswith(("foot_pad_", "gpu_rest_liner", "floor_cover_pad_")):
        return "TPU black"
    if name.startswith("light_"):
        return "PETG translucent green"
    if name.startswith(("tray_strip_",)):
        return "PETG neon green"
    if name in ("power_button_sleeve", "power_button"):
        return "PETG black"
    return "PETG-CF black"


MODULES = [("Front plate", ("mesh_cover_front", "button_switch_holder")),
           ("Front cover", ("front_cover", "light_power", "power_button", "button_retainer", "light_button")),
           ("Top", ("top_cover", "top_fan_plate", "light_top")),
           ("Left panel", ("left_panel", "grip_cup", "light_grip")),
           ("Window", ("window_bezel", "light_window")),
           ("Rear", ("rear_panel", "psu_bracket", "gpu_carrier", "gpu_slot_cover")),
           ("Base", ("bottom_plate", "bottom_strip", "foot", "floor_plate", "floor_cover", "floor_beam")),
           ("Sled", ("tray_",)),
           ("Fan brackets", ("bracket_",)),
           ("Interior", ("psu_", "gpu_rest", "cover_top_tray", "cable_board"))]


def build(printed, frame, cut):
    b = Bom()
    fix = "Screws into the frame (M5, drop-in T-nuts)"

    def m5(kind, where, clamp, qty, model=None):
        if qty == 0:
            return
        head = "button head, ISO 7380" if kind == "bh" else "countersunk, ISO 10642"
        b.add(fix, f"M5 × {m5_len(clamp)} {head}, black", qty, where, model)

    # --- frame
    fr = "Frame (2020, slot 6 B-type)"
    members = defaultdict(list)
    for f in frame:
        sz = f.bounding_box().size
        members[round(max(sz.X, sz.Y, sz.Z), 1)].append(f.label)
    for length, n in sorted(cut.items(), reverse=True):
        b.add(fr, f"2020 profile, black anodised, cut to {length:.0f} mm", n, ", ".join(sorted(members[length])), unit="pcs")
    joints = _frame_joints(frame)
    from .frame import BLIND_JOINTS, L_CONNECTOR_SECOND
    blind = [a for a, _ in BLIND_JOINTS]
    b.add(fr, "Hidden L connector for 2020 slots, with grub screws", len(joints) - len(blind),
          "every butt joint except the blind joints (ASSEMBLY.md 1.2)",
          note=f"legs <= 30 mm (checked); a second one fits at {L_CONNECTOR_SECOND} joints with both faces free (optional)")
    b.add(fr, "M5 tap in a profile end", len(blind), ", ".join(f"{a} 1" for a in sorted(blind)),
          note="only the blind joints' ends; the other joints use L connectors")
    b.add(fr, "M5 button head, ISO 7380, in a tapped end (blind joint)", len(blind),
          "; ".join(f"{a} into {r}" for a, r in BLIND_JOINTS),
          note="where both faces' slots are taken; length to confirm on an offcut; tightened through a Ø5 access hole in the receiving profile")

    # --- M5 into the frame
    m5("bh", "front plate", -E.FRONT_IN - 6.7, len(E.FRONT_COVER_SCREWS))
    m5("bh", "top fan plate", P.TOP_PLATE_T - 7.0, len(E.top_plate_bolts()))
    m5("bh", "floor tiles (from below)", E.FLOOR_T - 3.0, len(E.BASE_BOLTS))
    m5("bh", "feet (from below, under the TPU pad)", P.FEET_H - E.FOOT_PAD_T - 6.0, len(E.FOOT_XY))
    m5("bh", "floor beam", (P.MAIN_FLOOR_Z - 2 - 3.0) - S, 4)
    m5("bh", "fan brackets (one each)", BR.BR_T - 3.0, len(BR.bracket_placements()))
    m5("bh", "rail cover (top tray rail)", P.COVER_T, len(shell.RAIL_COVER_X))
    m5("bh", "sled (tray posts)", P.TRAY_T, len(PR.SLED_FIX))
    m5("bh", "cable board (tray posts' left faces)", shell.CB_T, len(shell.CB_SCREWS))
    m5("bh", "GPU rest (front face of post_tray_front, in counterbores)", 8.0, len(shell.GPU_REST_BOLT_DZ))
    m5("bh", "earth bond (ring terminal)", 1.5, 1)
    m5("cs", "left panel", P.PANEL_SIDE, len(E.LEFT_SCREWS))
    m5("cs", "carry grip cup (up into the top left rail)", P.FRAME_H - P.PROFILE - E.GRIP_Z[1], len(E.GRIP_SCREWS_X))
    if BOSS > P.PANEL_REAR + 0.05:                        # post_tray_rear / the PSU rail stand back from x 430: plates on bosses
        for boss in (False, True):
            n = sum(1 for _, _, bo in E.REAR_SCREWS if bo == boss)
            m5("cs", "rear panel" + (" (on the post_tray_rear boss)" if boss else ""), BOSS if boss else P.PANEL_REAR, n)
        for boss in (False, True):
            n = sum(1 for y, _ in E.GPU_CARRIER_SCREWS if (y == P.TRAY_Y - S / 2) == boss)
            m5("cs", "GPU carrier" + (" (on the post_tray_rear boss)" if boss else ""), BOSS if boss else P.PANEL_REAR, n)
        on_boss = [(y, z) for y, z in E.PSU_BR_SCREWS if z == P.PSU_RAIL_Z + S / 2 and 25.0 <= y <= 105.0]
        m5("cs", "PSU bracket", P.PANEL_REAR, len(E.PSU_BR_SCREWS) - len(on_boss))
        m5("cs", "PSU bracket (on the PSU rail boss)", BOSS, len(on_boss))
    else:                                                 # flush (x 430): every rear plate straight on the frame
        m5("cs", "rear panel", P.PANEL_REAR, len(E.REAR_SCREWS))
        m5("cs", "GPU carrier", P.PANEL_REAR, len(E.GPU_CARRIER_SCREWS))
        m5("cs", "PSU bracket", P.PANEL_REAR, len(E.PSU_BR_SCREWS))
    tn = sum(Bom.qty(line) for line in b.sections[fix].values())
    b.add(fix, "Drop-in T-nut M5, Nut 6 B-type (Hammermutter)", tn, "one per M5 screw above")

    # --- other screws
    os_ = "Other screws"
    nh = len(P.BOARD_HOLES)
    b.add(os_, "M3 × 8 countersunk, ISO 10642", nh, "sled: standoffs from the tray's back", "standoff_screw_")
    b.add(os_, "M3 × 4 pan / button head", nh, "sled: board into the standoffs")
    b.add(os_, "M3 × 6 button head, ISO 7380, black", sum(len(v) for v in PR.STRIP_SCREW_Z.values()), "sled: grommet strips")
    b.add(os_, "M3 × 6 button head, ISO 7380, black", P.GPU_SLOTS, "GPU carrier: bracket tabs / blanking cover (from below)", "gpu_screw_")
    b.add(os_, "M3 × 6 button head, ISO 7380, black", 2, "power button: switch holder", "button_holder_screw_")
    b.add(os_, "M3 × 6 countersunk, ISO 10642", len(PR.LEDGE_SCREWS), "sled: floor-cover ledge")
    b.add(os_, "M3 × 12 button head", len(E.BASE_CRADLE_SCREWS), "floor tile's left band into the PSU cradle")
    b.add(os_, "M4 × 20 button head", 1, "GPU rest: saddle adjuster (from below)")
    from .covers import COVER_DESIGNS, FRONT_COVER
    if COVER_DESIGNS[FRONT_COVER].button.screws:                 # else the retainer is glued in
        b.add(os_, "M2 × 6 countersunk self-tapping, DIN 7982", len(COVER_DESIGNS[FRONT_COVER].button.screws),
              "power button: retainer into the island", "button_screw_")
    b.add(os_, "6-32 UNC × 3/8\" countersunk", len(E.PSU_HOLES_UV), "PSU into the PSU bracket (5 mm plate)")
    n140 = len([n for n, *_ in BR.bracket_placements() if not n.startswith("bracket_rad")])
    b.add(os_, "Fan screws, self-tapping 5 × 10 mm (or silicone fan pins)", 4 * n140, f"{n140} × 140 mm fans onto their brackets")
    nrad = len([n for n, *_ in BR.bracket_placements() if n.startswith("bracket_rad")])
    b.add(os_, "Radiator screws through a 5 mm plate (thread M3 or 6-32: check the cooler)", 4 * nrad,
          f"radiator onto its {nrad} brackets", note="the cooler's short screws are made for a ~1 mm steel wall: about 3 mm longer, never deeper into the radiator than its own")

    # --- inserts, dowels, standoffs
    ins = "Heat-set inserts, dowels, standoffs, springs"
    nadapt = (P.GPU_SLOTS - 1) * len(E.GPU_ADAPTER_X)
    b.add(ins, f"M3 heat-set insert, standard (Ø{P.INSERT_M3_D:.0f} hole, {P.INSERT_M3_L} mm)", P.GPU_SLOTS + nadapt,
          f"GPU carrier ({P.GPU_SLOTS} tab rail, {nadapt} riser adapter)")
    b.add(ins, f"M3 heat-set insert, standard (Ø{P.INSERT_M3_D:.0f} hole, {P.INSERT_M3_L} mm)", len(E.BASE_CRADLE_SCREWS), "PSU cradle")
    b.add(ins, f"M3 heat-set insert, short (Ø{P.INSERT_M3_D:.0f} hole, ≤ {P.INSERT_M3S_L:.0f} mm)",
          sum(len(v) for v in PR.STRIP_SCREW_Z.values()) + len(PR.LEDGE_SCREWS), "sled (grommet strips, ledge)")
    b.add(ins, f"M3 heat-set insert, short (Ø{P.INSERT_M3_D:.0f} hole, ≤ {P.INSERT_M3S_L:.0f} mm)", 2, "power button: switch holder")
    b.add(ins, "M4 heat-set insert (Ø5.6 hole, 8 mm)", 1, "GPU rest saddle")
    b.add(ins, f"Steel dowel pin Ø{E.DOWEL_D:.0f} × {E.DOWEL_L:.0f}", len(E.FRONT_DOWELS), "front plate seams", "dowel_front_")
    b.add(ins, f"Steel dowel pin Ø{E.DOWEL_D:.0f} × {E.DOWEL_L:.0f}", len(E.BASE_DOWELS), "floor tile seams", "dowel_base_")
    b.add(ins, f"Steel dowel pin Ø{E.DOWEL_D:.0f} × {E.DOWEL_L:.0f}", len(E.LEFT_DOWELS), "left panel seams", "dowel_left_")
    b.add(ins, f"Steel dowel pin Ø{E.DOWEL_D:.0f} × {E.DOWEL_L:.0f}", len(E.WIN_DOWELS), "window ring seam", "dowel_window_")
    dd, dl = PR.SEAM_DOWEL
    b.add(ins, f"Steel dowel pin Ø{dd:.0f} × {dl:.0f}", len(PR.SEAM_DOWEL_X), "sled seam (glued)", "dowel_tray_")
    b.add(ins, f"Brass standoff M3 × {P.STANDOFF:.0f} female-female, 5.5 mm hex", nh, "sled", "standoff_")

    # --- magnets
    mg = "Magnets (N52)"
    b.add(mg, "Disc magnet 10 × 3 mm", len(E.TOP_MAGS), "top covers (bosses)")
    pairs, only = E.bottom_magnets()
    b.add(mg, "Disc magnet 10 × 3 mm", 2 * len(pairs) + len(only),
          f"bottom plate ↔ floor tiles ({len(pairs)} pairs) + {len(only)} in the plate under the floor fan brackets (partners for a closed floor)",
          "base_magnet_")
    b.add(mg, "Disc magnet 10 × 2 mm", len(E.TOP_MAGS), "top fan plate (partners of the covers')")
    cm = E.cover_mag_pairs()
    nb, ns = sum(p != "front_plate" for p, *_ in cm), sum(p == "front_plate" for p, *_ in cm)
    b.add(mg, "Block magnet 10 × 5 × 3 mm", 2 * len(cm),
          f"front cover ↔ case ({nb} pairs pulling it back onto the top fan plate and the floor tiles, {ns} in the front plate's side edges)",
          "front_magnet_")
    b.add(mg, "Block magnet 10 × 5 × 3 mm", 2 * len(E.WIN_MAG_X), "window ring ↔ top fan plate's edge, pairs", "win_magnet_")

    # --- electrical and lighting
    el = "Electrical and lighting"
    b.add(el, "Cherry MX2A Blue key switch, plate mount (MX2A-E1NW)", 1, "power button → F_PANEL PWR_SW", "power_switch")
    b.add(el, "WS2812D-F5 addressable LED, 5 mm through-hole", 2, "power button (own ARGB Gen2 header)", "power_led_")
    if COVER_DESIGNS[FRONT_COVER].button.spring:
        b.add(ins, f"Compression spring, wire {E.SPRING_WIRE:.1f} × outer Ø {E.SPRING_OD:.1f} × {E.SPRING_L0:.0f} mm free, "
                  f"inner Ø ≥ 6.4, solid ≤ {E.SPRING_SOLID:.0f} mm, music wire or stainless", 1,
              "power button: return spring round the plunger's tail", "power_button_spring",
              note="stock size at spring makers (e.g. Gutekunst federnshop.com dimension search); about 0.1–0.15 N/mm")
    lengths = [("window rear", E.WIN_LINE_REAR[2] - E.WIN_LINE_REAR[1]), ("window bottom", E.WIN_LINE_BOTTOM[2] - E.WIN_LINE_BOTTOM[1]),
               ("top", 400.0 - 40.0), ("grip", E.GRIP_LED_X[1] - E.GRIP_LED_X[0])]
    b.add(el, "5 V addressable COB LED strip, 5 mm wide (WS2812B type)", round(sum(L for _, L in lengths) / 1000, 2),
          ", ".join(f"{n} {L:.0f} mm" for n, L in lengths), "led_strip_", modelled=len(lengths), unit="m",
          note="cut lengths: buy with margin for the cut points; must pass the 6.2 mm slot opening (§8); check the header's current rating")
    b.add(el, "3-pin ARGB extension cable", 1, "power button LEDs → ARGB header")
    b.add(el, "3-pin ARGB leads / connectors to chain the 3 strips", 1, "light lines → one ARGB header", unit="set")
    b.add(el, "2-pin front-panel lead (e.g. a spare case power-switch cable)", 1, "power button → F_PANEL PWR_SW")
    b.add(el, "Earth bond: 1.5 mm² green-yellow wire with ring terminals", 1, "PSU housing (a 6-32 screw, No. 6 terminal) → frame T-nut (M5 terminal), ~15 cm",
          unit="set", note="the PSU bracket is printed: without it the frame floats")
    b.add(el, "Earth bond: 1.5 mm² green-yellow wire with ring terminals", 1,
          "PSU housing (the same 6-32 screw) → motherboard mounting hole near the rear edge (M3 terminal under the board screw: M3 × 6 there), ~40 cm",
          unit="set", note="the board sits on a printed tray: brass standoffs, no path to the chassis otherwise")
    b.add(el, "120 mm RGB PWM fan, high static pressure", nrad, "radiator (replace the Silent Wings 3)",
          note="same lighting connector as the 140s")
    b.add(el, "140 mm RGB PWM fan (same model as the existing six)", n140 - 6, f"{n140} needed, 6 owned")
    b.add(el, "PCIe 4.0+ riser cable (PCIe 5.0 preferred)", 1, "vertical GPU", "riser_", modelled=3,
          note="to choose (§8): ~136 mm + bends; modelled as be quiet! Riser Cable 5.0 envelopes")
    b.add(el, "PWM fan hub, 10 ports, SATA-powered (e.g. ARCTIC Case Fan Hub, 86 × 56 × 14 mm)", 1,
          f"cable board: {n140 + nrad} fans on one PWM header (the pump on its own)", "fan_hub",
          note="a hub up to ~90 × 57 mm fits the bay; the strap holds smaller ones")
    b.add(el, "ARGB hub, 5 V 3-pin, 10 ports, SATA-powered (e.g. Delock 64128, 90 × 48 × 16 mm)", 1,
          "cable board: fan rings and light lines on one ARGB header", "argb_hub")

    # --- window
    wd = "Window"
    acr = printed["acrylic_window"].bounding_box().size
    b.add(wd, f"Acrylic sheet 4 mm clear, laser-cut {max(acr.X, acr.Z):.0f} × {min(acr.X, acr.Z):.0f} mm to the hull outline, no holes",
          1, "window module", unit="pcs")
    vhb = 2 * (acr.X + acr.Z) + 2 * (lengths[0][1] + lengths[1][1])
    b.add(wd, "Clear VHB tape 0.5 mm, 12 mm wide (e.g. 3M 4905)", round(vhb / 1000 + 0.3, 1), "round the rebate + beside the two light lines",
          unit="m")

    # --- consumables
    cs = "Consumables"
    vol = defaultdict(float)
    for n, p in printed.items():
        if n == "acrylic_window":
            continue
        if n.startswith(("mesh_front", "mesh_bottom", "mesh_top")):
            vol["PETG-CF black"] += p.volume * MESH_FILL
        else:
            vol[material(n)] += p.volume
    for m in DENSITY:
        if vol[m]:
            b.add(cs, f"Filament: {m}", round(vol[m] / 1000 * DENSITY[m] / 1000, 3), "printed parts (solid model, upper bound)",
                  unit="kg", note="the slicer gives the real figure after the test prints")
    from .covers import COVER_DESIGNS, FRONT_COVER
    ret = "" if COVER_DESIGNS[FRONT_COVER].button.screws else ", button retainer"
    glued = [f"front cover ({sum(1 for n in printed if n.startswith('front_cover_'))} tiles{ret})", "sled tiles",
             f"window ring ({sum(1 for n in printed if n.startswith('window_bezel_'))} pieces)", "light-line inserts"]
    b.add(cs, "Hook-and-loop strap 20 × 200 mm", len(shell.CB_HUBS), "cable board: the hubs")
    b.add(cs, "Hook-and-loop cable ties 12 mm and zip ties ≤ 4.8 mm", 1, "cable board tie slots, cable runs", unit="set")
    b.add(cs, "Hook-up wire (AWG 24-26) and heat-shrink", 1, "power button (switch, 2 LEDs), LED strip joints", unit="set")
    b.add(cs, "Glue for PETG-CF seams (2-part epoxy or similar)", 1, ", ".join(glued), unit="set", note="type to choose (test with T06)")

    # --- printed parts
    rows = defaultdict(list)
    for n in sorted(printed):
        if n == "acrylic_window" or n.startswith(("mesh_front", "mesh_bottom", "mesh_top")):
            continue
        mod = next((m for m, pf in MODULES if n.startswith(pf)), "Other")
        rows[mod].append(n)
    return b, rows, vol


OWNED = [("Motherboard", "ASUS TUF Gaming X670E-Plus (non-WiFi), ATX"),
         ("CPU", "AMD Ryzen 9 7900X"),
         ("CPU cooler", "be quiet! Silent Loop 2 360 (its fan / radiator screws; its 3 × Silent Wings 3 become spares)"),
         ("GPU", "ASUS TUF Gaming Radeon RX 6800 XT OC"),
         ("PSU", "be quiet! Dark Power 12 1000 W (modular cables)"),
         ("RAM", "Corsair Vengeance DDR5 2 × 16 GB"),
         ("Storage", "Samsung 980 Pro M.2 NVMe"),
         ("Case fans", "6 × 140 mm RGB PWM")]

OPEN = ["PCIe riser: choose one (~136 mm + bends, §8)",
        "Frame joints: the joint system for the tapped ends, and whether to add corner connectors",
        "Fan / ARGB hubs: size against the board's headers (10 fans + pump, 3 ARGB headers: light lines, power button, fans)",
        "Radiator screws: the cooler's thread and a length for the 5 mm bracket plates",
        "Glue for the glued seams (test with T06)",
        "Front cover: glue only for the first print; rim dowels if it fails (§8)",
        "LED strip width: must pass the 6.2 mm slot opening (§8)",
        "Filament: replace the upper bounds with the slicer's totals"]

SUPPLIERS = ("Frame, T-nuts, screws: DE Dold Mechatronik, Motedis, alu-verkauf.de · CH waerchzueg.ch "
             "(buy profile, nuts and joint parts from one system). Electronics: Distrelec (CH), Reichelt (DE).")


def bom_check(b, hw):
    """Modelled hardware without a BOM line, and modelled counts that differ from the BOM."""
    refs = {}
    for sec in b.sections.values():
        for item, line in sec.items():
            for where, qty, model, modelled in line["where"]:
                if model:
                    refs.setdefault(model, [0, 0, item])
                    refs[model][0] += modelled if modelled is not None else qty
    missing = []
    for name in hw:
        pf = max((m for m in refs if name.startswith(m)), key=len, default=None)
        if pf is None:
            missing.append(name)
        else:
            refs[pf][1] += 1
    lines = ["## BOM check", "", "Every modelled hardware body against BOM.md (cad/bom.py).", ""]
    lines.append("- Modelled hardware without a BOM line: " + (", ".join(sorted(missing)) if missing else "none"))
    bad = [f"{item} ({m}*: BOM {want}, model {have})" for m, (want, have, item) in sorted(refs.items()) if want != have]
    lines.append("- Counts that differ: " + ("; ".join(bad) if bad else "none"))
    return lines + [""]


def write(path, b, rows, vol, printed, sizes):
    def fmt(q, unit):
        if unit == "kg" and q < 0.1:
            return f"{max(q * 1000, 1):.0f} g"
        if unit == "kg":
            return f"{q:.1f} kg"
        if unit == "m":
            return f"{q:g} {unit}"
        if unit == "set":
            return f"{q:g} set" if q == 1 else f"{q:g} sets"
        return f"{q:g}"

    nprinted = sum(len(v) for v in rows.values())
    out = ["# Bill of materials", "",
           "Generated from the model by `uv run python -m cad.assembly` (`cad/bom.py`); edit the model or `cad/bom.py`, not this file. "
           "Quantities follow the holes, pockets and parts in the model; `build/report.md` → BOM check confirms that every modelled "
           "hardware part is listed here. Screws into the frame are sized for drop-in T-nuts: the clamp + 4 to 5.5 mm.", "",
           f"**Printed parts:** {nprinted} (§9; the report lists {nprinted - 2} print files: the bottom window-ring pieces print as a pair, "
           "the plunger's black sleeve with its core). **Bought:** §1-8. **Already owned:** §10. **Open:** §11.", ""]
    order = ["Frame (2020, slot 6 B-type)", "Screws into the frame (M5, drop-in T-nuts)", "Other screws",
             "Heat-set inserts, dowels, standoffs, springs", "Magnets (N52)", "Electrical and lighting", "Window", "Consumables"]
    for i, sec in enumerate(order, 1):
        out += [f"## {i}. {sec}", "", "| Item | Qty | Where | Notes |", "|---|---|---|---|"]
        for item, line in b.sections[sec].items():
            where = "; ".join(f"{w} {q:g}" if len(line["where"]) > 1 else w for w, q, _, _ in line["where"] if w)
            out.append(f"| {item} | {fmt(Bom.qty(line), line['unit'])} | {where} | {line['note']} |")
        out.append("")
    out += [f"## 9. Printed parts ({nprinted})", "",
            "Print orientation, sizes and support: `build/report.md`; STLs in `build/stl/`. "
            "Filament totals: §8.", ""]
    for mod, names in rows.items():
        out += [f"### {mod} ({len(names)})", "", "| Part | Material | Print size (mm) |", "|---|---|---|"]
        for n in names:
            s = sizes.get(n)
            size = f"{s.X:.0f} × {s.Y:.0f} × {s.Z:.0f}" if s is not None else "printed with its pair"
            if n == "power_button_sleeve":
                size = "printed with light_power_button (2nd material)"
            out.append(f"| {n} | {material(n)} | {size} |")
        out.append("")
    out += ["## 10. Already owned", "", "| Part | Model |", "|---|---|"] + [f"| {a} | {m} |" for a, m in OWNED] + [""]
    out += ["## 11. Open items", ""] + [f"- {o}" for o in OPEN] + ["", "## Suppliers", "", SUPPLIERS, ""]
    path.write_text("\n".join(out))
