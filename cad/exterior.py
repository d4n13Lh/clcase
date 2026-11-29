"""Faceted-cyber exterior: every outer part is cut from one faceted hull.

The hull is the case outline (side profile with a large front-top facet and
small chamfers, extruded across the width, side outlines chamfered). Each
panel = hull ∩ its slab, so chamfers and facets run continuously across
panel seams. Light lines are translucent PETG inserts in channels, with an
LED strip behind each.
"""

from collections import namedtuple
from functools import lru_cache

from build123d import (
    Align, Axis, Color, Cone, Plane, Polyline, Pos, Rot, chamfer, extrude, loft, make_face, offset,
)

from . import params as P
from .shell import (
    ACCENT, ACCENT_TRANS, ACRYLIC, BODY, D, MESH, FAN_YC, FLOOR_TOP_FAN_XC, GPU_BAY_Y0, GPU_SLOT_Z,
    GPU_TAB_Z, H, S, SIDE_FAN_Y0, SIDE_FAN_YC, TPU, W, X_F, X_R, Y_L, Y_R, box, cyl, gpu_pcb_y, gpu_screw_y, one, slots, split,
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

# Power button (no front ports): an island in the front cover (top left, flush
# with the cover's front so it prints flat) guides a plunger, 2 mm proud, that
# presses a Cherry MX2A Blue key switch held behind the fixed front plate. The
# position, the x stack (travel, flange, retainer, tail) and everything on the
# plate are fixed; the island's and the plunger's shapes belong to the cover
# design (CoverDesign.button, see the Front cover section). The switch is the end stop (made to be bottomed out); the
# plunger rests on its stem pressed in a little, so it doesn't rattle and its
# flange closes the guide gap to light. Two addressable LEDs (WS2812D-F5, own
# ARGB header) light the plunger from behind; only its front face glows (black
# sleeve, 2nd material). No wiring in the removable cover.
BUTTON_YC = 57.611111111111114              # fixed for every design (top left, no fan behind): the fins design's 5th blade
BUTTON_Z = (398.0, 448.0)                   # island envelope height: centre z 423
ISLAND_W = 14.0                             # island envelope width: every design's island fits in ISLAND_W x BUTTON_Z
                                            # (the plate's solid pad round the button is sized from it)
ISLAND_CH = 3.5                             # the slim button (SLIM_BUTTON): chamfered bar round the blade ...
PLUNGER_W, PLUNGER_H, PLUNGER_CH = 5.4, 30.0, 1.5   # ... and a chamfered bar plunger
PLUNGER_PROUD = 2.0                         # front face proud of the island: the island stops a finger after the click
PLUNGER_FRONT_CH = 0.6
PLUNGER_SLEEVE = 0.8                        # opaque side wall (black PETG, multi-material print): only the front face glows
GUIDE_CLEAR = 0.3
FLANGE_GROW, FLANGE_TAPER_L, FLANGE_T = 2.0, 2.4, 2.9   # flange 2 mm wider all round, front tapered (40° off the axis:
                                            # prints front face down without support; seats in a matching taper)
RETAINER_T = 1.5                            # screwed into the island's back: keeps the plunger in with the cover off
RETAINER_SCREW_DZ = 20.65                   # 2 x M2 x 6 countersunk self-tapping, above / below the flange pocket
# Cherry MX2A Blue (MX2A-E1NW, clicky, black housing)
MX_PRETRAVEL, MX_TRAVEL = 2.2, 4.0          # datasheet
MX_PRELOAD = 0.8                            # stem pressed in by the plunger at rest (stays well short of the click)
BUTTON_TRAVEL = MX_TRAVEL                   # flange-to-retainer gap at rest: the switch bottoms out first
MX_STEM_H = 10.2      # ESTIMATE, measure the real switch: mounting face (plate top) to stem top, unpressed
                      # (Cherry: 18.5 overall - 3.3 pins - 5.0 plate top to PCB top)
MX_HOUSING_H = 6.6    # ESTIMATE: mounting face to the top housing's top
MX_BELOW, MX_PINS = 5.0, 3.3                # mounting face to the housing bottom (= plate top to PCB top), pins
MX_W, MX_CUTOUT, MX_PLATE_T = 15.6, 14.0, 1.5
STEM_FREE_X = -9.5                          # free stem top 0.5 behind the plate's front face: nothing sticks out with the cover off
MX_MOUNT_X = STEM_FREE_X + MX_STEM_H        # switch mounting face (front of the holder's 1.5 mm web)
TAIL_D = 5.4                                # round like a keycap stem, so it follows the stem into the housing
# WS2812D-F5 addressable LEDs, chained, above and below the switch
LED_D, LED_FLANGE_D, LED_FLANGE_T, LED_L = 5.0, 5.8, 1.0, 8.7
LED_DZ = 12.5
# switch holder (black PETG) on the plate's back: 2 x M3 x 6 button heads into short heat-set inserts
HOLDER_W, HOLDER_H, HOLDER_SCREW_DY = 32.0, 40.0, 12.5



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


FIN_DEPTH = 20.0      # depth of the fin cover, measured front to back (the 10 mm front plate behind it)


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


# The 10 mm front plate (x -10..0) is only as large as the frame's front
# (y 0..W, z 0..H) and is screwed to it. The fin cover's edge runs back 10 mm
# all round and surrounds the plate (flush with the sides, top and bottom),
# so the plate never shows and the top cover / side panels come off
# independently. The cover's top edge rests on the plate and carries it;
# lift it slightly and pull forward.
PLATE_GAP = 0.2


def clip(part):
    """Body parts: inside the hull, behind the front plate (x >= 0)."""
    return (part & hull()) - box(X_F - 10, Y_L - 10, Z_BOT - 10, 0, Y_R + 10, Z_TOP + 10)


def fins(axis, u0, u1, v0, v1, w0, w1, slot=6.0, pitch=8.5, along="u"):
    """Cutting tool for a field of parallel fin slots (2.5 mm fins).

    Same axis convention as shell.slots: (u, v) are the in-plane axes in xyz
    order without `axis`; slots run along `along` and repeat across."""
    ax = [a for a in "xyz" if a != axis]
    span = (v0, v1) if along == "u" else (u0, u1)
    n = int((span[1] - span[0] - slot) / pitch + 1e-6) + 1                 # 1e-6: exact fits must not lose a slot to rounding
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
TOP_MAGS = ([(9.0, y) for y in (60.0, 140.0, 220.0)] + [(X_R - 11.0, y) for y in (60.0, 140.0, 220.0)]
            + [(TOP_SEAM_X + dx, y) for dx in (-9.0, 9.0) for y in (60.0, 140.0, 220.0)])
TOP_MAG_COVER = (10.2, 3.2)       # 10 × 3 mm magnets in bosses under the cover
TOP_MAG_PLATE = (10.2, 2.2)       # 10 × 2 mm magnets in the 3 mm top fan plate
VENT_X = (38.0, 392.0)            # slot fields on the top cover AND the bottom plate (same range; clear of the feet)
TOP_SLOT_X = VENT_X
TOP_SEAM_BAND = 18.0              # solid stripe across the middle carries the seam magnets
LEFT_SEAM = (P.LEFT_BAR_X + S / 2, 245.0)   # left panel: x on the left bar (shared screws), z
_BOARD_Y = P.TRAY_Y + P.TRAY_T + P.STANDOFF + P.BOARD_T
# GPU carrier (printed, flush in the rear panel): rear plate y 88..289, z 240..400
# (25 mm of panel above the rear I/O opening)
GPU_CARRIER_Y0 = 88.0
GPU_CARRIER_Z = (240.0, 400.0)
IO_Y0 = _BOARD_Y - P.IO_BELOW_TOP   # ATX I/O aperture: bottom edge 3.81 mm below the board's top surface
REAR_SEAM = (IO_Y0 - 10.5, 320.0)  # y: 10 mm of panel left of the I/O opening (room for the shield's flange); z (right column, inside the carrier)
REAR_LEFT_Z = (197.0, GPU_CARRIER_Z[1])    # left column: top of the PSU bracket, panel seam in line with the carrier's top
# PSU bracket (printed, 5 mm, flush in the rear panel): ATX holes (No. 6-32) per
# the ATX12V PSU design guide, rear view with the fan side up, from its
# bottom-left corner: (6, 80), (144, 80), (6, 16), (120, 6). Fan side = the edge
# with both holes 6 mm in. Installed: fan to the left panel (design y 20), so
# v from the fan side -> y = 20 + v, u -> z = 170 - u (AC inlet low).
PSU_HOLES_UV = [(6.0, 80.0), (144.0, 80.0), (6.0, 16.0), (120.0, 6.0)]
# M5 into the frame on a 2 x 3 grid: rows on the rear bottom rail's and the
# PSU rail's slots (z 10 / 182), columns y 10 (rear-left post) / 55 / 100
PSU_BR_SCREWS = [(y, z) for z in (S / 2, P.PSU_RAIL_Z + S / 2) for y in (S / 2, 55.0, 100.0)]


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
                seams_u=(), seams_v=(), band=SEAM_BAND, bevel_face=None):
    """Parallelogram slots (MODCASE-style) through w0..w1 along `axis`.

    (u, v) are the in-plane axes in xyz order without `axis`. Slots are h
    long along v and lean toward +u; only whole slots inside one of the free
    (u0, v0, u1, v1) rectangles are kept, centred in each rectangle.
    bevel_face (axis "y" only): the slots run through the wall at 45° in u,
    with their outline exact on this visible face, so a panel printed standing
    on its u end (slots lying almost flat) prints them without supports."""
    lean = 0.0 if bevel_face is None else 1.0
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
                if lean:                             # outline shifts lean·t through the wall; exact on the visible face
                    u -= lean * (w1 - bevel_face)
                prism = extrude(make_face(Polyline((u, v), (u + w, v), (u + w + slant, v + h), (u + slant, v + h), close=True)),
                                amount=(w1 - w0) * (1 + lean * lean) ** 0.5, dir=(lean, 0, 1))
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
# 45° chamfer on the top fan plate's two side top edges, filled by the side
# panels: their chamfer strip necks down to 1.4 mm at the plate's corner
# without it, 3.5 mm with it (the M5 counterbores at y 10 / 270 keep 1.7 mm)
PLATE_CH = 3.0


def _prism_x(pts_yz, x0, x1):
    """Prism along x from a (y, z) polygon."""
    return extrude(Plane.YZ.offset(x0) * make_face(Polyline(*pts_yz, close=True)), amount=x1 - x0)


def plate_chamfer(side, cut=False):
    """The plate's chamfer triangle on the left (y 0) or window (y W) top edge,
    as a prism over the plate's length. cut=True grows it outward (no slivers)."""
    top, c, e = H + P.TOP_PLATE_T, PLATE_CH, (1.0 if cut else 0.0)
    if side == "window":
        pts = [(W - c - e, top + e), (W + e, top - c - e), (W + e, top + e)]
    else:
        pts = [(-e, top - c - e), (c + e, top + e), (-e, top + e)]
    return _prism_x(pts, -e, D + e)


# window module: the acrylic is bonded (VHB) onto the bezel ring; the ring stands
# on the skirt, snaps into the posts' slots at the bottom and is pulled onto the
# top fan plate's edge by magnet pairs at the top
VHB_T = 0.5                                   # clear VHB tape under the acrylic
WIN_MAG = (10.2, 3.2, 5.2)                    # 10 x 5 x 3 mm block magnets: pocket along x, depth (y), along z
WIN_MAG_X = (60.0, 160.0, 300.0, 400.0)       # clear of the plate seams (x 130 / 270)
WIN_MAG_Z = 473.0                             # in the bezel's rim above the acrylic / the plate's edge (z 470..477)
WIN_PEGS = [(S / 2, 20.0), (D - S / 2, 20.0)]  # snap pegs into the front / rear right posts' outer slots
WIN_DOWELS = [("x", D / 2, 270.0, 485.0), ("x", D / 2, 283.0, 1.5)]   # across the x seam: in the top strip and the bottom rim
# light strips under the acrylic, centred on the profile slots: a 5 mm COB
# LED strip lies in the slot, the translucent insert's stem sits in the slot opening
WIN_LINE_REAR = (D - S / 2, 45.0, 440.0)      # x (rear right post slot), z0, z1
WIN_LINE_BOTTOM = (S / 2, 30.0, 400.0)        # z (bottom right rail slot), x0, x1
LED_W, LED_T = 5.0, 2.0
TOP_LINE_Y = 256.3                            # top light strip centre (y), LED strip on the top fan plate under it
TOP_LED_HOLE = (120.0, TOP_LINE_Y)            # its cable goes down through the plate here (clear of the bracket pockets)


def slot_peg_y(x, z, face_y, along="z"):
    """Split snap peg pointing -y into a profile slot whose face is at face_y:
    neck through the 6.2 opening, barbs behind the lips, split along the slot
    so the halves flex across it (same as the floor covers' pegs)."""
    peg = cyl("y", (x, face_y - 2.5, z), 2.8, 5.0)
    peg += Pos(x, face_y - 5, z) * (Rot(X=-90) * Cone(3.0, 3.8, 1.5, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    peg += cyl("y", (x, face_y - 3.5 + 0.55, z), 3.8, 1.1)
    if along == "z":
        return peg - box(x - 0.75, face_y - 6, z - 6, x + 0.75, face_y - 0.5, z + 6)
    return peg - box(x - 6, face_y - 6, z - 0.75, x + 6, face_y - 0.5, z + 0.75)


def fan_hole_xy(xc, yc, pattern=P.FAN140_HOLES):
    h = pattern / 2
    return [(xc + dx, yc + dy) for dx in (-h, h) for dy in (-h, h)]


FLOOR_T = 10.0                # floor tiles: 10 mm plate z -10..0 under the bottom rails, skirt fused on
SKIRT_T = 3.0
BASE_SEAM = (250.0, P.TRAY_Y)  # tile seams: x (clear of fan 1's bracket clamp at x 200), y (tray rail's window-side face)
# M5 from below into T-nuts in the rails' bottom slots, only where a tool gets
# in (the bottom chamfers sit right under the side rails' slots): front and
# rear rails and the tray rail in front of the floor brackets
BASE_BOLTS = ([(S / 2, y) for y in (80.0, 140.0, 200.0)] + [(D - S / 2, y) for y in (80.0, 98.0, 140.0, 200.0)]
              + [(x, P.TRAY_Y - S / 2) for x in (40.0, 110.0)])
# the left band (rear chamber floor) also hangs on the PSU cradle, which is
# bolted to both rails: M3 from below into inserts in the cradle
BASE_CRADLE_SCREWS = [(300.0, 55.0), (370.0, 55.0)]
BASE_DOWELS = ([("y", x, BASE_SEAM[1]) for x in (25.0, 75.0, 125.0, 425.0)]
               + [("x", BASE_SEAM[0], y) for y in (30.0, 70.0, 271.0)])
BOTTOM_T = 4.0                # bottom plate (floor filter), z -20..-16
BOTTOM_MAGS = [(105.0, 50.0), (105.0, 230.0), (170.0, 28.0), (290.0, 28.0), (380.0, 28.0), (422.0, 170.0)]   # in the floor tiles, on the plate's bars / rim
# window side: no tile there (the skirt chamfer, the brackets), so these sit in
# pockets on the floor brackets' undersides (brackets.BRACKET_MAGS)
BOTTOM_MAGS_BRACKET = [(xc + dx, 250.0) for xc in FLOOR_TOP_FAN_XC for dx in (-40.0, 40.0)]
MAG_D, MAG_H = 10.2, 3.2      # 10 x 3 mm magnet pockets


def _base_slab(z0, z1):
    return clip(box(X_F - 1, Y_L - 1, z0, X_R + 1, Y_R + 1, z1))


def _skirt_ring(t=SKIRT_T):
    """Skirt wall along the hull's bottom facets (front wall at x 0 included)."""
    slab = _base_slab(Z_BOT, -P.FLOOR_PLATE_T)
    ends = [f for f in slab.faces() if abs(f.normal_at().Z) > 0.99]
    return offset(slab, amount=-t, openings=ends)


def _floor_fan_xy():
    """Floor fan footprints (x0, y0, x1, y1)."""
    return [(xc - P.FAN140 / 2, SIDE_FAN_Y0, xc + P.FAN140 / 2, SIDE_FAN_Y0 + P.FAN140) for xc in FLOOR_TOP_FAN_XC]


def _floor_bracket_cut():
    """The floor brackets close the floor themselves: no tile under them or the
    fans, so each fan comes out on its bracket from below (slide 2 mm toward
    the tray rail, lower it)."""
    from .brackets import bracket_footprints
    fps = [f.bounding_box() for f in bracket_footprints("floor")]
    fans = _floor_fan_xy()
    x0, x1 = min(f[0] for f in fans) - 0.3, max(f[2] for f in fans) + 0.3
    y0, y1 = min(f.min.Y for f in fps) - 2.3, max(f.max.Y for f in fps)
    return box(x0, y0, -FLOOR_T - 1, x1, y1, 1)


def floor_plate():
    """Floor tiles (4): the 10 mm floor under the bottom rails with the skirt
    printed on (upside down, no supports). Every tile is bolted from below
    (M5, heads in counterbores) and the tiles are aligned with steel dowels;
    nothing is glued. The skirt walls run as stiff L-beams from the front to the
    rear blocks. No tile under the floor brackets (they close the floor and
    come out from below); the left band also hangs on the PSU cradle. Magnets
    on the underside hold the bottom plate."""
    t = FLOOR_T
    p = clip(box(0, 0, -t, D, W, 0))                                 # under the frame
    p += _base_slab(-t, -P.FLOOR_PLATE_T)                            # out to the skirt below the panels
    p += _skirt_ring()
    p -= _floor_bracket_cut()
    for x, y in FOOT_XY:                                             # the feet pass through to the rails
        p -= foot_body_box(x, y, Z_BOT - 1, 1, grow=0.4)
    for x, y in BASE_BOLTS:
        p -= cyl("z", (x, y, -t / 2), P.M5_CLEAR / 2, t + 2)
        p -= cyl("z", (x, y, -t + 1.5 - 0.01), 5.3, 3.0)             # head from below
    for x, y in BASE_CRADLE_SCREWS:
        p -= cyl("z", (x, y, -t / 2), 1.7, t + 2)
        p -= cyl("z", (x, y, -t + 1.5 - 0.01), 3.2, 3.0)
    for ax, x, y in BASE_DOWELS:
        p -= cyl(ax, (x, y, -t / 2), DOWEL_D / 2 + 0.05, DOWEL_L + 0.4)
    for x, y in BOTTOM_MAGS:
        p -= cyl("z", (x, y, -t + MAG_H / 2 - 0.01), MAG_D / 2, MAG_H)
    return split("floor_plate", p, xs=[BASE_SEAM[0]], ys=[BASE_SEAM[1]], color=BODY)


def bottom_plate():
    """Floor filter, 2 halves: 4 mm plate with the mesh printed in (like the
    front plate: solid frame + mesh volume for a slicer modifier), flush with
    the skirt's bottom edge. Hangs on magnets under the floor tiles (bosses on
    top); the foot holes are larger than the foot bases, so it comes off by
    hand without touching the feet. Ribs on top stiffen the mesh."""
    z0, z1 = Z_BOT, Z_BOT + BOTTOM_T
    slab = _base_slab(z0 - 1, -P.FLOOR_PLATE_T)
    shell = offset(slab, amount=-(SKIRT_T + 0.3), openings=[f for f in slab.faces() if abs(f.normal_at().Z) > 0.99])
    opening = ((slab - shell) & box(-10, -50, z0, X_R + 10, Y_R + 50, z0 + 0.5)).faces().sort_by(Axis.Z)[0]
    outer = extrude(opening, amount=BOTTOM_T, dir=(0, 0, 1))         # straight edges: the skirt's bottom opening is its narrowest
    for cx, cy in (foot_centre(x, y) for x, y in FOOT_XY):
        outer -= box(cx - FOOT_X / 2 - 0.5, cy - FOOT_Y / 2 - 0.5, z0 - 1, cx + FOOT_X / 2 + 0.5, cy + FOOT_Y / 2 + 0.5, z1 + 1)
    rim, bar = 6.0, 6.0
    bottom = outer.faces().sort_by(Axis.Z)[0]
    frame = outer - extrude(offset(bottom, amount=-rim), amount=BOTTOM_T + 1, dir=(0, 0, 1))
    full = (-10.0, -50.0, X_R + 10, Y_R + 50)
    frame += outer & box(BOTTOM_SEAM_X - rim, full[1], z0, BOTTOM_SEAM_X + rim, full[3], z1)       # seam rims
    for xb in (105.0, 320.0):                                                                     # cross bars
        frame += outer & box(xb - bar / 2, full[1], z0, xb + bar / 2, full[3], z1)
    for yb in (100.0, 180.0):
        frame += outer & box(full[0], yb - bar / 2, z0, full[2], yb + bar / 2, z1)
    for x, y in BOTTOM_MAGS + BOTTOM_MAGS_BRACKET:
        frame += outer & cyl("z", (x, y, (z0 + z1) / 2), 9.0, BOTTOM_T)
    mesh = outer - frame
    # ribs and magnet bosses on top (in the plenum, under the floor tiles at z -10)
    ribs = None
    for xb in (105.0, 320.0, BOTTOM_SEAM_X - 2.5, BOTTOM_SEAM_X + 2.5):
        r = box(xb - 1.25, full[1], z1 - 0.01, xb + 1.25, full[3], z1 + 4)
        ribs = r if ribs is None else ribs + r
    for yb in (100.0, 180.0):
        ribs += box(full[0], yb - 1.25, z1 - 0.01, full[2], yb + 1.25, z1 + 4)
    ribs &= extrude(outer.faces().sort_by(Axis.Z)[-1], amount=4)
    frame += ribs
    for mags, ztop in ((BOTTOM_MAGS, -FLOOR_T), (BOTTOM_MAGS_BRACKET, -5.0)):     # up to the tile / bracket underside
        for x, y in mags:
            frame += cyl("z", (x, y, (z1 + ztop) / 2), 7.0, ztop - z1)
            frame -= cyl("z", (x, y, ztop - MAG_H / 2 + 0.01), MAG_D / 2, MAG_H)
    seam = box(BOTTOM_SEAM_X - 0.15, full[1], z0 - 1, BOTTOM_SEAM_X + 0.15, full[3], z1 + 10)
    frame -= seam
    mesh -= seam
    out = split("bottom_plate", frame, xs=[BOTTOM_SEAM_X], color=BODY)
    out.update(split("mesh_bottom", mesh, xs=[BOTTOM_SEAM_X], color=MESH))
    return out


# feet: centred under the front (x 10) and rear (x 420) bottom rails' slots
FOOT_X, FOOT_Y = 30.0, 40.0   # 30 in x keeps the rear feet within the flat rear face
FOOT_BODY = (26.0, 36.0)      # solid block from the base up to the rail
FOOT_PAD_T = 3.0              # TPU pad pressed into the base
FOOT_INSET = 8.0              # bolt (rail slot centre) to the block's outer end
FOOT_XY = [(S / 2, 43.0), (S / 2, 237.0), (D - S / 2, 43.0), (D - S / 2, 237.0)]   # bolt positions (rail slots)


def foot_centre(x, y):
    """Block centre: shifted inward so the feet stay clear of the front/rear faces."""
    sx = 1 if x < D / 2 else -1
    return x + sx * (FOOT_X / 2 - FOOT_INSET), y


def foot_body_box(x, y, z0, z1, grow=0.0):
    cx, cy = foot_centre(x, y)
    return box(cx - FOOT_BODY[0] / 2 - grow, cy - FOOT_BODY[1] / 2 - grow, z0, cx + FOOT_BODY[0] / 2 + grow, cy + FOOT_BODY[1] / 2 + grow, z1)


def base_parts():
    """Bottom plate (floor filter) and feet (the floor tiles carry the skirt,
    see floor_plate). Feet: one solid printed block each (PETG-CF, 100 % infill), from
    the floor straight up to the front / rear bottom rail; M5 from below into a
    T-nut in the rail (head recessed, under the TPU pad). Load path: floor ->
    pad -> solid block -> aluminium."""
    parts = bottom_plate()
    from .brackets import bracket_footprints
    for i, (x, y) in enumerate(FOOT_XY):
        cx, cy = foot_centre(x, y)
        base = box(cx - FOOT_X / 2, cy - FOOT_Y / 2, -P.FEET_H, cx + FOOT_X / 2, cy + FOOT_Y / 2, Z_BOT)
        base = chamfer([e for e in base.edges() if abs(e.center().Z + P.FEET_H) < 0.01], length=4)
        foot = base + foot_body_box(x, y, Z_BOT - 0.01, 0.0)
        for fp in bracket_footprints("floor", clear=0.3):                    # notch around a floor bracket and its fan
            b = fp.bounding_box()
            foot -= box(b.min.X, b.min.Y - 2.5, Z_BOT, b.max.X, b.max.Y, b.max.Z)
        for fx0, fy0, fx1, fy1 in _floor_fan_xy():
            foot -= box(fx0 - 0.5, fy0 - 0.5, Z_BOT, fx1 + 0.5, fy1 + 0.5, 0.01)
        foot -= cyl("z", (x, y, (0 - P.FEET_H) / 2), P.M5_CLEAR / 2, 60)
        foot -= cyl("z", (x, y, -P.FEET_H + FOOT_PAD_T + 3), 5.0, 6.0)          # bolt head
        pad = box(cx - FOOT_X / 2 + 4, cy - FOOT_Y / 2 + 4, -P.FEET_H, cx + FOOT_X / 2 - 4, cy + FOOT_Y / 2 - 4, -P.FEET_H + FOOT_PAD_T)
        foot -= pad
        parts.update(one(f"foot_{i+1}", foot))
        parts.update(one(f"foot_pad_{i+1}", pad, TPU))
    return parts


# --- Top -----------------------------------------------------------------

def top_plate_bolts():
    """RAIL_BOLTS that the top fan plate uses: not under a top bracket's pocket."""
    from .brackets import bracket_footprints
    fps = [f.bounding_box() for f in bracket_footprints("top")]
    return [(x, y) for x, y in RAIL_BOLTS
            if not any(b.min.X - 6 < x < b.max.X + 6 and b.min.Y - 6 < y < b.max.Y + 6 for b in fps)]


def top_fan_plate():
    """Continuous top plate on the top rails (10 mm), bolted (M5 heads in
    counterbores). Pockets underneath take the top fan brackets, openings
    only over the fans."""
    from .brackets import bracket_footprints
    t = P.TOP_PLATE_T
    top = H + t
    p = box(0, 0, H, D, W, top)
    fps = bracket_footprints("top")
    for fp in fps:
        p -= fp & box(-1000, -1000, -1000, 1000, 1000, H + 5.3)               # pocket only up to 0.3 above the bracket
    for xc in FLOOR_TOP_FAN_XC:
        p -= cyl("z", (xc, SIDE_FAN_YC, H + t / 2), P.FAN140 / 2 - 4, t + 2)
    for x, y in top_plate_bolts():
        p -= cyl("z", (x, y, H + t / 2), P.M5_CLEAR / 2, t + 2)
        p -= cyl("z", (x, y, top - 3.5 + 0.01), 5.3, 7.0)                   # head 7 mm deep
    for x, y in TOP_MAGS:
        p -= cyl("z", (x, y, top - TOP_MAG_PLATE[1] / 2 + 0.01), TOP_MAG_PLATE[0] / 2, TOP_MAG_PLATE[1])
    p -= plate_chamfer("left", cut=True) + plate_chamfer("window", cut=True)   # the side panels fill these
    mx, my, mz = WIN_MAG
    for x in WIN_MAG_X:                                                      # window module magnets, in the plate's edge
        p -= box(x - mx / 2, W - my, WIN_MAG_Z - mz / 2, x + mx / 2, W + 0.01, WIN_MAG_Z + mz / 2)
    p -= cyl("z", (TOP_LED_HOLE[0], TOP_LED_HOLE[1], H + t / 2), 3.0, t + 2)   # top light strip's cable, down into the case
    return split("top_fan_plate", clip(p), xs=PLATE_SEAMS_X, ys=[110])


def top_cover():
    """Hollow top: only the flat area between the top chamfers (the chamfer
    strips belong to the side panels), so it prints in 2 pieces. 4 mm skin
    with slots, rims at the edges."""
    skin = 4.0
    fy0, fy1 = Y_L + CH_TL, Y_R - CH_TR                      # flat top between the top chamfers
    p = clip(box(X_F - 1, fy0, Z_PLATE, X_R + 1, fy1, Z_TOP + 1))
    p -= box(X_F + 40, fy0 + 5, Z_PLATE - 1, X_R - 18, fy1 - 5, Z_TOP - skin)   # hollow (the mesh bars sit under the skin)
    # slanted slots across the whole flat top (like the bottom plate), clear of
    # the light line and the print seam; where no fan is below, the dark top
    # fan plate shows through
    edge = 6.0
    yl, yr = fy0 + edge, fy1 - 14.0                          # window side: room for the light line and its baffle
    xf, xr = TOP_SLOT_X
    p -= slant_vents([(xf, yl, xr, yr)], Z_PLATE - 1, Z_TOP + 1, axis="z", h=36.0, pitch_v=43.0,
                     seams_u=[TOP_SEAM_X], band=TOP_SEAM_BAND)
    # magnets: bosses down from the skin, 10 × 3 mm magnet pockets from below
    for x, y in TOP_MAGS:
        p += cyl("z", (x, y, (Z_PLATE + Z_TOP - skin) / 2 + 0.5), 6.5, Z_TOP - skin - Z_PLATE + 1)
        p -= cyl("z", (x, y, Z_PLATE + TOP_MAG_COVER[1] / 2 - 0.01), TOP_MAG_COVER[0] / 2, TOP_MAG_COVER[1])
    # light line along the window-side edge of the flat top: a T through the
    # skin (pushed in from below, glued), lit by a COB strip on the fixed top fan
    # plate 11 mm below; a baffle wall keeps the light out of the slots
    yc, zs0 = TOP_LINE_Y, Z_TOP - skin
    line = box(40, yc - 2, Z_TOP - 3, 400, yc + 2, Z_TOP) + box(40, yc - 3, zs0 - 1, 400, yc + 3, Z_TOP - 3)
    p -= box(39.95, yc - 2.05, Z_TOP - 3.05, 400.05, yc + 2.05, Z_TOP + 1) + box(39.95, yc - 3.05, zs0 - 1.05, 400.05, yc + 3.05, Z_TOP - 2.95)
    p += box(40, yc - 4.4, Z_PLATE + 0.6, 400, yc - 3.1, zs0 + 0.01)        # baffle
    out = split("top_cover", p, xs=[TOP_SEAM_X])
    out.update(split("light_top", clip(line), xs=[TOP_SEAM_X], color=ACCENT_TRANS))
    # dust mesh: printed into the cover under the whole skin (model: the mesh volume)
    x0, y0, x1, y1, z0, z1 = top_mesh_box()
    out.update(split("mesh_top", box(x0, y0, z0, x1, y1, z1) - p, xs=[TOP_SEAM_X], color=MESH))
    return out


# top cover dust mesh: two crossed layers of 0.6 mm bars at a 2 mm pitch (1.4 mm
# openings) right under the 4 mm skin, over the cover's whole hollow. The cover
# prints outer face down: the first layer (bars along x) bridges the 7 mm slots,
# the second (bars along y) rests on it.
MESH_BAR, MESH_PITCH, MESH_LAYER = 0.6, 2.0, 0.6


def top_mesh_box():
    """(x0, y0, x1, y1, z0, z1) of the top cover's mesh: the hollow under the
    skin, up to the light line's baffle."""
    fy0, fy1 = Y_L + CH_TL, Y_R - CH_TR
    zs = Z_TOP - 4.0
    return X_F + 40, fy0 + 5, X_R - 18, TOP_LINE_Y - 4.5, zs - 2 * MESH_LAYER, zs


def top_mesh_bars(x_lo, x_hi):
    """The mesh bars between x_lo and x_hi (for the print file; the slicer merges
    them with the cover)."""
    x0, y0, x1, y1, z0, z1 = top_mesh_box()
    x0, x1 = max(x0, x_lo), min(x1, x_hi)
    bars = []
    y = y0
    while y + MESH_BAR <= y1:                       # layer 1, against the skin: along x
        bars.append(box(x0, y, z1 - MESH_LAYER, x1, y + MESH_BAR, z1 + 0.05))
        y += MESH_PITCH
    x = x0
    while x + MESH_BAR <= x1:                       # layer 2: along y
        bars.append(box(x, y0, z0, x + MESH_BAR, y1, z1 - MESH_LAYER + 0.05))
        x += MESH_PITCH
    return bars


def _top_strip(y0, y1):
    """Top chamfer strip (above the top fan plate), joined to a side panel."""
    return clip(box(X_F - 1, y0, Z_PLATE, X_R + 1, y1, Z_TOP + 1))


# --- Front -----------------------------------------------------------------

MAGNET = (10.2, 3.2)          # pocket for 10 × 3 mm N52 disc magnets (Ø, depth)
COVER_BACK = X_F + FIN_DEPTH  # cover / fixed frame interface on the flat front
MAG_POS = []                  # no magnets on the plate's front face (no pads between the blades)
# fin cover magnets on the front plate's top and bottom edges: 10 x 5 x 3 mm
# blocks (10 along y, 5 across the 10 mm edge), pulling the cover's edge onto
# the plate vertically, near the corners (small solid pads in the mesh layer).
EDGE_MAG = (10.2, 5.2, 3.2)   # pocket (along y, along x, depth)
EDGE_MAG_Y = (7.5, 272.5)
# dust mesh: the front 4 mm of the front plate, over its whole face, printed
# with it (face down) as slicer infill: the STL is solid, a modifier STL over
# the mesh volume sets 0 walls / 0 top+bottom layers / sparse infill
FRONT_MESH_T = 4.0
FRONT_SPLIT_Y = [100.0]       # plate seam on the front bar's centre (left of the fan openings y 119..251): its 3 screws clamp both tiles
FRONT_SPLIT_Z = [165.0, 305.0]   # between the fan openings, on the fin cover ribs
# steel dowels Ø3 x 16 across the plate's z seams (in the 6 mm solid back layer)
DOWEL_D, DOWEL_L, DOWEL_X = 3.0, 16.0, -3.0
FRONT_DOWELS = [(y, z) for z in FRONT_SPLIT_Z for y in (30.0, 75.0, 120.0, 262.0)]
SEAM_GROOVE = 1.0             # 90° V-groove (2 wide, 1 deep) across the fin cover at its z seams


def _seam_groove(z):
    """V-groove cutter around the fin cover's front and side faces at height z."""
    g = SEAM_GROOVE
    def prism(pts, d, amount):
        return extrude(make_face(Polyline(*pts, close=True)), amount=amount, dir=d)
    c = prism([(X_F - g, Y_L - 5, z - 2 * g), (X_F + g, Y_L - 5, z), (X_F - g, Y_L - 5, z + 2 * g)], (0, 1, 0), Y_R - Y_L + 10)
    for y, sgn in ((Y_L, 1), (Y_R, -1)):
        c += prism([(X_F - 5, y - sgn * g, z - 2 * g), (X_F - 5, y + sgn * g, z), (X_F - 5, y - sgn * g, z + 2 * g)], (1, 0, 0), -X_F + 10)
    return c
RIB_Z = (165.0, 305.0)                # hidden ribs at the back of the fins: between the front fans (openings end 161 / 301, start 169 / 309)
BLIND_SKIN = 5.0              # back skin where the fins are blind
COVER_FRAME = 4.0             # frame width at the front face
COVER_FRAME_BACK = 6.0        # frame width at the back (subtle taper)
FIN_T = 3.0                   # thin blades, like the MODCASE HYPER front
FIN_SLOT = (P.CASE_W - 8.0 - 17 * FIN_T) / 18   # 17 blades, 18 gaps filling the frame opening
FIN_INSET = 0.0               # blade fronts flush with the frame face: the fin cover prints face down, flat on the bed


# --- Power button -------------------------------------------------------------
# x stack (front to back): plunger front, island face (X_F), guide, tapered
# flange seat, flange pocket (BUTTON_TRAVEL of free travel), retainer in the
# island's back, front plate (solid front with the light / tail openings,
# switch cavity behind), switch holder on the plate's back.

X_PLUNGER_FRONT = X_F - PLUNGER_PROUD
X_RETAINER = COVER_BACK - RETAINER_T                    # retainer's front face
X_FLANGE_BACK = X_RETAINER - BUTTON_TRAVEL              # flange back face at rest
X_FLANGE_FRONT = X_FLANGE_BACK - FLANGE_T
X_TAIL_END = STEM_FREE_X + MX_PRELOAD                   # = the pressed-in stem top at rest
X_CAVITY = MX_MOUNT_X - MX_HOUSING_H - 0.3              # front of the switch cavity in the plate
TAPER_K = FLANGE_TAPER_L / FLANGE_GROW                  # axial mm per radial mm of the flange taper


def button_centre():
    return BUTTON_YC, sum(BUTTON_Z) / 2


def chamfered_outline(w, h, ch):
    """Outline for a button shape: a w x h rectangle with 45° corners ch,
    centred on the button. outline(g) is it grown by g all round (a true
    parallel offset, so clearances stay even), as a face in the (y, z) sketch
    plane. Keep ch + g(2 - √2) <= half the width for the smallest g used
    (-PLUNGER_SLEEVE on the plunger, -1.2 on the island)."""
    def outline(g):
        yf, zc = button_centre()
        w_, h_, c_ = w + 2 * g, h + 2 * g, ch + g * (2 - 2 ** 0.5)
        return make_face(Polyline(*_chamfered(yf - w_ / 2, zc - h_ / 2, yf + w_ / 2, zc + h_ / 2, c_, c_, c_, c_), close=True))
    return outline


# A button shape: plunger(g) and island(g) -> outline faces grown by g (any
# shape whose offsets keep their topology, so the flange taper can loft).
# The island must fit the ISLAND_W x BUTTON_Z envelope and keep the light /
# tail openings 3 mm inside, the plunger's flange must cover the LED windows,
# and the retainer (island - 1.2) must hold its two screws: the report's power
# button section checks all of it for the built-in design.
ButtonShape = namedtuple("ButtonShape", "plunger island")
SLIM_BUTTON = ButtonShape(chamfered_outline(PLUNGER_W, PLUNGER_H, PLUNGER_CH),
                          chamfered_outline(ISLAND_W, BUTTON_Z[1] - BUTTON_Z[0], ISLAND_CH))


def _yz(face, x):
    """(y, z) sketch -> plane x = const."""
    return Pos(x, 0, 0) * (Rot(Z=90) * Rot(X=90) * face)


def _btn_prism(face, x0, x1):
    return Pos(x0, 0, 0) * (Rot(Z=90) * Rot(X=90) * extrude(face, amount=x1 - x0))


def _btn_taper(f0, x0, f1, x1):
    return loft([_yz(f0, x0), _yz(f1, x1)])


def button_plunger(shape):
    """(core, sleeve). Core (translucent PETG): the bar, the flange with its
    tapered front and the round tail onto the switch's stem. Sleeve (black
    PETG, printed with it): the bar's side walls, so only the front face
    glows. Prints front face down; the flange taper needs no support."""
    po = shape.plunger
    xf, xb, x0 = X_FLANGE_FRONT, X_FLANGE_BACK, X_PLUNGER_FRONT
    body = _btn_taper(po(-PLUNGER_FRONT_CH), x0, po(0), x0 + PLUNGER_FRONT_CH)
    body += _btn_prism(po(0), x0 + PLUNGER_FRONT_CH, xf)
    inner = _btn_prism(po(-PLUNGER_SLEEVE), x0 - 1, xf + 1)
    sleeve = body - inner
    core = body & inner
    core += _btn_taper(po(0), xf, po(FLANGE_GROW), xf + FLANGE_TAPER_L)
    core += _btn_prism(po(FLANGE_GROW), xf + FLANGE_TAPER_L, xb)
    yf, zc = button_centre()
    core += cyl("x", ((xb - 0.01 + X_TAIL_END) / 2, yf, zc), TAIL_D / 2, X_TAIL_END - xb + 0.01)
    return core, sleeve


def button_cover_cuts(shape):
    """(island, cut) for the front cover: the island (flush with the cover's
    front), then the guide, the tapered flange seat (the flange's taper extended, so
    they touch at rest), the flange pocket, the retainer recess and the
    retainer's two M2 pilot holes."""
    po, io = shape.plunger, shape.island
    k, g0, g1 = TAPER_K, GUIDE_CLEAR, FLANGE_GROW + GUIDE_CLEAR
    xs0, xs1 = X_FLANGE_FRONT + g0 * k, X_FLANGE_FRONT + g1 * k
    island = _btn_prism(io(0), X_F, COVER_BACK)
    cut = _btn_prism(po(g0), X_F - 1, xs0)
    cut += _btn_taper(po(g0), xs0, po(g1), xs1)
    cut += _btn_prism(po(g1), xs1, COVER_BACK + 1)
    cut += _btn_prism(io(-1.0), X_RETAINER, COVER_BACK + 1)
    yf, zc = button_centre()
    for s in (-1, 1):
        cut += cyl("x", (COVER_BACK - 3.5, yf, zc + s * RETAINER_SCREW_DZ), 0.85, 8.0)   # 7.5 deep
    return island, cut


def button_retainer(shape):
    """Black PETG plate in the island's back (flush with the cover's back
    face): stops the plunger after BUTTON_TRAVEL with the cover off. Windows
    for the light and the tail; 2 x M2 x 6 countersunk self-tapping screws."""
    yf, zc = button_centre()
    r = _btn_prism(shape.island(-1.2), X_RETAINER, COVER_BACK)
    xm = (X_RETAINER + COVER_BACK) / 2
    r -= cyl("x", (xm, yf, zc), TAIL_D / 2 + 0.4, RETAINER_T + 2)
    for s in (-1, 1):
        r -= cyl("x", (xm, yf, zc + s * LED_DZ), LED_D / 2 + 0.3, RETAINER_T + 2)
        z = zc + s * RETAINER_SCREW_DZ
        r -= cyl("x", (xm, yf, z), 1.1, RETAINER_T + 2)
        r -= Pos(COVER_BACK - 0.9, yf, z) * (Rot(Y=90) * Cone(1.1, 2.05, 0.95, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    return r


def button_plate_cuts():
    """(pad, cut) for the front plate. pad: no mesh infill around the button,
    3 mm beyond the island, so no light gets into the open mesh. cut: the tail
    hole and the LED bores through the solid front (all inside the island's
    outline), the switch cavity from the back (wider than the island, hidden
    behind the solid front) and the holder's two insert holes."""
    yf, zc = button_centre()
    m = 3.0
    pad = box(FRONT_IN - 1, yf - ISLAND_W / 2 - m, BUTTON_Z[0] - m,
              FRONT_IN + FRONT_MESH_T + 1, yf + ISLAND_W / 2 + m, BUTTON_Z[1] + m)
    x0 = FRONT_IN - 1
    cut = cyl("x", ((x0 + X_CAVITY + 0.5) / 2, yf, zc), TAIL_D / 2 + 0.4, X_CAVITY + 0.5 - x0)
    h = MX_W / 2 + 0.2
    cut += box(X_CAVITY, yf - h, zc - h, 1, yf + h, zc + h)
    d = P.INSERT_M3S_L + 0.5                                                     # short M3 inserts: 1.5 mm floor left
    for s in (-1, 1):
        z = zc + s * LED_DZ
        cut += cyl("x", ((x0 - LED_FLANGE_T) / 2, yf, z), LED_D / 2 + 0.1, -LED_FLANGE_T - x0)   # bulb, open to the front
        cut += cyl("x", (0.0, yf, z), LED_FLANGE_D / 2 + 0.1, 2 * LED_FLANGE_T)                  # flange seat from the back
        cut += cyl("x", ((-d + 1) / 2, yf + s * HOLDER_SCREW_DY, zc), P.INSERT_M3_D / 2, d + 1)
    return pad, cut


def button_holder():
    """Switch holder (black PETG) on the plate's back: the MX switch clips into
    its 1.5 mm web (14 mm cutout); its front face holds the two LEDs' flanges
    in their seats, the legs pass through slots. 2 x M3 x 6 button heads into
    short heat-set inserts in the plate."""
    assert MX_MOUNT_X >= 0, "MX_STEM_H < 9.5: the switch face would sit inside the plate; move STEM_FREE_X forward"
    yf, zc = button_centre()
    x1 = MX_MOUNT_X + MX_PLATE_T
    hd = box(0, yf - HOLDER_W / 2, zc - HOLDER_H / 2, x1, yf + HOLDER_W / 2, zc + HOLDER_H / 2)
    h, c = MX_W / 2 + 0.2, MX_CUTOUT / 2
    if MX_MOUNT_X > 0.05:
        hd -= box(-1, yf - h, zc - h, MX_MOUNT_X, yf + h, zc + h)                 # foot of the top housing
    hd -= box(-1, yf - c, zc - c, x1 + 1, yf + c, zc + c)
    for s in (-1, 1):
        z = zc + s * LED_DZ
        hd -= box(-1, yf - 2.5, z - 0.6, x1 + 1, yf + 2.5, z + 0.6)              # LED legs
        hd -= cyl("x", (x1 / 2, yf + s * HOLDER_SCREW_DY, zc), 1.7, x1 + 2)
    return hd


def button_hardware():
    """The MX switch (stem pressed in by MX_PRELOAD, as at rest), the two LEDs
    and the screws."""
    from .shell import METAL
    yf, zc = button_centre()
    out = {}
    xm, h, b = MX_MOUNT_X, MX_W / 2, 6.95
    xt = xm - MX_HOUSING_H
    sw = box(xt, yf - h, zc - h, xm, yf + h, zc + h)                             # top housing (envelope)
    sw += box(xm - 0.01, yf - b, zc - b, xm + MX_BELOW, yf + b, zc + b)          # bottom housing, through the cutout
    sw += box(X_TAIL_END, yf - 2.0, zc - 0.65, xt + 0.01, yf + 2.0, zc + 0.65)  # stem cross
    sw += box(X_TAIL_END, yf - 0.65, zc - 2.0, xt + 0.01, yf + 0.65, zc + 2.0)
    xp = xm + MX_BELOW
    sw += cyl("x", (xp + 1.49, yf, zc), 2.0, 3.0)                                # centre post
    for dy, dz in ((-3.81, 2.54), (2.54, 5.08)):                                 # contacts: wires soldered on
        sw += cyl("x", (xp + MX_PINS / 2 - 0.01, yf + dy, zc + dz), 0.75, MX_PINS)
    out.update(one("power_switch", sw, METAL))
    led = Color(0.3, 1.0, 0.35)
    for i, s in enumerate((-1, 1)):
        z = zc + s * LED_DZ
        bulb = LED_L - LED_FLANGE_T
        lt = cyl("x", (-LED_FLANGE_T - bulb / 2, yf, z), LED_D / 2, bulb)
        lt += cyl("x", (-LED_FLANGE_T / 2, yf, z), LED_FLANGE_D / 2, LED_FLANGE_T)
        lt += box(-0.01, yf - 2.15, z - 0.25, 6.0, yf + 2.15, z + 0.25)          # legs DOUT / VDD / GND / DIN, cut after soldering
        out.update(one(f"power_led_{i + 1}", lt, led))
    x1 = MX_MOUNT_X + MX_PLATE_T
    for i, s in enumerate((-1, 1)):
        z = zc + s * RETAINER_SCREW_DZ
        scr = Pos(COVER_BACK - 0.9, yf, z) * (Rot(Y=90) * Cone(0.8, 1.9, 0.9, align=(Align.CENTER, Align.CENTER, Align.MIN)))
        scr += cyl("x", (COVER_BACK - 0.9 - 2.55 + 0.01, yf, z), 0.8, 5.1)       # M2 x 6 countersunk self-tapping (core)
        out.update(one(f"button_screw_{i + 1}", scr, METAL))
        y = yf + s * HOLDER_SCREW_DY
        hs = cyl("x", (x1 + 0.825, y, zc), 2.85, 1.65) + cyl("x", (x1 - 3.0 + 0.01, y, zc), 1.5, 6.0)   # M3 x 6 button head
        out.update(one(f"button_holder_screw_{i + 1}", hs, METAL))
    return out


# front cover screws (y, z) into the front-face slots: left post, front bar,
# right post, front bottom / top rails
FRONT_COVER_SCREWS = [(S / 2, 60.0), (S / 2, 410.0), (P.TRAY_Y - S / 2, 60.0), (P.TRAY_Y - S / 2, 410.0),
                      (W - S / 2, 60.0), (W - S / 2, 410.0), (FAN_YC, S / 2), (FAN_YC, H - S / 2),
                      (S / 2, 200.0), (P.TRAY_Y - S / 2, 245.0), (W - S / 2, 200.0), (W - S / 2, 290.0)]   # >= 2 per tile


RIB_T = 5.0                   # rib / magnet pad thickness at the middle of a fin gap (10 x 3 magnet: 1.8 mm behind)


def _fin_gaps():
    """(y0, y1) of the gaps between the blades (same layout as fins())."""
    y0, y1 = Y_L + COVER_FRAME, Y_R - COVER_FRAME
    pitch = FIN_SLOT + FIN_T
    n = int((y1 - y0 - FIN_SLOT) / pitch + 1e-6) + 1
    start = y0 + (y1 - y0 - FIN_SLOT - (n - 1) * pitch) / 2
    return [(start + i * pitch, start + i * pitch + FIN_SLOT) for i in range(n)]


def _gabled_fill(z0, z1, t):
    """Solid at the back of the fin cover between z0 and z1: t thick at the
    middle of each gap, its front face rising at 45° to the blades on both
    sides, so it prints face down without bridging."""
    tool = None
    xb = COVER_BACK + 3
    for g0, g1 in _fin_gaps():
        g0, g1 = g0 - 0.5, g1 + 0.5                           # overlap into the blades
        half = (g1 - g0) / 2
        pts = [(xb, g0, z0), (xb, g1, z0), (COVER_BACK - t - half, g1, z0),
               (COVER_BACK - t, g0 + half, z0), (COVER_BACK - t - half, g0, z0)]
        prism = extrude(make_face(Polyline(*pts, close=True)), amount=z1 - z0, dir=(0, 0, 1))
        tool = prism if tool is None else tool + prism
    return tool


def front_plate():
    """Front plate (its front 4 mm is the dust mesh) on the frame's front
    faces, and the power button's switch holder on its back. The exchangeable
    front cover in front of it: front_cover()."""
    out = {}

    # front plate: 10 mm, lying directly on the front faces of the frame
    # (posts, front bar, front rails), no spacers, the frame's front outline.
    # M5 button heads into the front-face slots (every tile >= 2, so the tiles
    # need no glue). Front 4 mm = dust mesh over the whole face; 6 mm solid
    # behind it with openings over the fans.
    fc = box(FRONT_IN, 0, 0, 0, W, H)
    mesh = box(FRONT_IN, 0, 0, FRONT_IN + FRONT_MESH_T, W, H)
    for y in EDGE_MAG_Y:                                                       # solid pads in front of the edge magnets
        for z0, z1 in ((H - 7, H + 1), (-1, 7)):
            mesh -= box(FRONT_IN - 1, y - 6, z0, FRONT_IN + FRONT_MESH_T + 1, y + 6, z1)
    from .brackets import FRONT_ZC
    for zc in FRONT_ZC:                                                        # air openings over the fans
        fc -= cyl("x", (FRONT_IN / 2, FAN_YC, zc), P.FAN140 / 2 - 4, -FRONT_IN + 2)
    for y, z in FRONT_COVER_SCREWS:
        fc -= cyl("x", (FRONT_IN / 2, y, z), P.M5_CLEAR / 2, -FRONT_IN + 2)
        hd = cyl("x", (FRONT_IN + 3.35 - 0.01, y, z), 5.25, 6.7)               # button head (Ø 9.5), reached through the mesh
        fc -= hd
        mesh -= hd
    for y, z in MAG_POS:                                                       # fin cover magnets (10 x 3, 1.8 mm behind)
        fc -= cyl("x", (FRONT_IN + MAGNET[1] / 2 - 0.01, y, z), MAGNET[0] / 2, MAGNET[1])
    for y in EDGE_MAG_Y:                                                       # magnets in the top / bottom edge
        for z0, z1 in ((H - EDGE_MAG[2], H + 0.01), (-0.01, EDGE_MAG[2])):
            fc -= box(FRONT_IN / 2 - EDGE_MAG[1] / 2, y - EDGE_MAG[0] / 2, z0, FRONT_IN / 2 + EDGE_MAG[1] / 2, y + EDGE_MAG[0] / 2, z1)
    pad, cut = button_plate_cuts()                                             # power button: solid round it, light-tight
    mesh -= pad
    fc -= cut
    for y, z in FRONT_DOWELS:                                                  # teardrop holes (tip to the back = up in the print)
        r = DOWEL_D / 2 + 0.05
        k = r / 2 ** 0.5
        hole = cyl("z", (DOWEL_X, y, z), r, DOWEL_L + 1)
        tip = make_face(Polyline((DOWEL_X, y - k, 0), (DOWEL_X + k, y - k, 0), (DOWEL_X + r * 2 ** 0.5, y, 0),
                                 (DOWEL_X + k, y + k, 0), (DOWEL_X, y + k, 0), close=True))
        hole += Pos(0, 0, z - (DOWEL_L + 1) / 2) * extrude(tip, amount=DOWEL_L + 1)
        fc -= hole
    fc -= mesh
    out.update(split("mesh_cover_front", fc, ys=FRONT_SPLIT_Y, zs=FRONT_SPLIT_Z))
    out.update(split("mesh_front", mesh, ys=FRONT_SPLIT_Y, zs=FRONT_SPLIT_Z, color=MESH))   # printed with its plate tile (slicer infill)
    out.update(one("button_switch_holder", button_holder()))
    return out


# --- Front cover ---------------------------------------------------------------
# The exchangeable cover in front of the front plate: the whole front skin of
# the hull (cover_zone), so it takes in the top facet, the bottom chamfer and
# the corner chamfers. Every design shares the mount (the edge running back
# round the plate, its edge magnets), the button's position and mechanics
# (button_centre(), the x stack) and the tiles (seams at FRONT_SPLIT_Z and
# the middle of the width, glued). A design (CoverDesign) supplies:
#   face(zone)    -> the cover zone with the design cut / added, before the mount
#   finish(cover) -> cuts made after the mount and the button island (e.g.
#                    grooves that also run over the edge)
#   button        -> its ButtonShape: the island's and the plunger's outlines
# The island is added after face(), so the face may cut through its spot.
# The tile seams need glue faces behind the face (the fins design: hidden ribs).
CoverDesign = namedtuple("CoverDesign", "face finish button")
FRONT_COVER = "fins"          # the design built into the case (COVER_DESIGNS)


def _fins_face(zone):
    """Fins design: vertical blades over the whole cover, through in front of
    the fans, blind elsewhere (5 mm back skin) so no frame shows. Hidden back
    ribs tie the blades at the tile seams (glue faces); the button's island
    is a slim bar round the blade at BUTTON_YC."""
    assert min(abs(g1 + FIN_T / 2 - BUTTON_YC) for _, g1 in _fin_gaps()) < 1e-6, "no blade at BUTTON_YC"
    cover = zone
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
    # hidden ribs tie the blades at the back; magnet pads on the ribs. The
    # cover prints face down, so their undersides are 45° gables growing out
    # of the blades (no bridges across the gaps)
    for zr in RIB_Z:
        slots_ -= _gabled_fill(zr - 3, zr + 3, RIB_T)
    for y, z in MAG_POS:
        ya = min([g0 for g0, g1 in _fin_gaps() if g1 > y - 7] + [y - 7]) - 0.5      # pad fills every gap it touches,
        yb = max([g1 for g0, g1 in _fin_gaps() if g0 < y + 7] + [y + 7]) + 0.5      # blade to blade
        slots_ -= _gabled_fill(z - 7, z + 7, RIB_T) & box(COVER_BACK - 30, ya, z - 7, COVER_BACK + 3, yb, z + 7)
    cover -= slots_
    if FIN_INSET > 0:
        cover -= inner & box(X_F - 1, Y_L - 1, Z_BOT - 1, X_F + FIN_INSET, Y_R + 1, Z_TOP + 1)   # blades behind the frame face
    return cover


def _fins_finish(cover):
    for z in FRONT_SPLIT_Z:                                   # seams shown as deliberate grooves
        cover -= _seam_groove(z)
    return cover


COVER_DESIGNS = {"fins": CoverDesign(_fins_face, _fins_finish, SLIM_BUTTON)}


def _cover_mount(cover):
    """The edge running back 10 mm round the front plate (flush with the
    sides, top and bottom) and the magnets in it, facing the plate's edges."""
    cover += (hull() & box(COVER_BACK - 0.01, Y_L - 10, Z_BOT - 10, 0, Y_R + 10, Z_TOP + 10)) \
        - box(COVER_BACK - 1, -PLATE_GAP, -PLATE_GAP, 1, W + PLATE_GAP, H + PLATE_GAP)
    for y in EDGE_MAG_Y:
        for z0, z1 in ((H + PLATE_GAP - 0.01, H + PLATE_GAP + EDGE_MAG[2]), (-PLATE_GAP - EDGE_MAG[2], -PLATE_GAP + 0.01)):
            cover -= box(FRONT_IN / 2 - EDGE_MAG[1] / 2, y - EDGE_MAG[0] / 2, z0, FRONT_IN / 2 + EDGE_MAG[1] / 2, y + EDGE_MAG[0] / 2, z1)
    for y, z in MAG_POS:
        cover -= cyl("x", (COVER_BACK - MAGNET[1] / 2 + 0.01, y, z), MAGNET[0] / 2, MAGNET[1])
    return cover


def front_cover(design=None):
    """Exchangeable front cover (held by magnets) in the given design
    (COVER_DESIGNS; default FRONT_COVER), split into its tiles, with the
    design's power button plunger and retainer."""
    d = COVER_DESIGNS[design or FRONT_COVER]
    yf, zc = button_centre()
    ib = d.button.island(0).bounding_box()
    assert (ib.min.X >= yf - ISLAND_W / 2 - 1e-6 and ib.max.X <= yf + ISLAND_W / 2 + 1e-6
            and ib.min.Y >= BUTTON_Z[0] - 1e-6 and ib.max.Y <= BUTTON_Z[1] + 1e-6), "island outside the ISLAND_W x BUTTON_Z envelope"
    cover = _cover_mount(d.face(cover_zone()))
    island, cut = button_cover_cuts(d.button)                 # power button: island, guide, flange seat, retainer recess
    cover += island
    cover -= cut
    cover = d.finish(cover)
    out = split("front_cover", cover, ys=[(Y_L + Y_R) / 2], zs=FRONT_SPLIT_Z)   # y: centre of the case; z on the seams
    core, sleeve = button_plunger(d.button)
    out.update(light("light_power_button", core))                              # translucent: lit by the LEDs behind
    out.update(one("power_button_sleeve", sleeve))                             # black side walls, printed with it
    out.update(one("button_retainer", button_retainer(d.button)))
    return out


FLOOR_BEAM_X = (55.0, 129.0)   # floor beam on the tray rail's and the right bottom rail's tops, in front of floor fan 1
COVER_SPLIT_X = 270.0          # floor covers split between the two floor fans


def floor_covers():
    """Visible inner floor (2 mm, z 28..30) and the floor beam.

    The floor beam (PETG-CF) lies on the top faces of the tray rail and the
    right bottom rail (4 x M5 into their top slots), with a web between them:
    it carries the GPU support pillar (4 x M4 into inserts) and the covers'
    front edge. The covers (one per floor fan, split between them, plus the
    front-left zone) rest on ribs on the rails' tops with pegs in the top
    slots, on the beam and, along the tray, on the sled's ledge strip
    (x 178..409, screwed to the lower tile); one TPU pad on floor fan 1's
    front corner bridges the gap between the beam and the ledge. They don't touch the fans otherwise and
    lift out by hand (cover 1 around the pillar)."""
    from .printed import LEDGE_X, LEDGE_Y
    from .shell import GPU_PILLAR_BOLTS, gpu_pillar_foot
    z0, z1, rt = P.MAIN_FLOOR_Z - 2, P.MAIN_FLOOR_Z, S        # cover 28..30, rail tops 20
    out = {}
    bx0, bx1 = FLOOR_BEAM_X
    beam = box(bx0, P.TRAY_Y - S + 2, rt, bx1, W - 2, z0)
    beam += box(100.0, P.TRAY_Y + 0.5, 6.0, bx1, W - S - 0.5, rt + 0.01)     # web between the rails, under the pillar
    for x in (65.0, 120.0):
        for y in (P.TRAY_Y - S / 2, W - S / 2):
            beam -= cyl("z", (x, y, (rt + z0) / 2), P.M5_CLEAR / 2, 10)
            beam -= cyl("z", (x, y, z0 - 1.5 + 0.01), 5.3, 3.0)
    for x, y in GPU_PILLAR_BOLTS:
        beam -= cyl("z", (x, y, z0 - 4.05 + 0.5), 2.8, 9.1)                  # M4 heat-set inserts
    out.update(one("floor_beam", beam))

    def pegs(part, pts, along):
        """Split snap pegs into a rail's top slot: neck through the opening, barbs
        under the lips, split along the slot so the halves flex across it."""
        for x, y in pts:
            peg = cyl("z", (x, y, rt - 2.5), 2.8, 5.0)
            peg += Pos(x, y, rt - 5) * Cone(3.0, 3.8, 1.5, align=(Align.CENTER, Align.CENTER, Align.MIN))
            peg += cyl("z", (x, y, rt - 3.5 + 0.55), 3.8, 1.1)
            split_ = box(x - 6, y - 0.75, rt - 6, x + 6, y + 0.75, rt - 0.5) if along == "x" else \
                box(x - 0.75, y - 6, rt - 6, x + 0.75, y + 6, rt - 0.5)
            part += peg - split_
        return part

    fan_cut = [cyl("z", (xc, SIDE_FAN_YC, (z0 + z1) / 2), 68, 10) for xc in FLOOR_TOP_FAN_XC]
    a = box(51.0, P.FAN_Y0, z0, COVER_SPLIT_X, W - 5, z1)
    a += box(bx1 + 0.5, W - 15, rt, COVER_SPLIT_X, W - 5, z0 + 0.01)        # rib on the right rail
    a = pegs(a, [(160.0, W - S / 2), (240.0, W - S / 2)], "x")
    a -= gpu_pillar_foot(grow=0.5, z0=z0 - 1, z1=z1 + 1)
    b = box(COVER_SPLIT_X, P.FAN_Y0, z0, D - 2, W - 5, z1)
    b += box(COVER_SPLIT_X, W - 15, rt, D - S - 0.5, W - 5, z0 + 0.01)       # rib on the right rail
    b += box(D - S + 2, P.FAN_Y0, rt, D - 2, 234.0, z0 + 0.01)               # rib on the rear rail
    b = pegs(b, [(300.0, W - S / 2), (380.0, W - S / 2)], "x")
    b = pegs(b, [(D - S / 2, 140.0), (D - S / 2, 200.0)], "y")
    b -= box(D - S - 0.5, W - S - 0.5, rt - 10, D + 1, W + 1, z1 + 1)        # rear-right post
    for fc in fan_cut:
        a -= fc
        b -= fc
    flange = box(LEDGE_X[0] - 0.5, P.FAN_Y0 - 1, z0 - 1, LEDGE_X[1] + 0.5, LEDGE_Y[1] + 0.2, z1 + 1)   # the ledge's flange
    a -= flange
    b -= flange
    out.update(one("floor_cover_1", a))
    out.update(one("floor_cover_2", b))
    left = box(26.0, 14.0, z0, P.TRAY_X0 - 0.5, P.TRAY_Y + 2, z1)            # front-left zone
    left += box(26.0, 14.0, rt, 165.0, 19.0, z0 + 0.01)                       # rib on the left rail (clear of the radiator brackets)
    left += box(26.0, P.TRAY_Y - S + 2, rt, bx0 - 0.5, P.TRAY_Y - 2, z0 + 0.01) + box(bx1 + 0.5, P.TRAY_Y - S + 2, rt, P.TRAY_X0 - 0.5, P.TRAY_Y - 2, z0 + 0.01)
    left = pegs(left, [(40.0, P.TRAY_Y - S / 2), (150.0, P.TRAY_Y - S / 2)], "x")
    left -= box(P.LEFT_BAR_X - 0.5, -1, rt - 10, P.LEFT_BAR_X + S + 1, S + 0.5, z1 + 1)   # left bar post
    left -= box(P.LEFT_BAR_X - 5.2, -1, rt - 10, P.LEFT_BAR_X + S + 1, S + 5.6, z1 + 1)   # radiator hat bracket (wall + flange)
    out.update(one("floor_cover_left", left))
    x0 = FLOOR_TOP_FAN_XC[0] - P.FAN140 / 2                                   # beam .. tray ledge: one TPU pad on fan 1's corner,
    px, py = x0 + 4.5, SIDE_FAN_Y0 + 4.5                                      # its peg pressed into a blind hole in cover 1
    pad = cyl("z", (px, py, (P.FAN140_T + z0) / 2), 3.0, z0 - P.FAN140_T) + cyl("z", (px, py, z0 + 0.7), 1.5, 1.4)
    out["floor_cover_1"] = out["floor_cover_1"] - cyl("z", (px, py, z0 + 0.7), 1.6, 1.42)
    out["floor_cover_1"].label, out["floor_cover_1"].color = "floor_cover_1", BODY
    out.update(one("floor_cover_pad_1", pad, TPU))
    return out


# --- Sides -----------------------------------------------------------------

def left_panel():
    """Left side, 4 tiles, each screwed (countersunk M5 into T-nuts) into the
    exposed outer slots of the front-left post, the left bar, the rear-left
    post and the left bottom / top rails. The vertical seam sits on the left
    bar: shared screws, half the countersink in each tile. The horizontal seam
    has 4 mm ribs inside with steel dowels so the faces stay flush. 10 mm
    hollow panel: 3 mm skin, solid rims and a solid strip over the left bar;
    the radiator screws' heads sit in the hollow."""
    p = clip(box(FRONT_IN, Y_L - 1, -P.FLOOR_PLATE_T, D, 0, Z_PLATE))      # from the front panel: no corner gap
    p += _top_strip(Y_L - 1, Y_L + CH_TL)                                    # carries the top-left chamfer
    p += plate_chamfer("left")                                               # fills the top fan plate's chamfer
    hx0, hx1, hz0, hz1 = FRONT_IN + 30, D - 30, 30.0, H - 30
    hollow = box(hx0, Y_L + 3, hz0, hx1, 1, hz1)                             # hollow: 3 mm skin, rims carry the chamfers
    hollow -= box(P.LEFT_BAR_X, Y_L, 0, P.LEFT_BAR_X + S, 2, H)             # solid over the left bar
    hollow -= box(FRONT_IN, Y_L, LEFT_SEAM[1] - SEAM_BAND, D, Y_L + 7, LEFT_SEAM[1] + SEAM_BAND)   # seam ribs
    # 45° ends: the tiles print standing on their front / rear edge, where the
    # hollow's ends would be 7 mm flat ceilings
    ys, yo = Y_L + 3 - 0.01, 1.0
    for xe, sgn in ((hx0, -1), (P.LEFT_BAR_X, 1), (P.LEFT_BAR_X + S, -1), (hx1, 1)):
        k = yo - ys
        tri = [(xe - sgn * k, ys), (xe + sgn * 0.01, ys), (xe + sgn * 0.01, yo)]
        hollow -= extrude(Plane.XY.offset(hz0 - 1) * make_face(Polyline(*tri, close=True)), amount=hz1 - hz0 + 2)
    p -= hollow
    p -= slant_vents([(P.RAD_X0 + 6, P.RAD_Z0 + 8, P.RAD_X0 + P.RAD_W - 6, P.RAD_Z0 + P.RAD_L - 8),   # radiator exhaust
                      (D - P.PSU_L + 8, S + 6, D - S - 5, S + P.PSU_W - 6)],                         # PSU intake
                     Y_L - 2, 1, axis="y", seams_u=[LEFT_SEAM[0]], seams_v=[LEFT_SEAM[1]], bevel_face=Y_L)
    for x, z in LEFT_SCREWS:
        p -= cyl("y", (x, Y_L / 2, z), P.M5_CLEAR / 2, 14)
        p -= Pos(x, Y_L - 0.01, z) * (Rot(X=-90) * Cone(5.1, P.M5_CLEAR / 2, 2.4, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    for ax, x, y, z in LEFT_DOWELS:
        p -= cyl(ax, (x, y, z), DOWEL_D / 2 + 0.05, DOWEL_L + 0.4)
    return split("left_panel", p, xs=[LEFT_SEAM[0]], zs=[LEFT_SEAM[1]])


# left panel screws (x, z): front-left post x 10, left bar x 180 (shared by
# the front and rear tiles), rear-left post x 420, bottom / top rails z 10 / 460
LEFT_SCREWS = ([(S / 2, 120.0), (60.0, S / 2), (130.0, S / 2), (S / 2, 360.0), (60.0, H - S / 2), (130.0, H - S / 2)]
               + [(D - S / 2, 120.0), (250.0, S / 2), (350.0, S / 2), (D - S / 2, 360.0), (250.0, H - S / 2), (350.0, H - S / 2)]
               + [(LEFT_SEAM[0], z) for z in (60.0, 200.0, 290.0, 420.0)])
# dowels: across the horizontal seam (rims, ribs, bar strip) and the bar seam
LEFT_DOWELS = ([("z", x, Y_L / 2, LEFT_SEAM[1]) for x in (5.0, 175.0, 185.0, D - 15.0)]
               + [("z", x, Y_L + 3.5, LEFT_SEAM[1]) for x in (60.0, 120.0, 250.0, 330.0)]
               + [("x", LEFT_SEAM[0], Y_L / 2, z) for z in (130.0, 370.0)])


ACR_X = (2.0, 428.0)
ACR_Z = (6.0, 466.0)


def window():
    """Window module, lifted off as one piece: the acrylic (no holes) is
    bonded with clear VHB tape into the rebate of a printed bezel ring (4
    pieces glued into one; the acrylic splices the seams, Ø3 dowels where the
    ring is thick enough: top strip, bottom rim). The ring stands on the
    skirt's top edge, two snap pegs at the bottom go into the right posts'
    outer slots, and 4 block-magnet pairs at the top pull it onto the top fan
    plate's edge. Off: tip the top out, lift. The light lines are T inserts
    glued into the ring, their stems in the slot openings over COB LED strips
    lying in the profile slots (the LEDs stay on the frame)."""
    t_acr = P.ACRYLIC_T
    yb = Y_R - t_acr - VHB_T                           # rebate floor: acrylic + tape flush with the outside
    bez = clip(box(FRONT_IN, W, -P.FLOOR_PLATE_T, D, Y_R + 1, Z_PLATE))   # from the front panel: no corner gap
    bez += _top_strip(Y_R - CH_TR, Y_R + 1) & box(-1000, -1000, -1000, D, 1000, 1000)   # top chamfer (its last 5 mm over the rear panel belong to the rear panel)
    bez += plate_chamfer("window")                                           # fills the top fan plate's chamfer
    bez -= box(ACR_X[0], yb, ACR_Z[0], ACR_X[1], Y_R + 2, ACR_Z[1])
    bez -= box(25, W - 1, 25, D - 25, Y_R + 2, H - 25)
    # light lines: head (4 wide) to the rebate floor, stem (5.8 wide) through
    # the ring into the slot opening; channels 0.05 / 0.1 mm oversize
    xr, zr0, zr1 = WIN_LINE_REAR
    zb, xb0, xb1 = WIN_LINE_BOTTOM
    lines = [box(xr - 2, yb - 2.5, zr0, xr + 2, yb, zr1) + box(xr - 2.9, W - 1.6, zr0, xr + 2.9, yb - 2.5, zr1),
             box(xb0, yb - 2.5, zb - 2, xb1, yb, zb + 2) + box(xb0, W - 1.6, zb - 2.9, xb1, yb - 2.5, zb + 2.9)]
    bez -= box(xr - 2.05, yb - 2.6, zr0 - 0.05, xr + 2.05, yb + 0.1, zr1 + 0.05)
    bez -= box(xr - 3.0, W - 0.1, zr0 - 0.05, xr + 3.0, yb - 2.5, zr1 + 0.05)
    bez -= box(xb0 - 0.05, yb - 2.6, zb - 2.05, xb1 + 0.05, yb + 0.1, zb + 2.05)
    bez -= box(xb0 - 0.05, W - 0.1, zb - 3.0, xb1 + 0.05, yb - 2.5, zb + 3.0)
    # cable grooves on the back, from the slots to the window opening at the
    # rear-bottom corner (the LED strips' leads go into the case there)
    bez -= box(D - 26, W - 0.01, zr0 - 6, xr + 3, W + 2, zr0 - 0.5)
    bez -= box(xb1 - 1, W - 0.01, zb - 3, D - 25 + 0.5, W + 2, 26)
    mx, my, mz = WIN_MAG
    for x in WIN_MAG_X:                                                      # magnets facing the plate's
        bez -= box(x - mx / 2, W - 0.01, WIN_MAG_Z - mz / 2, x + mx / 2, W + my, WIN_MAG_Z + mz / 2)
    for ax, x, y, z in WIN_DOWELS:
        bez -= cyl(ax, (x, y, z), DOWEL_D / 2 + 0.05, DOWEL_L + 0.4)
    for x, z in WIN_PEGS:
        bez += slot_peg_y(x, z, W)
    out = split("window_bezel", bez, xs=[D / 2], zs=[LEFT_SEAM[1]])
    out.update(split("light_window_rear", lines[0], zs=[LEFT_SEAM[1]], color=ACCENT_TRANS))
    out.update(split("light_window_bottom", lines[1], xs=[D / 2], color=ACCENT_TRANS))
    acr = box(ACR_X[0] + 0.3, Y_R - t_acr, ACR_Z[0] + 0.3, ACR_X[1] - 0.3, Y_R, ACR_Z[1] - 0.3)
    # trim to the hull outline on the outer face: straight edges, laser-cuttable
    outer = (hull() & box(X_F - 5, Y_R - 0.2, Z_BOT - 5, X_R + 5, Y_R + 1, Z_TOP + 5)).faces().sort_by(Axis.Y)[-1]
    acr &= extrude(outer, amount=t_acr + 1, dir=(0, -1, 0))
    out.update(one("acrylic_window", acr, ACRYLIC))
    return out


# --- Rear --------------------------------------------------------------------

def rear_panel():
    p = clip(box(D, Y_L - 1, -P.FLOOR_PLATE_T, X_R + 1, Y_R + 1, Z_PLATE))
    p += _top_strip(Y_R - CH_TR, Y_R + 1) & box(D, -1000, -1000, 1000, 1000, 1000)   # window-side top chamfer over the panel (the window module ends at x 430)
    io_y1 = IO_Y0 + P.IO_H + 0.5
    p -= box(D - 1, IO_Y0 - 0.5, P.BOARD_Z0 - 1, X_R + 1, io_y1, P.BOARD_Z0 + P.IO_L + 1)   # ATX aperture + 0.5
    p -= box(D - 1, Y_L - 2, -50, X_R + 1, REAR_SEAM[0], REAR_LEFT_Z[0])    # the PSU bracket takes the lower-left corner
    p -= _gpu_carrier_outline(D - 1, X_R + 1)                               # the GPU carrier takes the band above the I/O
    # slanted slot vents (MODCASE-style cutouts), only whole slots that fit in
    # the free areas: clear of the openings, brackets and the frame members
    # right behind the panel
    gpu_post_y = W - S                                                      # post_rear_right
    cz0, cz2 = GPU_CARRIER_Z
    free = [
        (S + 3, P.PSU_RAIL_Z + S + 6, GPU_CARRIER_Y0 - 5, H - S - 3),       # above the PSU, left of the tray post
        (io_y1 + 4, S + 3, gpu_post_y - 3, cz0 - 4),                       # beside the I/O, below the carrier
        (P.TRAY_Y + 3, cz2 + 4, gpu_post_y - 3, H - S - 3),                 # above the carrier
    ]
    p -= slant_vents(free, D - 1, X_R + 1, axis="x", seams_u=[REAR_SEAM[0]], seams_v=[REAR_SEAM[1], REAR_LEFT_Z[1]])
    for y, z, boss in REAR_SCREWS:                                          # countersunk M5 into the rear posts / rails
        if boss:                                                            # post_tray_rear's rear face is at x 428.2
            p += box(P.TRAY_POST_REAR_X + S, y - 8, z - 8, D + 0.01, y + 8, z + 8)
        p -= cyl("x", (D, y, z), P.M5_CLEAR / 2, 14)
        p -= Pos(X_R + 0.01, y, z) * (Rot(Y=-90) * Cone(5.1, P.M5_CLEAR / 2, 2.4, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    left = p & box(D - 5, Y_L - 2, -50, X_R + 1, REAR_SEAM[0], Z_TOP + 10)     # x from D - 5: incl. the bosses
    right = p - box(D - 5, Y_L - 2, -50, X_R + 1, REAR_SEAM[0], Z_TOP + 10)
    out = {}
    tiles = list(split("t", left, zs=[REAR_LEFT_Z[1]]).values()) + list(split("t", right, zs=[REAR_SEAM[1]]).values())
    for i, part in enumerate(tiles):
        part.label = f"rear_panel_{i + 1}"
        out[part.label] = part
    out.update(psu_bracket())
    out.update(gpu_carrier())
    out.update(gpu_slot_covers())
    return out


# rear panel tiles: (y, z, boss onto post_tray_rear) — rear-left post (y 10),
# post_tray_rear (y 100), rear-right post (y 270), rear bottom / top rails (z 10 / 460)
REAR_SCREWS = [(S / 2, 230.0, False), (S / 2, 330.0, False), (P.TRAY_Y - S / 2, 208.0, True),        # rear_panel_1
               (S / 2, 430.0, False), (60.0, H - S / 2, False), (P.TRAY_Y - S / 2, 430.0, True),       # rear_panel_2
               (140.0, S / 2, False), (230.0, S / 2, False), (W - S / 2, 100.0, False), (W - S / 2, 190.0, False),   # rear_panel_3
               (150.0, H - S / 2, False), (240.0, H - S / 2, False), (W - S / 2, 430.0, False)]        # rear_panel_4


def _gpu_carrier_outline(x0, x1):
    cz0, cz1 = GPU_CARRIER_Z
    return box(x0, GPU_CARRIER_Y0, cz0, x1, Y_R + 2, cz1)


GPU_ARM_Y = (166.0, 234.5)      # arm / gusset over the card (board side clear for the riser cable)
GPU_WALL_Y1 = W - S - 0.5       # bay wall block: right up to post_rear_right (stiff link to its screws)
GPU_ARM = (280.0, GPU_SLOT_Z + 1.6 + 10.0, GPU_SLOT_Z + 1.6 + 22.0)   # over the riser's slot board (+10 for the adapter): front x, z bottom / top
GPU_ADAPTER_X = (295.0, 330.0, 365.0)
# M5 into the rear faces of post_tray_rear (via a boss) and post_rear_right
GPU_CARRIER_SCREWS = [(P.TRAY_Y - S / 2, GPU_CARRIER_Z[0] + 12), (P.TRAY_Y - S / 2, GPU_CARRIER_Z[1] - 12),
                      (W - S / 2, GPU_CARRIER_Z[0] + 12), (W - S / 2, GPU_CARRIER_Z[1] - 12)]


def gpu_carrier():
    """Vertical-GPU carrier (PETG-CF), one piece, flush in the rear panel.

    - rear plate (x 430..435) with 4 x M5 countersunk into post_tray_rear
      (via a boss) and post_rear_right, one each side of the card; the bay
      wall block runs on to post_rear_right
    - slot bay (x 420.5..435): 4 positions at the 20.32 mm pitch; the card's
      bracket rests against its inner face. The card hangs contacts-up (real
      case = mirror of the design), so the bracket tabs (bent outward) are at
      the BOTTOM, under the bay's bottom rail in a pocket of the plate: one M3
      insert per position, M3 x 6 button heads from below (hex key beside the
      card). The bracket's tongue is at the top, behind a lip.
    - arm forward over the card: the riser's slot end hangs (connector down)
      on an adapter plate (to be designed with the riser in hand) on M3
      inserts in the arm's underside, one row per position a card's PCB can take
    Card in: hold it 8 mm low, push it rearward (tabs under the rail, tongue
    under the lip), lift it into the riser slot, screw the tabs from below.
    Positions follow PCIe CEM r2.0; the card always fills the window-side ones.
    Prints rear face down."""
    bx = P.GPU_BRACKET_X
    cz0, cz1 = GPU_CARRIER_Z
    yb0 = GPU_BAY_Y0
    yb1 = yb0 + P.CEM_BR_T[0] - P.CEM_BR_T[1] + (P.GPU_SLOTS - 1) * P.CEM_PITCH
    tongue_tip = GPU_SLOT_Z - P.CEM_TONGUE_H                                    # h -> z = GPU_SLOT_Z - h (card hangs from the slot)
    body_top = GPU_SLOT_Z - P.CEM_BODY_H
    c = clip(_gpu_carrier_outline(D, X_R))
    c += box(bx, yb0 - 5, GPU_TAB_Z, D + 0.01, GPU_WALL_Y1, cz1)                # slot bay wall from the tab rail up, on to post_rear_right
    ax0, az0, az1 = GPU_ARM
    ay0, ay1 = GPU_ARM_Y
    c += box(ax0, ay0, az0, bx + 0.01, ay1, az1)                                # arm over the card
    c += box(bx - 15, yb0 - 1, tongue_tip + 2, bx + 0.01, ay1, az1)             # gusset arm -> bay, above the bracket tongue
    c += box(bx - 4.0, yb0 - 1, body_top + 1.5, bx - 1.9, yb1 + 1, tongue_tip + 2.01)   # lip in front of the tongue
    c += box(P.TRAY_POST_REAR_X + S, P.TRAY_Y - S + 2, cz0, D + 0.01, P.TRAY_Y - 2, cz1)     # boss onto post_tray_rear (rear face x 428.2)
    # bay opening (the bracket's connector opening + 2 mm) and the tab pocket under the bottom rail
    c -= box(bx - 1, yb0 - 1, GPU_SLOT_Z - P.CEM_OPEN_H[1] - 2, X_R + 1, yb1 + 1, GPU_SLOT_Z - P.CEM_OPEN_H[0] + 2)
    c -= box(bx - 1, yb0 - 1, GPU_TAB_Z - 11.6, bx + P.CEM_TAB_OUT + 1.0, yb1 + 1, GPU_TAB_Z)
    for k in range(P.GPU_SLOTS):                                                # inserts from below into the rail
        c -= cyl("z", (bx + P.CEM_SCREW_OUT, gpu_screw_y(k), GPU_TAB_Z + P.INSERT_M3_L / 2 - 0.5), P.INSERT_M3_D / 2, P.INSERT_M3_L + 1)
    for s in range(1, P.GPU_SLOTS):                                             # riser adapter rows (cards of 3, 2, 1 slots), arm underside
        yc = gpu_pcb_y(P.GPU_SLOTS - s) + 0.8
        for x in GPU_ADAPTER_X:
            c -= cyl("z", (x, yc, az0 + P.INSERT_M3_L / 2 - 0.5), P.INSERT_M3_D / 2, P.INSERT_M3_L + 1)
    c -= slant_vents([(P.TRAY_Y + 3, cz0 + 5, yb0 - 9, cz1 - 5)], D - 1, X_R + 1, axis="x")   # between the board and the card
    for y, z in GPU_CARRIER_SCREWS:
        c -= cyl("x", (D, y, z), P.M5_CLEAR / 2, 14)
        c -= Pos(X_R + 0.01, y, z) * (Rot(Y=-90) * Cone(5.1, P.M5_CLEAR / 2, 2.4, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    return one("gpu_carrier", c)


def gpu_slot_covers(slots_used=P.GPU_NOW_SLOTS):
    """Printed blanks for the unused bay positions (board side), shaped like a
    bracket: 1.7 mm plate against the bay face, tab under the bottom rail,
    U-notch for the same M3 screw (from below)."""
    bx, out = P.GPU_BRACKET_X, {}
    for k in range(P.GPU_SLOTS - slots_used):
        ya = GPU_BAY_Y0 + k * P.CEM_PITCH
        b = box(bx - 1.7, ya + 0.2, GPU_TAB_Z - 1.7, bx, ya + 18.22, GPU_SLOT_Z - P.CEM_BODY_H)
        b += box(bx - 1.7, ya + 0.2, GPU_TAB_Z - 1.7, bx + P.CEM_TAB_OUT, ya + 18.22, GPU_TAB_Z)
        xs, ys = bx + P.CEM_SCREW_OUT, gpu_screw_y(k)
        b -= cyl("z", (xs, ys, GPU_TAB_Z - 0.85), 1.7, 4) + box(xs - 1.7, ya - 1, GPU_TAB_Z - 3, xs + 1.7, ys, GPU_TAB_Z + 1)
        out.update(one(f"gpu_slot_cover_{k+1}", b))
    return out


def psu_holes():
    """ATX hole centres in design (y, z) on the PSU's rear face."""
    return [(S + v, S + P.PSU_W - u) for u, v in [(u, P.PSU_H - y) for u, y in PSU_HOLES_UV]]


def psu_bracket():
    """5 mm printed plate in the rear panel's lower-left corner: 4 x 6-32 into
    the PSU, 6 x M5 (countersunk) into the rear-left post, the rear bottom rail
    and the PSU rail. The panel tiles come off without touching it."""
    b = clip(box(D, Y_L - 1, -P.FLOOR_PLATE_T, X_R, REAR_SEAM[0], REAR_LEFT_Z[0]))
    b += box(P.TRAY_POST_REAR_X + S, 25.0, P.PSU_RAIL_Z + 1, D + 0.01, 105.0, P.PSU_RAIL_Z + S - 1)   # boss onto the PSU rail (rear face x 428.2)
    opening = box(D - 3, S + 4, S + 4, X_R + 1, S + P.PSU_H - 4, S + P.PSU_W - 4)
    for y, z in psu_holes():
        opening -= box(D - 4, y - 6, z - 6, X_R + 2, y + 6, z + 6)                      # solid pads around the PSU screws
    b -= opening
    for y, z in psu_holes():
        b -= cyl("x", (D + 2.5, y, z), 1.85, 8)                                          # 6-32 clearance
        b -= Pos(X_R + 0.01, y, z) * (Rot(Y=-90) * Cone(3.6, 1.85, 1.76, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    for y, z in PSU_BR_SCREWS:
        b -= cyl("x", (D, y, z), P.M5_CLEAR / 2, 14)
        b -= Pos(X_R + 0.01, y, z) * (Rot(Y=-90) * Cone(5.1, P.M5_CLEAR / 2, 2.4, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    return one("psu_bracket", b)
