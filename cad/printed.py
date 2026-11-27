"""Printed parts (PETG), modelled in frame coordinates.

Each builder returns {name: Part}. `lay_flat` turns a part into its print
orientation for STL export.
"""

from build123d import (
    Align, Box, Color, Cylinder, Location, Part, Pos, Rot, Text, extrude,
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


# sled fixings (x, z): front tray post below/above the board, rear tray post above it
_BOARD_TOP = P.BOARD_Z0 + P.BOARD_L
SLED_FIX = [(P.TRAY_POST_FRONT_X + 10, P.MAIN_FLOOR_Z + 12),
            (P.TRAY_POST_FRONT_X + 10, _BOARD_TOP + 25), (P.TRAY_POST_FRONT_X + 10, P.FRAME_H - P.PROFILE - 15),
            (P.TRAY_POST_REAR_X + 10, _BOARD_TOP + 25), (P.TRAY_POST_REAR_X + 10, P.FRAME_H - P.PROFILE - 15)]
RIB_D, RIB_D_PSU = 12.0, 3.5                   # rib depth; shallow where the PSU sits behind the sled
PSU_X0 = P.PSU_REAR_X - P.PSU_L - 2
PSU_Z1 = P.PROFILE + P.PSU_W + 4
_RX0, _RX1 = P.TRAY_POST_FRONT_X + P.PROFILE + 2, P.TRAY_POST_REAR_X - 2
SLED_RIBS = ([(_RX0, z, _RX1, z + 3) for z in (P.MAIN_FLOOR_Z + 4, 230.0, 300.0, _BOARD_TOP + 8, P.FRAME_H - P.PROFILE - 6)]
             + [(x, P.MAIN_FLOOR_Z + 4, x + 3, P.FRAME_H - P.PROFILE - 3) for x in (_RX0 + 20, 340.0, _RX1 - 3)])
# bottom edge: the lower tile reaches down in front of the bottom tray rail
# (y 90..110) and screws into its front-face slot (z 10): bottom fixing
# outside the board footprint, and it hides the rail face
SLED_BOTTOM_Z = 2.0
SLED_BOTTOM_X1 = P.FRAME_D - P.PROFILE - 0.5            # stops before the rear bottom y-rail
SLED_BOTTOM_SCREWS = (215.0, 300.0, 390.0)


def motherboard_tray():
    """Motherboard sled: two tiles (split at TRAY_SPLIT_Z, bonded into one
    sled with tongue-and-groove + glue) and two grommet strips in front.

    The board is fitted to the sled at the desk; the sled then goes into the
    case with 6 M5 thumbscrews into drop-in T-nuts, all outside the board's
    footprint: front tray post (1 below, 2 above the board), rear tray post
    (2 above the board), and 3 screws each along the bottom and top edges into
    the front faces of the bottom / top tray rails. Ribs on the rear-chamber side stiffen
    the sled between the posts (shallow where the PSU sits behind it).
    """
    y0, t = P.TRAY_Y, P.TRAY_T
    t_ = t
    x0, x1 = P.TRAY_X0, P.FRAME_D
    z_lo, z_hi, zs = P.MAIN_FLOOR_Z, P.FRAME_H - P.PROFILE, P.TRAY_SPLIT_Z
    post_xs = (P.TRAY_POST_FRONT_X + 10, P.TRAY_POST_REAR_X + 10)

    sx = P.BOARD_REAR_X - P.SOCKET_FROM_REAR
    sz = P.BOARD_Z0 + P.SOCKET_FROM_IO_EDGE
    eps0, eps1 = (P.BOARD_REAR_X - r for r in reversed(P.EPS_FROM_REAR))

    parts = {}
    for name, za, zb in (("tray_lower", z_lo, zs), ("tray_upper", zs, z_hi)):
        tile = Pos(x0, y0, za) * Box(x1 - x0, t, zb - za, align=MIN3)
        # printed standoffs on the board side (replace metal standoffs),
        # M3 insert in the top; the board screws straight into them
        for fr, ft in P.BOARD_HOLES:
            hx, hz = _board_hole_xz(fr, ft)
            if not (za + 6 < hz < zb - 6):
                continue
            tile += Pos(hx, y0 + t, hz) * Rot(X=-90) * Cylinder(4.5, P.STANDOFF, align=(Align.CENTER, Align.CENTER, Align.MIN))
            tile -= Pos(hx, y0 + t + P.STANDOFF - 6.5, hz) * Rot(X=-90) * Cylinder(
                P.INSERT_M3_D / 2, 7, align=(Align.CENTER, Align.CENTER, Align.MIN))
        # sled fixings (thumbscrews), outside the board footprint
        for px, pz in SLED_FIX:
            if za < pz < zb:
                tile -= Pos(px, y0 - 1, pz) * Rot(X=-90) * Cylinder(M5_CLEAR / 2, t + 2, align=(Align.CENTER, Align.CENTER, Align.MIN))
        # stiffening ribs on the rear-chamber side, between the posts
        for rx0, rz0, rx1, rz1 in SLED_RIBS:
            a0, a1 = max(rz0, za), min(rz1, zb)
            if a0 >= a1:
                continue
            rib = Pos(rx0, y0 - RIB_D, a0) * Box(rx1 - rx0, RIB_D, a1 - a0, align=MIN3)
            if za < PSU_Z1:
                rib -= Pos(PSU_X0 - 1, y0 - RIB_D - 1, za - 1) * Box(x1 - PSU_X0 + 2, RIB_D - RIB_D_PSU + 1, PSU_Z1 - za + 1, align=MIN3)
            tile += rib
        # M3 inserts along the front edge for the grommet strip flange
        for z in (za + 25, (za + zb) / 2, zb - 25):
            tile -= Pos(x0 + 5, y0 - 1, z) * Rot(X=-90) * Cylinder(P.INSERT_M3_D / 2, P.INSERT_M3_L + 1, align=(Align.CENTER, Align.CENTER, Align.MIN))
        if name == "tray_upper":
            top = Pos(x0, y0, zb - 1) * Box(SLED_BOTTOM_X1 - x0, t_, P.FRAME_H - zb + 1, align=MIN3)
            for sx in SLED_BOTTOM_SCREWS:
                top -= Pos(sx, y0 - 1, P.FRAME_H - P.PROFILE / 2) * Rot(X=-90) * Cylinder(M5_CLEAR / 2, t_ + 2, align=(Align.CENTER, Align.CENTER, Align.MIN))
            tile += top
        if name == "tray_lower":
            skirt = Pos(x0, y0, SLED_BOTTOM_Z) * Box(SLED_BOTTOM_X1 - x0, t, za - SLED_BOTTOM_Z + 1, align=MIN3)
            for sx in SLED_BOTTOM_SCREWS:
                skirt -= Pos(sx, y0 - 1, P.PROFILE / 2) * Rot(X=-90) * Cylinder(M5_CLEAR / 2, t + 2, align=(Align.CENTER, Align.CENTER, Align.MIN))
            tile += skirt
            # ledge on the front face carries the floor covers' tray-side edge
            # (z 25..28: above the floor fans, under the covers)
            tile += Pos(x0 + 0.5, y0 + t, P.MAIN_FLOOR_Z - 5) * Box(SLED_BOTTOM_X1 - x0 - 1, 4, 3, align=MIN3)
        parts[name] = tile

    # cut-outs: CPU backplate access, EPS pass-through below the board,
    # header pass-through above the board (inverted bottom edge)
    cuts = [
        Pos(sx - 45, y0 - 10, sz - 60) * Box(90, 30, 120, align=MIN3),
        Pos(eps0 - 6, y0 - 10, z_lo + 4) * Box(eps1 - eps0 + 12, 30, P.BOARD_Z0 - z_lo - 6, align=MIN3),
        Pos(220, y0 - 10, P.BOARD_Z0 + P.BOARD_L + 6) * Box(180, 30, 20, align=MIN3),
    ]
    for k in parts:
        for c in cuts:
            parts[k] = parts[k] - c

    # grommet strips in front of the tiles
    for name, za, zb in (("tray_strip_lower", z_lo, zs), ("tray_strip_upper", zs, z_hi)):
        strip = Pos(P.TRAY_STRIP_X0, y0, za) * Box(x0 - P.TRAY_STRIP_X0, t, zb - za, align=MIN3)
        flange = Pos(x0 - 5, y0 - 2.5, za) * Box(15, 2.5, zb - za, align=MIN3)              # lap flange behind the tray tile,
        flange += Pos(x0 - 5, y0 - 2.5, za) * Box(4.9, 2.8, zb - za, align=MIN3)            # joined into the strip's back
        strip += flange
        for z in (za + 25, (za + zb) / 2, zb - 25):
            strip -= Pos(x0 + 5, y0 - 4, z) * Rot(X=-90) * Cylinder(1.7, 6, align=(Align.CENTER, Align.CENTER, Align.MIN))
        # cable slots (24-pin, front panel, fans)
        slot_h = 70
        z = za + 25
        while z + slot_h < zb - 15:
            strip -= Pos(P.TRAY_STRIP_X0 + 6, y0 - 1, z) * Box(x0 - P.TRAY_STRIP_X0 - 12, t + 2, slot_h, align=MIN3)
            z += slot_h + 20
        parts[name] = strip

    for k, v in parts.items():
        v.label = k
        v.color = ACCENT if "strip" in k else BODY
    return parts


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
