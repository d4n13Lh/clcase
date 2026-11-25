"""Fan carriers: printed adapters that carry one fan each and mount to the
2020 frame with M5 thumbscrews into drop-in T-nuts (no extra aluminium).

Fans are fixed to a carrier on the bench (silicone anti-vibration pins or
fan screws, 124.5 mm pattern for 140 mm fans); the carrier then goes into
the case with one or two thumbscrews and can slide along its rail.

  top (2)     left top rail (tongue in the inner-face slot) <-> right top rail
              (thumbscrew), carrier top flush with the rail tops, fan hangs below
  floor (2)   tongue slides into a printed groove track on the floor plate <->
              right bottom rail (thumbscrew), fan stands on the carrier
  front (3)   front fan post <-> right front post (thumbscrews), see shell
  radiator    two PETG-CF carriers in the left panel's hollow, bolted to the
              outer faces of the bottom-left and top-left rails; the radiator
              is the beam between them
"""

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
    p += box(x0 + 20, y0 - 3.5, zc - 2.7, x0 + FAN - 20, y0, zc + 2.7)
    # right: downturned tab, M5 thumbscrew into a drop-in T-nut
    p += box(x0 + 20, y1 - 3, zc - 8, x0 + FAN - 20, y1, TOP_Z1)
    for x in (x0 + 40, x0 + FAN - 40):
        p -= cyl("y", (x, y1 - 1.5, zc), M5 / 2, 6)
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
    # right: upturned tab, M5 thumbscrew into the right rail's inner-face slot
    p += box(x0 + 20, y1 - 3, FLOOR_Z0, x0 + FAN - 20, y1, S - 2)
    for x in (x0 + 40, x0 + FAN - 40):
        p -= cyl("y", (x, y1 - 1.5, S / 2), M5 / 2, 6)
    p = _stub_notch(p, x0, -1, S + 2)
    return one(name, p)


def floor_track(x0, x1):
    """Groove track moulded onto the floor plate: the floor carriers' tongues
    slide into it (no loose parts)."""
    rib = box(x0, TRACK_Y[0], 0, x1, TRACK_Y[1], TRACK_Z1)
    rib -= box(x0 - 1, TRACK_Y[1] - GROOVE_D, GROOVE_Z[0], x1 + 1, TRACK_Y[1] + 1, GROOVE_Z[1])
    rib -= box(STUB[0], TRACK_Y[0] - 1, -1, STUB[1], P.TRAY_Y + 0.5, TRACK_Z1 + 1)   # gap for the tray-post stub
    return rib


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
    out.update(rad_carriers())
    return out
