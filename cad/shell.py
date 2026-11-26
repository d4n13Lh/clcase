"""Outer shell, mounts and covers (PETG unless noted), in frame coordinates.

Every builder returns {name: Part}. Large panels are built whole and then
split into bed-sized tiles with `split`, with seams over frame members.
"""

from build123d import Align, Box, Color, Cylinder, Part, Pos, Rot

from . import params as P

BODY = Color(0.07, 0.07, 0.08)          # black PETG(-CF)
ACCENT = Color(0.15, 1.0, 0.2)          # neon green PETG
ACCENT_TRANS = Color(0.3, 1.0, 0.35, 0.6)
TPU = Color(0.2, 0.2, 0.2)
ACRYLIC = Color(0.85, 0.92, 1.0, 0.18)
METAL = Color(0.15, 0.15, 0.16)
MESH = Color(0.25, 0.25, 0.27)

S = P.PROFILE
D, W, H = P.FRAME_D, P.FRAME_W, P.FRAME_H
X_F = -P.PANEL_FRONT
X_R = D + P.PANEL_REAR
Y_L = -P.PANEL_SIDE
Y_R = W + P.PANEL_WINDOW
FAN_YC = P.FAN_Y0 + P.FAN140 / 2
FLOOR_TOP_FAN_XC = (130 + 70, 270 + 70)


def box(x0, y0, z0, x1, y1, z1) -> Part:
    return Pos(x0, y0, z0) * Box(x1 - x0, y1 - y0, z1 - z0, align=(Align.MIN,) * 3)


def cyl(axis, c, r, length) -> Part:
    """Cylinder centred on point c along axis, total length `length`."""
    cy = Cylinder(r, length)
    if axis == "x":
        cy = Rot(Y=90) * cy
    elif axis == "y":
        cy = Rot(X=90) * cy
    return Pos(*c) * cy


def slots(part, axis, u0, u1, v0, v1, w0, w1, slot_w, pitch, along="u"):
    """Cut a field of slots through `part` (normal = axis).

    (u, v) are the two in-plane axes in xyz order without `axis`; w is the
    through range on `axis`. Slots run along u (or v) and repeat along the other.
    """
    axes = [a for a in "xyz" if a != axis]
    cuts = []
    if along == "u":
        v = v0
        while v + slot_w <= v1:
            cuts.append({axes[0]: (u0, u1), axes[1]: (v, v + slot_w), axis: (w0, w1)})
            v += pitch
    else:
        u = u0
        while u + slot_w <= u1:
            cuts.append({axes[0]: (u, u + slot_w), axes[1]: (v0, v1), axis: (w0, w1)})
            u += pitch
    for c in cuts:
        part = part - box(c["x"][0], c["y"][0], c["z"][0], c["x"][1], c["y"][1], c["z"][1])
    return part


def split(name, part, xs=None, ys=None, zs=None, color=BODY):
    """Split `part` along the given cut coordinates into named tiles."""
    bb = part.bounding_box()
    xs = [bb.min.X - 1] + (xs or []) + [bb.max.X + 1]
    ys = [bb.min.Y - 1] + (ys or []) + [bb.max.Y + 1]
    zs = [bb.min.Z - 1] + (zs or []) + [bb.max.Z + 1]
    out, n = {}, 0
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            for k in range(len(zs) - 1):
                piece = part & box(xs[i], ys[j], zs[k], xs[i + 1], ys[j + 1], zs[k + 1])
                if piece is None or piece.volume < 1:
                    continue
                n += 1
                piece.label = f"{name}_{n}"
                piece.color = color
                out[piece.label] = piece
    return out


def one(name, part, color=BODY):
    part.label = name
    part.color = color
    return {name: part}


# --- Base -----------------------------------------------------------------

def floor_plate():
    t = P.FLOOR_PLATE_T
    p = box(0, 0, -t, D, W, 0)
    for xc in FLOOR_TOP_FAN_XC:
        p -= cyl("z", (xc, FAN_YC, -t / 2), 66, t + 2)
    return split("floor_plate", p, xs=[D / 2], ys=[110])


def floor_covers():
    """Visible inner floor over the floor fans, plus the front-left zone."""
    z0, z1 = P.MAIN_FLOOR_Z - 5, P.MAIN_FLOOR_Z - 2
    main = box(45, P.FAN_Y0, z0, D - S, W - S, z1)
    main = slots(main, "z", 130, 410, P.FAN_Y0 + 8, W - S - 8, z0 - 1, z1 + 1, 6, 12, along="v")
    out = split("floor_cover", main, xs=[228])
    out.update(one("floor_cover_left", box(47, S, z0, 140, P.FAN_Y0 - S - 3, z1)))
    return out


def base_skirt():
    z0, z1, t = -P.FEET_H + 5, -P.FLOOR_PLATE_T, 4.0
    ring = box(X_F, Y_L, z0, X_R, Y_R, z1) - box(X_F + t, Y_L + t, z0 - 1, X_R - t, Y_R - t, z1 + 1)
    ring -= box(X_F - 1, 108, -17, X_F + t + 1, 264, z1 + 1)          # drawer opening
    for (a, b) in ((40, 180), (250, 400)):                            # side air inlets
        ring = slots(ring, "y", a, b, z0 + 3, z1 - 2, Y_L - 1, Y_R + 1, 6, 10, along="v")
    parts = split("base_skirt", ring, xs=[210], ys=[140])
    for i, (x, y) in enumerate(((X_F + 6, Y_L + 6), (X_F + 6, Y_R - 46), (X_R - 46, Y_L + 6), (X_R - 46, Y_R - 46))):
        parts.update(one(f"foot_{i+1}", box(x, y, -P.FEET_H, x + 40, y + 40, z0), TPU))
    return parts


def filter_drawer():
    z0, z1 = -15.0, -6.0
    frame = box(X_F, 110, z0, 425, 262, z1) - box(X_F + 8, 118, z0 - 1, 417, 254, z1 + 1)
    out = split("filter_drawer", frame, xs=[205], color=ACCENT)
    out.update(one("filter_mesh", box(X_F + 8, 118, z0 + 2, 417, 254, z0 + 3), MESH))
    return out


# --- Top -----------------------------------------------------------------

def top_fan_plate():
    t = P.TOP_PLATE_T
    p = box(0, 0, H, D, W, H + t)
    for xc in FLOOR_TOP_FAN_XC:
        p -= cyl("z", (xc, FAN_YC, H + t / 2), 66, t + 2)
    return split("top_fan_plate", p, xs=[D / 2], ys=[110])


def top_cover():
    z0 = H + P.TOP_PLATE_T
    z1 = z0 + P.TOP_COVER_T
    p = box(X_F, Y_L, z0, X_R, Y_R, z1)
    p = slots(p, "z", 130, 410, P.FAN_Y0 + 6, W - S - 6, z0 - 1, z1 + 1, 6, 12, along="v")
    # leave a solid bridge under the handle feet
    p += box(160, 120, z0, 190, 160, z1) + box(290, 120, z0, 320, 160, z1)
    return split("top_cover", p, xs=[210], ys=[140])


def handle():
    z0 = H + P.PANEL_TOP
    yc = 140.0
    feet = box(160, yc - 20, z0, 190, yc + 20, z0 + P.HANDLE_H - 12) + box(290, yc - 20, z0, 320, yc + 20, z0 + P.HANDLE_H - 12)
    grip = box(160, yc - 16, z0 + P.HANDLE_H - 14, 320, yc + 16, z0 + P.HANDLE_H)
    return one("handle", feet + grip, ACCENT)


# --- Front ---------------------------------------------------------------

def front_panel():
    x0, x1 = X_F, P.FRONT_FAN_X0
    col_y1 = 105.0
    column = box(x0, Y_L, 0, x1, col_y1, H)
    yc = 50.0
    column -= cyl("x", (x0 + 7, yc, 440), 8, 20)                  # power button
    column -= box(x0 - 1, yc - 5, 414, x1 + 1, yc + 5, 418)        # USB-C
    column -= box(x0 - 1, yc - 7, 394, x1 + 1, yc + 7, 400)        # USB-A
    column -= box(x0 - 1, yc - 7, 379, x1 + 1, yc + 7, 385)        # USB-A
    column -= cyl("x", (x0 + 7, yc, 364), 3.2, 20)                 # audio
    column -= box(x0 - 1, yc - 4, 40, x1 + 1, yc + 4, 290)         # light strip slot
    out = split("front_column", column, zs=[235])
    out.update(one("front_light_strip", box(x0, yc - 4, 40, x0 + 6, yc + 4, 290), ACCENT_TRANS))
    out.update(one("power_button", cyl("x", (x0 + 3, yc, 440), 7.5, 6), ACCENT))

    grille = box(x0, col_y1, 0, x1, Y_R, H)
    grille = slots(grille, "x", col_y1 + 12, Y_R - 12, 14, H - 14, x0 - 1, x1 + 1, 6, 12, along="u")
    out.update(split("front_grille", grille, zs=[235]))
    return out


# --- Sides ---------------------------------------------------------------

def left_panel():
    p = box(0, Y_L, 0, D, 0, H)
    p = slots(p, "y", P.RAD_X0 + 8, P.RAD_X0 + P.RAD_W - 8, P.RAD_Z0 + 10, P.RAD_Z0 + P.RAD_L - 10, Y_L - 1, 1, 5, 10, along="u")
    p = slots(p, "y", D - P.PSU_L + 10, D - 10, S + 8, S + P.PSU_W - 8, Y_L - 1, 1, 5, 10, along="u")
    for x in (60, 370):
        p -= cyl("y", (x, Y_L / 2, H - 12), 2.75, 10)
    return split("left_panel", p, xs=[D / 2], zs=[235])


def window():
    t_acr = P.ACRYLIC_T
    ring = box(0, W, 0, D, Y_R, H) - box(25, W - 1, 25, D - 25, Y_R + 1, H - 25)
    ring -= box(15, W - 1, 15, D - 15, W + t_acr, H - 15)          # rebate for the acrylic
    for x in (60, 370):
        ring -= cyl("y", (x, W + P.PANEL_WINDOW / 2, H - 12), 2.75, 12)
    out = split("window_bezel", ring, xs=[D / 2], zs=[235])
    out.update(one("acrylic_window", box(15.5, W, 15.5, D - 15.5, W + t_acr, H - 15.5), ACRYLIC))
    return out


# --- Rear ----------------------------------------------------------------

def rear_panel():
    p = box(D, Y_L, 0, X_R, Y_R, H)
    board_y = P.TRAY_Y + P.TRAY_T + P.STANDOFF + P.BOARD_T
    p -= box(D - 1, board_y - 1, P.BOARD_Z0 - 1, X_R + 1, board_y + P.IO_H + 1, P.BOARD_Z0 + P.IO_L + 1)
    gpu_y0 = board_y + P.GPU_GAP_TO_BOARD
    p -= box(D - 1, gpu_y0, P.GPU_Z0, X_R + 1, gpu_y0 + P.GPU_MAX_T, P.GPU_Z0 + P.GPU_MAX_H)
    p -= box(D - 1, S + 3, S + 3, X_R + 1, S + P.PSU_H - 3, S + P.PSU_W - 3)
    # pockets for the metal PSU and GPU brackets (2 mm) behind the panel
    p -= box(D - 1, S - 6, S - 6, D + 2, S + P.PSU_H + 6, S + P.PSU_W + 6)
    p -= box(D - 1, gpu_y0 - 5, P.GPU_Z0 - 10, D + 2, W - S + 3, P.GPU_Z0 + P.GPU_MAX_H + 10)
    # passive vents beside the GPU and above the PSU
    p = slots(p, "x", 30, 160, 200, 440, D - 1, X_R + 1, 5, 10, along="u")
    return split("rear_panel", p, ys=[140], zs=[235])


# --- Mounts ----------------------------------------------------------------

def radiator_frame():
    y0, y1 = 0.0, P.RAD_FRAME_T
    p = box(P.RAD_X0 - 5, y0, S, P.RAD_X0 + P.RAD_W + 5, y1, H - S)
    pitch = (P.RAD_L - 3 * 120) / 2 + 120
    for i in range(3):
        zc = P.RAD_Z0 + 60 + i * pitch
        p -= box(P.RAD_X0 + 4, y0 - 1, zc - 56, P.RAD_X0 + P.RAD_W - 4, y1 + 1, zc + 56)
    return split("radiator_frame", p, zs=[158, 296])


def psu_supports():
    x0 = D - P.PSU_L + 5
    cradle = box(x0, S, 0, D - S - 5, P.TRAY_Y - S - 3.5, S - 2)       # clear of the floor brackets' slide-in flanges (y 87.5..90); PSU's front edge rests on the bottom tray rail
    cradle -= box(x0 + 6, S + 6, -1, D - S - 11, P.TRAY_Y - S - 6.5, S - 6)
    out = one("psu_cradle", cradle)
    out.update(one("psu_pad_bottom", box(x0, S + 10, S - 2, D - S - 5, P.TRAY_Y - S - 4, S), TPU))
    out.update(one("psu_pad_top", box(D - P.PSU_L + 10, S + 10, S + P.PSU_W, D - 10, S + P.PSU_H - 10, P.PSU_RAIL_Z), TPU))
    return out


def gpu_support():
    board_y = P.TRAY_Y + P.TRAY_T + P.STANDOFF + P.BOARD_T
    gy = board_y + P.GPU_GAP_TO_BOARD + P.GPU_MAX_T / 2
    gx0 = D - P.GPU_MAX_L
    pillar = box(gx0 + 10, gy - 11, P.MAIN_FLOOR_Z, gx0 + 30, gy + 11, P.GPU_Z0)
    pillar += box(gx0 + 4, gy - 17, P.MAIN_FLOOR_Z, gx0 + 36, gy + 17, P.MAIN_FLOOR_Z + 6)
    return one("gpu_support_pillar", pillar, ACCENT)


def sleeves(frame_parts):
    """Printed covers over profiles visible through the window."""
    out = {}
    c, t = 0.25, P.COVER_T
    for f in frame_parts:
        if f.label not in ("post_gpu_mount",):
            continue
        bb = f.bounding_box()
        from .brackets import TOP_FAN_Z0
        z0, z1 = P.MAIN_FLOOR_Z, TOP_FAN_Z0                    # visible span: floor cover to top fans
        outer = box(bb.min.X - c - t, bb.min.Y - c - t, z0, bb.max.X + c + t, bb.max.Y + c + t, z1)
        inner = box(bb.min.X - c, bb.min.Y - c, z0 - 1, bb.max.X + c, bb.max.Y + c, z1 + 1)
        s = outer - inner
        # open the face that sits against a mounting surface
        if f.label == "post_gpu_mount":
            s -= box(bb.max.X - 1, bb.min.Y - 5, bb.min.Z - 1, bb.max.X + 5, bb.max.Y + 5, bb.max.Z + 1)
        else:
            s -= box(bb.min.X - 5, bb.min.Y - 5, bb.min.Z - 1, bb.min.X + 1, bb.max.Y + 5, bb.max.Z + 1)
        out.update(split(f"sleeve_{f.label}", s, zs=[235]))
    return out


def rail_covers():
    """Printed covers over aluminium that would show through the window, each
    fixed with 2 M5 button heads into drop-in T-nuts in the covered face's slot.
      - window-facing (+y) face of the top tray rail in front of the top fans
        (x 20..130; behind that the top fans hide it)
      - the left bar's front face + the visible strip of its inner face, in two
        lengths"""
    out = {}
    t, c = 2.0, 0.2
    y0 = P.TRAY_Y + c
    strip = box(S, y0, H - S, 130.0, y0 + t, H)
    for x in (40.0, 110.0):
        strip -= cyl("y", (x, y0 + t / 2, H - S / 2), P.M5_CLEAR / 2, t + 2)
    out.update(one("cover_top_tray_rail", strip))
    # left bar: its front (-x) face and the visible part of its inner (+y) face
    # (x 170..178; the rest is behind the tray); rear face hidden behind the tray
    # and taken by the radiator brackets' slide-in flanges
    xb = P.LEFT_BAR_X
    zmid = (P.MAIN_FLOOR_Z + H - S) / 2
    for k, (za, zb) in enumerate(((P.MAIN_FLOOR_Z, zmid - 0.5), (zmid + 0.5, H - S))):
        cv = box(xb - c - t, 0, za, xb - c, S + c + t, zb) + box(xb - c - t, S + c, za, P.TRAY_X0 - 0.5, S + c + t, zb)
        for z in (za + 30, zb - 30):
            cv -= cyl("x", (xb - c - t / 2, S / 2, z), P.M5_CLEAR / 2, t + 2)
        out.update(one(f"cover_left_bar_{k+1}", cv))
    return out


# --- Bought / metal parts (placeholders) -----------------------------------

def hardware():
    out = {}
    board_y = P.TRAY_Y + P.TRAY_T + P.STANDOFF + P.BOARD_T
    gpu_y0 = board_y + P.GPU_GAP_TO_BOARD
    # power micro switch (Omron D2F-01 size) on the back of the front cover, behind the button
    from .exterior import BUTTON_Z, button_fin_y
    yf, zc = button_fin_y(), sum(BUTTON_Z) / 2
    out.update(one("power_microswitch", box(-4.5, yf - 2.9, zc - 6.4, 2.0, yf + 2.9, zc + 6.4), METAL))   # in the front plate's switch window
    from .exterior import DOWEL_D, DOWEL_L, DOWEL_X, FRONT_DOWELS
    for i, (y, z) in enumerate(FRONT_DOWELS):                      # steel dowels across the front plate's seams
        out.update(one(f"dowel_front_{i+1}", cyl("z", (DOWEL_X, y, z), DOWEL_D / 2, DOWEL_L), METAL))
    psu_b = box(D, S - 5, S - 5, D + 2, S + P.PSU_H + 5, S + P.PSU_W + 5) - box(D - 1, S + 3, S + 3, D + 3, S + P.PSU_H - 3, S + P.PSU_W - 3)
    out.update(one("psu_rear_bracket_steel", psu_b, METAL))
    gb = box(D, gpu_y0 - 4, P.GPU_Z0 - 9, D + 2, W - S + 2, P.GPU_Z0 + P.GPU_MAX_H + 9)
    gb -= box(D - 1, gpu_y0, P.GPU_Z0, D + 3, gpu_y0 + P.GPU_MAX_T, P.GPU_Z0 + P.GPU_MAX_H)
    out.update(one("gpu_vertical_bracket_steel", gb, METAL))
    out.update(one("pcie_riser", box(330, board_y + 1, 200, 400, gpu_y0 - 2, 242), Color(0.6, 0.45, 0.1)))
    return out
