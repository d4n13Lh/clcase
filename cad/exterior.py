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
# power button: a slim chamfered island in the fins (top left) guides a slim
# rectangular plunger (translucent green PETG, lit from behind) that presses a
# sub-miniature micro switch (e.g. Omron D2F-01) on the fixed front frame.
# No wiring in the removable cover. No front ports for now.
BUTTON_Y = 60.0                             # centred on the fin nearest this y (top left, no fan behind)
BUTTON_Z = (400.0, 446.0)                   # island height
ISLAND_W, ISLAND_CH = 14.0, 3.5             # slim chamfered bar around the fin
PLUNGER_W, PLUNGER_H, PLUNGER_CH = 5.4, 30.0, 1.5
BUTTON_TRAVEL = 1.5
ISLAND_RECESS = 2.5                         # island face sits this far behind the fin fronts; the plunger is flush with the fins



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
TOP_SEAM_X = (X_F + FIN_DEPTH + X_R) / 2   # top cover (behind the fin cover): one seam in the middle, 2 equal pieces
# magnetic top cover: 10 magnet pairs in solid bands (front edge, both sides of the seam, rear edge)
# front and rear edge rows; seam rows only over the rear chamber (the fan
# openings are under the seam on the main-chamber side)
TOP_MAGS = ([(10.0, y) for y in (60.0, 140.0, 220.0)] + [(X_R - 11.0, y) for y in (60.0, 140.0, 220.0)]
            + [(TOP_SEAM_X + dx, y) for dx in (-9.0, 9.0) for y in (40.0, 95.0)])
TOP_MAG_COVER = (10.2, 3.2)       # 10 × 3 mm magnets in bosses under the cover
TOP_MAG_PLATE = (10.2, 2.2)       # 10 × 2 mm magnets in the 3 mm top fan plate
TOP_SLOT_X = (22.0, X_R - 23.0)   # slot field in x (front / rear bands carry magnets)
TOP_SEAM_BAND = 18.0              # solid stripe across the middle carries the seam magnets
LEFT_SEAM = (D / 2, 245.0)        # x, z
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
                seams_u=(), seams_v=(), band=SEAM_BAND):
    """Parallelogram slots (MODCASE-style) through w0..w1 along `axis`.

    (u, v) are the in-plane axes in xyz order without `axis`. Slots are h
    long along v and lean toward +u; only whole slots inside one of the free
    (u0, v0, u1, v1) rectangles are kept, centred in each rectangle."""
    tool = None
    for u0, v0, u1, v1 in _split_free(free, seams_u, seams_v, band):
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

# M5 bolt positions on the top / bottom rails (slot centres), clear of the
# top-cover magnets: along the side rails (y 10 / 270) and front/rear rails (x 10 / 420)
RAIL_BOLTS = ([(x, S / 2) for x in (40, 110, 170, 250, 320, 390)]
              + [(x, W - S / 2) for x in (40, 110, 170, 250, 320, 390)]
              + [(S / 2, y) for y in (100, 180)] + [(D - S / 2, y) for y in (100, 180)])
PLATE_SEAMS_X = [130.0, 270.0]      # between / beside the 140 mm fans (fans at x 130..270, 270..410)


def fan_hole_xy(xc, yc, pattern=P.FAN140_HOLES):
    h = pattern / 2
    return [(xc + dx, yc + dy) for dx in (-h, h) for dy in (-h, h)]


def floor_plate():
    """Bolted from below into the bottom rails (M5 + T-nuts). Opening for the
    two floor fan cassettes (they hook over its edge and drop out below)."""
    from .carriers import floor_opening
    t = P.FLOOR_PLATE_T
    p = box(0, 0, -t, D, W, 0)
    op = floor_opening()
    ob = op.bounding_box()
    p -= op
    for x, y in RAIL_BOLTS:
        if ob.min.X - 6 < x < ob.max.X + 6 and ob.min.Y - 6 < y < ob.max.Y + 6:
            continue                                                         # under the cassettes
        if any(abs(x - fx) < 15 and abs(y - fy) < 15 for fx, fy in FOOT_XY):
            continue                                                         # a foot bolt does this job
        p -= cyl("z", (x, y, -t / 2), P.M5_CLEAR / 2, t + 2)
    for x, y in FOOT_XY:                                                     # foot bolts pass through into the rails
        p -= cyl("z", (x, y, -t / 2), P.M5_CLEAR / 2, t + 2)
    return split("floor_plate", clip(p), xs=PLATE_SEAMS_X, ys=[140])


# feet: centred under the front (x 10) and rear (x 420) bottom rails' slots;
# front-right one beside the filter drawer's path
FOOT_X, FOOT_Y = 30.0, 40.0   # 30 in x keeps the rear feet within the flat rear face
FOOT_XY = [(S / 2, 43.0), (S / 2, 95.0), (D - S / 2, 43.0), (D - S / 2, 237.0)]


def base_skirt():
    """Thin wall following the hull's bottom facets, closed underneath by a
    removable slotted bottom plate; the floor fans breathe through its slots
    and the 15 mm gap between the feet."""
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

    # bottom plate (removable): held by the 4 foot bolts. Each foot bolt (M5)
    # runs through the foot, the plate and a printed spacer post into a T-nut in
    # the bottom rails, so the weight goes into the frame, not the plastic.
    # The front-right foot sits beside the filter drawer's path.
    edge, bt = 6.0, 3.0
    yl, yr = Y_L + CH_BL, Y_R - CH_BR                 # flat bottom face between the bottom chamfers
    plate = clip(box(X_F - 1, Y_L - 1, Z_BOT, X_R + 1, Y_R + 1, Z_BOT + bt)) - ring
    fx0, fx1 = FOOT_XY[0][0] + FOOT_X / 2 + edge, FOOT_XY[2][0] - FOOT_X / 2 - edge
    plate -= slant_vents([(fx0, yl + edge, fx1, yr - edge)], Z_BOT - 1, Z_BOT + bt + 1, axis="z", h=36.0, pitch_v=43.0,
                         seams_u=[BOTTOM_SEAM_X])
    for x, y in FOOT_XY:
        plate += cyl("z", (x, y, (Z_BOT + bt + -P.FLOOR_PLATE_T) / 2), 7.0, -P.FLOOR_PLATE_T - Z_BOT - bt)   # spacer post
        plate -= cyl("z", (x, y, (Z_BOT - P.FLOOR_PLATE_T) / 2), P.M5_CLEAR / 2, 40)
    parts.update(split("bottom_plate", plate, xs=[BOTTOM_SEAM_X]))

    for i, (x, y) in enumerate(FOOT_XY):
        foot = box(x - FOOT_X / 2, y - FOOT_Y / 2, -P.FEET_H, x + FOOT_X / 2, y + FOOT_Y / 2, Z_BOT)
        foot = chamfer([e for e in foot.edges() if abs(e.center().Z + P.FEET_H) < 0.01], length=5)
        foot -= cyl("z", (x, y, -P.FEET_H + 3), 5.0, 6.2)                       # counterbore for the bolt head
        foot -= cyl("z", (x, y, (Z_BOT - P.FEET_H) / 2), P.M5_CLEAR / 2, 40)
        parts.update(one(f"foot_{i+1}", foot, TPU))
    return parts


# --- Top -----------------------------------------------------------------

def top_fan_plate():
    """Fixed, bolted onto the top rails (M5 heads in 3 mm counterbores). A
    rebated opening takes the two top fan cassettes (lift-out from above)."""
    from .carriers import top_rebate
    t = P.TOP_PLATE_T
    top = H + t
    p = box(0, 0, H, D, W, top)
    rebate, opening, pins = top_rebate()
    p -= rebate
    p -= opening
    for pin in pins:
        p -= pin
    for x, y in RAIL_BOLTS:
        p -= cyl("z", (x, y, H + t / 2), P.M5_CLEAR / 2, t + 2)
        p -= cyl("z", (x, y, top - 1.5 + 0.01), 5.3, 3.0)                   # M5 button head Ø 9.5
    for x, y in TOP_MAGS:
        p -= cyl("z", (x, y, top - TOP_MAG_PLATE[1] / 2 + 0.01), TOP_MAG_PLATE[0] / 2, TOP_MAG_PLATE[1])
    return split("top_fan_plate", clip(p), xs=PLATE_SEAMS_X, ys=[110])


def top_cover():
    """Hollow top: only the flat area between the top chamfers (the chamfer
    strips belong to the side panels), so it prints in 2 pieces. 4 mm skin
    with slots, rims at the edges."""
    skin = 4.0
    fy0, fy1 = Y_L + CH_TL, Y_R - CH_TR                      # flat top between the top chamfers
    p = clip(box(X_F - 1, fy0, Z_PLATE, X_R + 1, fy1, Z_TOP + 1))
    p -= box(X_F + 40, fy0 + 5, Z_PLATE - 1, X_R - 18, fy1 - 5, Z_TOP - skin)   # room for the filters on the fan cassettes
    # slanted slots across the whole flat top (like the bottom plate), clear of
    # the light line and the print seam; where no fan is below, the dark top
    # fan plate shows through
    edge = 6.0
    yl, yr = fy0 + edge, fy1 - 12.0                          # window side: room for the light line
    xf, xr = TOP_SLOT_X
    p -= slant_vents([(xf, yl, xr, yr)], Z_PLATE - 1, Z_TOP + 1, axis="z", h=36.0, pitch_v=43.0,
                     seams_u=[TOP_SEAM_X], band=TOP_SEAM_BAND)
    # magnets: bosses down from the skin, 10 × 3 mm magnet pockets from below
    for x, y in TOP_MAGS:
        p += cyl("z", (x, y, (Z_PLATE + Z_TOP - skin) / 2 + 0.5), 6.5, Z_TOP - skin - Z_PLATE + 1)
        p -= cyl("z", (x, y, Z_PLATE + TOP_MAG_COVER[1] / 2 - 0.01), TOP_MAG_COVER[0] / 2, TOP_MAG_COVER[1])
    # light line along the window-side edge of the flat top
    line = box(40, fy1 - 9, Z_TOP - 3, 400, fy1 - 5, Z_TOP + 1)
    p -= line
    out = split("top_cover", p, xs=[TOP_SEAM_X])
    out.update(split("light_top", clip(line), xs=[TOP_SEAM_X], color=ACCENT_TRANS))
    return out


def _top_strip(y0, y1):
    """Top chamfer strip (above the top fan plate), joined to a side panel."""
    return clip(box(X_F - 1, y0, Z_PLATE, X_R + 1, y1, Z_TOP + 1))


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


def button_fin_y():
    """Centre y of the fin nearest BUTTON_Y (same field layout as fins())."""
    y0, y1 = Y_L + COVER_FRAME, Y_R - COVER_FRAME
    pitch = FIN_SLOT + FIN_T
    n = int((y1 - y0 - FIN_SLOT) // pitch) + 1
    start = y0 + (y1 - y0 - FIN_SLOT - (n - 1) * pitch) / 2
    centres = [start + i * pitch + FIN_SLOT + FIN_T / 2 for i in range(n - 1)]
    return min(centres, key=lambda c: abs(c - BUTTON_Y))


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

    # front fan cassette: the frame carries the 3 fans on its back and the 3
    # magnetic filters in front pockets; 4 thumbscrews into the front faces of
    # the corner posts (reachable once the fin cover is off); comes out forward
    from .carriers import FILTER_T, FMAG, FRONT_FILTER_Y, FRONT_FILTER_Z, front_filter_mags, front_filters
    frame = clip(box(COVER_BACK, Y_L - 1, -P.FLOOR_PLATE_T, FRONT_IN, Y_R + 1, Z_PLATE))
    h = P.FAN140_HOLES / 2
    for i, (z0, z1) in enumerate(FRONT_FILTER_Z):
        frame -= box(COVER_BACK - 1, FRONT_FILTER_Y[0], z0, COVER_BACK + FILTER_T, FRONT_FILTER_Y[1], z1)   # filter pocket
        zc = P.PROFILE + 5 + i * P.FAN140 + P.FAN140 / 2
        frame -= cyl("x", (COVER_BACK + 3, FAN_YC, zc), P.FAN140 / 2 - 4, 10)                         # fan opening
        for dy in (-h, h):
            for dz in (-h, h):
                frame -= cyl("x", (COVER_BACK + 3, FAN_YC + dy, zc + dz), 2.3, 10)                    # fan pins / screws
        for y, z in front_filter_mags(z0, z1):
            frame -= cyl("x", (COVER_BACK + FILTER_T + FMAG[1] / 2 - 0.01, y, z), FMAG[0] / 2, FMAG[1])
    for y, z in MAG_POS:
        frame -= cyl("x", (COVER_BACK + MAGNET[1] / 2 - 0.01, y, z), MAGNET[0] / 2, MAGNET[1])
    for y in (S / 2, W - S / 2):                                               # spacer bosses + thumbscrews into the posts
        for z in (60.0, 410.0):
            frame += cyl("x", ((FRONT_IN + 0) / 2, y, z), 7.0, -FRONT_IN)
            frame -= cyl("x", (COVER_BACK + 3, y, z), P.M5_CLEAR / 2, 20)
            frame -= cyl("x", (COVER_BACK + 1.75, y, z), 8.2, 3.5)              # low knurled head sits flush
    yf = button_fin_y()
    frame -= box(COVER_BACK - 1, yf - 4, BUTTON_Z[0] + 6, FRONT_IN + 1, yf + 4, BUTTON_Z[1] - 6)   # switch lever + LED window
    out.update(split("front_fan_cassette", frame, ys=[140], zs=[235]))
    out.update(front_filters(COVER_BACK))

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
    # power button: slim chamfered island around one fin + slim plunger
    yf = button_fin_y()
    zb0, zb1 = BUTTON_Z
    zc = (zb0 + zb1) / 2
    xf = X_F + FIN_INSET

    def yz_prism(w, h, ch, x0, x1):
        f = make_face(Polyline(*_chamfered(yf - w / 2, zc - h / 2, yf + w / 2, zc + h / 2, ch, ch, ch, ch), close=True))
        return Pos(x0, 0, 0) * (Rot(Z=90) * Rot(X=90) * extrude(f, amount=x1 - x0))

    cover += yz_prism(ISLAND_W, zb1 - zb0, ISLAND_CH, xf + ISLAND_RECESS, COVER_BACK)
    cover -= yz_prism(PLUNGER_W + 0.6, PLUNGER_H + 0.6, PLUNGER_CH, xf - 1, COVER_BACK + 1)          # guide
    cover -= yz_prism(PLUNGER_W + 4.6, PLUNGER_H + 4.6, PLUNGER_CH, COVER_BACK - 4, COVER_BACK + 1)  # flange pocket
    out.update(split("front_cover", cover, ys=[140], zs=[160, 330]))
    plunger = yz_prism(PLUNGER_W, PLUNGER_H, PLUNGER_CH, xf, COVER_BACK - 2)   # flush with the fin fronts, proud of the recessed island
    plunger += yz_prism(PLUNGER_W + 4, PLUNGER_H + 4, PLUNGER_CH, COVER_BACK - 3.8, COVER_BACK - 2)   # stop flange
    out.update(light("light_power_button", plunger))                           # translucent: glows from the LED behind
    return out


def filter_drawer():
    """Slide-out floor filter under the floor fans. A dark front panel fills the
    skirt's drawer opening flush with the backing behind the fin cover; take
    the cover off to pull the drawer."""
    z0, z1 = -15.0, -6.0
    x0 = COVER_BACK + 4.0                                    # behind the front panel
    fr = box(x0, 110, z0, 395, 262, z1) - box(x0 + 26, 118, z0 - 1, 387, 254, z1 + 1)
    out = split("filter_drawer", clip(fr), xs=[205], color=ACCENT)
    out.update(split("filter_mesh", clip(box(x0 + 26, 118, z0 + 2, 387, 254, z0 + 4.5)), xs=[205], color=MESH))   # printed lattice insert
    out.update(one("drawer_front", clip(box(COVER_BACK, 108.5, -16.5, x0, 263.5, -3.5))))
    return out


def floor_covers():
    """Visible inner floor: open over the floor fans (fully exposed); the
    remaining strips keep the bottom rails hidden."""
    z0, z1 = P.MAIN_FLOOR_Z - 2, P.MAIN_FLOOR_Z                          # above the floor fans on their carriers
    main = box(P.FRONT_FAN_POST_X, P.FAN_Y0, z0, D - S, W - S - 3.5, z1)             # stops short of the floor carriers' latch webs
    for xc in FLOOR_TOP_FAN_XC:
        main -= cyl("z", (xc, FAN_YC, (z0 + z1) / 2), 68, 10)          # fans fully exposed
    out = split("floor_cover", main, xs=[228])
    out.update(one("floor_cover_left", box(47, S, z0, 140, P.FAN_Y0 - S - 3, z1)))
    return out


# --- Sides -----------------------------------------------------------------

def left_panel():
    p = clip(box(FRONT_IN, Y_L - 1, -P.FLOOR_PLATE_T, D, 0, Z_PLATE))      # from the front panel: no corner gap
    p += _top_strip(Y_L - 1, Y_L + CH_TL)                                    # carries the top-left chamfer
    from .carriers import rad_carrier_envelopes
    for env in rad_carrier_envelopes():                                      # pockets for the radiator carriers
        p -= env
    from .carriers import FILTER_T, FMAG, PSU_FILTER_X, PSU_FILTER_Z, psu_filter, psu_filter_mags
    hollow = box(FRONT_IN + 30, Y_L + 3, 30, D - 30, 1, H - 30)              # hollow: 3 mm skin, rims carry the chamfers
    hollow -= box(PSU_FILTER_X[0] - 4, Y_L - 1, PSU_FILTER_Z[0] - 4, PSU_FILTER_X[1] + 4, 2, PSU_FILTER_Z[1] + 4)   # solid behind the PSU filter
    p -= hollow
    p -= box(PSU_FILTER_X[0], Y_L - 1, PSU_FILTER_Z[0], PSU_FILTER_X[1], Y_L + FILTER_T, PSU_FILTER_Z[1])           # flush filter pocket
    for x, z in psu_filter_mags():
        p -= cyl("y", (x, Y_L + FILTER_T + FMAG[1] / 2 - 0.01, z), FMAG[0] / 2, FMAG[1])
    p -= slant_vents([(P.RAD_X0 + 6, P.RAD_Z0 + 8, P.RAD_X0 + P.RAD_W - 6, P.RAD_Z0 + P.RAD_L - 8),   # radiator exhaust
                      (D - P.PSU_L + 8, S + 6, D - S - 5, S + P.PSU_W - 6)],                         # PSU intake
                     Y_L - 2, 1, axis="y", seams_u=[LEFT_SEAM[0]], seams_v=[LEFT_SEAM[1]])
    for x in (60, 370):
        p -= cyl("y", (x, Y_L / 2, H - 12), 2.75, 10)
    out = split("left_panel", p, xs=[LEFT_SEAM[0]], zs=[LEFT_SEAM[1]])
    out.update(psu_filter(Y_L))
    return out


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
    bez += _top_strip(Y_R - CH_TR, Y_R + 1)                                  # carries the top window-side chamfer
    bez -= box(ACR_X[0], yb, ACR_Z[0], ACR_X[1], Y_R + 2, ACR_Z[1])
    bez -= box(25, W - 1, 25, D - 25, Y_R + 2, H - 25)
    lines = [box(412, yb - 2, 40, 416, yb, 440), box(30, yb - 2, 12, 400, yb, 16)]
    for ln in lines:
        bez -= ln
    for x, z in STANDOFFS:
        bez -= cyl("y", (x, W + 3, z), 2.75, 12)
    out = split("window_bezel", bez, xs=[D / 2], zs=[LEFT_SEAM[1]])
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
