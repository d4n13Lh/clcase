"""Faceted-cyber exterior: every outer part is cut from one faceted hull.

The hull is the case outline (side profile with a large front-top facet and
small chamfers, extruded across the width, side outlines chamfered). Each
panel = hull ∩ its slab, so chamfers and facets run continuously across
panel seams. Light lines are translucent PETG inserts in channels, with an
LED strip behind each.
"""

from functools import lru_cache

from build123d import (
    HexLocations, Plane, Polyline, Pos, RegularPolygon, Rot, Sketch, chamfer,
    extrude, make_face,
)

from . import params as P
from .shell import (
    ACCENT, ACCENT_TRANS, ACRYLIC, BODY, D, FAN_YC, FLOOR_TOP_FAN_XC, H, S,
    TPU, W, X_F, X_R, Y_L, Y_R, box, cyl, one, slots, split,
)

Z_BOT = -P.FEET_H + 5                       # bottom of the skirt
Z_PLATE = H + P.TOP_PLATE_T                 # top of the top fan plate
Z_TOP = Z_PLATE + P.TOP_COVER_T             # top of the case
FACET = 24.0                                # front-top facet (larger exposes the top-front rail)
CH = 10.0                                   # other profile corners
SIDE_CH = 4.0                               # chamfer on the side outlines
COL_Y1 = 105.0                              # control column / grille boundary
FRONT_IN = P.FRONT_FAN_X0                   # inner face of the front panel

# handle pocket: above the rear chamber, centred front-to-back
POCKET = (175.0, 24.0, 305.0, 86.0)         # x0, y0, x1, y1 (tub stays clear of the tray post at y 90)
POCKET_Z0 = H - 33.0


@lru_cache(maxsize=1)
def hull():
    pts = [
        (X_F, Z_BOT + CH), (X_F + CH, Z_BOT), (X_R - CH, Z_BOT), (X_R, Z_BOT + CH),
        (X_R, Z_TOP - CH), (X_R - CH, Z_TOP), (X_F + FACET, Z_TOP), (X_F, Z_TOP - FACET),
    ]
    width = Y_R - Y_L
    prof = extrude(make_face(Polyline(*pts, close=True)), amount=width)
    solid = Pos(0, Y_R, 0) * (Rot(X=90) * prof)
    side_edges = [e for e in solid.edges()
                  if abs(e.center().Y - Y_L) < 0.01 or abs(e.center().Y - Y_R) < 0.01]
    return chamfer(side_edges, length=SIDE_CH)


def clip(part):
    return part & hull()


def hex_cut(y0, y1, z0, z1, x0, x1, r=6.5, gap=2.2):
    """Hex holes through x0..x1 filling the y/z rectangle."""
    apothem = r * 3 ** 0.5 / 2
    pitch = 2 * apothem + gap
    ny = int((y1 - y0) / (pitch * 0.866)) + 2
    nz = int((z1 - z0) / pitch) + 2
    sk = Sketch() + (HexLocations(apothem + gap / 2, ny, nz) * RegularPolygon(r, 6, rotation=30))
    tool = extrude(Plane.YZ * sk, amount=x1 - x0)
    tool = Pos(x0, (y0 + y1) / 2, (z0 + z1) / 2) * tool
    return tool & box(x0 - 1, y0, z0, x1 + 1, y1, z1)


def light(name, part):
    return one(name, part, ACCENT_TRANS)


# --- Base ------------------------------------------------------------------

def floor_plate():
    t = P.FLOOR_PLATE_T
    p = box(0, 0, -t, D, W, 0)
    for xc in FLOOR_TOP_FAN_XC:
        p -= cyl("z", (xc, FAN_YC, -t / 2), 66, t + 2)
    return split("floor_plate", clip(p), xs=[D / 2], ys=[110])


def base_skirt():
    z1, t = -P.FLOOR_PLATE_T, 4.0
    ring = clip(box(X_F - 1, Y_L - 1, Z_BOT, X_R + 1, Y_R + 1, z1))
    ring -= box(X_F + t, Y_L + t, Z_BOT - 1, X_R - t, Y_R - t, z1 + 1)
    ring -= box(X_F - 1, 108, -17, X_F + t + 1, 264, z1 + 1)            # filter drawer opening
    for a, b in ((40, 180), (250, 400)):                                # side air inlets
        ring = slots(ring, "y", a, b, Z_BOT + 5, z1 - 3, Y_L - 1, Y_R + 1, 6, 10, along="v")
    parts = split("base_skirt", ring, xs=[210], ys=[140])
    # angled feet (TPU pads) under the corners
    for i, (x, y) in enumerate(((X_F + 12, Y_L + 10), (X_F + 12, Y_R - 50), (X_R - 62, Y_L + 10), (X_R - 62, Y_R - 50))):
        foot = box(x, y, -P.FEET_H, x + 50, y + 40, Z_BOT)
        foot = chamfer([e for e in foot.edges() if abs(e.center().Z + P.FEET_H) < 0.01], length=4)
        parts.update(one(f"foot_{i+1}", foot, TPU))
    return parts


# --- Top -----------------------------------------------------------------

def _pocket_cut(z0, z1):
    x0, y0, x1, y1 = POCKET
    return box(x0, y0, z0, x1, y1, z1)


def top_fan_plate():
    t = P.TOP_PLATE_T
    p = box(0, 0, H, D, W, H + t)
    for xc in FLOOR_TOP_FAN_XC:
        p -= cyl("z", (xc, FAN_YC, H + t / 2), 66, t + 2)
    p -= box(POCKET[0] - 3, 0, H - 1, POCKET[2] + 3, POCKET[3] + 3, H + t + 1)   # pocket tub + flange
    return split("top_fan_plate", clip(p), xs=[D / 2], ys=[110])


def top_cover():
    p = clip(box(X_F - 1, Y_L - 1, Z_PLATE, X_R + 1, Y_R + 1, Z_TOP + 1))
    # hex vents over the top fans (cut along z)
    for xc in FLOOR_TOP_FAN_XC:
        vent = _hex_z(xc - 62, xc + 62, P.FAN_Y0 + 8, W - S - 8, Z_PLATE - 1, Z_TOP + 1)
        p -= vent
    p -= _pocket_cut(Z_PLATE - 1, Z_TOP + 1)
    # light-line channel along the window-side top edge
    ch = box(30, W - 12, Z_TOP - 3, 400, W - 8, Z_TOP + 1)
    p -= ch
    out = split("top_cover", p, xs=[210], ys=[140])
    out.update(split("light_top", box(30, W - 12, Z_TOP - 3, 400, W - 8, Z_TOP), xs=[215], color=ACCENT_TRANS))
    return out


def _hex_z(x0, x1, y0, y1, z0, z1, r=6.5, gap=2.2):
    apothem = r * 3 ** 0.5 / 2
    pitch = 2 * apothem + gap
    nx = int((x1 - x0) / (pitch * 0.866)) + 2
    ny = int((y1 - y0) / pitch) + 2
    sk = Sketch() + (HexLocations(apothem + gap / 2, nx, ny) * RegularPolygon(r, 6, rotation=30))
    tool = Pos((x0 + x1) / 2, (y0 + y1) / 2, z0) * extrude(sk, amount=z1 - z0)
    return tool & box(x0, y0, z0 - 1, x1, y1, z1 + 1)


def handle_pocket():
    """Recessed grip above the rear chamber. The tub bolts to the top-left rail;
    an aluminium flat bar inside the inner lip carries the load."""
    x0, y0, x1, y1 = POCKET
    t = 3.0
    tub = box(x0 - t, y0 - t, POCKET_Z0 - t, x1 + t, y1 + t, Z_PLATE) - box(x0, y0, POCKET_Z0, x1, y1, Z_PLATE + 1)
    flange = box(x0 - t, 0, H, x1 + t, y0 - t, H + P.TOP_PLATE_T)
    tub += flange
    out = one("handle_pocket", tub)
    out.update(light("light_pocket", box(x0 + 5, y0 + 5, POCKET_Z0, x1 - 5, y1 - 5, POCKET_Z0 + 1.5)))
    return out


# --- Front -----------------------------------------------------------------

def front_panel():
    region = box(X_F - 1, Y_L - 1, -P.FLOOR_PLATE_T, FRONT_IN, Y_R + 1, Z_PLATE)
    front = clip(region)
    column = front & box(X_F - 1, Y_L - 1, -10, FRONT_IN + 1, COL_Y1, Z_TOP)
    grille = front & box(X_F - 1, COL_Y1, -10, FRONT_IN + 1, Y_R + 1, Z_TOP)

    yc = 50.0
    column -= cyl("x", (X_F + 7, yc, 430), 8, 20)                      # power button
    column -= box(X_F - 1, yc - 5, 404, FRONT_IN + 1, yc + 5, 408)      # USB-C
    column -= box(X_F - 1, yc - 7, 384, FRONT_IN + 1, yc + 7, 390)      # USB-A
    column -= box(X_F - 1, yc - 7, 369, FRONT_IN + 1, yc + 7, 375)      # USB-A
    column -= cyl("x", (X_F + 7, yc, 354), 3.2, 20)                     # audio
    line = box(X_F - 1, COL_Y1 - 7, 30, X_F + 6, COL_Y1 - 3, 440)        # light line along the column edge
    column -= line
    out = split("front_column", column, zs=[235])
    out.update(split("light_column", box(X_F, COL_Y1 - 7, 30, X_F + 6, COL_Y1 - 3, 440), zs=[235], color=ACCENT_TRANS))
    out.update(one("power_button", cyl("x", (X_F + 3, yc, 430), 7.5, 6), ACCENT))

    # grille: a separate, layered plate in front of a recessed frame. Its face
    # is angled toward the window (5 mm back at the column, flush at the
    # window edge) and it floats with a reveal to the column.
    gap, x_back = 3.0, X_F + 10.0
    pz0, pz1 = 10.0, Z_TOP - FACET - 6
    frame = grille & box(x_back, COL_Y1, -10, FRONT_IN + 1, Y_R + 1, Z_TOP)
    frame -= box(x_back - 1, COL_Y1 + gap + 4, pz0 + 6, FRONT_IN + 2, Y_R - 8, pz1 - 6)    # opening over the fans
    frame -= box(x_back - 1, COL_Y1 + 12, 2, x_back + 3, Y_R - 14, 6)                    # light channel under the plate
    out.update(split("front_frame", frame, zs=[235]))
    out.update(light("light_front_bottom", box(x_back, COL_Y1 + 12, 2, x_back + 3, Y_R - 14, 6)))

    y0, y1 = COL_Y1 + gap, Y_R - 0.5
    face = Polyline((X_F + 5, y0), (X_F + 0.5, y1), (x_back, y1), (x_back, y0), close=True)
    plate = Pos(0, 0, pz0) * extrude(make_face(face), amount=pz1 - pz0)
    plate = chamfer([e for e in plate.edges() if e.center().X < x_back - 0.5
                     and (abs(e.center().Z - pz0) < 0.01 or abs(e.center().Z - pz1) < 0.01
                          or abs(e.center().Y - y0) < 0.01 or abs(e.center().Y - y1) < 0.01)], length=2.5)
    # hex only in front of the fans (y 115..255), so the right front post stays hidden
    plate -= hex_cut(y0 + 9, P.FAN_Y0 + P.FAN140 + 3, pz0 + 6, pz1 - 4, X_F - 2, x_back + 2)
    out.update(split("front_grille", plate, zs=[235]))
    return out


def floor_covers():
    """Visible inner floor; hex vents over the floor fans so their rings show."""
    z0, z1 = P.MAIN_FLOOR_Z - 5, P.MAIN_FLOOR_Z - 2
    main = box(P.FRONT_FAN_POST_X, P.FAN_Y0, z0, D - S, W - S, z1)                   # covers the front bottom rail too
    for xc in FLOOR_TOP_FAN_XC:
        main -= _hex_z(xc - 66, xc + 66, FAN_YC - 66, FAN_YC + 66, z0 - 1, z1 + 1) & cyl("z", (xc, FAN_YC, (z0 + z1) / 2), 64, 10)
    out = split("floor_cover", main, xs=[228])
    out.update(one("floor_cover_left", box(47, S, z0, 140, P.FAN_Y0 - S - 3, z1)))
    return out


# --- Sides -----------------------------------------------------------------

def left_panel():
    p = clip(box(FRONT_IN, Y_L - 1, -P.FLOOR_PLATE_T, D, 0, Z_PLATE))      # from the front panel: no corner gap
    p = slots(p, "y", P.RAD_X0 + 8, P.RAD_X0 + P.RAD_W - 8, P.RAD_Z0 + 10, P.RAD_Z0 + P.RAD_L - 10, Y_L - 2, 1, 5, 10, along="u")
    p = slots(p, "y", D - P.PSU_L + 10, D - S - 5, S + 8, S + P.PSU_W - 8, Y_L - 2, 1, 5, 10, along="u")   # stop before the rear post
    for x in (60, 370):
        p -= cyl("y", (x, Y_L / 2, H - 12), 2.75, 10)
    return split("left_panel", p, xs=[D / 2], zs=[235])


ACR_X = (2.0, 428.0)
ACR_Z = (6.0, 466.0)
STANDOFFS = [(10.0, 20.0), (420.0, 20.0), (10.0, 450.0), (420.0, 450.0)]


def window():
    """Near-frameless: acrylic covers almost the whole side, held by four
    corner standoff screws into the right-hand posts. The black bezel behind
    it hides the frame; light lines glow through the acrylic edge zone."""
    t_acr = P.ACRYLIC_T
    yb = Y_R - t_acr                                   # bezel / acrylic interface
    bez = clip(box(FRONT_IN, W, -P.FLOOR_PLATE_T, D, Y_R + 1, Z_PLATE))   # from the front panel: no corner gap
    bez -= box(ACR_X[0], yb, ACR_Z[0], ACR_X[1], Y_R + 2, ACR_Z[1])
    bez -= box(25, W - 1, 25, D - 25, Y_R + 2, H - 25)
    lines = [box(412, yb - 2, 40, 416, yb, 440), box(30, yb - 2, 12, 400, yb, 16)]
    for ln in lines:
        bez -= ln
    for x, z in STANDOFFS:
        bez -= cyl("y", (x, W + 3, z), 2.75, 12)
    out = split("window_bezel", bez, xs=[D / 2], zs=[235])
    out.update(split("light_window_rear", lines[0], zs=[240], color=ACCENT_TRANS))
    out.update(split("light_window_bottom", lines[1], xs=[215], color=ACCENT_TRANS))
    acr = box(ACR_X[0] + 0.3, yb, ACR_Z[0] + 0.3, ACR_X[1] - 0.3, Y_R, ACR_Z[1] - 0.3)
    for x, z in STANDOFFS:
        acr -= cyl("y", (x, Y_R - t_acr / 2, z), 3.0, 10)
    out.update(one("acrylic_window", acr, ACRYLIC))
    for i, (x, z) in enumerate(STANDOFFS):
        out.update(one(f"standoff_cap_{i+1}", cyl("y", (x, Y_R + 2.5, z), 6.5, 5), ACCENT))
    return out


# --- Rear --------------------------------------------------------------------

def rear_panel():
    p = clip(box(D, Y_L - 1, -P.FLOOR_PLATE_T, X_R + 1, Y_R + 1, Z_PLATE))
    board_y = P.TRAY_Y + P.TRAY_T + P.STANDOFF + P.BOARD_T
    p -= box(D - 1, board_y - 1, P.BOARD_Z0 - 1, X_R + 1, board_y + P.IO_H + 1, P.BOARD_Z0 + P.IO_L + 1)
    gpu_y0 = board_y + P.GPU_GAP_TO_BOARD
    p -= box(D - 1, gpu_y0, P.GPU_Z0, X_R + 1, gpu_y0 + P.GPU_MAX_T, P.GPU_Z0 + P.GPU_MAX_H)
    p -= box(D - 1, S + 3, S + 3, X_R + 1, S + P.PSU_H - 3, S + P.PSU_W - 3)
    p -= box(D - 1, S - 6, S - 6, D + 2, S + P.PSU_H + 6, S + P.PSU_W + 6)
    p -= box(D - 1, gpu_y0 - 5, P.GPU_Z0 - 10, D + 2, W - S + 3, P.GPU_Z0 + P.GPU_MAX_H + 10)
    p -= hex_cut(30, 85, 200, 440, D - 1, X_R + 2, r=5)                      # clear of post_tray_rear (y 90)
    gpu_post_y = gpu_y0 + P.GPU_MAX_T + 4                                   # post_gpu_mount starts here
    p -= hex_cut(gpu_y0 + 2, gpu_post_y - 3, 30, P.GPU_Z0 - 15, D - 1, X_R + 2, r=5)
    return split("rear_panel", p, ys=[140], zs=[235])
