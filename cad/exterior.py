"""Faceted-cyber exterior: every outer part is cut from one faceted hull.

The hull is the case outline (side profile with a large front-top facet and
small chamfers, extruded across the width, side outlines chamfered). Each
panel = hull ∩ its slab, so chamfers and facets run continuously across
panel seams. Light lines are translucent PETG inserts in channels, with an
LED strip behind each.
"""

import math
from collections import namedtuple
from functools import lru_cache

from build123d import (
    Align, Axis, Color, Compound, Cone, Kind, Plane, Polyline, Pos, Rot, SlotOverall, Vector, chamfer, extrude, loft, make_face,
    offset,
)

from . import params as P
from .shell import (
    ACCENT, ACCENT_TRANS, ACRYLIC, BODY, D, MESH, FAN_YC, FLOOR_FAN_XC, GPU_BAY_Y0, GPU_SLOT_Z,
    GPU_TAB_Z, H, S, SIDE_FAN_Y0, SIDE_FAN_YC, TOP_FAN_XC, TPU, W, X_F, X_R, Y_L, Y_R, box, cyl, gpu_pcb_y, gpu_screw_y, one, slots, split,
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
BUTTON_Z = (398.0, 448.0)                   # light envelope height: centre z 423
BUTTON_W = 33.0                             # light envelope width: every design's lit parts (flange pocket, lit windows)
                                            # stay inside BUTTON_W x BUTTON_Z; the plate's solid pad is it + 3 mm all round
ISLAND_W, ISLAND_CH = 14.0, 3.5             # the slim button (SLIM_BUTTON): chamfered bar round the blade ...
PLUNGER_W, PLUNGER_H, PLUNGER_CH = 5.4, 30.0, 1.5   # ... and a chamfered bar plunger
PLUNGER_PROUD = 2.0                         # front face proud of the island: the island stops a finger after the click
PLUNGER_FRONT_CH = 0.6
PLUNGER_SLEEVE = 0.8                        # opaque side wall (black PETG, multi-material print): only the front face glows
GUIDE_CLEAR = 0.3
FLANGE_GROW, FLANGE_TAPER_L, FLANGE_T = 2.0, 2.4, 2.9   # flange 2 mm wider all round, front tapered (40° off the axis:
                                            # prints front face down without support; seats in a matching taper)
RETAINER_T = 1.5                            # screwed into the island's back: keeps the plunger in with the cover off
RETAINER_SCREW_DZ = 20.65                   # 2 x M2 x 6 countersunk self-tapping, above / below the flange pocket (default positions)
# Cherry MX2A Blue (MX2A-E1NW, clicky, black housing)
MX_PRETRAVEL, MX_TRAVEL = 2.2, 4.0          # datasheet
MX_PRELOAD = 0.0                            # stem pressed in by the plunger at rest: none, the tail just touches it.
                                            # T05 (2026-11-30): pressed 0.8 mm the click jacket did not reset (clicked once
                                            # only); with 0.8 mm of shims (no press) it clicked every time
BUTTON_TRAVEL = MX_TRAVEL                   # flange-to-retainer gap at rest: the switch bottoms out first
MX_HOUSING_H = 6.4    # measured 2026-11-30: mounting face (the ledge under the top housing) to the housing's top
MX_STEM_H = MX_HOUSING_H + 3.3                # measured: the stem stands 3.3 above the housing (unpressed) -> 9.7
MX_BELOW, MX_PINS = 5.0, 3.3                # mounting face to the housing bottom (= plate top to PCB top), pins
MX_W, MX_CUTOUT, MX_PLATE_T = 15.6, 14.0, 1.5
STEM_FREE_X = -9.5                          # free stem top 0.5 behind the plate's front face: nothing sticks out with the cover off
MX_MOUNT_X = STEM_FREE_X + MX_STEM_H        # switch mounting face (front of the holder's 1.5 mm web)
TAIL_D = 5.4                                # round like a keycap stem, so it follows the stem into the housing
TAIL_HOLE_D = 8.0                           # its hole in the plate: 1.3 mm all round, so the cover's play on its rim
                                            # (PLATE_GAP + print error) can't make the tail rub (the guide is in the cover)
# WS2812D-F5 addressable LEDs, chained, above and below the switch
LED_D, LED_FLANGE_D, LED_FLANGE_T, LED_L = 5.0, 5.8, 1.0, 8.7
LED_DZ = 12.5
# switch holder (black PETG) on the plate's back: 2 x M3 x 6 button heads into short heat-set inserts,
# located by a pocket in the plate's back (HOLDER_POCKET deep, HOLDER_CLEAR all round; holder corners chamfered)
HOLDER_W, HOLDER_H, HOLDER_SCREW_DY = 32.0, 40.0, 12.5
HOLDER_POCKET, HOLDER_CLEAR, HOLDER_CH = 1.0, 0.1, 0.6
X_HOLDER_FRONT = -HOLDER_POCKET                 # holder's front face = the LED flanges' back (it clamps them)
# retainer cap (buttons with `plug`): a lid on the island's walls (shortened by LID_T, the lid flush with the cover's
# back) and a plug part in the flange pocket, held by friction (line to line), its front the stop
LID_T, LID_CLEAR, CAP_LEAD = 0.8, 0.15, 0.3
# return spring (buttons with `spring`): around the tail, from a groove in the plunger's back to the retainer:
# compression spring, wire 0.4, outer 7.5 (inner >= 6.4: the cap's tail hole is 6.2), free length 12, solid <= 4
SPRING_WIRE, SPRING_OD, SPRING_L0, SPRING_SOLID = 0.4, 7.5, 12.0, 4.0
SPRING_GROOVE = 6.0                             # groove depth into the plunger (outer diameter SPRING_OD + 0.3)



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
# Rim clearance round the plate (hidden inside the rim): no gap above the
# plate because the cover hangs on its top edge, so all the vertical clearance
# is below it, and the sides share the lateral play. Sized for the M5 play of
# the 6-tile plate (±0.25 per screw) and PETG-CF shrink on the 470 mm cover
# (DESIGN_REVIEW FRONT-01). RIM_LEAD_IN: 45° chamfer on the opening's back
# edge at the top and the sides, so the rim finds the plate when pushed
# straight back; the bottom's clearance is its own lead-in.
# RIM_RELIEF: the rim's back face stops short of x 0, where the parts behind
# it start (top covers, window module, left panel, top fan plate, floor
# tiles), so the plate face (x -10) is the cover's only depth stop, the seam
# shows an even shadow line and the window module tips out without rubbing
# (DESIGN_REVIEW PANEL-01). The back magnet pairs pull across it.
PLATE_GAP = 0.5               # each side (y)
PLATE_GAP_BOTTOM = 1.0        # below the plate (z); none above it
RIM_LEAD_IN = 0.8
RIM_RELIEF = 0.3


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


VENT_W, VENT_L, VENT_GAP, VENT_PITCH = 10.0, 40.0, 8.0, 16.0   # rounded vent slots: width, length, gap in a row, row pitch (6 mm webs)
VENT_STRETCH = 0.15           # a field may stretch / shrink its slots this much to fill its length with whole slots


def vent_slots(free, w0, w1, axis="x", along="u", cut_seams=(), row_seams=(), band=SEAM_BAND):
    """Rounded vent slots (VENT_W x VENT_L) through w0..w1 along `axis`.

    (u, v) are the in-plane axes in xyz order without `axis`; the slots run
    along `along`, rows stack across it. Each free (u0, v0, u1, v1[, opts])
    rectangle gets whole slots only: k per row (lengths stretched up to
    VENT_STRETCH to fill the rectangle, else centred; a rectangle shorter than a
    slot gets one short slot per row), the same in every row (a plain grid).
    cut_seams cross the slots: the rectangles are
    split there with `band` of solid each side. row_seams run between rows:
    the rows are anchored so a seam lies in the middle of a normal web (even
    spacing, no gap). opts (dict): "seams" replaces row_seams for this
    rectangle; "anchor" "lo" / "hi" starts the rows at that edge instead of
    centring them (fields that meet a solid stripe). Returns one cutter."""
    l_ax, r_ax = (0, 1) if along == "u" else (1, 0)
    seams_u = cut_seams if along == "u" else ()           # cut seams cross the slots: positions along the slots' axis
    seams_v = cut_seams if along == "v" else ()
    cells = []
    for rect in free:
        opts = rect[4] if len(rect) > 4 else {}
        own = opts.get("seams", row_seams)
        for r in _split_free([rect[:4]], seams_u, seams_v, band):
            lo, hi = (r[0], r[2]) if l_ax == 0 else (r[1], r[3])
            r0, r1 = (r[1], r[3]) if l_ax == 0 else (r[0], r[2])
            span = hi - lo
            k = round((span + VENT_GAP) / (VENT_L + VENT_GAP))
            L = (span + VENT_GAP) / k - VENT_GAP if k >= 1 else 0.0
            if k < 1 or abs(L - VENT_L) > VENT_STRETCH * VENT_L:
                k, L = int((span + VENT_GAP) // (VENT_L + VENT_GAP)), VENT_L
            if k == 0:
                if span < 3 * VENT_W:
                    continue
                k, L = 1, span
            seams = [s for s in own if r0 < s < r1]
            if seams:                                     # rows anchored on the first seam, the others skipped
                a = seams[0] + VENT_PITCH / 2
                j0 = -int((a - r0) // VENT_PITCH) - 1
                rows = [(j, a + j * VENT_PITCH) for j in range(j0, j0 + int((r1 - r0) // VENT_PITCH) + 3)]
                rows = [(j, c) for j, c in rows if r0 + VENT_W / 2 <= c <= r1 - VENT_W / 2
                        and all(abs(c - s) >= VENT_PITCH / 2 - 0.01 for s in seams)]
            else:                                         # centred, or from one edge
                n = int((r1 - r0 - VENT_W) // VENT_PITCH) + 1
                if opts.get("anchor") == "lo":
                    rows = [(j, r0 + VENT_W / 2 + j * VENT_PITCH) for j in range(n)]
                elif opts.get("anchor") == "hi":
                    rows = [(j, r1 - VENT_W / 2 - j * VENT_PITCH) for j in range(n)]
                else:
                    c0 = r0 + (r1 - r0 - VENT_W - (n - 1) * VENT_PITCH) / 2 + VENT_W / 2
                    rows = [(j, c0 + j * VENT_PITCH) for j in range(n)]
            for j, c in rows:
                start = lo + (span - (k * L + (k - 1) * VENT_GAP)) / 2
                for i in range(k):
                    m = start + i * (L + VENT_GAP) + L / 2
                    uc, vc = (m, c) if l_ax == 0 else (c, m)
                    slot = SlotOverall(L, VENT_W) if l_ax == 0 else Rot(Z=90) * SlotOverall(L, VENT_W)
                    prism = extrude(Pos(uc, vc) * slot, amount=w1 - w0)
                    if axis == "x":                       # (u, v) = (y, z)
                        cell = Pos(w0, 0, 0) * (Rot(Z=90) * Rot(X=90) * prism)
                    elif axis == "y":                     # (u, v) = (x, z)
                        cell = Pos(0, w1, 0) * (Rot(X=90) * prism)
                    else:                                 # (u, v) = (x, y)
                        cell = Pos(0, 0, w0) * prism
                    cells.append(cell)
    return Compound(children=cells)


def light(name, part):
    return one(name, part, ACCENT_TRANS)


# Light-line inserts (translucent PETG T bars: top cover, window lines, grip)
# sit in channels LIGHT_CLEAR wider per side and longer at each end, so they
# seat although FDM prints slots narrow and ribs wide (DESIGN_REVIEW PRINT-04,
# test print T15). The depths stay exact: the insert's shoulder bears on the
# channel's step, at least 0.5 mm wide even with the insert pushed to one
# side, so no light gets round the head.
LIGHT_CLEAR = 0.2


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
TOP_LED_RECESS = (7.5, 1.5, 38.0, 402.0)      # channel for the strip in the top fan plate: width, depth, x0, x1 (strips up to 7 mm wide)
TOP_LED_SLOT = (26.0, 40.0, 249.5, 259.5)     # x0, x1, y0, y1: the strip's lead and plug drop into the case here (front end, beside the top right rail)
TOP_LED_ROOM = 9.0                            # free width under the top light line in the cover (baffle to the inner wall)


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
BASE_SEAM = (LEFT_SEAM[0], P.TRAY_Y)  # tile seams: x in line with the left panel's (x 180, on the left bar), y (tray rail's window-side face)
# M5 from below into T-nuts in the rails' bottom slots, only where a tool gets
# in (the bottom chamfers sit right under the side rails' slots): front and
# rear rails and the tray rail in front of the floor brackets
BASE_BOLTS = ([(x, y) for x in (S / 2, D - S / 2) for y in (80.0, 140.0, 200.0)]          # front / rear rails, mirrored
              + [(x, P.TRAY_Y - S / 2) for x in (40.0, 105.0)])                            # tray rail (x 105: a grid node)
# the left band (rear chamber floor) also hangs on the PSU cradle, which is
# bolted to both rails: M3 from below into inserts in the cradle
BASE_CRADLE_SCREWS = [(300.0, 55.0), (370.0, 55.0)]
BASE_DOWELS = ([("y", x, BASE_SEAM[1]) for x in (25.0, 75.0, 92.0, 425.0)]   # x 92: between the tray-rail bolt (x 105) and floor fan 1
               + [("x", BASE_SEAM[0], y) for y in (30.0, 70.0, 271.0)])
BOTTOM_T = 4.0                # bottom plate (floor filter), z -20..-16
# The removable filter lies between two solid end strips that the feet clamp (each strip's holes fit the
# feet's bodies, the wider bases press it up, a collar round each hole bears on the floor tile), so the
# filter goes round no foot. Its x range; the strips end 0.15 mm short of it on each side of the joint.
BOTTOM_FILTER_X = (37.0, 393.0)   # 5 mm clear of the front feet's bases (x 2..32) and the rear ones' (x 398..428)
BOTTOM_STRIP_COLLAR = 3.0         # collar round each foot hole, from the strip's top up to the floor tile
# bottom plate grid: its bars (x 105 / 320, y 100 / 180), the seam (x 210) and the rim. Magnets sit where a
# bar or the seam meets the rim (none at the inner crossings): a pair (plate + floor tile), or where a floor
# fan bracket is (no tile) one in the plate only (its partner goes into a blank if the floor is ever closed).
# Front / rear: 8 mm inside the filter's ends; rim nodes next to a floor-tile bolt or cradle screw are skipped.
# The window edge hangs in a groove (WIN_GROOVE).
BOTTOM_BARS_X, BOTTOM_BARS_Y = (105.0, 320.0), (100.0, 180.0)
BOTTOM_GRID_X = (BOTTOM_FILTER_X[0] + 8.0, BOTTOM_BARS_X[0], BOTTOM_SEAM_X - 12.0, BOTTOM_SEAM_X + 12.0,
                 BOTTOM_BARS_X[1], BOTTOM_FILTER_X[1] - 8.0)
BOTTOM_GRID_Y = (28.0, BOTTOM_BARS_Y[0], BOTTOM_BARS_Y[1], W - 28.0)
BOTTOM_SCREW_NODES = [(BOTTOM_BARS_X[0], P.TRAY_Y - S / 2)]
# window edge: the plate's upstand + tongue slides into a groove in a rib along the skirt's inside (x range,
# rib inner face y, groove z0 / z1, tongue z0 / z1 and tip y)
WIN_GROOVE = (38.0, 392.0, 261.0, -12.6, -10.4, -12.3, -10.7, 263.5)
WIN_TONGUE_CH = 0.8           # chamfer on the tongue's top outer edge: it passes the groove's top edge as the plate swings up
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
    return [(xc - P.FAN140 / 2, SIDE_FAN_Y0, xc + P.FAN140 / 2, SIDE_FAN_Y0 + P.FAN140) for xc in FLOOR_FAN_XC]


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


def bottom_magnets():
    """(pairs, plate_only): the bottom-plate grid's rim nodes with a floor tile above (magnet in both) and
    those under a floor fan bracket (magnet in the plate only); inner crossings, nodes in a foot's way or
    holding a screw are skipped."""
    cut = _floor_bracket_cut().bounding_box()
    feet = [foot_centre(x, y) for x, y in FOOT_XY]
    pairs, only = [], []
    for y in BOTTOM_GRID_Y:
        for x in BOTTOM_GRID_X:
            rim = x in (BOTTOM_GRID_X[0], BOTTOM_GRID_X[-1]) or y in (BOTTOM_GRID_Y[0], BOTTOM_GRID_Y[-1])
            if not rim or (x, y) in BOTTOM_SCREW_NODES or any(abs(x - cx) < FOOT_X / 2 + 9.5 and abs(y - cy) < FOOT_Y / 2 + 9.5 for cx, cy in feet):
                continue
            if any((x - bx) ** 2 + (y - by) ** 2 < 12.0 ** 2 for bx, by in BASE_BOLTS + BASE_CRADLE_SCREWS):   # head in the tile's underside
                continue
            under_bracket = cut.min.X - 6 < x < cut.max.X + 6 and y > cut.min.Y - 6
            (only if under_bracket else pairs).append((x, y))
    return pairs, only


def _window_groove_rib():
    """Rib along the skirt's inside on the window side (45 deg underside: prints without support) with the
    groove the bottom plate's tongue slides into."""
    from build123d import Plane
    gx0, gx1, ry, gz0, gz1 = WIN_GROOVE[:5]
    prof = Plane.YZ * make_face(Polyline((ry, -FLOOR_T), (ry, gz0 - 1.0), (ry + 6.0, gz0 - 7.0), (W + 12.0, gz0 - 7.0),
                                         (W + 12.0, -FLOOR_T), close=True))
    rib = Pos(gx0, 0, 0) * extrude(prof, amount=gx1 - gx0)
    rib &= _base_slab(Z_BOT, -P.FLOOR_PLATE_T)
    return rib - box(gx0 - 1, ry - 1, gz0, gx1 + 1, WIN_GROOVE[7] + 0.7, gz1)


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
    p += _window_groove_rib()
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
    for x, y in bottom_magnets()[0]:
        p -= cyl("z", (x, y, -t + MAG_H / 2 - 0.01), MAG_D / 2, MAG_H)
    for part, _, k, _, _ in cover_mag_pairs():                       # front cover magnets in the front face
        if part == "floor_plate":
            p -= k
    return split("floor_plate", p, xs=[BASE_SEAM[0]], ys=[BASE_SEAM[1]], color=BODY)


def bottom_plate():
    """Floor filter between two fixed end strips, flush with the skirt's bottom edge.

    Filter, 2 halves: 4 mm plate with the mesh printed in (like the front
    plate: solid frame + mesh volume for a slicer modifier). Hangs on magnets
    under the floor tiles (bosses on top, one on every rim node of its bar
    grid; under the floor fan brackets they wait for a closed floor) and, at
    the window edge, on a tongue in a groove of the skirt: hook that edge in,
    swing the half up about its window-side bottom edge
    (tools/bottom_swing.py checks the path). It goes round no foot, so it
    comes off by hand without touching them. Ribs on top stiffen the mesh.

    End strips (`bottom_strip_front` / `_rear`): solid, clamped by the feet.
    Each strip's holes fit the feet's bodies, the wider bases press it up
    and a collar round each hole bears on the floor tile."""
    z0, z1 = Z_BOT, Z_BOT + BOTTOM_T
    ztop = -FLOOR_T                                                  # the floor tiles' underside
    slab = _base_slab(z0 - 1, -P.FLOOR_PLATE_T)
    shell = offset(slab, amount=-(SKIRT_T + 0.3), openings=[f for f in slab.faces() if abs(f.normal_at().Z) > 0.99])
    opening = ((slab - shell) & box(-10, -50, z0, X_R + 10, Y_R + 50, z0 + 0.5)).faces().sort_by(Axis.Z)[0]
    whole = extrude(opening, amount=BOTTOM_T, dir=(0, 0, 1))         # straight edges: the skirt's bottom opening is its narrowest
    fx0, fx1 = BOTTOM_FILTER_X
    out = {}
    for name, xa, xb in (("bottom_strip_front", -50.0, fx0 - 0.15), ("bottom_strip_rear", fx1 + 0.15, X_R + 50)):
        cut = box(xa, -100, z0 - 1, xb, Y_R + 100, ztop + 1)
        strip = whole & cut
        within = extrude(opening, amount=ztop - z0, dir=(0, 0, 1)) & cut
        for x, y in FOOT_XY:
            if xa < x < xb:
                strip += foot_body_box(x, y, z1 - 0.01, ztop, grow=0.3 + BOTTOM_STRIP_COLLAR) & within
                strip -= foot_body_box(x, y, z0 - 1, ztop + 1, grow=0.3)
        out.update(one(name, strip, BODY))
    outer = whole & box(fx0 + 0.15, -100, z0 - 1, fx1 - 0.15, Y_R + 100, z1 + 1)
    rim, bar = 6.0, 6.0
    bottom = outer.faces().sort_by(Axis.Z)[0]
    frame = outer - extrude(offset(bottom, amount=-rim), amount=BOTTOM_T + 1, dir=(0, 0, 1))
    full = (-10.0, -50.0, X_R + 10, Y_R + 50)
    frame += outer & box(BOTTOM_SEAM_X - rim, full[1], z0, BOTTOM_SEAM_X + rim, full[3], z1)       # seam rims
    for xb in BOTTOM_BARS_X:                                                                      # cross bars
        frame += outer & box(xb - bar / 2, full[1], z0, xb + bar / 2, full[3], z1)
    for yb in BOTTOM_BARS_Y:
        frame += outer & box(full[0], yb - bar / 2, z0, full[2], yb + bar / 2, z1)
    pairs, only = bottom_magnets()
    for x, y in pairs + only:
        frame += outer & cyl("z", (x, y, (z0 + z1) / 2), 9.0, BOTTOM_T)
    mesh = outer - frame
    # ribs and magnet bosses on top (in the plenum, under the floor tiles at z -10)
    ribs = None
    for xb in (*BOTTOM_BARS_X, BOTTOM_SEAM_X - 2.5, BOTTOM_SEAM_X + 2.5):
        r = box(xb - 1.25, full[1], z1 - 0.01, xb + 1.25, full[3], z1 + 4)
        ribs = r if ribs is None else ribs + r
    for yb in BOTTOM_BARS_Y:
        ribs += box(full[0], yb - 1.25, z1 - 0.01, full[2], yb + 1.25, z1 + 4)
    ribs &= extrude(outer.faces().sort_by(Axis.Z)[-1], amount=4)
    frame += ribs
    for x, y in pairs + only:                                                     # bosses up to the tile's underside (or a blank's)
        frame += cyl("z", (x, y, (z1 + ztop) / 2), 7.0, ztop - z1)
        frame -= cyl("z", (x, y, ztop - MAG_H / 2 + 0.01), MAG_D / 2, MAG_H)
    gx0, gx1, ry, gz0, gz1, tz0, tz1, tip = WIN_GROOVE                           # window edge: upstand + tongue into the groove
    tongue = box(gx0, ry - 0.71, tz0, gx1, tip, tz1)
    tongue = chamfer([e for e in tongue.edges() if abs(e.center().Y - tip) < 0.01 and abs(e.center().Z - tz1) < 0.01], length=WIN_TONGUE_CH)
    frame += box(gx0, ry - 3.7, z1 - 0.01, gx1, ry - 0.7, tz1) + tongue
    seam = box(BOTTOM_SEAM_X - 0.15, full[1], z0 - 1, BOTTOM_SEAM_X + 0.15, full[3], z1 + 10)
    frame -= seam
    mesh -= seam
    out.update(split("bottom_plate", frame, xs=[BOTTOM_SEAM_X], color=BODY))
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
        assert cx + FOOT_X / 2 <= BOTTOM_FILTER_X[0] - 4 or cx - FOOT_X / 2 >= BOTTOM_FILTER_X[1] + 4, \
            f"foot_{i+1}'s base is not fully under an end strip of the bottom plate"
        base = box(cx - FOOT_X / 2, cy - FOOT_Y / 2, -P.FEET_H, cx + FOOT_X / 2, cy + FOOT_Y / 2, Z_BOT)
        base = chamfer([e for e in base.edges() if abs(e.center().Z + P.FEET_H) < 0.01], length=4)
        foot = base + foot_body_box(x, y, Z_BOT - 0.01, 0.0)
        fb = foot.bounding_box()                                             # all 4 feet alike: none reaches a floor fan or its bracket
        for fp in bracket_footprints("floor", clear=0.3):
            b = fp.bounding_box()
            assert b.max.X <= fb.min.X or fb.max.X <= b.min.X or b.max.Y <= fb.min.Y or fb.max.Y <= b.min.Y, f"foot_{i+1} meets a floor fan bracket"
        for fx0, fy0, fx1, fy1 in _floor_fan_xy():
            assert fx1 + 0.5 <= fb.min.X or fb.max.X <= fx0 - 0.5 or fy1 + 0.5 <= fb.min.Y or fb.max.Y <= fy0 - 0.5, f"foot_{i+1} is in a floor fan's way"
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
    for xc in TOP_FAN_XC:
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
    for part, _, k, _, _ in cover_mag_pairs():                               # front cover magnets in the front edge
        if part == "top_fan_plate":
            p -= k
    w, d, x0, x1 = TOP_LED_RECESS                                              # top light strip: channel, and a slot for its lead
    p -= box(x0, TOP_LINE_Y - w / 2, top - d, x1, TOP_LINE_Y + w / 2, top + 1)
    sx0, sx1, sy0, sy1 = TOP_LED_SLOT
    p -= box(sx0, sy0, H - 1, sx1, sy1, top + 1)
    return split("top_fan_plate", clip(p), xs=PLATE_SEAMS_X, ys=[110])


def top_cover():
    """Hollow top: only the flat area between the top chamfers (the chamfer
    strips belong to the side panels), so it prints in 2 pieces. 4 mm skin
    with slots, rims at the edges."""
    skin = 4.0
    fy0, fy1 = Y_L + CH_TL, Y_R - CH_TR                      # flat top between the top chamfers
    p = clip(box(X_F - 1, fy0, Z_PLATE, X_R + 1, fy1, Z_TOP + 1))
    p -= box(X_F + 40, fy0 + 5, Z_PLATE - 1, X_R - 18, TOP_LINE_Y + TOP_LED_ROOM / 2, Z_TOP - skin)   # hollow (the mesh bars sit under the skin)
    # rounded slots across the cover over the whole flat top (where no fan is
    # below, the dark top fan plate shows through), clear of the magnets at the
    # front / rear edges and of the light line; the columns start at the seam's
    # magnet stripe on both sides
    yl, yr = fy0 + 6.0, TOP_LINE_Y - TOP_LED_ROOM / 2 - 3.0             # window side: room for the light line and its baffle
    xf, xr = 38.0, 392.0
    sb = TOP_SEAM_BAND                                                  # the seam's 36 mm magnet stripe: columns start at its edges
    p -= vent_slots([(xf, yl, TOP_SEAM_X - sb, yr, {"anchor": "hi"}), (TOP_SEAM_X + sb, yl, xr, yr, {"anchor": "lo"})],
                              Z_PLATE - 1, Z_TOP + 1, axis="z", along="v")
    # magnets: bosses down from the skin, 10 × 3 mm magnet pockets from below
    for x, y in TOP_MAGS:
        p += cyl("z", (x, y, (Z_PLATE + Z_TOP - skin) / 2 + 0.5), 6.5, Z_TOP - skin - Z_PLATE + 1)
        p -= cyl("z", (x, y, Z_PLATE + TOP_MAG_COVER[1] / 2 - 0.01), TOP_MAG_COVER[0] / 2, TOP_MAG_COVER[1])
    # light line along the window-side edge of the flat top: a T through the
    # skin (pushed in from below, glued), lit by a COB strip on the fixed top fan
    # plate 11 mm below; a baffle wall keeps the light out of the slots
    yc, zs0 = TOP_LINE_Y, Z_TOP - skin
    line = box(40, yc - 2, Z_TOP - 3, 400, yc + 2, Z_TOP) + box(40, yc - 3, zs0 - 1, 400, yc + 3, Z_TOP - 3)
    lc = LIGHT_CLEAR
    p -= box(40 - lc, yc - 2 - lc, Z_TOP - 3.05, 400 + lc, yc + 2 + lc, Z_TOP + 1) \
        + box(40 - lc, yc - 3 - lc, zs0 - 1.05, 400 + lc, yc + 3 + lc, Z_TOP - 2.95)
    p += box(40, yc - TOP_LED_ROOM / 2 - 1.3, Z_PLATE + 0.6, 400, yc - TOP_LED_ROOM / 2, zs0 + 0.01)   # baffle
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
    return X_F + 40, fy0 + 5, X_R - 18, TOP_LINE_Y - TOP_LED_ROOM / 2 - 1.4, zs - 2 * MESH_LAYER, zs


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
# front cover magnets: 10 x 5 x 3 mm block pairs (cover_mag_pairs()).
# COVER_MAG_BACK pull the cover's rim straight back (x) toward the fixed parts
# behind it, across the visible seam (RIM_RELIEF, so they hold the cover on
# the plate face and never close): into the top fan plate's front
# edge above the front plate and the floor tiles' front below it ((y, z),
# blocks 10 along y, 5 along z). COVER_MAG_SIDE_Z: one pair in each side edge
# of the front plate (left, window side), pulling sideways (blocks 10 along z,
# 5 along x); their cover pockets sit COVER_MAG_PRELOAD forward of the plate's,
# so a seated pair still pulls the cover back onto the plate (lined-up pockets
# give no force at rest, and the power button's switch spring pushes the cover
# forward). Clear of the plate screws, the top plate's bolts and magnets, the
# floor bolts, feet and seam (y 110) and the cover's tile seams. The floor
# pair sits 0.5 below the floor tiles' middle: 1.9 mm of skin to the rim
# opening (PLATE_GAP_BOTTOM below the plate) and to the tiles' underside.
EDGE_MAG = (10.2, 5.2, 3.2)   # pocket (along the edge, across, depth)
COVER_MAG_BACK = [(30.0, H + P.TOP_PLATE_T / 2), (W - 30.0, H + P.TOP_PLATE_T / 2),
                  (95.0, -FLOOR_T / 2 - 0.5), (W - 95.0, -FLOOR_T / 2 - 0.5)]
COVER_MAG_SIDE_Z = 235.0
COVER_MAG_PRELOAD = 0.75
# dust mesh: the front 4 mm of the front plate, over its whole face, printed
# with it (face down) as slicer infill: the STL is solid, a modifier STL over
# the mesh volume sets 1 wall / 0 top+bottom layers / gyroid sparse infill
# (PLAN.md, "Printing the plate tiles"). The mesh runs to every tile edge, so
# that one wall is what the cover's rim slides on and the tiles butt with;
# pockets reaching into the mesh layer get solid pads round them.
FRONT_MESH_T = 4.0


def cover_mag_pairs():
    """Front cover magnet pairs: [(case part, cover pocket, case pocket,
    cover magnet, case magnet)], boxes in design coordinates. The case part is
    "top_fan_plate", "floor_plate" or "front_plate". Pockets EDGE_MAG
    (3.2 deep for the 3 mm magnet), the magnets centred in them."""
    pl, pw, pd = EDGE_MAG
    out = []
    xb = -RIM_RELIEF
    for y, z in COVER_MAG_BACK:                       # rim's back face (xb) <-> the part behind it (x 0)
        part = "top_fan_plate" if z > H else "floor_plate"
        out.append((part,
                    box(xb - pd, y - pl / 2, z - pw / 2, xb + 0.01, y + pl / 2, z + pw / 2),
                    box(-0.01, y - pl / 2, z - pw / 2, pd, y + pl / 2, z + pw / 2),
                    box(xb - pd + 0.1, y - 5, z - 2.5, xb - 0.1, y + 5, z + 2.5),
                    box(0.1, y - 5, z - 2.5, pd - 0.1, y + 5, z + 2.5)))
    z, xk = COVER_MAG_SIDE_Z, FRONT_IN / 2
    xc = xk - COVER_MAG_PRELOAD                       # the cover's pocket sits forward of the plate's
    def ybox(f, s, d0, d1):                           # y range from f, d0..d1 outward (s: outward sign)
        return sorted((f + s * d0, f + s * d1))
    for face, s in ((0.0, -1), (W, 1)):               # plate's side edge (left, window side)
        gap = face + s * PLATE_GAP                    # the cover rim's inner face
        (a0, a1), (b0, b1) = ybox(gap, s, -0.01, pd), ybox(face, s, 0.01, -pd)
        (m0, m1), (n0, n1) = ybox(gap, s, 0.1, pd - 0.1), ybox(face, s, -0.1, -pd + 0.1)
        out.append(("front_plate",
                    box(xc - pw / 2, a0, z - pl / 2, xc + pw / 2, a1, z + pl / 2),
                    box(xk - pw / 2, b0, z - pl / 2, xk + pw / 2, b1, z + pl / 2),
                    box(xc - 2.5, m0, z - 5, xc + 2.5, m1, z + 5),
                    box(xk - 2.5, n0, z - 5, xk + 2.5, n1, z + 5)))
    return out


FRONT_SPLIT_Y = [100.0]      # plate seam on the front bar's centre (left of the fan openings y 119..251): its 3 screws clamp both tiles
FRONT_SPLIT_Z = [165.0, 305.0]   # between the fan openings, on the fin cover ribs
# steel dowels Ø3 x 16 across the plate's z seams (in the 6 mm solid back layer)
DOWEL_D, DOWEL_L, DOWEL_X = 3.0, 16.0, -3.0
FRONT_DOWELS = [(y, z) for z in FRONT_SPLIT_Z for y in (30.0, 75.0, 120.0, 262.0)]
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


def hex_outline(af, dy=0.0, dz=0.0, flat_top=True):
    """Outline for a button shape: a regular hexagon, af across the flats,
    centred dy / dz off the button's centre (flat top: flats at the top and
    bottom). outline(g) is it grown by g (a regular hexagon af + 2g)."""
    def outline(g):
        yf, zc = button_centre()
        r = (af + 2 * g) / 3 ** 0.5
        a0 = 0.0 if flat_top else 30.0
        return make_face(Polyline(*[(yf + dy + r * math.cos(math.radians(a0 + 60 * k)),
                                     zc + dz + r * math.sin(math.radians(a0 + 60 * k))) for k in range(6)], close=True))
    return outline


def slot_outline(w, h, slant, dz=0.0):
    """Outline for a button shape: a slanted slot like the vents' (w wide, h
    tall, its top shifted `slant` toward +y), centred (centroid) on the
    button, dz above it. outline(g) is it grown by g (sharp corners)."""
    def outline(g):
        yf, zc = button_centre()
        u, v = yf - (w + slant) / 2, zc + dz - h / 2
        base = make_face(Polyline((u, v), (u + w, v), (u + w + slant, v + h), (u + slant, v + h), close=True))
        return base if g == 0 else offset(base, amount=g, kind=Kind.INTERSECTION).face()
    return outline


# A button shape (the part of the power button that belongs to a cover design):
#   plunger(g), island(g) -> outline faces grown by g (any shape whose offsets
#       keep their topology, so the flange taper can loft). The island is the
#       solid block round the guide, from island_x (default the cover's front)
#       to its back; its back holds the retainer (island - 1.2) in a recess.
#   grow     the flange: the plunger grown by this (seats on a matching taper)
#   screws   the retainer's screws, (dy, dz) from the button's centre; none:
#       the retainer is glued in
#   windows  outlines of fixed translucent windows over the LEDs (inserts in
#       the cover, against the plate). With windows the LEDs light them and the
#       plunger is one opaque part; without, the LEDs light the plunger (its
#       translucent core, black sleeve) through its flange.
#   marks    optional g -> face: lines printed black (with the sleeve) into
#       the plunger's front, MARK_T deep
#   plug     the retainer is a cap: a plug part in the back of the flange
#       pocket (friction fit) under a lid on the island's walls (shortened by
#       LID_T), flush with the cover's back (for buttons as big as the pattern
#       allows: no room for screws)
#   spring   a return spring round the tail (groove in the plunger's back, seat
#       on the retainer): returns the button even when it rubs in the guide
# The lit parts (the flange pocket, windows) stay inside BUTTON_W x BUTTON_Z
# (front_cover asserts it); the report's power button checks cover the rest.
ButtonShape = namedtuple("ButtonShape", "plunger island grow island_x screws windows marks plug spring",
                         defaults=(FLANGE_GROW, None, ((0.0, -RETAINER_SCREW_DZ), (0.0, RETAINER_SCREW_DZ)), (), None, False, False))
MARK_T = 1.2                                # depth of the black marks in a plunger's front
SLIM_BUTTON = ButtonShape(chamfered_outline(PLUNGER_W, PLUNGER_H, PLUNGER_CH),
                          chamfered_outline(ISLAND_W, BUTTON_Z[1] - BUTTON_Z[0], ISLAND_CH))


def button_screws(shape):
    """The retainer screws' (y, z)."""
    yf, zc = button_centre()
    return [(yf + dy, zc + dz) for dy, dz in shape.screws]


def button_light(shape):
    """Faces of the lit parts at the plate: the flange pocket and the windows."""
    return [shape.plunger(shape.grow + GUIDE_CLEAR)] + [w(0) for w in shape.windows]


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
    glows. Prints front face down; the flange taper needs no support.
    (With windows the two make one opaque part: front_cover joins them.)"""
    po, fg = shape.plunger, shape.grow
    xf, xb, x0 = X_FLANGE_FRONT, X_FLANGE_BACK, X_PLUNGER_FRONT
    body = _btn_taper(po(-PLUNGER_FRONT_CH), x0, po(0), x0 + PLUNGER_FRONT_CH)
    body += _btn_prism(po(0), x0 + PLUNGER_FRONT_CH, xf)
    inner = _btn_prism(po(-PLUNGER_SLEEVE), x0 - 1, xf + 1)
    sleeve = body - inner
    core = body & inner
    if shape.marks is not None:                             # black lines in the front face, printed with the sleeve
        m = _btn_prism(shape.marks(0), x0 - 1, x0 + MARK_T) & core
        sleeve += m
        core -= m
    core += _btn_taper(po(0), xf, po(fg), xf + FLANGE_TAPER_L)
    core += _btn_prism(po(fg), xf + FLANGE_TAPER_L, xb)
    yf, zc = button_centre()
    core += cyl("x", ((xb - 0.01 + X_TAIL_END) / 2, yf, zc), TAIL_D / 2, X_TAIL_END - xb + 0.01)
    if shape.spring:                                        # groove for the return spring, round the tail
        r = SPRING_OD / 2 + 0.15
        assert po(-PLUNGER_SLEEVE - 0.8).is_inside(Vector(yf + r, zc, 0)) and po(-PLUNGER_SLEEVE - 0.8).is_inside(
            Vector(yf, zc + r, 0)), "spring groove too close to the plunger's side walls"
        g0 = xb - SPRING_GROOVE
        core -= cyl("x", ((g0 + xb + 0.01) / 2, yf, zc), r, xb + 0.01 - g0) - cyl("x", ((g0 + xb) / 2, yf, zc), TAIL_D / 2, xb - g0 + 1)
    return core, sleeve


def button_cover_cuts(shape):
    """(island, cut) for the front cover: the island (flush with the cover's
    front), then the guide, the tapered flange seat (the flange's taper extended, so
    they touch at rest), the flange pocket, the retainer recess and the
    retainer's two M2 pilot holes."""
    po, io = shape.plunger, shape.island
    k, g0, g1 = FLANGE_TAPER_L / shape.grow, GUIDE_CLEAR, shape.grow + GUIDE_CLEAR
    xs0, xs1 = X_FLANGE_FRONT + g0 * k, X_FLANGE_FRONT + g1 * k
    island = _btn_prism(io(0), X_F if shape.island_x is None else shape.island_x, COVER_BACK)
    cut = _btn_prism(po(g0), X_F - 1, xs0)
    cut += _btn_taper(po(g0), xs0, po(g1), xs1)
    cut += _btn_prism(po(g1), xs1, COVER_BACK + 1)
    if not shape.plug:
        cut += _btn_prism(io(-1.0), X_RETAINER, COVER_BACK + 1)
    else:                                                   # the cap's lid sits on the island's walls, shortened by LID_T
        cut += _btn_prism(io(0), COVER_BACK - LID_T, COVER_BACK + 1)
    for y, z in button_screws(shape):
        cut += cyl("x", (COVER_BACK - 3.5, y, z), 0.85, 8.0)   # 7.5 deep
    return island, cut


def button_retainer(shape):
    """Black PETG plate in the island's back (flush with the cover's back
    face): stops the plunger after BUTTON_TRAVEL with the cover off. Windows
    for the light and the tail; held by the shape's screws (M2 x 6 countersunk
    self-tapping) or, without screws, glued."""
    yf, zc = button_centre()
    if shape.plug:                                          # cap: plug part (line to line, lead-in at its front) + lid
        g = shape.grow + GUIDE_CLEAR - 0.01
        r = _btn_taper(shape.plunger(g - CAP_LEAD), X_RETAINER, shape.plunger(g), X_RETAINER + CAP_LEAD)
        r += _btn_prism(shape.plunger(g), X_RETAINER + CAP_LEAD, COVER_BACK - LID_T + 0.01)
        r += _btn_prism(shape.island(-LID_CLEAR), COVER_BACK - LID_T, COVER_BACK)
    else:
        r = _btn_prism(shape.island(-1.2), X_RETAINER, COVER_BACK)
    xm = (X_RETAINER + COVER_BACK) / 2
    r -= cyl("x", (xm, yf, zc), TAIL_D / 2 + 0.4, RETAINER_T + 2)
    for s in (-1, 1):
        r -= cyl("x", (xm, yf, zc + s * LED_DZ), LED_D / 2 + 0.3, RETAINER_T + 2)
    for y, z in button_screws(shape):
        r -= cyl("x", (xm, y, z), 1.1, RETAINER_T + 2)
        r -= Pos(COVER_BACK - 0.9, y, z) * (Rot(Y=90) * Cone(1.1, 2.05, 0.95, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    return r


def button_plate_cuts():
    """(pad, cut) for the front plate. pad: no mesh infill around the button,
    3 mm beyond the light envelope (BUTTON_W x BUTTON_Z), so no light gets into
    the open mesh. cut: the tail hole and the LED bores through the solid
    front, the switch cavity from the back (hidden behind the solid front)
    and the holder's two insert holes."""
    yf, zc = button_centre()
    m = 3.0
    pad = box(FRONT_IN - 1, yf - BUTTON_W / 2 - m, BUTTON_Z[0] - m,
              FRONT_IN + FRONT_MESH_T + 1, yf + BUTTON_W / 2 + m, BUTTON_Z[1] + m)
    x0, xh = FRONT_IN - 1, X_HOLDER_FRONT
    cut = cyl("x", ((x0 + X_CAVITY + 0.5) / 2, yf, zc), TAIL_HOLE_D / 2, X_CAVITY + 0.5 - x0)
    h = MX_W / 2 + 0.2
    cut += box(X_CAVITY, yf - h, zc - h, 1, yf + h, zc + h)
    hw, hh = HOLDER_W / 2 + HOLDER_CLEAR, HOLDER_H / 2 + HOLDER_CLEAR
    cut += box(xh, yf - hw, zc - hh, 1, yf + hw, zc + hh)                       # pocket that locates the holder
    d = P.INSERT_M3S_L + 0.5                                                     # short M3 inserts, from the pocket floor
    for s in (-1, 1):
        z = zc + s * LED_DZ
        cut += cyl("x", ((x0 + xh - LED_FLANGE_T) / 2, yf, z), LED_D / 2 + 0.1, xh - LED_FLANGE_T - x0)   # bulb, open to the front
        cut += cyl("x", (xh, yf, z), LED_FLANGE_D / 2 + 0.1, 2 * LED_FLANGE_T)                         # flange seat
        cut += cyl("x", (xh + (-d + 1) / 2, yf + s * HOLDER_SCREW_DY, zc), P.INSERT_M3_D / 2, d + 1)
    return pad, cut


def button_holder():
    """Switch holder (black PETG) on the plate's back: the MX switch clips into
    its 1.5 mm web (14 mm cutout); its front face holds the two LEDs' flanges
    in their seats, the legs pass through slots. 2 x M3 x 6 button heads into
    short heat-set inserts in the plate."""
    xh = X_HOLDER_FRONT
    assert MX_MOUNT_X >= xh, "the switch's mounting face would sit in front of the holder; move STEM_FREE_X forward"
    yf, zc = button_centre()
    x1 = MX_MOUNT_X + MX_PLATE_T
    hd = box(xh, yf - HOLDER_W / 2, zc - HOLDER_H / 2, x1, yf + HOLDER_W / 2, zc + HOLDER_H / 2)
    hd = chamfer(hd.edges().filter_by(Axis.X), HOLDER_CH)                     # clears the printed pocket's round corners
    h, c = MX_W / 2 + 0.2, MX_CUTOUT / 2
    if MX_MOUNT_X > xh + 0.05:
        hd -= box(xh - 1, yf - h, zc - h, MX_MOUNT_X, yf + h, zc + h)            # foot of the top housing
    hd -= box(xh - 1, yf - c, zc - c, x1 + 1, yf + c, zc + c)
    for s in (-1, 1):
        z = zc + s * LED_DZ
        hd -= box(xh - 1, yf - 2.5, z - 0.6, x1 + 1, yf + 2.5, z + 0.6)         # LED legs
        hd -= cyl("x", ((xh + x1) / 2, yf + s * HOLDER_SCREW_DY, zc), 1.7, x1 - xh + 2)
    return hd


def button_hardware(shape=SLIM_BUTTON):
    """The MX switch (stem pressed in by MX_PRELOAD, as at rest), the two LEDs
    and the screws (the retainer's: where `shape` puts them)."""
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
        bulb, xh = LED_L - LED_FLANGE_T, X_HOLDER_FRONT
        lt = cyl("x", (xh - LED_FLANGE_T - bulb / 2, yf, z), LED_D / 2, bulb)
        lt += cyl("x", (xh - LED_FLANGE_T / 2, yf, z), LED_FLANGE_D / 2, LED_FLANGE_T)
        lt += box(xh - 0.01, yf - 2.15, z - 0.25, 6.0, yf + 2.15, z + 0.25)      # legs DOUT / VDD / GND / DIN, cut after soldering
        out.update(one(f"power_led_{i + 1}", lt, led))
    if shape.spring:                                                           # return spring at rest (envelope)
        g0 = X_FLANGE_BACK - SPRING_GROOVE
        sp = cyl("x", ((g0 + X_RETAINER) / 2, yf, zc), SPRING_OD / 2, X_RETAINER - g0)
        sp -= cyl("x", ((g0 + X_RETAINER) / 2, yf, zc), SPRING_OD / 2 - SPRING_WIRE, X_RETAINER - g0 + 1)
        out.update(one("power_button_spring", sp, METAL))
    x1 = MX_MOUNT_X + MX_PLATE_T
    for i, (ys, z) in enumerate(button_screws(shape)):                         # retainer screws (none: glued in)
        scr = Pos(COVER_BACK - 0.9, ys, z) * (Rot(Y=90) * Cone(0.8, 1.9, 0.9, align=(Align.CENTER, Align.CENTER, Align.MIN)))
        scr += cyl("x", (COVER_BACK - 0.9 - 2.55 + 0.01, ys, z), 0.8, 5.1)       # M2 x 6 countersunk self-tapping (core)
        out.update(one(f"button_screw_{i + 1}", scr, METAL))
    for i, s in enumerate((-1, 1)):                                            # the switch holder's screws, every design
        y = yf + s * HOLDER_SCREW_DY
        hs = cyl("x", (x1 + 0.825, y, zc), 2.85, 1.65) + cyl("x", (x1 - 3.0 + 0.01, y, zc), 1.5, 6.0)   # M3 x 6 button head
        out.update(one(f"button_holder_screw_{i + 1}", hs, METAL))
    return out


# front cover screws (y, z) into the front-face slots: left post, front bar,
# right post, front bottom / top rails
FRONT_COVER_SCREWS = [(S / 2, 60.0), (S / 2, 410.0), (P.TRAY_Y - S / 2, 60.0), (P.TRAY_Y - S / 2, 410.0),
                      (W - S / 2, 60.0), (W - S / 2, 410.0), (FAN_YC, S / 2), (FAN_YC, H - S / 2),
                      (S / 2, 200.0), (P.TRAY_Y - S / 2, 245.0), (W - S / 2, 200.0), (W - S / 2, 290.0)]   # >= 2 per tile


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
    side_mags = [k for part, _, k, _, _ in cover_mag_pairs() if part == "front_plate"]
    for k in side_mags:                                                        # solid pads round the side-edge magnets: the pockets
        b = k.bounding_box()                                                   # reach 1.6 mm into the mesh layer; 2.5 solid above / below
        mesh -= box(FRONT_IN - 1, b.min.Y - 4, b.min.Z - 2.5, FRONT_IN + FRONT_MESH_T + 1, b.max.Y + 4, b.max.Z + 2.5)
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
    for k in side_mags:                                                        # front cover magnets in the side edges
        fc -= k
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


FLOOR_BEAM_X = (55.0, FLOOR_FAN_XC[0] - P.FAN140 / 2 - 1)   # floor beam on the tray rail's and the right bottom rail's tops, 1 mm in front of floor fan 1 (x 114)
FLOOR_BEAM_SCREW_X = (65.0, FLOOR_BEAM_X[1] - 10)           # M5 into both rails' top slots, 10 mm in from the beam's ends
COVER_SPLIT_X = FLOOR_FAN_XC[0] + P.FAN140 / 2              # floor covers split between the two floor fans (x 255)


def floor_covers():
    """Visible inner floor (2 mm, z 28..30) and the floor beam.

    The floor beam (PETG-CF) lies on the top faces of the tray rail and the
    right bottom rail (4 x M5 into their top slots) and carries the covers'
    front edge. The covers (one per floor fan, split between them, plus the
    front-left zone) rest on ribs on the rails' tops with pegs in the top
    slots, on the beam and, along the tray, on the sled's ledge strip
    (x 178..409, screwed to the lower tile); one TPU pad on floor fan 1's
    front corner bridges the gap between the beam and the ledge. They don't touch the fans otherwise and
    lift out by hand."""
    from .printed import LEDGE_X, LEDGE_Y
    z0, z1, rt = P.MAIN_FLOOR_Z - 2, P.MAIN_FLOOR_Z, S        # cover 28..30, rail tops 20
    out = {}
    bx0, bx1 = FLOOR_BEAM_X
    beam = box(bx0, P.TRAY_Y - S + 2, rt, bx1, W - 2, z0)
    for x in FLOOR_BEAM_SCREW_X:
        for y in (P.TRAY_Y - S / 2, W - S / 2):
            beam -= cyl("z", (x, y, (rt + z0) / 2), P.M5_CLEAR / 2, 10)
            beam -= cyl("z", (x, y, z0 - 1.5 + 0.01), 5.3, 3.0)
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

    fan_cut = [cyl("z", (xc, SIDE_FAN_YC, (z0 + z1) / 2), 68, 10) for xc in FLOOR_FAN_XC]
    a = box(51.0, P.FAN_Y0, z0, COVER_SPLIT_X, W - 5, z1)
    a += box(bx1 + 0.5, W - 15, rt, COVER_SPLIT_X, W - 5, z0 + 0.01)        # rib on the right rail
    a = pegs(a, [(160.0, W - S / 2), (240.0, W - S / 2)], "x")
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
    x0 = FLOOR_FAN_XC[0] - P.FAN140 / 2                                   # beam .. tray ledge: one TPU pad on fan 1's corner,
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
    p += _top_strip(Y_L - 1, Y_L + CH_TL) & box(-1000, -1000, -1000, D, 1000, 1000)   # top-left chamfer (its last 5 mm over the rear panel belong to the rear panel, as on the window side: the rear tiles stay <= 250 tall)
    p += plate_chamfer("left")                                               # fills the top fan plate's chamfer
    hx0, hx1, hz0, hz1 = FRONT_IN + 30, D - 30, 30.0, H - 30
    hollow = box(hx0, Y_L + 3, hz0, hx1, 1, hz1)                             # hollow: 3 mm skin, rims carry the chamfers
    hollow -= box(P.LEFT_BAR_X, Y_L, 0, P.LEFT_BAR_X + S, 2, H)             # solid over the left bar
    hollow -= box(FRONT_IN, Y_L, LEFT_SEAM[1] - SEAM_BAND, D, Y_L + 7, LEFT_SEAM[1] + SEAM_BAND)   # seam ribs
    g = GRIP_T + 4.0
    hollow -= box(GRIP_X[0] - g, Y_L, GRIP_Z[0] - g, GRIP_X[1] + g, 2, H)                      # solid round the grip
    # 45° ends: the tiles print standing on their front / rear edge, where the
    # hollow's ends would be 7 mm flat ceilings
    ys, yo = Y_L + 3 - 0.01, 1.0
    for xe, sgn in ((hx0, -1), (P.LEFT_BAR_X, 1), (P.LEFT_BAR_X + S, -1), (hx1, 1)):
        k = yo - ys
        tri = [(xe - sgn * k, ys), (xe + sgn * 0.01, ys), (xe + sgn * 0.01, yo)]
        hollow -= extrude(Plane.XY.offset(hz0 - 1) * make_face(Polyline(*tri, close=True)), amount=hz1 - hz0 + 2)
    p -= hollow
    p -= vent_slots([(P.RAD_X0 + 6, P.RAD_Z0 + 8, P.RAD_X0 + P.RAD_W - 6, P.RAD_Z0 + P.RAD_L - 8),   # radiator exhaust
                               (D - P.PSU_L + 8, S + 6, D - S - 5, S + P.PSU_W - 6)],                          # PSU intake
                              Y_L - 2, 1, axis="y", along="u", cut_seams=[LEFT_SEAM[0]], row_seams=[LEFT_SEAM[1]])   # front to back
    c = GRIP_T + 0.3                                                         # grip: hole for the cup, light-line channel, cable groove
    p -= box(GRIP_X[0] - c, Y_L - 1, GRIP_Z[0] - c, GRIP_X[1] + c, 1, H - S + 0.3)
    lx0, lx1, zl = GRIP_LED_X[0], GRIP_LED_X[1], GRIP_LED_Z
    lc = LIGHT_CLEAR
    p -= box(lx0 - lc, Y_L - 1, zl - 2 - lc, lx1 + lc, Y_L + 2.6, zl + 2 + lc)
    p -= box(lx0 - lc, Y_L + 2.5, zl - 2.9 - lc, lx1 + lc, 1, zl + 2.9 + lc)
    p -= box(lx1 + 1, -2.0, H - S - 10, lx1 + 5, 1, zl + 2.9 + lc)
    for x, z in LEFT_SCREWS:
        p -= cyl("y", (x, Y_L / 2, z), P.M5_CLEAR / 2, 14)
        p -= Pos(x, Y_L - 0.01, z) * (Rot(X=-90) * Cone(5.1, P.M5_CLEAR / 2, 2.4, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    for ax, x, y, z in LEFT_DOWELS:
        p -= cyl(ax, (x, y, z), DOWEL_D / 2 + 0.05, DOWEL_L + 0.4)
    return split("left_panel", p, xs=[LEFT_SEAM[0]], zs=[LEFT_SEAM[1]])


# left panel screws (x, z): front-left post x 10, left bar x 180 (shared by
# the front and rear tiles), rear-left post x 420, bottom / top rails z 10 / 460
# (the rear tile's top screws clear of the grip's LED strip in the rail's slot)
LEFT_SCREWS = ([(S / 2, 120.0), (60.0, S / 2), (130.0, S / 2), (S / 2, 360.0), (60.0, H - S / 2), (130.0, H - S / 2)]
               + [(D - S / 2, 215.0), (250.0, S / 2), (350.0, S / 2), (D - S / 2, 360.0), (330.0, H - S / 2), (395.0, H - S / 2)]
               + [(LEFT_SEAM[0], z) for z in (60.0, 200.0, 290.0, 420.0)])
# dowels: across the horizontal seam (rims, ribs, bar strip) and the bar seam
LEFT_DOWELS = ([("z", x, Y_L / 2, LEFT_SEAM[1]) for x in (5.0, 175.0, 185.0, D - 15.0)]
               + [("z", x, Y_L + 3.5, LEFT_SEAM[1]) for x in (P.RAD_X0 + 3, P.RAD_X0 + P.RAD_W / 2, 250.0, 330.0)]   # clear of the radiator field's slots: its edge, the gap between its 2 columns
               + [("x", LEFT_SEAM[0], Y_L / 2, z) for z in (130.0, 370.0)])


# carry grip on the PSU side: a pocket in the left panel under the top left
# rail, near the centre of mass (x ~230; clear of the left bar at x 170..190).
# The fingers go in under the rail and curl up behind it: a closed L-shaped
# printed cup round the rail's underside and inner face (the hand wraps a
# ~27 mm bar: the rail and the cup's 4 / 3 mm walls), screwed up into the
# rail's bottom slot; the load goes straight into the aluminium. A light line runs
# above it: COB strip in the rail's outer slot, translucent T insert in the
# panel (the strip stays on the frame; its lead leaves through a groove in the
# panel's inner face behind the pocket).
GRIP_X = (200.0, 310.0)       # pocket inside, along x
GRIP_Z = (412.0, H - S - 4.0) # pocket inside, height (34 mm); ceiling 4 mm under the rail
GRIP_DEPTH = 45.0             # pocket inside reaches y 45 (55 mm from the panel's face)
GRIP_UP = H - 6.0             # behind the rail the pocket reaches up to here (fingertips; 4 mm under the top fan plate)
GRIP_T = 2.5                  # cup walls
GRIP_SCREWS_X = (225.0, 285.0)   # M5 countersunk up through the ceiling into the rail's bottom slot (y 10)
GRIP_LED_X = (195.0, 315.0)   # light line / LED strip
GRIP_LED_Z = H - S / 2        # the rail's outer slot centre


def grip():
    """The carry grip's cup and its light-line insert."""
    t, wall = GRIP_T, 3.0                                                     # wall: between the rail's inner face and the fingertips
    x0, x1, z0, z1 = GRIP_X[0] - t, GRIP_X[1] + t, GRIP_Z[0] - t, H - S
    cup = box(x0, Y_L, z0, x1, GRIP_DEPTH + t, z1)
    cup += box(x0, S, GRIP_Z[1], x1, GRIP_DEPTH + t, GRIP_UP + t)             # up behind the rail
    cup -= box(GRIP_X[0], Y_L - 1, GRIP_Z[0], GRIP_X[1], GRIP_DEPTH, GRIP_Z[1])
    cup -= box(GRIP_X[0], S + wall, GRIP_Z[1] - 0.01, GRIP_X[1], GRIP_DEPTH, GRIP_UP)
    tri = [(S + wall + 0.01, GRIP_Z[1] - 0.01), (S + wall + 0.01, GRIP_Z[1] + 2.0), (S + wall - 2.0, GRIP_Z[1] - 0.01)]
    cup -= Pos(x0 - 1, 0, 0) * (Rot(Z=90) * Rot(X=90) * extrude(make_face(Polyline(*tri, close=True)), amount=x1 - x0 + 2))   # round the bend
    for zc, sgn in ((GRIP_Z[1], 1), (GRIP_Z[0], -1)):                          # 2 mm chamfers on the mouth's top and bottom edges
        tri = [(Y_L - 0.01, zc + sgn * 0.01), (Y_L + 2.0, zc + sgn * 0.01), (Y_L - 0.01, zc + sgn * 2.0)]
        cup -= Pos(x0 - 1, 0, 0) * (Rot(Z=90) * Rot(X=90) * extrude(make_face(Polyline(*tri, close=True)), amount=x1 - x0 + 2))
    for x in GRIP_SCREWS_X:
        cup -= cyl("z", (x, S / 2, (GRIP_Z[1] + z1) / 2), P.M5_CLEAR / 2, z1 - GRIP_Z[1] + 2)
        cup -= Pos(x, S / 2, GRIP_Z[1] - 0.01) * Cone(5.1, P.M5_CLEAR / 2, 2.4, align=(Align.CENTER, Align.CENTER, Align.MIN))
    lx0, lx1, zl = GRIP_LED_X[0], GRIP_LED_X[1], GRIP_LED_Z
    insert = box(lx0, Y_L, zl - 2, lx1, Y_L + 2.5, zl + 2) + box(lx0, Y_L + 2.5, zl - 2.9, lx1, 1.6, zl + 2.9)
    out = one("grip_cup", cup)
    out.update(light("light_grip", insert))
    return out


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
    bez -= box(D - RIM_RELIEF, Y_R - CH_TR - 1, Z_BOT - 10, D + 10, Y_R + 10, Z_TOP + 10)   # rear end (incl. the top chamfer
                                                                                  # strip) short of the rear panel, like the front
                                                                                  # seam: tips out without rubbing either face
    # light lines: head (4 wide) to the rebate floor, stem (5.8 wide) through
    # the ring into the slot opening; channels LIGHT_CLEAR oversize
    xr, zr0, zr1 = WIN_LINE_REAR
    zb, xb0, xb1 = WIN_LINE_BOTTOM
    lines = [box(xr - 2, yb - 2.5, zr0, xr + 2, yb, zr1) + box(xr - 2.9, W - 1.6, zr0, xr + 2.9, yb - 2.5, zr1),
             box(xb0, yb - 2.5, zb - 2, xb1, yb, zb + 2) + box(xb0, W - 1.6, zb - 2.9, xb1, yb - 2.5, zb + 2.9)]
    lc = LIGHT_CLEAR
    bez -= box(xr - 2 - lc, yb - 2.6, zr0 - lc, xr + 2 + lc, yb + 0.1, zr1 + lc)
    bez -= box(xr - 2.9 - lc, W - 0.1, zr0 - lc, xr + 2.9 + lc, yb - 2.5, zr1 + lc)
    bez -= box(xb0 - lc, yb - 2.6, zb - 2 - lc, xb1 + lc, yb + 0.1, zb + 2 + lc)
    bez -= box(xb0 - lc, W - 0.1, zb - 2.9 - lc, xb1 + lc, yb - 2.5, zb + 2.9 + lc)
    # cable grooves on the back, from the slots to the window opening at the
    # rear-bottom corner (the LED strips' leads go into the case there); the
    # rear one stops 0.45 short of its channel
    bez -= box(D - 26, W - 0.01, zr0 - 6, xr + 3, W + 2, zr0 - lc - 0.45)
    bez -= box(xb1 - 1, W - 0.01, zb - 2.9 - lc, D - 25 + 0.5, W + 2, 26)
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
    p += _top_strip(Y_L - 1, Y_L + CH_TL) & box(D, -1000, -1000, 1000, 1000, 1000)    # left top chamfer over the panel (the left panel ends at x 430)
    io_y1 = IO_Y0 + P.IO_H + 0.5
    p -= box(D - 1, IO_Y0 - 0.5, P.BOARD_Z0 - 1, X_R + 1, io_y1, P.BOARD_Z0 + P.IO_L + 1)   # ATX aperture + 0.5
    p -= box(D - 1, Y_L - 2, -50, X_R + 1, REAR_SEAM[0], REAR_LEFT_Z[0])    # the PSU bracket takes the lower-left corner
    p -= _gpu_carrier_outline(D - 1, X_R + 1)                               # the GPU carrier takes the band above the I/O
    # rounded slot vents, horizontal, only whole slots that fit in the free
    # areas: clear of the openings, brackets and the frame members right
    # behind the panel
    gpu_post_y = W - S                                                      # post_rear_right
    cz0, cz2 = GPU_CARRIER_Z
    free = [
        (S + 3, P.PSU_RAIL_Z + S + 6, GPU_CARRIER_Y0 - 5, H - S - 3, {"seams": [REAR_LEFT_Z[1]]}),   # above the PSU, left of the tray post
        (io_y1 + 4, S + 3, gpu_post_y - 3, cz0 - 4),                       # beside the I/O, below the carrier
        (P.TRAY_Y + 3, cz2 + 4, gpu_post_y - 3, H - S - 3),                 # above the carrier
    ]
    p -= vent_slots(free, D - 1, X_R + 1, axis="x", along="u", cut_seams=[REAR_SEAM[0]])
    for y, z, boss in REAR_SCREWS:                                          # countersunk M5 into the rear posts / rails
        if boss and P.TRAY_POST_REAR_X + S < D - 0.05:                      # a boss only if post_tray_rear stands back from x 430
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
    if P.TRAY_POST_REAR_X + S < D - 0.05:                                   # boss onto post_tray_rear, if it stands back from x 430
        c += box(P.TRAY_POST_REAR_X + S, P.TRAY_Y - S + 2, cz0, D + 0.01, P.TRAY_Y - 2, cz1)
    # bay opening (the bracket's connector opening + 2 mm) and the tab pocket under the bottom rail
    c -= box(bx - 1, yb0 - 1, GPU_SLOT_Z - P.CEM_OPEN_H[1] - 2, X_R + 1, yb1 + 1, GPU_SLOT_Z - P.CEM_OPEN_H[0] + 2)
    c -= box(bx - 1, yb0 - 1, GPU_TAB_Z - 11.6, bx + P.CEM_TAB_OUT + 1.0, yb1 + 1, GPU_TAB_Z)
    for k in range(P.GPU_SLOTS):                                                # inserts from below into the rail
        c -= cyl("z", (bx + P.CEM_SCREW_OUT, gpu_screw_y(k), GPU_TAB_Z + P.INSERT_M3_L / 2 - 0.5), P.INSERT_M3_D / 2, P.INSERT_M3_L + 1)
    for s in range(1, P.GPU_SLOTS):                                             # riser adapter rows (cards of 3, 2, 1 slots), arm underside
        yc = gpu_pcb_y(P.GPU_SLOTS - s) + 0.8
        for x in GPU_ADAPTER_X:
            c -= cyl("z", (x, yc, az0 + P.INSERT_M3_L / 2 - 0.5), P.INSERT_M3_D / 2, P.INSERT_M3_L + 1)
    c -= vent_slots([(P.TRAY_Y + 3, cz0 + 5, yb0 - 9, cz1 - 5)], D - 1, X_R + 1, axis="x", along="u")   # between the board and the card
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
    return [(P.PSU_Y0 + v, S + P.PSU_W - u) for u, v in [(u, P.PSU_H - y) for u, y in PSU_HOLES_UV]]


def psu_bracket():
    """5 mm printed plate in the rear panel's lower-left corner: 4 x 6-32 into
    the PSU, 6 x M5 (countersunk) into the rear-left post, the rear bottom rail
    and the PSU rail. The panel tiles come off without touching it."""
    b = clip(box(D, Y_L - 1, -P.FLOOR_PLATE_T, X_R, REAR_SEAM[0], REAR_LEFT_Z[0]))
    if P.TRAY_POST_REAR_X + S < D - 0.05:                                   # boss onto the PSU rail, if it stands back from x 430
        b += box(P.TRAY_POST_REAR_X + S, 25.0, P.PSU_RAIL_Z + 1, D + 0.01, 105.0, P.PSU_RAIL_Z + S - 1)
    opening = box(D - 3, P.PSU_Y0 + 4, S + 4, X_R + 1, P.PSU_Y0 + P.PSU_H - 4, S + P.PSU_W - 4)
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
