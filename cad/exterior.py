"""Faceted-cyber exterior: every outer part is cut from one faceted hull.

The hull is the case outline (side profile with a large front-top facet and
small chamfers, extruded across the width, side outlines chamfered). Each
panel = hull ∩ its slab, so chamfers and facets run continuously across
panel seams. Light lines are translucent PETG inserts in channels, with an
LED strip behind each.
"""

from functools import lru_cache

from build123d import (
    Axis, Polyline, Pos, Rot, chamfer, extrude, loft, make_face, offset,
)

from . import params as P
from .shell import (
    ACCENT, ACCENT_TRANS, ACRYLIC, BODY, D, MESH, FAN_YC, FLOOR_TOP_FAN_XC, H, S,
    TPU, W, X_F, X_R, Y_L, Y_R, box, cyl, one, slots, split,
)

Z_BOT = -20.0                               # bottom of the skirt (feet go below it)
Z_PLATE = H + P.TOP_PLATE_T                 # top of the top fan plate
Z_TOP = Z_PLATE + P.TOP_COVER_T             # top of the case
# Chamfer legs per edge (mm). Each is as large as the 2020 frame allows with
# >= 3 mm of wall over the frame corner (leg <= gap_a + gap_b - 4.2), so the
# front/bottom get big facets and the tight top/rear get smaller ones.
FACET = 0.0           # front-top edge: square (the front is fully flat)
CH_FB = 0.0           # front-bottom: square
CH_RB = 0.0           # rear-bottom: square (the rear is flat)
CH_RT = 0.0           # rear-top: square
CH_TL, CH_TR = 26.0, 24.0     # top edges, left / window side   (10|8 + 21)
CH_BL, CH_BR = 25.0, 23.0     # bottom edges                     (10|8 + 20)
CH_FL, CH_FR = 0.0, 0.0       # front vertical edges: square
CH_KL, CH_KR = 0.0, 0.0       # rear vertical edges: square
FRONT_IN = P.FRONT_FAN_X0                   # inner face of the front panel

# front I/O on the top, just behind the facet (clear of the front fans and the
# top fans; the module drops into the hollow top cover)
# power button in the front: switch on the fixed front frame, its button
# reaches through a solid round island in the fin cover (top left, nothing
# behind it there). No front ports for now.
BUTTON_YZ = (60.0, 440.0)
BUTTON_R = 8.1                              # Ø16 momentary switch, mounting hole
ISLAND_R = 16.0

# handle pocket: above the rear chamber, centred front-to-back
POCKET = (175.0, 24.0, 305.0, 86.0)         # x0, y0, x1, y1 (tub stays clear of the tray post at y 90)
POCKET_Z0 = H - 20.0                        # ≈ 41 mm deep grip from the top surface


def _chamfered(u0, v0, u1, v1, c00, c10, c11, c01):
    """Rectangle polygon with chamfered corners (legs given per corner)."""
    pts = [(u0 + c00, v0), (u1 - c10, v0), (u1, v0 + c10), (u1, v1 - c11),
           (u1 - c11, v1), (u0 + c01, v1), (u0, v1 - c01), (u0, v0 + c00)]
    out = []                                  # zero legs give square corners: drop duplicates
    for q in pts:
        if not out or abs(q[0] - out[-1][0]) > 1e-6 or abs(q[1] - out[-1][1]) > 1e-6:
            out.append(q)
    if abs(out[0][0] - out[-1][0]) < 1e-6 and abs(out[0][1] - out[-1][1]) < 1e-6:
        out.pop()
    return out


@lru_cache(maxsize=1)
def hull():
    """Case outline = side ∩ front ∩ plan profiles, each chamfered.

    Intersecting three extrusions gives crisp faceted corners where the
    chamfers meet, like a bevelled block."""
    big = 2000
    # side profile (x, z), extruded along y: edges running across the width
    side = make_face(Polyline(*_chamfered(X_F, Z_BOT, X_R, Z_TOP, CH_FB, CH_RB, CH_RT, FACET), close=True))
    side = Pos(0, Y_R + 1, 0) * (Rot(X=90) * extrude(side, amount=Y_R - Y_L + 2))
    # front profile (y, z), extruded along x: edges running front to back
    front = make_face(Polyline(*_chamfered(Y_L, Z_BOT, Y_R, Z_TOP, CH_BL, CH_BR, CH_TR, CH_TL), close=True))
    front = Pos(X_F - 1, 0, 0) * (Rot(Z=90) * Rot(X=90) * extrude(front, amount=X_R - X_F + 2))
    # plan profile (x, y), extruded along z: vertical edges
    plan = make_face(Polyline(*_chamfered(X_F, Y_L, X_R, Y_R, CH_FL, CH_KL, CH_KR, CH_FR), close=True))
    plan = Pos(0, 0, Z_BOT - 1) * extrude(plan, amount=Z_TOP - Z_BOT + 2)
    h = side & front & plan
    bb = h.bounding_box()
    assert abs(bb.min.X - X_F) < 0.1 and abs(bb.max.Y - Y_R) < 0.1 and abs(bb.max.Z - Z_TOP) < 0.1, bb
    return h


FIN_DEPTH = 25.0      # depth of the fin cover, measured front to back


@lru_cache(maxsize=1)
def cover_zone():
    """The fin cover = every bit of the hull within FIN_DEPTH of its front
    surface (front face, top facet, bottom chamfer, corner chamfers)."""
    layer = hull() - Pos(FIN_DEPTH, 0, 0) * hull()
    # keep clear of the frame: on the flat front stop at the mesh frame; only
    # above the top plate / below the floor plate may it follow the facets back
    big = 2000
    allowed = (box(-big, -big, -big, X_F + FIN_DEPTH, big, big)
               + box(-big, -big, Z_PLATE, big, big, big)
               + box(-big, -big, -big, big, big, -P.FLOOR_PLATE_T))
    return layer & allowed


def clip(part):
    """Body parts: inside the hull and behind the fin cover."""
    return (part & hull()) - cover_zone()


def fins(axis, u0, u1, v0, v1, w0, w1, slot=6.0, pitch=8.5, along="u"):
    """Cutting tool for a field of parallel fin slots (2.5 mm fins).

    Same axis convention as shell.slots: (u, v) are the in-plane axes in xyz
    order without `axis`; slots run along `along` and repeat across."""
    ax = [a for a in "xyz" if a != axis]
    span = (v0, v1) if along == "u" else (u0, u1)
    n = int((span[1] - span[0] - slot) // pitch) + 1
    start = span[0] + (span[1] - span[0] - slot - (n - 1) * pitch) / 2      # centre the field
    tool = None
    for i in range(n):
        a0 = start + i * pitch
        r = {axis: (w0, w1)}
        if along == "u":
            r[ax[0]], r[ax[1]] = (u0, u1), (a0, a0 + slot)
        else:
            r[ax[0]], r[ax[1]] = (a0, a0 + slot), (v0, v1)
        bx = box(r["x"][0], r["y"][0], r["z"][0], r["x"][1], r["y"][1], r["z"][1])
        tool = bx if tool is None else tool + bx
    return tool


SEAM_BAND = 8.0       # solid plastic each side of a print seam (glue face)
# print seams of the vented panels (design coordinates)
BOTTOM_SEAM_X = 210.0
TOP_SEAM = (210.0, 90.0)          # x, y
LEFT_SEAM = (D / 2, 235.0)        # x, z
REAR_SEAM = (140.0, 235.0)        # y, z


def _split_free(free, seams_u=(), seams_v=(), band=SEAM_BAND):
    """Cut free rectangles at print seams, leaving a solid band at each seam."""
    for c in seams_u:
        nxt = []
        for u0, v0, u1, v1 in free:
            if u0 < c < u1:
                nxt += [(u0, v0, c - band, v1), (c + band, v0, u1, v1)]
            else:
                nxt.append((u0, v0, u1, v1))
        free = nxt
    for c in seams_v:
        nxt = []
        for u0, v0, u1, v1 in free:
            if v0 < c < v1:
                nxt += [(u0, v0, u1, c - band), (u0, c + band, u1, v1)]
            else:
                nxt.append((u0, v0, u1, v1))
        free = nxt
    return free


def slant_vents(free, w0, w1, axis="x", w=7.0, h=34.0, slant=12.0, pitch_u=14.0, pitch_v=42.0,
                seams_u=(), seams_v=()):
    """Parallelogram slots (MODCASE-style) through w0..w1 along `axis`.

    (u, v) are the in-plane axes in xyz order without `axis`. Slots are h
    long along v and lean toward +u; only whole slots inside one of the free
    (u0, v0, u1, v1) rectangles are kept, centred in each rectangle."""
    tool = None
    for u0, v0, u1, v1 in _split_free(free, seams_u, seams_v):
        nu = int((u1 - u0 - w - slant) // pitch_u) + 1
        nv = int((v1 - v0 - h) // pitch_v) + 1
        if nu < 1 or nv < 1:
            continue
        ou = u0 + (u1 - u0 - (w + slant) - (nu - 1) * pitch_u) / 2
        ov = v0 + (v1 - v0 - h - (nv - 1) * pitch_v) / 2
        for j in range(nv):
            for i in range(nu):
                u, v = ou + i * pitch_u, ov + j * pitch_v
                prism = extrude(make_face(Polyline((u, v), (u + w, v), (u + w + slant, v + h), (u + slant, v + h), close=True)),
                                amount=w1 - w0)
                if axis == "x":                      # (u, v) = (y, z)
                    cell = Pos(w0, 0, 0) * (Rot(Z=90) * Rot(X=90) * prism)
                elif axis == "y":                    # (u, v) = (x, z)
                    cell = Pos(0, w1, 0) * (Rot(X=90) * prism)
                else:                                # (u, v) = (x, y)
                    cell = Pos(0, 0, w0) * prism
                tool = cell if tool is None else tool + cell
    return tool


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
    """Thin wall following the hull's bottom facets, closed underneath by a
    slotted bottom plate; the floor fans breathe through its slots and the
    15 mm gap between the feet."""
    z1, t = -P.FLOOR_PLATE_T, 3.0
    slab = clip(box(X_F - 1, Y_L - 1, Z_BOT, X_R + 1, Y_R + 1, z1))
    faces = slab.faces()
    ends = [f for f in faces if abs(f.normal_at().Z) > 0.99]
    ring = offset(slab, amount=-t, openings=ends)
    ring -= box(X_F - 40, 108, -17, 60, 264, z1 + 1)                    # filter drawer opening (front facet)
    # side inlets: small slanted slots (same style as the other vents, scaled to
    # the 15 mm band), kept above the bottom plate
    side_free = [(a, Z_BOT + 5, b, z1 - 2) for a, b in ((60, 190), (260, 400))]
    for y0, y1 in ((Y_L - 5, Y_L + 30), (Y_R - 30, Y_R + 5)):
        ring -= slant_vents(side_free, y0, y1, axis="y", w=5.0, h=9.0, slant=4.0, pitch_u=10.0, pitch_v=12.0)
    parts = split("base_skirt", ring, xs=[210], ys=[140])

    # bottom plate across the whole underside, same slanted slots as the top;
    # solid pads under the feet
    # feet sit fully on the flat bottom (inside the bottom chamfers), inset from
    # the flat front/rear faces; the plate stays solid over each foot
    FL, FW, inset = 50.0, 40.0, 8.0
    edge = 6.0
    yl, yr = Y_L + CH_BL, Y_R - CH_BR                 # flat bottom face between the bottom chamfers
    fxs = (COVER_BACK + 15, X_R - 15 - FL)
    fys = (yl + inset, yr - inset - FW)
    feet = [(x, y) for x in fxs for y in fys]
    bt = 3.0
    plate = clip(box(X_F - 1, Y_L - 1, Z_BOT, X_R + 1, Y_R + 1, Z_BOT + bt)) - ring
    xa, xb = fxs[0] + FL + edge, fxs[1] - edge        # between the front and rear feet
    ya, yb = fys[0] + FW + edge, fys[1] - edge        # between the left and right feet
    free = [(xa, yl + edge, xb, yr - edge),                      # middle, full width
            (COVER_BACK + edge, ya, xa - 4, yb),                 # front, between the feet
            (xb + 4, ya, X_R - edge, yb)]                        # rear, between the feet
    plate -= slant_vents(free, Z_BOT - 1, Z_BOT + bt + 1, axis="z", h=36.0, pitch_v=43.0, seams_u=[BOTTOM_SEAM_X])
    parts.update(split("bottom_plate", plate, xs=[BOTTOM_SEAM_X]))

    for i, (x, y) in enumerate(feet):
        foot = box(x, y, -P.FEET_H, x + FL, y + FW, Z_BOT)
        foot = chamfer([e for e in foot.edges() if abs(e.center().Z + P.FEET_H) < 0.01], length=5)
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
    """Hollow top: a 4 mm skin with deep rims that carry the corner chamfers."""
    skin = 4.0
    p = clip(box(X_F - 1, Y_L - 1, Z_PLATE, X_R + 1, Y_R + 1, Z_TOP + 1))
    p -= box(X_F + 40, Y_L + 30, Z_PLATE - 1, X_R - 35, Y_R - 28, Z_TOP - skin)
    # fins over the top fans, running front to back
    # slanted slots across the whole flat top (like the bottom plate), clear of
    # the handle pocket, the light line and the print seams; where no fan is
    # below, the dark top fan plate shows through
    edge = 6.0
    yl, yr = Y_L + CH_TL + edge, Y_R - CH_TR - edge          # flat top between the top chamfers
    xf, xr = 3.0, X_R - edge                                 # x 3: in front of that is the front cover / fan gap
    px0, py0, px1, py1 = POCKET
    pk = 3.0 + edge                                          # tub wall + margin
    free = [(xf, yl, px0 - pk, yr),                          # front of the handle pocket
            (px1 + pk, yl, xr, yr),                          # behind it
            (px0 - pk, py1 + pk, px1 + pk, yr)]              # beside it
    p -= slant_vents(free, Z_PLATE - 1, Z_TOP + 1, axis="z", h=36.0, pitch_v=43.0,
                     seams_u=[TOP_SEAM[0]], seams_v=[TOP_SEAM[1]])
    # fine dust mesh under all top slots: one sheet on the top fan plate, in a
    # 0.6 mm rebate in the cover's underside, cut around the handle pocket
    mesh = box(1, yl - 4, Z_PLATE, D - 1, yr + 4, Z_PLATE + 0.6)
    mesh -= box(px0 - 4, Y_L - 5, Z_PLATE - 1, px1 + 4, py1 + 4, Z_PLATE + 2)
    p -= mesh
    p -= _pocket_cut(Z_PLATE - 1, Z_TOP + 1)
    # light line along the window-side top edge
    lines = [box(40, W - 14, Z_TOP - 3, 400, W - 10, Z_TOP + 1)]
    for ln in lines:
        p -= ln
    out = split("top_cover", p, xs=[TOP_SEAM[0]], ys=[TOP_SEAM[1]])
    out.update(one("top_filter_mesh", mesh, MESH))
    out.update(split("light_top", clip(lines[0]), xs=[215], color=ACCENT_TRANS))
    return out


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

MAGNET = (10.2, 3.2)          # pocket for 10 × 3 mm N52 disc magnets (Ø, depth)
COVER_BACK = X_F + FIN_DEPTH  # cover / fixed frame interface on the flat front
# on the solid parts of the fixed frame (outside the fan opening), on the cover's back ribs
MAG_POS = [(70.0, 15.0), (228.0, 15.0), (70.0, 455.0), (228.0, 455.0),
           (106.0, 160.0), (106.0, 330.0), (266.0, 160.0), (266.0, 330.0)]
RIB_Z = (15.0, 160.0, 330.0, 455.0)   # hidden ribs at the back of the fins (160/330 straddle the print splits)
BLIND_SKIN = 5.0              # back skin where the fins are blind
COVER_FRAME = 4.0             # frame width at the front face
COVER_FRAME_BACK = 6.0        # frame width at the back (subtle taper)
FIN_T = 3.0                   # thin blades, like the MODCASE HYPER front
FIN_SLOT = (P.CASE_W - 8.0 - 17 * FIN_T) / 18   # 17 blades, 18 gaps filling the frame opening
FIN_INSET = 2.0               # blade fronts sit just behind the frame face


def front_panel():
    """Front = fixed frame with a fine dust mesh over the fans, plus an
    exchangeable fin cover held by magnets.

    The cover is the whole front skin of the hull (cover_zone), so it takes in
    the top facet, the bottom chamfer and the corner chamfers. Vertical fins
    run over all of it: through in front of the fans, blind elsewhere (5 mm
    back skin) so no frame shows. Hidden back ribs tie the fins at the fan
    seams; the cover tiles are bonded into one piece."""
    out = {}
    fan_y = (P.FAN_Y0 + 3, P.FAN_Y0 + P.FAN140 - 3)
    fan_z = (P.PROFILE + 8, P.PROFILE + 5 + 3 * P.FAN140 - 3)

    # fixed frame: ring around the fan area, carries the mesh and the magnets
    frame = clip(box(COVER_BACK, Y_L - 1, -P.FLOOR_PLATE_T, FRONT_IN, Y_R + 1, Z_PLATE))
    frame -= box(COVER_BACK - 1, fan_y[0], fan_z[0], FRONT_IN + 1, fan_y[1], fan_z[1])
    frame -= box(COVER_BACK + 1, fan_y[0] - 4, fan_z[0] - 4, COVER_BACK + 2, fan_y[1] + 4, fan_z[1] + 4)  # mesh rebate
    for y, z in MAG_POS:
        frame -= cyl("x", (COVER_BACK + MAGNET[1] / 2 - 0.01, y, z), MAGNET[0] / 2, MAGNET[1])
    frame -= cyl("x", (COVER_BACK + 2, *BUTTON_YZ), BUTTON_R, 10)            # power switch
    out.update(split("front_frame", frame, ys=[140], zs=[235]))
    out.update(one("front_filter_mesh", box(COVER_BACK + 1, fan_y[0] - 4, fan_z[0] - 4, COVER_BACK + 1.6, fan_y[1] + 4, fan_z[1] + 4), MESH))

    # exchangeable fin cover: solid frame around the edge, fins inset inside it
    cover = cover_zone()
    outline = make_face(Polyline(*_chamfered(Y_L, Z_BOT, Y_R, Z_TOP, CH_BL, CH_BR, CH_TR, CH_TL), close=True))

    def at_x(face, x):                       # (y, z) sketch -> plane x = const
        return Pos(x, 0, 0) * (Rot(Z=90) * Rot(X=90) * face)

    f_front = offset(outline, amount=-COVER_FRAME)
    f_back = offset(outline, amount=-COVER_FRAME_BACK)
    # tapered opening: thin frame at the face, wider toward the back
    inner = loft([at_x(f_front, X_F), at_x(f_back, X_F + FIN_DEPTH + 2)])
    inner += Pos(X_F - 10, 0, 0) * (Rot(Z=90) * Rot(X=90) * extrude(f_front, amount=10))
    field = fins("x", Y_L + COVER_FRAME, Y_R - COVER_FRAME, Z_BOT - 10, Z_TOP + 10, X_F - 5, X_F + FIN_DEPTH + 5,
                 slot=FIN_SLOT, pitch=FIN_SLOT + FIN_T, along="v")
    # every gap is open to the back: the dark fixed frame (solid) or the dust
    # mesh (over the fans) shows evenly behind all blades
    slots_ = field & inner
    for zr in RIB_Z:                                          # hidden ribs tie the blades at the back
        slots_ -= box(COVER_BACK - 5, Y_L - 30, zr - 3, COVER_BACK + 3, Y_R + 30, zr + 3)
    for y, z in MAG_POS:                                      # magnet pads on the ribs
        slots_ -= box(COVER_BACK - 6, y - 7, z - 7, COVER_BACK + 3, y + 7, z + 7)
    cover -= slots_
    cover -= inner & box(X_F - 1, Y_L - 1, Z_BOT - 1, X_F + FIN_INSET, Y_R + 1, Z_TOP + 1)   # blades behind the frame face
    for y, z in MAG_POS:
        cover -= cyl("x", (COVER_BACK - MAGNET[1] / 2 + 0.01, y, z), MAGNET[0] / 2, MAGNET[1])
    yb, zb = BUTTON_YZ
    xm = (X_F + COVER_BACK) / 2
    cover += cyl("x", (xm, yb, zb), ISLAND_R, FIN_DEPTH) & hull()             # solid island in the fins
    cover -= cyl("x", (xm, yb, zb), BUTTON_R + 1.5, FIN_DEPTH + 2)            # button passes through
    ring = cyl("x", (X_F + 1.7, yb, zb), ISLAND_R - 2.5, 3.2) - cyl("x", (X_F + 1.7, yb, zb), ISLAND_R - 5, 4)
    cover -= ring                                                             # light ring channel
    out.update(split("front_cover", cover, ys=[140], zs=[160, 330]))
    out.update(light("light_power", ring))
    # printed plunger (green) glued on the switch actuator: runs through the island to the front face;
    # the cover lifts off over it
    out.update(one("power_button", cyl("x", (xm, yb, zb), BUTTON_R - 0.6, FIN_DEPTH - 0.4), ACCENT))
    return out


def filter_drawer():
    """Slide-out floor filter under the floor fans. A dark front panel fills the
    skirt's drawer opening flush with the backing behind the fin cover; take
    the cover off to pull the drawer."""
    z0, z1 = -15.0, -6.0
    x0 = COVER_BACK + 4.0                                    # behind the front panel
    fr = box(x0, 110, z0, 395, 262, z1) - box(x0 + 26, 118, z0 - 1, 387, 254, z1 + 1)
    out = split("filter_drawer", clip(fr), xs=[205], color=ACCENT)
    out.update(one("filter_mesh", clip(box(x0 + 26, 118, z0 + 2, 387, 254, z0 + 3)), MESH))
    out.update(one("drawer_front", clip(box(COVER_BACK, 108.5, -16.5, x0, 263.5, -3.5))))
    return out


def floor_covers():
    """Visible inner floor: open over the floor fans (fully exposed); the
    remaining strips keep the bottom rails hidden."""
    z0, z1 = P.MAIN_FLOOR_Z - 5, P.MAIN_FLOOR_Z - 2
    main = box(P.FRONT_FAN_POST_X, P.FAN_Y0, z0, D - S, W - S, z1)                   # covers the front bottom rail too
    for xc in FLOOR_TOP_FAN_XC:
        main -= cyl("z", (xc, FAN_YC, (z0 + z1) / 2), 68, 10)          # fans fully exposed
    out = split("floor_cover", main, xs=[228])
    out.update(one("floor_cover_left", box(47, S, z0, 140, P.FAN_Y0 - S - 3, z1)))
    return out


# --- Sides -----------------------------------------------------------------

def left_panel():
    p = clip(box(FRONT_IN, Y_L - 1, -P.FLOOR_PLATE_T, D, 0, Z_PLATE))      # from the front panel: no corner gap
    p -= box(FRONT_IN + 30, Y_L + 3, 30, D - 30, 1, H - 30)                 # hollow: 3 mm skin, rims carry the chamfers
    p -= slant_vents([(P.RAD_X0 + 6, P.RAD_Z0 + 8, P.RAD_X0 + P.RAD_W - 6, P.RAD_Z0 + P.RAD_L - 8),   # radiator exhaust
                      (D - P.PSU_L + 8, S + 6, D - S - 5, S + P.PSU_W - 6)],                         # PSU intake
                     Y_L - 2, 1, axis="y", seams_u=[LEFT_SEAM[0]], seams_v=[LEFT_SEAM[1]])
    for x in (60, 370):
        p -= cyl("y", (x, Y_L / 2, H - 12), 2.75, 10)
    return split("left_panel", p, xs=[LEFT_SEAM[0]], zs=[LEFT_SEAM[1]])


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
    # trim to the hull outline on the outer face: straight edges, laser-cuttable
    outer = (hull() & box(X_F - 5, Y_R - 0.2, Z_BOT - 5, X_R + 5, Y_R + 1, Z_TOP + 5)).faces().sort_by(Axis.Y)[-1]
    acr &= extrude(outer, amount=t_acr + 1, dir=(0, -1, 0))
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
    # slanted slot vents (MODCASE-style cutouts), only whole slots that fit in
    # the free areas: clear of the openings, bracket pockets and the frame
    # members right behind the panel
    gpu_post_y = gpu_y0 + P.GPU_MAX_T + 4                                   # post_gpu_mount
    free = [
        (S + 3, P.PSU_RAIL_Z + S + 6, P.TRAY_Y - S - 3, H - S - 3),          # above the PSU, left of the tray post
        (board_y + P.IO_H + 4, S + 3, gpu_post_y - 3, P.GPU_Z0 - 13),       # beside the I/O, below the GPU
        (P.TRAY_Y + 3, P.GPU_Z0 + P.GPU_MAX_H + 13, gpu_post_y - 3, H - S - 3),  # above the GPU
    ]
    p -= slant_vents(free, D - 1, X_R + 1, axis="x", seams_u=[REAR_SEAM[0]], seams_v=[REAR_SEAM[1]])
    return split("rear_panel", p, ys=[REAR_SEAM[0]], zs=[REAR_SEAM[1]])
