"""Fan cassettes and filters: every fan comes out from the OUTSIDE.

  front (3)   the front frame is the front fan cassette (fans pinned to its
              back, see exterior.front_panel): pull the fin cover, undo 4
              thumbscrews, the cassette comes out forward
  top (2)     one cassette per fan: a plate that drops into a rebate in the
              fixed top plate, the fan hangs below it. Lift off the top cover
              and its filter, lift the cassette out
  floor (2)   one cassette per fan: a plate in an opening of the fixed floor
              plate, the fan stands on it. Tip the case, take off the bottom
              plate, undo 2 thumbscrews (into the right bottom rail), the
              cassette hooks off the floor plate's edge and drops out
  radiator    two carriers outside the frame (in the left panel's hollow):
              take off the left panel, undo 4 thumbscrews, tilt the radiator
              out sideways on its tubes

Filters are fully printed (thin lattice: print with 0 top/bottom layers,
the infill forms the mesh) in separate frames held by 6 x 2 mm magnets.
Fans are fixed with silicone anti-vibration pins or fan screws (124.5 mm).
"""

from . import params as P
from .shell import FAN_YC, FLOOR_TOP_FAN_XC, H, MESH, S, W, box, cyl, one

FAN = P.FAN140
HOLE = P.FAN140_HOLES / 2    # half pattern
PIN = 4.6                    # silicone pin / fan screw hole
M5 = P.M5_CLEAR
FILTER_T = 2.5               # printed filter thickness
FMAG = (6.2, 2.1)            # 6 x 2 mm filter magnets (pocket dia, depth)
HEAD_POCKET = (10.0, 2.0)    # filter underside pockets over fan pin / screw heads

FAN_X0 = tuple(xc - FAN / 2 for xc in FLOOR_TOP_FAN_XC)     # x 130, 270

# top cassettes: plate flush with the top of the fixed top plate
Z_PLATE = H + P.TOP_PLATE_T                   # 475
TOP_CASSETTE_T = 3.0
TOP_CASSETTE_Y = (P.FAN_Y0 - 10, P.FAN_Y0 + FAN + 10)        # y 105..265 (ledges in y)
TOP_FAN_Z0 = Z_PLATE - TOP_CASSETTE_T - P.FAN140_T           # 447
# floor cassettes: plate in the fixed floor plate (z -3..0), fan stands on it
FLOOR_FAN_Z0 = 0.0
FLOOR_OPEN_Y = (107.0, W - S / 2 + 3.6)       # opening in the floor plate (to under the right rail)
FLOOR_LIP_Y = (101.0, FLOOR_OPEN_Y[0])        # lip resting on the floor plate's edge
FLOOR_BOLT_Y = W - S / 2                      # thumbscrews into the right bottom rail's bottom-face slot

# the front tray post's bottom stub crosses the floor cassettes' lip
STUB = (P.TRAY_POST_FRONT_X - 2, P.TRAY_POST_FRONT_X + S + 2)


def _fan_holes(p, axis, xc, yc, zc, t):
    """Fan opening + pin/screw pattern through a plate (normal = axis)."""
    p -= cyl(axis, (xc, yc, zc), FAN / 2 - 4, t + 2)
    for da in (-HOLE, HOLE):
        for db in (-HOLE, HOLE):
            c = {"z": (xc + da, yc + db, zc), "x": (xc, yc + da, zc + db)}[axis]
            p -= cyl(axis, c, PIN / 2, t + 2)
    return p


def _mag_corners(c1, c2, half1, half2):
    return [(c1 + s1 * half1, c2 + s2 * half2) for s1 in (-1, 1) for s2 in (-1, 1)]


def _mag_sides(c1, c2, half1, half2):
    return [(c1 - half1, c2), (c1 + half1, c2), (c1, c2 - half2), (c1, c2 + half2)]


TOP_MAG = (63.0, 70.0)       # top filter magnets: middle of each side, around the fan centre


# --- top -----------------------------------------------------------------------

def top_cassette(i):
    x0 = FAN_X0[i]
    xc = x0 + FAN / 2
    z0, z1 = Z_PLATE - TOP_CASSETTE_T, Z_PLATE
    p = box(x0 + 0.2, TOP_CASSETTE_Y[0] + 0.3, z0, x0 + FAN - 0.2, TOP_CASSETTE_Y[1] - 0.3, z1)
    p = _fan_holes(p, "z", xc, FAN_YC, (z0 + z1) / 2, TOP_CASSETTE_T)
    for x, y in _mag_sides(xc, FAN_YC, *TOP_MAG):                              # filter magnets
        p -= cyl("z", (x, y, z1 - FMAG[1] / 2 + 0.01), FMAG[0] / 2, FMAG[1])
    for x, y in ((x0 + 20, TOP_CASSETTE_Y[0] + 5), (x0 + FAN - 20, TOP_CASSETTE_Y[1] - 5)):   # locating pins
        p += cyl("z", (x, y, z0 - 1.0), 1.9, 2.0)
    return one(f"top_fan_cassette_{i+1}", p)


def top_filter(i):
    x0 = FAN_X0[i]
    xc = x0 + FAN / 2
    z0 = Z_PLATE
    f = box(x0 + 1, FAN_YC - 74, z0, x0 + FAN - 1, FAN_YC + 74, z0 + FILTER_T)   # inside the top cover's rims
    for x, y in _mag_sides(xc, FAN_YC, *TOP_MAG):
        f -= cyl("z", (x, y, z0 + FMAG[1] / 2 - 0.01), FMAG[0] / 2, FMAG[1])
    for da in (-HOLE, HOLE):                                                   # clear the fan pin heads
        for db in (-HOLE, HOLE):
            f -= cyl("z", (xc + da, FAN_YC + db, z0 + HEAD_POCKET[1] / 2 - 0.01), HEAD_POCKET[0] / 2, HEAD_POCKET[1])
    return one(f"top_filter_{i+1}", f, MESH)


def top_rebate():
    """What the fixed top plate gives up for the cassettes (rebate + fan opening + pin holes)."""
    x0, x1 = FAN_X0[0] - 0.4, FAN_X0[-1] + FAN + 0.4
    rebate = box(x0, TOP_CASSETTE_Y[0], Z_PLATE - TOP_CASSETTE_T, x1, TOP_CASSETTE_Y[1], Z_PLATE + 1)
    opening = box(x0, P.FAN_Y0 - 0.4, H - 1, x1, P.FAN_Y0 + FAN + 0.4, Z_PLATE + 1)
    pins = []
    for x0_ in FAN_X0:
        for x, y in ((x0_ + 20, TOP_CASSETTE_Y[0] + 5), (x0_ + FAN - 20, TOP_CASSETTE_Y[1] - 5)):
            pins.append(cyl("z", (x, y, H + 1), 2.1, 4))
    return rebate, opening, pins


# --- floor ---------------------------------------------------------------------

def floor_cassette(i):
    x0 = FAN_X0[i]
    xc = x0 + FAN / 2
    t = P.FLOOR_PLATE_T
    p = box(x0 + 0.2, FLOOR_OPEN_Y[0] + 0.3, -t, x0 + FAN - 0.2, FLOOR_OPEN_Y[1] - 0.3, 0)
    p = _fan_holes(p, "z", xc, FAN_YC, -t / 2, t)
    # lip over the floor plate's edge (the hook) + web joining it to the plate
    p += box(x0 + 10, FLOOR_LIP_Y[0], 0, x0 + FAN - 10, FLOOR_LIP_Y[1] + 2.4, 2)
    if x0 < STUB[1] and x0 + FAN > STUB[0]:
        p -= box(STUB[0], FLOOR_LIP_Y[0] - 1, -0.5, STUB[1], P.TRAY_Y + 0.5, 3)
    for x in (x0 + 30, x0 + FAN - 30):                                         # thumbscrews up into the rail
        p -= cyl("z", (x, FLOOR_BOLT_Y, -t / 2), M5 / 2, t + 2)
    return one(f"floor_fan_cassette_{i+1}", p)


def floor_opening():
    return box(FAN_X0[0] - 0.3, FLOOR_OPEN_Y[0], -P.FLOOR_PLATE_T - 1, FAN_X0[-1] + FAN + 0.3, FLOOR_OPEN_Y[1], 1)


# --- front filters (sit in pockets in the front fan cassette) --------------------

FRONT_FILTER_Y = (P.FAN_Y0 - 5, P.FAN_Y0 + FAN + 5)                      # y 110..260
FRONT_FILTER_Z = [(S + 1, 164.5), (165.5, 304.5), (305.5, H - S - 1)]     # one per fan


def front_filter_mags(z0, z1):
    yc = sum(FRONT_FILTER_Y) / 2
    return _mag_corners(yc, (z0 + z1) / 2, (FRONT_FILTER_Y[1] - FRONT_FILTER_Y[0]) / 2 - 4, (z1 - z0) / 2 - 4)


def front_filters(x_front):
    """Printed filters in the cassette's front pockets (x_front = pocket face)."""
    out = {}
    for i, (z0, z1) in enumerate(FRONT_FILTER_Z):
        f = box(x_front, FRONT_FILTER_Y[0] + 0.3, z0 + 0.3, x_front + FILTER_T, FRONT_FILTER_Y[1] - 0.3, z1 - 0.3)
        for y, z in front_filter_mags(z0, z1):
            f -= cyl("x", (x_front + FILTER_T - FMAG[1] / 2 + 0.01, y, z), FMAG[0] / 2, FMAG[1])
        zc = S + 5 + i * FAN + FAN / 2
        for da in (-HOLE, HOLE):
            for db in (-HOLE, HOLE):
                f -= cyl("x", (x_front + FILTER_T - HEAD_POCKET[1] / 2 + 0.01, FAN_YC + da, zc + db), HEAD_POCKET[0] / 2, HEAD_POCKET[1])
        out.update(one(f"front_filter_{i+1}", f, MESH))
    return out


# --- PSU intake filter (flush in the left panel's outer face) ---------------------

PSU_FILTER_X = (P.PSU_REAR_X - P.PSU_L + 3, P.FRAME_D - S)      # x 258..410
PSU_FILTER_Z = (S + 1, S + P.PSU_W - 1)                          # z 21..169


def psu_filter_mags():
    return _mag_corners(sum(PSU_FILTER_X) / 2, sum(PSU_FILTER_Z) / 2,
                        (PSU_FILTER_X[1] - PSU_FILTER_X[0]) / 2 - 4, (PSU_FILTER_Z[1] - PSU_FILTER_Z[0]) / 2 - 4)


def psu_filter(y_out):
    f = box(PSU_FILTER_X[0] + 0.3, y_out, PSU_FILTER_Z[0] + 0.3, PSU_FILTER_X[1] - 0.3, y_out + FILTER_T, PSU_FILTER_Z[1] - 0.3)
    for x, z in psu_filter_mags():
        f -= cyl("y", (x, y_out + FILTER_T - FMAG[1] / 2 + 0.01, z), FMAG[0] / 2, FMAG[1])
    return one("psu_filter", f, MESH)


# --- radiator carriers ------------------------------------------------------------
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


def fan_carriers():
    """Top/floor cassettes, top filters and the radiator carriers (front
    cassette, front and PSU filters are built with their panels)."""
    out = {}
    for i in range(len(FAN_X0)):
        out.update(top_cassette(i))
        out.update(top_filter(i))
        out.update(floor_cassette(i))
    out.update(rad_carriers())
    return out
