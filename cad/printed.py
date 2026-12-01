"""Printed parts (PETG), modelled in frame coordinates.

Each builder returns {name: Part}. The STL export picks each part's print
orientation (cad.assembly.print_orientation); `lay_flat` is an older helper.
"""

import math

from build123d import (
    Align, Box, Color, Cone, Cylinder, Location, Part, Pos, Rot, Text, extrude,
)

from . import params as P
from .parts import MIN3, place_min

BODY = Color(0.08, 0.08, 0.09)      # black PETG(-CF)
ACCENT = Color(0.2, 1.0, 0.25)      # neon green PETG

M5_CLEAR = 5.5
M5_HEAD = 10.0


def _board_hole_xz(from_rear, from_top):
    """Board hole -> frame (x, z). Inverted board: its top edge is at the bottom."""
    x = P.BOARD_REAR_X - from_rear
    z = P.BOARD_Z0 + from_top
    return x, z


# --- Sled ----------------------------------------------------------------------
# The sled hangs on the tray posts and stands on the bottom tray rail: its bottom
# rib sits on the rail's top face (z 20), which sets its height. To take it out
# (window, GPU + carrier, floor covers off, pump parked): undo the 5 post screws,
# slide it 20 mm forward along the post faces (clear of post_rear_right, I/O out
# of the rear panel), lift it 7 mm (clear of the floor fans), pull it out through
# the window opening between the floor fans (z 25) and the top fans (z 445).
_BOARD_TOP = P.BOARD_Z0 + P.BOARD_L
SLED_Z0 = P.PROFILE                    # 20: bottom edge / bottom rib on the bottom tray rail's top face
SLED_Z1 = 436.0                        # top edge: lifted it still clears the top fans
SLED_LIFT = 7.0                        # lift before pulling it out: 27..443, 2 mm off both fan rows
SLED_SLIDE = 20.0                      # slide forward before lifting: clears post_rear_right (x 410)
# M5 button heads into drop-in T-nuts in the posts' front slots, outside the board:
# front tray post 1 below / 2 above the board, rear tray post 2 above it (reach the
# rear ones with a ball-end hex key, ~8 deg past post_rear_right)
SLED_FIX = [(P.TRAY_POST_FRONT_X + 10, 42.0),
            (P.TRAY_POST_FRONT_X + 10, _BOARD_TOP + 25), (P.TRAY_POST_FRONT_X + 10, SLED_Z1 - 11),
            (P.TRAY_POST_REAR_X + 10, _BOARD_TOP + 25), (P.TRAY_POST_REAR_X + 10, SLED_Z1 - 11)]
RIB_D, RIB_D_PSU = 12.0, 1.5           # rib depth; shallow where the PSU sits behind the sled (cable channel)
PSU_X0 = P.PSU_REAR_X - P.PSU_MAX_L - 2       # ribs shallow over the longest PSU's length (psu_max_zone), not just the current one
PSU_Z1 = P.PROFILE + P.PSU_W + 4
# ribs between the posts; slid 20 mm forward they still clear the front post
_RX0, _RX1 = P.TRAY_POST_FRONT_X + P.PROFILE + 2 + SLED_SLIDE, P.TRAY_POST_REAR_X - 2
SLED_RIBS = ([(_RX0, z, _RX1, z + 3) for z in (SLED_Z0, 70.0, 230.0, 300.0, _BOARD_TOP + 30, SLED_Z1 - 5)]
             + [(x, SLED_Z0, x + 3, SLED_Z1 - 2) for x in (_RX0, 345.5, _RX1 - 3)])   # x 345.5: between the CPU and EPS cut-outs
# seam: glued, 4 steel dowels (4 x 20) in bosses behind the plate
SEAM_DOWEL = (4.0, 20.0)
SEAM_DOWEL_X = (_RX0 + 6, 290.0, 347.0, _RX1 - 6)
SEAM_BOSS = 12.0
# vents in the upper tile's free band above the board: 2 rows of 3 slots (the
# case's 10 x 40 mm vents) between the two top ribs, the middle rib (x 345.5..348.5)
# in a normal 8 mm gap: air from the pocket above the PSU to the top exhaust fans
_VZ = (_BOARD_TOP + 33 + 2, SLED_Z1 - 5 - 2)           # 2 mm clear of the top ribs
SLED_VENTS = [(347.0 - 4 - 88, _VZ[0], 347.0 - 4, _VZ[1]), (347.0 + 4, _VZ[0], 347.0 + 4 + 40, _VZ[1])]
# floor-cover ledge: a separate L strip screwed to the lower tile's board face
# (3 x M3 x 6 countersunk into short inserts); shelf just above the floor fans
LEDGE_X = (P.TRAY_X0 + 0.5, P.FRAME_D - P.PROFILE - 1.0)
LEDGE_Y = (P.TRAY_Y + P.TRAY_T, P.TRAY_Y + P.TRAY_T + 2.0, P.TRAY_Y + P.TRAY_T + 6.0)   # flange back / front, shelf front
LEDGE_Z = (P.MAIN_FLOOR_Z - 4.5, P.MAIN_FLOOR_Z - 2.0, P.MAIN_FLOOR_Z + 5.0)          # bottom, shelf top (covers 28..30), flange top
LEDGE_SCREWS = (210.0, 300.0, 400.0)
LEDGE_SCREW_Z = 31.5
# grommet strips: 3 x M3 each, through their flange into short inserts in the tile's front edge
STRIP_SCREW_Z = {"lower": (55.0, 135.0, 168.0), "upper": (265.0, 338.0, 411.0)}   # lower top screw under the GPU window
# cable slots: two equal ones per strip, 20 mm apart (x TRAY_STRIP_X0+6 .. TRAY_X0-6). The lower strip's
# upper slot is also the GPU window: it ends at z 234, so its top part is where cards 120..150 mm tall have
# their bottom edge; the GPU rest (shell.gpu_rest) passes through there at the card's height, cables beside it
STRIP_SLOT_GAP = 20.0
STRIP_GPU_TOP = 234.0


def _two_slots(z_a, z_b, gap=STRIP_SLOT_GAP):
    h = (z_b - z_a - gap) / 2
    return ((z_a, z_a + h), (z_b - h, z_b))


STRIP_SLOTS = {"lower": _two_slots(P.MAIN_FLOOR_Z + 25, STRIP_GPU_TOP), "upper": _two_slots(265.0, 421.0)}
STRIP_GPU_WINDOW = STRIP_SLOTS["lower"][1]


def _y_cyl(x, y, z, r, length):
    return Pos(x, y, z) * Rot(X=-90) * Cylinder(r, length, align=(Align.CENTER, Align.CENTER, Align.MIN))


def _insert_back(x, z):
    """Short M3 insert pocket from the tile's back face (rib side)."""
    return _y_cyl(x, P.TRAY_Y - 1, z, P.INSERT_M3_D / 2, P.INSERT_M3S_L + 1.2)


def _csk_back(x, z):
    """M3 countersunk head flush in the tile's back face."""
    return Pos(x, P.TRAY_Y - 0.01, z) * Rot(X=-90) * Cone(3.15, 1.7, 1.45, align=(Align.CENTER, Align.CENTER, Align.MIN))


def motherboard_tray():
    """Motherboard sled: two tiles split at TRAY_SPLIT_Z, glued into one sled
    with 4 steel dowels in bosses behind the seam; the floor-cover ledge and two
    grommet strips in front are screwed on.

    The board is fitted to the sled at the desk: 9 brass M3 x 6 female-female
    standoffs, each held by an M3 x 8 countersunk screw from the back (flush,
    the back slides along the post faces); board screws M3 x 4. The sled stands on the
    bottom tray rail and is held by 5 x M5 into the tray posts, all outside the
    board's footprint. Ribs on the rear-chamber side stiffen it (shallow where
    the PSU sits behind it). Both tiles print board face down without supports.
    """
    y0, t = P.TRAY_Y, P.TRAY_T
    x0, x1 = P.TRAY_X0, P.FRAME_D
    zs = P.TRAY_SPLIT_Z

    sx = P.BOARD_REAR_X - P.SOCKET_FROM_REAR
    sz = P.BOARD_Z0 + P.SOCKET_FROM_IO_EDGE
    eps0, eps1 = (P.BOARD_REAR_X - r for r in reversed(P.EPS_FROM_REAR))
    dd, dl = SEAM_DOWEL

    parts = {}
    for name, za, zb in (("tray_lower", SLED_Z0, zs), ("tray_upper", zs, SLED_Z1)):
        tile = Pos(x0, y0, za) * Box(x1 - x0, t, zb - za, align=MIN3)
        # stiffening ribs on the rear-chamber side, between the posts
        for rx0, rz0, rx1, rz1 in SLED_RIBS:
            a0, a1 = max(rz0, za), min(rz1, zb)
            if a0 >= a1:
                continue
            rib = Pos(rx0, y0 - RIB_D, a0) * Box(rx1 - rx0, RIB_D, a1 - a0, align=MIN3)
            if za < PSU_Z1:
                rib -= Pos(PSU_X0 - 1, y0 - RIB_D - 1, za - 1) * Box(x1 - PSU_X0 + 2, RIB_D - RIB_D_PSU + 1, PSU_Z1 - za + 1, align=MIN3)
            tile += rib
        # dowel bosses behind the seam (half on each tile)
        for dx in SEAM_DOWEL_X:
            bz0, bz1 = (zs - SEAM_BOSS, zs) if za < zs - 1 else (zs, zs + SEAM_BOSS)
            tile += Pos(dx - SEAM_BOSS / 2, y0 - RIB_D, bz0) * Box(SEAM_BOSS, RIB_D, bz1 - bz0, align=MIN3)
            tile -= Pos(dx, y0 - RIB_D / 2, zs) * Cylinder(dd / 2 + 0.05, dl + 1)
        # board holes: standoff held by an M3 countersunk screw from the back (flush:
        # the back face lies on the posts and slides along them)
        for fr, ft in P.BOARD_HOLES:
            hx, hz = _board_hole_xz(fr, ft)
            if za + 6 < hz < zb - 6:
                tile -= _y_cyl(hx, y0 - 1, hz, 1.7, t + 2) + _csk_back(hx, hz)
        # sled fixings (M5), outside the board footprint
        for px, pz in SLED_FIX:
            if za < pz < zb:
                tile -= _y_cyl(px, y0 - 1, pz, M5_CLEAR / 2, t + 2)
        # short inserts for the grommet strip flange (front edge)
        for z in STRIP_SCREW_Z[name.split("_")[1]]:
            tile -= _insert_back(x0 + 5, z)
        if name == "tray_lower":
            # front corner below the floor: slid forward it would hit the front-left floor cover
            tile -= Pos(x0 - 1, y0 - 1, SLED_Z0 - 1) * Box(SLED_SLIDE + 1.5, t + 2, P.MAIN_FLOOR_Z - SLED_Z0 + 1.5, align=MIN3)
            # short inserts from the board face for the ledge
            for lx in LEDGE_SCREWS:
                tile -= _y_cyl(lx, y0 + t - P.INSERT_M3S_L - 0.2, LEDGE_SCREW_Z, P.INSERT_M3_D / 2, P.INSERT_M3S_L + 1.2)
        parts[name] = tile

    # cut-outs (through the ribs too): CPU backplate access, EPS pass-through
    # below the board, header pass-through above the board (inverted bottom edge)
    yc = y0 - RIB_D - 1
    cuts = [
        Pos(sx - 45, yc, sz - 60) * Box(90, 30, 120, align=MIN3),
        Pos(eps0 - 6, yc, P.MAIN_FLOOR_Z + 4) * Box(eps1 - eps0 + 12, 30, P.BOARD_Z0 - P.MAIN_FLOOR_Z - 6, align=MIN3),
        Pos(220, yc, _BOARD_TOP + 6) * Box(180, 30, 20, align=MIN3),
    ]
    for k in parts:
        for c in cuts:
            parts[k] = parts[k] - c
    from .exterior import vent_slots
    parts["tray_upper"] -= vent_slots(SLED_VENTS, y0 - 1, y0 + t + 1, axis="y", along="u")

    # floor-cover ledge (L: flange on the tile's board face, shelf under the covers' edge)
    lx0, lx1 = LEDGE_X
    fy0, fy1, sy1 = LEDGE_Y
    lz0, lz_shelf, lz1 = LEDGE_Z
    ledge = Pos(lx0, fy0, lz0) * Box(lx1 - lx0, fy1 - fy0, lz1 - lz0, align=MIN3)
    ledge += Pos(lx0, fy0, lz0) * Box(lx1 - lx0, sy1 - fy0, lz_shelf - lz0, align=MIN3)
    for lx in LEDGE_SCREWS:
        ledge -= _y_cyl(lx, fy0 - 1, LEDGE_SCREW_Z, 1.7, 4)
        ledge -= Pos(lx, fy1 + 0.01, LEDGE_SCREW_Z) * Rot(X=90) * Cone(3.0, 1.7, 1.5, align=(Align.CENTER, Align.CENTER, Align.MIN))
    ledge -= cuts[1]
    parts["tray_ledge"] = ledge

    # grommet strips in front of the tiles
    for name, key, za, zb in (("tray_strip_lower", "lower", P.MAIN_FLOOR_Z, zs), ("tray_strip_upper", "upper", zs, SLED_Z1)):
        strip = Pos(P.TRAY_STRIP_X0, y0, za) * Box(x0 - P.TRAY_STRIP_X0, t, zb - za, align=MIN3)
        flange = Pos(x0 - 5, y0 - 2.5, za) * Box(15, 2.5, zb - za, align=MIN3)              # lap flange behind the tray tile,
        flange += Pos(x0 - 5, y0 - 2.5, za) * Box(4.9, 2.8, zb - za, align=MIN3)            # joined into the strip's back
        strip += flange
        for z in STRIP_SCREW_Z[key]:
            strip -= _y_cyl(x0 + 5, y0 - 4, z, 1.7, 6)
        # cable slots (24-pin, front panel, fans, GPU power): two per strip, the lower strip's upper one the GPU window
        for sa, sb in STRIP_SLOTS[key]:
            strip -= Pos(P.TRAY_STRIP_X0 + 6, y0 - 1, sa) * Box(x0 - P.TRAY_STRIP_X0 - 12, t + 2, sb - sa, align=MIN3)
        parts[name] = strip

    for k, v in parts.items():
        v.label = k
        v.color = ACCENT if "strip" in k else BODY
    return parts


def sled_hardware():
    """Bought parts on the sled: 9 brass standoffs (M3 x 6 female-female, 5.5 mm
    hex) with their M3 x 8 countersunk screws from the back, and the 4 seam dowels."""
    import math
    from build123d import RegularPolygon
    out = {}
    brass = Color(0.75, 0.6, 0.25)
    steel = Color(0.6, 0.6, 0.62)
    yb = P.TRAY_Y + P.TRAY_T
    for i, (fr, ft) in enumerate(P.BOARD_HOLES):
        hx, hz = _board_hole_xz(fr, ft)
        hexa = extrude(RegularPolygon(5.5 / 2 / math.cos(math.pi / 6), 6), amount=P.STANDOFF)
        s = Pos(hx, yb, hz) * Rot(X=-90) * hexa - _y_cyl(hx, yb - 1, hz, 1.55, P.STANDOFF + 2)
        s.label, s.color = f"standoff_{i + 1}", brass
        out[s.label] = s
        sc = Pos(hx, P.TRAY_Y + 0.05, hz) * Rot(X=-90) * Cone(3.0, 1.5, 1.4, align=(Align.CENTER, Align.CENTER, Align.MIN))
        sc += _y_cyl(hx, P.TRAY_Y + 1.4, hz, 1.5, 8.0 - 1.4)
        sc.label, sc.color = f"standoff_screw_{i + 1}", steel
        out[sc.label] = sc
    dd, dl = SEAM_DOWEL
    for i, dx in enumerate(SEAM_DOWEL_X):
        d = Pos(dx, P.TRAY_Y - RIB_D / 2, P.TRAY_SPLIT_Z) * Cylinder(dd / 2, dl)
        d.label, d.color = f"dowel_tray_{i + 1}", steel
        out[d.label] = d
    return out


# --- Test coupons ------------------------------------------------------------

def coupon_inserts():
    """Insert hole sizes 3.8-4.3 mm, 8 mm deep, labelled."""
    diam = [3.8, 3.9, 4.0, 4.1, 4.2, 4.3]
    plate = Box(14 * len(diam) + 6, 22, 8, align=MIN3)
    for i, d in enumerate(diam):
        cx = 10 + i * 14
        plate -= Pos(cx, 8, 0) * Cylinder(d / 2, 9, align=(Align.CENTER, Align.CENTER, Align.MIN))
        label = Pos(cx, 18, 8 - 0.6) * extrude(Text(f"{d:.1f}", font_size=4), amount=0.7)
        plate -= label
    plate.label = "coupon_inserts"
    plate.color = BODY
    return {"coupon_inserts": plate}


def coupon_mx_cutouts():
    """MX switch cutouts 13.9 / 14.0 / 14.1 mm in a plate as thick as the
    power-button holder's web, labelled: pick the one the switch clips into
    firmly and set exterior.MX_CUTOUT."""
    from .exterior import MX_PLATE_T
    sizes = [13.9, 14.0, 14.1]
    plate = Box(20 * len(sizes) + 4, 26, MX_PLATE_T, align=MIN3)
    for i, s in enumerate(sizes):
        cx = 12 + i * 20
        plate -= Pos(cx, 10, -1) * Box(s, s, MX_PLATE_T + 2, align=(Align.CENTER, Align.CENTER, Align.MIN))
        plate -= Pos(cx, 22.5, MX_PLATE_T - 0.4) * extrude(Text(f"{s:.1f}", font_size=3.5), amount=0.5)
    plate.label = "coupon_mx_cutouts"
    plate.color = BODY
    return {"coupon_mx_cutouts": plate}


def coupon_magnets():
    """The case's three magnet pockets (10 x 3 disc, 10 x 2 disc, 10 x 5 x 3
    block), open at the top face, in two identical plates: check the press
    fit, then put the plates face to face for the pull of one pair."""
    from .exterior import EDGE_MAG, MAG_D, MAG_H, TOP_MAG_PLATE
    pockets = [("10x3", (MAG_D, MAG_H)), ("10x2", tuple(TOP_MAG_PLATE)), ("10x5x3", tuple(EDGE_MAG))]
    t, pitch = 5.0, 18.0
    out = None
    for k in range(2):
        plate = Box(pitch * len(pockets) + 4, 24, t, align=MIN3)
        for i, (label, dims) in enumerate(pockets):
            cx = 11 + i * pitch
            if len(dims) == 2:                                   # disc: Ø, depth
                plate -= Pos(cx, 9, t - dims[1]) * Cylinder(dims[0] / 2, dims[1] + 1, align=(Align.CENTER, Align.CENTER, Align.MIN))
            else:                                                # block: length, width, depth
                plate -= Pos(cx, 9, t - dims[2]) * Box(dims[1], dims[0], dims[2] + 1, align=(Align.CENTER, Align.CENTER, Align.MIN))
            plate -= Pos(cx, 20.5, t - 0.4) * extrude(Text(label, font_size=3), amount=0.5)
        plate = Pos(0, k * 30, 0) * plate
        out = plate if out is None else out + plate
    out.label = "coupon_magnets"
    out.color = BODY
    return {"coupon_magnets": out}


def sled_template():
    """Board test template (TESTPRINTS T13), design coordinates: a frame in
    the tray's plane with posts where the sled's standoffs are (Ø6 shoulder
    as tall as a standoff, Ø3.5 pin into the board's Ø3.96 hole). Two pieces,
    because the hole pattern is larger than the bed; both have the middle
    row. Drop the board onto each piece: every pin must go through its hole."""
    rows = sorted({ft for _, ft in P.BOARD_HOLES})
    y0, t, bw = P.TRAY_Y + P.TRAY_T, 2.4, 8.0                # frame behind the board face of the tray

    def bar(p, q):
        (x0, z0), (x1, z1) = p, q
        length = ((x1 - x0) ** 2 + (z1 - z0) ** 2) ** 0.5
        ang = math.degrees(math.atan2(z1 - z0, x1 - x0))
        return Pos((x0 + x1) / 2, y0 - t / 2, (z0 + z1) / 2) * Rot(Y=-ang) * Box(length, t, bw)

    out = {}
    for name, rr in (("a", rows[:2]), ("b", rows[1:])):
        lines = [sorted(_board_hole_xz(fr, ft) for fr, ft in P.BOARD_HOLES if ft == r) for r in rr]
        holes = lines[0] + lines[1]
        part = None
        for line in lines:                                      # along each row
            for p, q in zip(line, line[1:]):
                part = bar(p, q) if part is None else part + bar(p, q)
        for p, q in zip(lines[0], lines[1]):                    # rungs between the rows
            part += bar(p, q)
        part += bar(lines[0][0], lines[1][-1])                  # one diagonal against racking
        for x, z in holes:
            part += Pos(x, y0 - t, z) * Rot(X=-90) * Cylinder(5.0, t, align=(Align.CENTER, Align.CENTER, Align.MIN))
            post = Pos(x, y0, z) * Rot(X=-90) * Cylinder(3.0, P.STANDOFF, align=(Align.CENTER, Align.CENTER, Align.MIN))
            post += Pos(x, y0 + P.STANDOFF, z) * Rot(X=-90) * Cylinder(1.75, 2.2, align=(Align.CENTER, Align.CENTER, Align.MIN))
            post += Pos(x, y0 + P.STANDOFF + 2.2, z) * Rot(X=-90) * Cone(1.75, 1.0, 0.75, align=(Align.CENTER, Align.CENTER, Align.MIN))
            part += post
        part.label = f"sled_template_{name}"
        part.color = BODY
        out[name] = part
    return out


def coupon_sleeves():
    """Clip-on covers for 2020 profile with three clearances, 25 mm long.

    U-shaped: covers three faces, small lips hook behind the fourth face's
    edges. Prints standing up (open side to the side).
    """
    out = {}
    for i, c in enumerate((0.15, 0.25, 0.35)):
        inner = P.PROFILE + 2 * c
        w = P.COVER_T
        outer = inner + 2 * w
        body = Box(outer, outer, 25, align=(Align.CENTER, Align.CENTER, Align.MIN))
        body -= Box(inner, inner, 26, align=(Align.CENTER, Align.CENTER, Align.MIN))
        # open the fourth side, leaving 1.8 mm lips
        body -= Pos(0, -outer / 2 + w / 2, 0) * Box(inner - 3.6, w + 1, 26, align=(Align.CENTER, Align.CENTER, Align.MIN))
        mark = Pos(0, outer / 2 - 0.6, 12.5) * Rot(X=-90) * extrude(Text(f"{c:.2f}", font_size=4), amount=0.7)
        body -= mark
        body = Pos(i * (outer + 6), 0, 0) * body
        body.label = f"coupon_sleeve_{c:.2f}"
        body.color = BODY
        out[body.label] = body
    return out


def lay_flat(part: Part, thin_axis: str) -> Part:
    """Rotate so `thin_axis` points up, then sit it on z = 0."""
    if thin_axis == "y":
        part = Rot(X=90) * part
    elif thin_axis == "-y":
        part = Rot(X=-90) * part
    elif thin_axis == "x":
        part = Rot(Y=90) * part
    return place_min(part, 0, 0, 0)
