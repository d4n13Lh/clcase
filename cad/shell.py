"""Shared helpers, interior mounts and bought hardware, in frame coordinates.

Used by the build: the helpers (box, cyl, slots, split, one), the GPU bay
geometry (GPU_BAY_Y0, gpu_pcb_y, ...), psu_supports, gpu_rest, sleeves,
rail_covers and hardware (switch, dowels, magnets, LED strips, GPU screws,
riser envelopes).

The v1 shell builders further down (floor_plate, floor_covers, base_skirt,
filter_drawer, top_fan_plate, top_cover, handle, front_panel, left_panel,
window, rear_panel, radiator_frame) are superseded by cad/exterior.py and are
not called; some no longer run (their parameters are gone).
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
# top / floor fans sit 2.3 mm off the tray: their side brackets unhook by sliding 2 mm toward it
SIDE_FAN_SHIFT = 2.3
SIDE_FAN_Y0 = P.FAN_Y0 + SIDE_FAN_SHIFT
SIDE_FAN_YC = FAN_YC + SIDE_FAN_SHIFT
TOP_FAN_XC = (130 + 70, 270 + 70)        # x 130..410: fans edge to edge, the rear one at the rear rail
FLOOR_FAN_XC = (115 + 70, 255 + 70)      # x 115..395: 15 mm forward of the top fans, clear of the rear feet
ZONE_C = Color(1.0, 0.5, 0.1, 0.25)

# vertical GPU: slot bay of P.GPU_SLOTS positions, board side first; a card of n
# slots sits in the n window-side positions (fans toward the window)
BOARD_FRONT_Y = P.TRAY_Y + P.TRAY_T + P.STANDOFF + P.BOARD_T
GPU_BAY_Y0 = BOARD_FRONT_Y + P.GPU_GAP_TO_BOARD          # board-side edge of position 0
GPU_SLOT_Z = P.GPU_EDGE_Z + P.CEM_EDGE_H                 # underside of the riser's slot board (above the card)
GPU_TAB_Z = P.GPU_EDGE_Z - P.CEM_TAB_H                   # underside of the rail the bracket tabs (at the bottom) are screwed to


def gpu_pcb_y(slots=P.GPU_NOW_SLOTS):
    """Secondary (back) side of the PCB for a card of `slots` slots."""
    return GPU_BAY_Y0 + P.CEM_BR_T[0] + P.CEM_PITCH * (P.GPU_SLOTS - slots)


def gpu_screw_y(k):
    """Bracket screw of bay position k (0 = board side)."""
    return GPU_BAY_Y0 + P.CEM_BR_T[0] - P.CEM_SCREW_T + P.CEM_PITCH * k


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


# --- v1 shell builders: superseded by cad/exterior.py, not called -------------

def floor_plate():
    t = P.FLOOR_PLATE_T
    p = box(0, 0, -t, D, W, 0)
    for xc in FLOOR_FAN_XC:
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
    for xc in TOP_FAN_XC:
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


# --- (v1, superseded) mounts -------------------------------------------------

def radiator_frame():
    y0, y1 = 0.0, P.RAD_FRAME_T
    p = box(P.RAD_X0 - 5, y0, S, P.RAD_X0 + P.RAD_W + 5, y1, H - S)
    pitch = (P.RAD_L - 3 * 120) / 2 + 120
    for i in range(3):
        zc = P.RAD_Z0 + 60 + i * pitch
        p -= box(P.RAD_X0 + 4, y0 - 1, zc - 56, P.RAD_X0 + P.RAD_W - 4, y1 + 1, zc + 56)
    return split("radiator_frame", p, zs=[158, 296])


# --- Interior mounts (used by the build) -------------------------------------

# PSU cradle: captured by the frame (tongues in three rails' slots, no screws)
CRADLE_X = (P.PSU_REAR_X - P.PSU_MAX_L, D - S - 0.3)       # 210 .. 409.7: carries PSUs up to PSU_MAX_L
CRADLE_GAP = 0.3                                            # to each rail face
CRADLE_TONGUE = (2.5, 5.6)                                  # into the slot from the rail face (past the 1.8 mm lip), height


def psu_supports():
    """Cradle under the PSU, built in while the frame is assembled: straight
    tongues (like the fan brackets' hooks) along three sides go into the inner
    slots of the left and tray bottom rails and the front-face slot of the rear
    bottom rail; nothing is screwed, no T-nuts. Its front edge is free, so any
    PSU up to 220 mm long (post_tray_front) fits and rests on it. Assembly: hook
    the left tongue into the left rail, slide the cradle back along it into the
    rear rail, push the tray rail onto the third tongue, bolt the tray rail's
    ends. Open-top tray (3 mm floor, 4 mm walls and ribs) flush with the rail
    tops: the PSU stands directly on its walls and ribs (no pad; it is held by
    its rear bracket, 2 mm air gap to the PSU rail). The floor tile's left band
    hangs on its two columns (M3 from below). Prints upright."""
    x0, x1 = CRADLE_X
    g = CRADLE_GAP
    y0, y1 = S + g, P.TRAY_Y - S - g
    zt, w, fl = S, 4.0, 3.0                                                   # top flush with the rails: the PSU's seat
    cradle = box(x0, y0, 0, x1, y1, zt)
    cradle -= box(x0 + w, y0 + w, fl, x1 - w, y1 - w, zt + 1)                # open top
    for k in (1, 2):                                                          # ribs along x, at thirds of the width
        yc = y0 + w + k * (y1 - y0 - 2 * w) / 3
        cradle += box(x0, yc - w / 2, 0, x1, yc + w / 2, zt)
    for x in (D - P.PSU_L, 300.0, 370.0):                                     # ribs across: the PSU's front edge, the columns
        cradle += box(x - w / 2, y0, 0, x + w / 2, y1, zt)
    from .exterior import BASE_CRADLE_SCREWS
    for x, y in BASE_CRADLE_SCREWS:                                           # the floor tile's left band hangs on these
        cradle += box(x - 6, y - 6, 0, x + 6, y + 6, zt)
        cradle -= cyl("z", (x, y, P.INSERT_M3_L / 2 - 0.01), P.INSERT_M3_D / 2, P.INSERT_M3_L)
    reach, th = CRADLE_TONGUE
    za, zb = S / 2 - th / 2, S / 2 + th / 2                                   # slot centres z 10
    cradle += box(x0 + 3, S - reach, za, x1 - 3, y0 + 0.01, zb)                                   # left rail
    cradle += box(x0 + 3, y1 - 0.01, za, x1 - 3, P.TRAY_Y - S + reach, zb)                        # tray rail
    cradle += box(x1 - 0.01, y0 + 3, za, D - S + reach, y1 - 3, zb)                               # rear rail
    return one("psu_cradle", cradle)




# --- Cable board: above the PSU, on the tray posts' left faces ------------------
# A 4 mm plate across post_tray_front and post_tray_rear (x 190..430), its back
# flat on their left faces (y 90), from the PSU rail's top face (z 192: its rear
# corner sits on the rail) up to z 360, below the sled's header pass-through and
# vents (their air passes over its top edge). 4 x M5 button heads into drop-in
# T-nuts in the posts' left slots. On its face (toward the left panel): two hub
# bays (PWM fan hub, ARGB hub, standing), each located by 4 corner stops and held by
# a 20 mm hook-and-loop strap through a slot pair above and below it (the long
# sides stay free for the plugs); round them a plain grid of 5 x 16 mm slots for
# zip ties and 12 mm hook-and-loop cable ties. Prints back face down.
CB_X = (P.TRAY_POST_FRONT_X, P.TRAY_POST_REAR_X + P.PROFILE)      # 190 .. 430
CB_Z = (P.PSU_RAIL_Z + P.PROFILE, 360.0)                           # 192 .. 360
CB_T = 4.0
CB_Y = (P.TRAY_Y - P.PROFILE - CB_T, P.TRAY_Y - P.PROFILE)        # 86 .. 90
CB_SCREWS = [(x + P.PROFILE / 2, z) for x in (P.TRAY_POST_FRONT_X, P.TRAY_POST_REAR_X) for z in (CB_Z[0] + 10, CB_Z[1] - 10)]
CB_HUBS = {"fan_hub": (55.6, 86.3, 14.3),     # ARCTIC Case Fan Hub (10 x PWM, SATA): x x z x thickness, standing
           "argb_hub": (48.0, 90.0, 16.0)}    # Delock 64128 (10 x ARGB, SATA)
CB_HUB_CLEAR, CB_HUB_GAP, CB_HUB_ZC = 0.5, 12.0, 300.0
CB_STOP = (10.0, 2.5, 5.0)                    # corner stop: leg, wall, height
CB_STRAP = (22.0, 4.0, 2.0)                   # strap slot: length, width, gap to the bay
CB_TIE = (5.0, 16.0, 15.0, 28.0)              # tie slot: width, length (along z), column / row pitch


def cable_hub_bays():
    """{hub: (x0, z0, x1, z1)} bay (hub + clearance), side by side about the screws' middle."""
    ws = [w + 2 * CB_HUB_CLEAR for w, _, _ in CB_HUBS.values()]
    x = (CB_SCREWS[0][0] + CB_SCREWS[-1][0]) / 2 - (sum(ws) + CB_HUB_GAP * (len(ws) - 1)) / 2
    out = {}
    for (name, (w, h, _)), bw in zip(CB_HUBS.items(), ws):
        bh = h + 2 * CB_HUB_CLEAR
        out[name] = (x, CB_HUB_ZC - bh / 2, x + bw, CB_HUB_ZC + bh / 2)
        x += bw + CB_HUB_GAP
    return out


def cable_board():
    from build123d import SlotOverall, extrude
    (x0, x1), (z0, z1), (y0, y1) = CB_X, CB_Z, CB_Y
    p = box(x0, y0, z0, x1, y1, z1)
    keep = [(sx - 9, sz - 9, sx + 9, sz + 9) for sx, sz in CB_SCREWS]     # no tie slots there
    ls, ws, gs = CB_STRAP
    leg, wall, ht = CB_STOP
    for bx0, bz0, bx1, bz1 in cable_hub_bays().values():
        for cx, sx in ((bx0, 1), (bx1, -1)):                              # corner stops (L), outside the bay
            for cz, sz in ((bz0, 1), (bz1, -1)):
                ox, oz = cx - (wall if sx > 0 else 0), cz - (wall if sz > 0 else 0)
                p += box(min(ox, ox + sx * (leg + wall)), y0 - ht, oz, max(ox, ox + sx * (leg + wall)), y0 + 0.01, oz + wall)
                p += box(ox, y0 - ht, min(oz, oz + sz * (leg + wall)), ox + wall, y0 + 0.01, max(oz, oz + sz * (leg + wall)))
        mx = (bx0 + bx1) / 2
        for zc in (bz0 - gs - ws / 2, bz1 + gs + ws / 2):                 # strap slot pair
            p -= Pos(mx, y1 + 1, zc) * (Rot(X=90) * extrude(SlotOverall(ls, ws), amount=CB_T + 2))
        keep.append((bx0 - wall - 4, bz0 - gs - ws - 4, bx1 + wall + 4, bz1 + gs + ws + 4))
    tw, tl, px, pz = CB_TIE
    xc = (CB_SCREWS[0][0] + CB_SCREWS[-1][0]) / 2
    m = 8.0
    ties = []
    for i in range(-20, 21):
        for j in range(0, 12):
            cx, cz = xc + i * px, z0 + m + tl / 2 + j * pz
            r = (cx - tw / 2, cz - tl / 2, cx + tw / 2, cz + tl / 2)
            if r[0] < x0 + m or r[2] > x1 - m or r[3] > z1 - m:
                continue
            if any(r[0] < k[2] and k[0] < r[2] and r[1] < k[3] and k[1] < r[3] for k in keep):
                continue
            ties.append(Pos(cx, y1 + 1, cz) * (Rot(X=90) * extrude(Rot(Z=90) * SlotOverall(tl, tw), amount=CB_T + 2)))
    from build123d import Compound
    p -= Compound(children=ties)
    for sx, sz in CB_SCREWS:
        p -= cyl("y", (sx, (y0 + y1) / 2, sz), P.M5_CLEAR / 2, CB_T + 2)
    return one("cable_board", p)


def cable_hubs():
    """The two hubs on the cable board (bought; envelopes)."""
    out = {}
    for name, (bx0, bz0, bx1, bz1) in cable_hub_bays().items():
        w, h, t = CB_HUBS[name]
        cx, cz = (bx0 + bx1) / 2, (bz0 + bz1) / 2
        out.update(one(name, box(cx - w / 2, CB_Y[0] - t, cz - h / 2, cx + w / 2, CB_Y[0], cz + h / 2), METAL))
    return out


# GPU rest: under the card's bottom edge near its front, bolted into the front face of
# post_tray_front behind the lower tray strip, the arm through the strip's GPU window
GPU_REST_X = (158.0, P.TRAY_POST_FRONT_X)    # base block: front face (counterbores) .. on the post's front face
GPU_REST_Y = (92.0, 107.0)                   # base block (clear of the strip's lap flange, y 107.5)
GPU_REST_ARM_X = (158.0, 171.5)              # neck / arm, in the strip's window (x 151..172)
GPU_REST_ARM = (20.0, 30.0, 186.0)           # arm height, root height (through the window), tip y
GPU_REST_SADDLE = (160.5, 169.5, 174.0, 183.0)   # saddle body x0, x1, y0, y1 (square: it can't turn)
GPU_REST_TRAVEL = (4.0, 14.0)                # saddle top above the arm top (M4 adjuster from below)
GPU_REST_LINER = 2.0
GPU_REST_BOLT_DZ = (-4.0, 34.0)              # 2 x M5 into the post's front slot, from the root's bottom


def gpu_rest_z0(card_h=P.GPU_NOW[1]):
    """Arm bottom (root bottom) for a card of height card_h: saddle at mid-travel."""
    s = sum(GPU_REST_TRAVEL) / 2
    return P.GPU_EDGE_Z - card_h - GPU_REST_LINER - s - GPU_REST_ARM[0]


def gpu_rest(card_h=P.GPU_NOW[1]):
    """GPU rest (PETG-CF): carries the card's bottom edge (backplate side) near its
    front, about 255 mm in front of the bracket; cards from ~260 mm reach it. A
    base block behind the lower tray strip and the sled tile lies on the front
    face of post_tray_front: 2 x M5 in counterbores into T-nuts in that face's
    slot, which runs the full height, so the rest is clamped at the card's height
    (the top of the window, z 180..234: cards 120..150 mm tall). The arm leaves through the
    strip's GPU window (printed.STRIP_GPU_WINDOW; cables pass beside it) to a
    square saddle (M4 x 20 from below into an insert, 10 mm travel) with a TPU
    liner. The strip carries no load. It comes off (2 x M5) before the sled is
    slid out. Prints on its front face: the arm lies in the layers."""
    x0, x1 = GPU_REST_X
    y0, y1 = GPU_REST_Y
    ax0, ax1 = GPU_REST_ARM_X
    ah, rh, tip = GPU_REST_ARM
    z0 = gpu_rest_z0(card_h)
    at = z0 + ah                                                              # arm top
    r = box(x0, y0, z0 - 10, x1, y1, z0 + rh + 10)                            # base block
    r += box(ax0, y0, z0, ax1, tip, at)                                       # arm
    r += box(ax0, y0, z0, ax1, 128.0, z0 + rh)                                # root, through the window
    for dz in GPU_REST_BOLT_DZ:
        r -= cyl("x", (x0 + 16, 100.0, z0 + dz), P.M5_CLEAR / 2, x1 - x0 + 2)
        r -= cyl("x", (x0 + 12 - 0.01, 100.0, z0 + dz), 5.3, 24.02)           # counterbore, 8 mm left to the post
    sx0, sx1, sy0, sy1 = GPU_REST_SADDLE
    lo, hi = GPU_REST_TRAVEL
    r -= box(sx0 - 0.2, sy0 - 0.2, at - (20 - lo) - 0.5, sx1 + 0.2, sy1 + 0.2, at + 1)   # saddle pocket
    r -= cyl("z", ((sx0 + sx1) / 2, (sy0 + sy1) / 2, z0 + 2), 2.25, 6)        # M4 adjuster
    top = P.GPU_EDGE_Z - card_h - GPU_REST_LINER                              # saddle top (liner under the card)
    cap = (sx0 - 1.5, sy0 - 2.0, sx1 + 1.5, sy1 + 1.0)
    saddle = box(sx0, sy0, top - 20, sx1, sy1, top - 2) + box(cap[0], cap[1], top - 2, cap[2], cap[3], top)
    saddle -= cyl("z", ((sx0 + sx1) / 2, (sy0 + sy1) / 2, top - 20 + 4.0), 2.8, 8.0)   # M4 insert
    saddle -= cyl("z", ((sx0 + sx1) / 2, (sy0 + sy1) / 2, top - 20 + 8.5), 2.1, 17.0)                # screw room
    liner = box(cap[0], cap[1], top, cap[2], cap[3], top + GPU_REST_LINER)
    out = one("gpu_rest", r)
    out.update(one("gpu_rest_saddle", saddle))
    out.update(one("gpu_rest_liner", liner, TPU))
    return out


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


RAIL_COVER_X = (40.0, 110.0)          # cover_top_tray_rail: M5 button heads into its slot


def rail_covers():
    """Printed covers over aluminium that would show through the window, each
    fixed with 2 M5 button heads into drop-in T-nuts in the covered face's slot:
    the window-facing (+y) face of the top tray rail in front of the top fans
    (x 20..130; behind that the top fans hide it). The left bar needs none: the
    radiator hat brackets' walls and flanges cover it."""
    out = {}
    t, c = 2.0, 0.2
    y0 = P.TRAY_Y + c
    strip = box(S, y0, H - S, 130.0, y0 + t, H)
    for x in RAIL_COVER_X:
        strip -= cyl("y", (x, y0 + t / 2, H - S / 2), P.M5_CLEAR / 2, t + 2)
    out.update(one("cover_top_tray_rail", strip))
    return out


# --- Bought / metal parts (used by the build) ---------------------------------

def hardware():
    out = {}
    # power button: MX key switch in its holder behind the front plate, 2 ARGB LEDs, screws
    from .covers import COVER_DESIGNS, FRONT_COVER
    from .exterior import button_hardware
    out.update(button_hardware(COVER_DESIGNS[FRONT_COVER].button))
    out.update(cable_hubs())                                       # PWM fan hub, ARGB hub on the cable board
    from .exterior import DOWEL_D, DOWEL_L, DOWEL_X, FRONT_DOWELS
    for i, (y, z) in enumerate(FRONT_DOWELS):                      # steel dowels across the front plate's seams
        out.update(one(f"dowel_front_{i+1}", cyl("z", (DOWEL_X, y, z), DOWEL_D / 2, DOWEL_L), METAL))
    from .exterior import BASE_DOWELS, FLOOR_T, LEFT_DOWELS
    for i, (ax, x, y) in enumerate(BASE_DOWELS):                   # steel dowels across the floor tiles' seams
        out.update(one(f"dowel_base_{i+1}", cyl(ax, (x, y, -FLOOR_T / 2), DOWEL_D / 2, DOWEL_L), METAL))
    for i, (ax, x, y, z) in enumerate(LEFT_DOWELS):                # ... and the left panel's
        out.update(one(f"dowel_left_{i+1}", cyl(ax, (x, y, z), DOWEL_D / 2, DOWEL_L), METAL))
    # window module: dowels in its ring, block-magnet pairs (ring <-> top fan plate edge)
    from .exterior import (GRIP_LED_X, GRIP_LED_Z, LED_T, LED_W, TOP_LED_RECESS, TOP_LINE_Y, WIN_DOWELS, WIN_LINE_BOTTOM,
                           WIN_LINE_REAR, WIN_MAG, WIN_MAG_X, WIN_MAG_Z)
    for i, (ax, x, y, z) in enumerate(WIN_DOWELS):
        out.update(one(f"dowel_window_{i+1}", cyl(ax, (x, y, z), DOWEL_D / 2, DOWEL_L), METAL))
    for i, x in enumerate(WIN_MAG_X):
        for side, y0 in (("bezel", W + 0.1), ("plate", W - 3.1)):
            out.update(one(f"win_magnet_{side}_{i+1}", box(x - 5, y0, WIN_MAG_Z - 2.5, x + 5, y0 + 3, WIN_MAG_Z + 2.5), METAL))
    # front cover magnets (10 x 5 x 3 blocks): in the cover's rim and in the part it pulls onto, named after
    # that part (top fan plate / floor plate / front plate) so the Blender scene groups them with it
    from .exterior import cover_mag_pairs
    count = {}
    for i, (part, _, _, mc, mk) in enumerate(cover_mag_pairs()):
        count[part] = count.get(part, 0) + 1
        out.update(one(f"front_magnet_cover_{i+1}", mc, METAL))
        out.update(one(f"front_magnet_{part}_{count[part]}", mk, METAL))
    # bottom plate magnets (10 x 3 discs): in the plate's bosses (top at the tiles' underside, z -10) and,
    # where a floor tile is above, its partner in the tile's pocket
    from .exterior import FLOOR_T, MAG_H, bottom_magnets
    pairs, only = bottom_magnets()
    for i, (x, y) in enumerate(pairs + only):
        out.update(one(f"base_magnet_plate_{i+1}", cyl("z", (x, y, -FLOOR_T - MAG_H / 2 - 0.05), 5.0, 3.0), METAL))
    for i, (x, y) in enumerate(pairs):
        out.update(one(f"base_magnet_tile_{i+1}", cyl("z", (x, y, -FLOOR_T + MAG_H / 2 + 0.05), 5.0, 3.0), METAL))
    # 5 mm COB LED strips: in the window-side profile slots (on the slot floor),
    # and on the top fan plate under the top light line
    led = Color(0.3, 1.0, 0.35)
    xr, zr0, zr1 = WIN_LINE_REAR
    zb, xb0, xb1 = WIN_LINE_BOTTOM
    ys = W - P.SLOT_DEPTH + 0.1
    out.update(one("led_strip_window_rear", box(xr - LED_W / 2, ys, zr0, xr + LED_W / 2, ys + LED_T, zr1), led))
    out.update(one("led_strip_window_bottom", box(xb0, ys, zb - LED_W / 2, xb1, ys + LED_T, zb + LED_W / 2), led))
    zt = H + P.TOP_PLATE_T - TOP_LED_RECESS[1]                        # in the top fan plate's channel
    out.update(one("led_strip_top", box(40, TOP_LINE_Y - LED_W / 2, zt, 400, TOP_LINE_Y + LED_W / 2, zt + LED_T), led))
    gx0, gx1 = GRIP_LED_X                                               # grip light: on the floor of the top left rail's outer slot
    out.update(one("led_strip_grip", box(gx0, P.SLOT_DEPTH - 0.1 - LED_T, GRIP_LED_Z - LED_W / 2, gx1, P.SLOT_DEPTH - 0.1,
                                         GRIP_LED_Z + LED_W / 2), led))
    # GPU bracket screws: M3 x 6 button heads into inserts in the carrier's ledge
    # (position 0 holds a blanking cover with a 1.7 mm tab)
    bx = P.GPU_BRACKET_X
    for k in range(P.GPU_SLOTS):                                   # from below, through the tab up into the rail
        tb = GPU_TAB_Z - (1.7 if k < P.GPU_SLOTS - P.GPU_NOW_SLOTS else P.CEM_SHEET)
        xs, ys = bx + P.CEM_SCREW_OUT, gpu_screw_y(k)
        out.update(one(f"gpu_screw_{k+1}", cyl("z", (xs, ys, tb - 0.825), 2.85, 1.65) + cyl("z", (xs, ys, tb + 3), 1.5, 6), METAL))
    # riser still to be chosen (see PLAN TODO); the be quiet! Riser Cable 5.0
    # (BGA15, 180 mm) as envelopes until one is bought and measured.
    # Its slot end hangs (connector down) on an adapter plate (designed once the
    # riser is here) under the carrier's arm above the card; the cable runs up
    # from the board's x16 slot between the board and the card's backplate.
    riser = Color(0.6, 0.45, 0.1)
    yc = gpu_pcb_y() + 0.8
    fx0, fx1 = bx - P.CEM_FINGERS[1] - 2.5, bx - P.CEM_FINGERS[0] + 2.5
    female = box(fx0, yc - 3.75, GPU_SLOT_Z - 11.25, fx1, yc + 3.75, GPU_SLOT_Z)
    female += box(fx0 - 5, yc - 12, GPU_SLOT_Z, fx1 + 5, yc + 12, GPU_SLOT_Z + 1.6)
    out.update(one("riser_female", female, riser))
    pz = P.BOARD_Z0 + P.PCIE1_FROM_TOP                     # board's x16 slot (standard bracket face at x 430)
    mx0, mx1 = P.BOARD_REAR_X + 2 - P.CEM_FINGERS[1] - 2.5, P.BOARD_REAR_X + 2 - P.CEM_FINGERS[0] + 2.5
    out.update(one("riser_male", box(mx0, BOARD_FRONT_Y, pz - 6, mx1, BOARD_FRONT_Y + 24, pz + 6), riser))
    out.update(one("riser_path_zone", box(min(fx0, mx0), BOARD_FRONT_Y + 24, pz - 6, max(fx1, mx1), yc - 12.2, GPU_SLOT_Z + 1.6), ZONE_C))
    return out
