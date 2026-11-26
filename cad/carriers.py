"""Fan carriers: printed adapters (plain PETG) that carry one fan each and
CLICK onto the 2020 frame: one end hooks in with a fixed tongue, the other
end snaps an arrow latch into a slot when the carrier is swung shut. No
tools, no metal parts; carriers stay slidable along their rail.

Fans are fixed to a carrier on the bench (silicone anti-vibration pins or
fan screws, 124.5 mm pattern for 140 mm fans).

  top (2)     tongue in the left top rail's inner-face slot; swing up, snaps
              click into the right top rail's bottom-face slot
  floor (2)   tongue in the printed groove on the floor plate; swing down,
              snaps click into the right bottom rail's top-face slot
  front (3)   tongue in the left front post's inner-face slot; swing forward,
              snaps click into the right front post's rear-face slot
  radiator    two PETG-CF carriers in the left panel's hollow, bolted to the
              outer faces of the bottom-left and top-left rails; the radiator
              is the beam between them
"""

from build123d import Plane, Polyline, Pos, Rot, extrude, make_face

from . import params as P
from .shell import FAN_YC, FLOOR_TOP_FAN_XC, H, S, W, box, cyl, one

FAN = P.FAN140
T = 3.0                      # carrier plate thickness
HOLE = P.FAN140_HOLES / 2    # half pattern
PIN = 4.6                    # silicone pin / fan screw hole
M5 = P.M5_CLEAR

# top carriers: plate top flush with the top rails' top faces
TOP_Z1 = H                   # 470
TOP_Z0 = TOP_Z1 - T
TOP_FAN_Z0 = TOP_Z0 - P.FAN140_T
# floor carriers: plate bottom flush with the bottom rails' bottom faces
FLOOR_Z0 = 0.0
FLOOR_Z1 = FLOOR_Z0 + T
FLOOR_FAN_Z0 = FLOOR_Z1
# groove track on the floor plate (left anchor of the floor carriers)
TRACK_Y = (101.0, 113.0)     # between the PSU cradle (y <= 100) and the floor fans (y >= 115)
TRACK_Z1 = 10.0              # track top
GROOVE_Z = (4.0, 7.0)        # groove opening toward the fans
GROOVE_D = 6.0               # groove depth into the track
TONGUE_T = 2.4               # carrier tongue thickness (0.3 clearance each side)


# arrow snap into a 2020 slot ----------------------------------------------
SNAP_HEAD = 7.4              # head width (tune with coupon_snaps, then set here)
SNAP_STEM = 5.4              # stem through the 6.2 mm opening
SNAP_SLIT = 2.2              # gap between the two prongs
SNAP_L = 18.0                # length along the groove
SNAP_BOSS = 8.0              # boss depth behind the face (slit runs into it: long flexing prongs)
SLOT_Y = W - S / 2           # slot centre of the right-hand members (y 270)
SNAP_BOSS_W = 3.2            # boss half-width around the stem (keeps carriers <= 256 mm)
TONGUE_D = 2.0               # fixed tongues reach this far into their slot (past the 1.8 mm lip)
ARM_END = SLOT_Y + SNAP_BOSS_W


def slot_snap(origin, orient, head=SNAP_HEAD):
    """Arrow snap entering a slot at `origin` (slot centre on the face, start
    of the snap along the groove). orient: 'up' (into a bottom face, groove
    along x), 'down' (into a top face, groove along x), 'fwd' (toward -x into
    a rear face, groove along z). Returns (solid incl. boss, relief cutter)."""
    st, hd, g = SNAP_STEM / 2, head / 2, SNAP_SLIT / 2
    lip = P.SLOT_LIP + 0.2
    # cross-section (across the opening = local y, into the slot = local z)
    pts = [(-st, -SNAP_BOSS), (-st, lip), (-hd, lip + 0.7), (-1.4, 5.0),
           (1.4, 5.0), (hd, lip + 0.7), (st, lip), (st, -SNAP_BOSS)]
    snap = extrude(Plane.YZ * make_face(Polyline(*pts, close=True)), amount=SNAP_L)
    snap += box(0, -SNAP_BOSS_W, -SNAP_BOSS, SNAP_L, SNAP_BOSS_W, 0)          # boss on the carrier
    cutter = box(-1, -g, -SNAP_BOSS + 1.5, SNAP_L + 1, g, 6)                    # slit: two prongs
    tf = {"up": Rot(), "down": Rot(X=180), "fwd": Rot(Y=-90)}[orient]
    return Pos(*origin) * (tf * snap), Pos(*origin) * (tf * cutter)


def _add_snaps(p, origins, orient):
    for o in origins:
        sn, cut = slot_snap(o, orient)
        p = (p + sn) - cut
    return p


def _fan_plate(x0, y0, y1, z0, z1):
    """Plate with the fan opening and pattern, fan centred at (x0 + 70, FAN_YC)."""
    xc = x0 + FAN / 2
    p = box(x0, y0, z0, x0 + FAN, y1, z1)
    p -= cyl("z", (xc, FAN_YC, (z0 + z1) / 2), FAN / 2 - 4, z1 - z0 + 2)
    for dx in (-HOLE, HOLE):
        for dy in (-HOLE, HOLE):
            p -= cyl("z", (xc + dx, FAN_YC + dy, (z0 + z1) / 2), PIN / 2, z1 - z0 + 2)
    return p


# the front tray post's top/bottom stubs cross the carriers' left ends
STUB = (P.TRAY_POST_FRONT_X - 2, P.TRAY_POST_FRONT_X + S + 2)        # x range incl. clearance


def _stub_notch(p, x0, z0, z1):
    if x0 < STUB[1] and x0 + FAN > STUB[0]:
        p -= box(STUB[0], S - 10, z0, STUB[1], P.TRAY_Y + 2, z1)
    return p


def top_carrier(name, x0):
    """Spans the inner faces of the top rails (y 20..260)."""
    y0, y1 = S, W - S
    p = _fan_plate(x0, y0, y1, TOP_Z0, TOP_Z1)
    # lighten the part over the rear chamber
    p -= box(x0 + 14, y0 + 14, TOP_Z0 - 1, x0 + FAN - 14, P.FAN_Y0 - 8, TOP_Z1 + 1)
    zc = H - S / 2                                             # slot centre of the rails' inner faces
    # left: downturned tab with a tongue that slides into the left rail's inner-face slot
    p += box(x0 + 20, y0, zc - 8, x0 + FAN - 20, y0 + 3, TOP_Z1)
    p += box(x0 + 20, y0 - TONGUE_D, zc - 2.7, x0 + FAN - 20, y0, zc + 2.7)
    # right: downturned beam + arm under the right top rail, snaps up into its bottom-face slot
    zr = H - S                                                 # rail bottom face (450)
    p += box(x0 + 20, y1 - 3, zr - 4, x0 + FAN - 20, y1, TOP_Z1)
    p += box(x0 + 20, y1 - 3, zr - 4, x0 + FAN - 20, ARM_END, zr)
    p = _add_snaps(p, [(x, SLOT_Y, zr) for x in (x0 + 31, x0 + FAN - 49)], "up")
    p = _stub_notch(p, x0, H - S - 12, H + 5)
    return one(name, p)


def floor_carrier(name, x0):
    """From the floor-plate groove track (tongue, no screw) to the right bottom rail."""
    y1 = W - S
    yt = TRACK_Y[1]
    p = _fan_plate(x0, yt, y1, FLOOR_Z0, FLOOR_Z1)
    # left: web up to a tongue that slides into the groove
    zt = sum(GROOVE_Z) / 2
    p += box(x0 + 20, yt + 0.3, FLOOR_Z0, x0 + FAN - 20, yt + 1.9, zt + TONGUE_T / 2 + 2)
    p += box(x0 + 20, yt - GROOVE_D + 0.5, zt - TONGUE_T / 2, x0 + FAN - 20, yt + 0.3, zt + TONGUE_T / 2)
    # right: upturned beam + arm over the right bottom rail, snaps down into its top-face slot
    p += box(x0 + 20, y1 - 3, FLOOR_Z0, x0 + FAN - 20, y1, S + 4)
    p += box(x0 + 20, y1 - 3, S, x0 + FAN - 20, ARM_END, S + 4)
    p = _add_snaps(p, [(x, SLOT_Y, S) for x in (x0 + 31, x0 + FAN - 49)], "down")
    p = _stub_notch(p, x0, -1, S + 2)
    return one(name, p)


def floor_track(x0, x1):
    """Groove track moulded onto the floor plate: the floor carriers' tongues
    slide into it (no loose parts)."""
    rib = box(x0, TRACK_Y[0], 0, x1, TRACK_Y[1], TRACK_Z1)
    rib -= box(x0 - 1, TRACK_Y[1] - GROOVE_D, GROOVE_Z[0], x1 + 1, TRACK_Y[1] + 1, GROOVE_Z[1])
    rib -= box(STUB[0], TRACK_Y[0] - 1, -1, STUB[1], P.TRAY_Y + 0.5, TRACK_Z1 + 1)   # gap for the tray-post stub
    return rib


def front_carriers():
    """Front fans: tongue into the left front post's inner-face slot, swing
    forward, snaps click into the right front post's rear-face slot. The
    plate reaches behind the right post (y 17.5..273.2, < 256 mm)."""
    out = {}
    x0, x1 = P.FRONT_FAN_POST_X - P.FAN_TILE_T, P.FRONT_FAN_POST_X       # x 20..23
    edges = [S, 165, 305, H - S]
    h = HOLE
    for i in range(3):
        z0, z1 = edges[i], edges[i + 1]
        zc = S + 5 + i * FAN + FAN / 2
        t = box(x0, S, z0, x1, ARM_END, z1)
        t -= cyl("x", (x0 + 1.5, FAN_YC, zc), FAN / 2 - 4, 6)
        for dy in (-h, h):
            for dz in (-h, h):
                t -= cyl("x", (x0 + 1.5, FAN_YC + dy, zc + dz), PIN / 2, 6)
        t -= box(x0 - 1, S + 14, z0 + 14, x1 + 1, P.FAN_Y0 - 10, z1 - 14)   # lighten in front of the open zone
        # left: tab along the left post's inner face with a tongue in its slot
        t += box(3, S, z0 + 4, x0, S + 3, z1 - 4)
        t += box(S / 2 - SNAP_STEM / 2, S - TONGUE_D, z0 + 10, S / 2 + SNAP_STEM / 2, S, z1 - 10)
        # right: snaps forward into the right post's rear-face slot
        t = _add_snaps(t, [(x0, SLOT_Y, z) for z in (z0 + 22, z1 - 40)], "fwd")
        out.update(one(f"front_fan_carrier_{i+1}", t))
    return out


def coupon_snaps():
    """Test piece: three snaps with head widths 7.0 / 7.4 / 7.8 on a strip;
    try it on a 2020 offcut and set SNAP_HEAD to the one that clicks firmly."""
    from build123d import Text
    base = box(0, -6, -12, 3 * (SNAP_L + 8) + 4, 6, -SNAP_BOSS)
    for i, hw in enumerate((7.0, 7.4, 7.8)):
        sn, cut = slot_snap((4 + i * (SNAP_L + 8), 0, 0), "up", head=hw)
        base = (base + sn) - cut
        base -= Pos(4 + i * (SNAP_L + 8) + SNAP_L / 2, 0, -12.01) * extrude(Text(f"{hw:.1f}", font_size=4), amount=0.6)
    base.label = "coupon_snaps"
    return {"coupon_snaps": base}


# radiator carriers --------------------------------------------------------
RAD_T = 5.0                                   # in the left panel's hollow, y -5..0
RAD_PITCH = (P.RAD_L - 3 * 120) / 2 + 120


def _rad_carrier(name, fan_i, z0, z1, bolt_z):
    """Frame around one radiator fan position, bolted to a left rail."""
    x0, x1 = P.RAD_X0 - 5, P.RAD_X0 + P.RAD_W + 5
    xc = P.RAD_X0 + P.RAD_W / 2
    zc = P.RAD_Z0 + 60 + fan_i * RAD_PITCH
    p = box(x0, -RAD_T, z0, x1, 0, z1)
    p -= cyl("y", (xc, -RAD_T / 2, zc), 54, RAD_T + 2)                          # exhaust opening
    h = P.FAN120_HOLES / 2
    for dx in (-h, h):                                                           # radiator screws
        for dz in (-h, h):
            p -= cyl("y", (xc + dx, -RAD_T / 2, zc + dz), 2.0, RAD_T + 2)
    for x in (xc - 40, xc + 40):                                                 # M5 thumbscrews into the rail
        p -= cyl("y", (x, -RAD_T / 2, bolt_z), M5 / 2, RAD_T + 2)
    return one(name, p)


def rad_carriers():
    out = {}
    out.update(_rad_carrier("rad_carrier_bottom", 0, 2.0, P.RAD_Z0 + 120 + 8, S / 2))
    top_zc = P.RAD_Z0 + 60 + 2 * RAD_PITCH
    out.update(_rad_carrier("rad_carrier_top", 2, top_zc - 68, H - 2.0, H - S / 2))
    return out


def rad_carrier_envelopes(clear=0.4):
    """Pockets the left panel needs for the radiator carriers."""
    x0, x1 = P.RAD_X0 - 5 - clear, P.RAD_X0 + P.RAD_W + 5 + clear
    top_zc = P.RAD_Z0 + 60 + 2 * RAD_PITCH
    return [box(x0, -RAD_T - clear, 2.0 - clear, x1, 1, P.RAD_Z0 + 128 + clear),
            box(x0, -RAD_T - clear, top_zc - 68 - clear, x1, 1, H - 2.0 + clear)]


FAN_X0 = tuple(xc - FAN / 2 for xc in FLOOR_TOP_FAN_XC)     # default positions (slidable)


def fan_carriers():
    out = {}
    for i, x0 in enumerate(FAN_X0):
        out.update(top_carrier(f"top_fan_carrier_{i+1}", x0))
        out.update(floor_carrier(f"floor_fan_carrier_{i+1}", x0))
    out.update(front_carriers())
    out.update(rad_carriers())
    return out
