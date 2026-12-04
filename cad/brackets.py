"""Fan brackets: the side variant (top / floor) and the hat variant (front / radiator).

Bracket: a 190 x 136 x 5 mm plate (PETG-CF) lying flat on two 2020 members
whose faces are 150 mm apart (slot centres 170 mm apart). ONE end SLIDES INTO
the aluminium: a flange over the member's far face with a tongue that slides
into that face's slot. The OTHER end is screwed (M5 button head into a
drop-in T-nut, head in a counterbore, slotted hole for the 2 mm slide). So
only the reachable end needs a tool. Both fan patterns (124.5 mm for 140
fans, 105 mm for 120 fans); fans are fixed to the bracket at the bench.

  top (2)       SIDE variant (side_bracket): screwed on the top face of the
                tray rail, hooked into the INNER side slot of the right top
                rail, so it stays inside the frame (y 90..260); in pockets
                under the top plate; fan below (top cover + top plate off)
  floor (2)     SIDE variant, under the bottom faces: screwed at the tray rail
                (M5 from below), hooked into the right bottom rail's inner
                slot; the floor tiles leave the bracket area open, so with the
                bottom plate off: loosen one M5, slide 2 mm, lower it out
  front (3)     HAT variant (front_bracket): same flanges on the rear faces,
                slides in at the front bar, screwed at the right front post;
                the fan plate sits forward between the two members, flush with
                the frame's front, fan behind it (x 5..30). One piece, printed
                fan plate down, supports under the flanges
  radiator (3)  the hat bracket in a narrower variant (119.6 mm, so three
                fit the radiator's 120 mm fan pitch; 105 mm pattern only, a
                rounded-square opening over the fins). At the left bar it hooks
                like the side variant: its side wall on the bar's NEAR face with a
                tongue into that face's slot, so it never covers the bar (the bar's
                rear face carries the rail above the PSU); flange on the front-left
                post's inner face (M5 from inside); plate flush with the frame's
                outer left face; radiator behind the plates (y 5..32), fans on
                its inner side, radiator screws through the plates (heads in the
                left panel's hollow). The outer faces of the post and the bar stay
                free for the left panel's screws. The radiator comes out to the
                inside (front fan brackets and GPU out first)

All dust meshes are printed into their parts (front plate, bottom plate, top
cover); there are no loose mesh inlays.
"""

from build123d import Location, Plane, Pos

from . import params as P
from .shell import FAN_YC, FLOOR_FAN_XC, H, S, SIDE_FAN_SHIFT, TOP_FAN_XC, W, box, cyl, one

# --- bracket -----------------------------------------------------------------------
BR_L, BR_W, BR_T = 190.0, 136.0, 5.0
BR_SLOT = 85.0               # screw end: M5 slot at +85 along the length
HOOK_T, HOOK_TONGUE, HOOK_DEPTH = 2.5, 2.0, P.PROFILE / 2   # slide-in end: flange thickness, tongue reach, slot centre depth
BR_OPEN = 64.0               # round opening radius (d 128)
BR_CORNER, BR_EDGE = 4.0, 1.0   # chamfers: vertical outer corners, outer top edges
H140, H120 = P.FAN140_HOLES / 2, P.FAN120_HOLES / 2
PIN = 4.6

FAN = P.FAN140
TOP_FAN_X0 = tuple(xc - FAN / 2 for xc in TOP_FAN_XC)             # x 130, 270
FLOOR_FAN_X0 = tuple(xc - FAN / 2 for xc in FLOOR_FAN_XC)         # x 115, 255
SPAN_MID_Y = (P.TRAY_Y - S / 2 + W - S / 2) / 2                   # y 185 (= FAN_YC)

# fan positions that follow from the brackets
TOP_FAN_Z0 = H - P.FAN140_T                                       # 445: fan below the bracket (z 470..475)
FLOOR_FAN_Z0 = 0.0                                                # fan above the bracket (z -5..0)
FRONT_FAN_X0 = BR_T                                               # 5: fan behind the front bracket's recessed plate (x 0..5)
RAD_FAN_Y0 = P.RAD_Y0 + P.RAD_T                                   # 27: fans on the radiator's inner face
RAD_PITCH = P.RAD_FAN_PITCH                                       # fans side by side over the core (be quiet! drawing)
RAD_BR_W = RAD_PITCH - 0.4                                        # radiator brackets: narrower, so 3 fit the 120 pitch
FRONT_ZC = [P.PROFILE + 5 + i * FAN + FAN / 2 for i in range(3)]  # 95, 235, 375
RAD_ZC = [P.RAD_Z0 + P.RAD_TANK_TUBE + 60 + i * RAD_PITCH for i in range(3)]


def universal_bracket():
    """Local frame: length along x (centred), width along y, plate z 0..BR_T,
    the aluminium members on the -z side. Slide-in end at -x, screw end at +x."""
    from build123d import chamfer
    p = box(-BR_L / 2, -BR_W / 2, 0, BR_L / 2, BR_W / 2, BR_T)
    # round opening (d 128), outer corners chamfered
    p -= cyl("z", (0, 0, BR_T / 2), BR_OPEN, BR_T + 2)
    p = chamfer([e for e in p.edges() if abs(abs(e.center().X) - BR_L / 2) < 1e-3 and abs(abs(e.center().Y) - BR_W / 2) < 1e-3], BR_CORNER)
    for hh in (H140, H120):                                       # both fan patterns
        for sx in (-1, 1):
            for sy in (-1, 1):
                p -= cyl("z", (sx * hh, sy * hh, BR_T / 2), PIN / 2, BR_T + 2)
    # slide-in end: flange down over the member's far face, tongue into its slot
    x0 = -BR_L / 2
    tz = -HOOK_DEPTH
    p += box(x0 - HOOK_T, -BR_W / 2 + 10, tz - 2.7, x0, BR_W / 2 - 10, BR_T)
    p += box(x0, -BR_W / 2 + 10, tz - 2.7, x0 + HOOK_TONGUE, BR_W / 2 - 10, tz + 2.7)
    # screw end: slotted M5 (+-2 mm along the length) with a counterbore for the head
    x = BR_SLOT
    p -= box(x - 2, -P.M5_CLEAR / 2, -1, x + 2, P.M5_CLEAR / 2, BR_T + 1)
    p -= box(x - 2, -5.25, BR_T - 3, x + 2, 5.25, BR_T + 1)
    for dx in (-2, 2):
        p -= cyl("z", (x + dx, 0, BR_T / 2), P.M5_CLEAR / 2, BR_T + 2)
        p -= cyl("z", (x + dx, 0, BR_T - 1.5 + 0.01), 5.25, 3.0)
    # outer top edges (incl. the flange) chamfered
    def outer(e):
        c = e.center()
        return abs(c.Z - BR_T) < 1e-3 and (abs(c.Y) > BR_W / 2 - 0.1 or abs(c.X) > BR_L / 2 - 0.1
                                           or (abs(c.X) > BR_L / 2 - BR_CORNER - 0.1 and abs(c.Y) > BR_W / 2 - BR_CORNER - 0.1))
    return chamfer([e for e in p.edges() if outer(e)], BR_EDGE)


# front bracket: hat profile. Same flanges / tongue / screw slot on the rear
# faces of the front bar and right post as the universal bracket, but the fan
# plate sits forward between the two members, flush with the frame's front
# (local z -S .. -S + BR_T), so the fan moves 20 mm forward (x 5..30).
FB_GAP_SLIDE, FB_GAP = 2.3, 0.3          # to the front bar's inner face (2 mm slide travel) / to the post's
FB_WALL_BAR, FB_WALL_POST = 2.4, 4.0     # side walls: as thick as the 150 mm gap allows around the 140 fan
MEMBER_IN = BR_SLOT - P.PROFILE / 2      # 75: members' inner faces at local x -75 / +75


def front_bracket(width=BR_W, radiator=False):
    """Local frame as universal_bracket (members on -z, their rear faces at z 0).
    radiator: the 120-pitch variant (119.6 wide, 105 mm pattern only, the opening
    a rounded square over the radiator's fins, solid round the screw holes). Its
    slide-in end hooks like side_bracket: the bar-side wall lies on the bar's near
    face with a tongue into that face's slot (no flange over the bar), and the
    2 mm slide room is at the post side."""
    from build123d import chamfer
    m = MEMBER_IN
    gb, gp = (FB_GAP, FB_GAP_SLIDE) if radiator else (FB_GAP_SLIDE, FB_GAP)   # slide room at the post / at the bar
    xb0, xb1 = -m + gb, -m + gb + FB_WALL_BAR                           # bar-side wall
    xp1, xp0 = m - gp, m - gp - FB_WALL_POST                             # post-side wall
    w = width / 2
    p = box(xp0, -w, 0, BR_L / 2, w, BR_T)                                          # flange on the post's rear face
    if not radiator:
        p += box(-BR_L / 2, -w, 0, xb1, w, BR_T)                                    # flange on the bar's rear face
    p = chamfer([e for e in p.edges() if abs(abs(e.center().X) - BR_L / 2) < 1e-3 and abs(abs(e.center().Y) - w) < 1e-3], BR_CORNER)
    p += box(xb0, -w, -S, xb1, w, BR_T) + box(xp0, -w, -S, xp1, w, BR_T)              # side walls along the members' inner faces
    p += box(xb0, -w, -S, xp1, w, -S + BR_T)                                        # fan plate, front flush with the frame
    if radiator:
        p -= cyl("z", (0, 0, -S + BR_T / 2), 59.0, BR_T + 2) & box(-56, -w + 4, -S - 1, 56, w - 4, -S + BR_T + 1)
    else:
        p -= cyl("z", (0, 0, -S + BR_T / 2), BR_OPEN, BR_T + 2)
    for hh in ((H120,) if radiator else (H140, H120)):
        for sx in (-1, 1):
            for sy in (-1, 1):
                p -= cyl("z", (sx * hh, sy * hh, -S + BR_T / 2), PIN / 2, BR_T + 2)
    x0, tz = -BR_L / 2, -HOOK_DEPTH
    if radiator:                                                                    # slide-in end, as side_bracket: tongue
        p += box(-m - HOOK_TONGUE, -w + 10, tz - 2.7, xb0 + 0.01, w - 10, tz + 2.7)  # from the wall into the bar's near-face slot
    else:                                                                           # slide-in end, as universal_bracket
        p += box(x0 - HOOK_T, -w + 10, tz - 2.7, x0, w - 10, BR_T)
        p += box(x0, -w + 10, tz - 2.7, x0 + HOOK_TONGUE, w - 10, tz + 2.7)
    x = BR_SLOT                                                                     # screw end
    p -= box(x - 2, -P.M5_CLEAR / 2, -1, x + 2, P.M5_CLEAR / 2, BR_T + 1)
    p -= box(x - 2, -5.25, BR_T - 3, x + 2, 5.25, BR_T + 1)
    for dx in (-2, 2):
        p -= cyl("z", (x + dx, 0, BR_T / 2), P.M5_CLEAR / 2, BR_T + 2)
        p -= cyl("z", (x + dx, 0, BR_T - 1.5 + 0.01), 5.25, 3.0)
    return p


def side_bracket():
    """Local frame as universal_bracket (members on -z). Screw end at -x on
    member A (slotted M5 at -85, plate to A's far face at -95); the hook end at
    +x hangs on member B's NEAR face (x +75): flange on the span side, tongue
    into B's inner side slot. The plate never covers B, so the bracket ends at
    the side rail's inner face instead of the frame's outside."""
    from build123d import chamfer
    m, f, ht = MEMBER_IN, SIDE_FAN_SHIFT, 2.0          # fan centre 2.3 mm toward B (room for the slide), 2 mm flange
    p = box(-BR_L / 2, -BR_W / 2, 0, m, BR_W / 2, BR_T)
    p -= cyl("z", (f, 0, BR_T / 2), BR_OPEN, BR_T + 2)
    p = chamfer([e for e in p.edges() if (abs(e.center().X + BR_L / 2) < 1e-3 or abs(e.center().X - m) < 1e-3)
                 and abs(abs(e.center().Y) - BR_W / 2) < 1e-3], BR_CORNER)
    for hh in (H140, H120):
        for sx in (-1, 1):
            for sy in (-1, 1):
                p -= cyl("z", (f + sx * hh, sy * hh, BR_T / 2), PIN / 2, BR_T + 2)
    tz = -HOOK_DEPTH                                                  # hook on B's near face
    p += box(m - ht, -BR_W / 2 + 10, tz - 2.7, m, BR_W / 2 - 10, BR_T)
    p += box(m, -BR_W / 2 + 10, tz - 2.7, m + HOOK_TONGUE, BR_W / 2 - 10, tz + 2.7)
    x = -BR_SLOT                                                      # screw end (as universal, mirrored)
    p -= box(x - 2, -P.M5_CLEAR / 2, -1, x + 2, P.M5_CLEAR / 2, BR_T + 1)
    p -= box(x - 2, -5.25, BR_T - 3, x + 2, 5.25, BR_T + 1)
    for dx in (-2, 2):
        p -= cyl("z", (x + dx, 0, BR_T / 2), P.M5_CLEAR / 2, BR_T + 2)
        p -= cyl("z", (x + dx, 0, BR_T - 1.5 + 0.01), 5.25, 3.0)
    def outer(e):
        c = e.center()
        return abs(c.Z - BR_T) < 1e-3 and (abs(c.Y) > BR_W / 2 - 0.1 or c.X < -BR_L / 2 + 0.1 or c.X > m - 0.1)
    p = chamfer([e for e in p.edges() if outer(e)], BR_EDGE)
    return p


def bracket_shape(name):
    if name.startswith("bracket_rad"):
        return front_bracket(RAD_BR_W, radiator=True)
    if name.startswith("bracket_front"):
        return front_bracket()
    if name.startswith(("bracket_top", "bracket_floor")):
        return side_bracket()
    return universal_bracket()


def _place(part, origin, x_dir, z_dir):
    return Location(Plane(origin=origin, x_dir=x_dir, z_dir=z_dir)) * part


def bracket_placements():
    """(name, origin, local x direction (-x = slide-in end), local z (away from the members))."""
    out = []
    for i, xc in enumerate(TOP_FAN_XC):
        out.append((f"bracket_top_{i+1}", (xc, SPAN_MID_Y, H), (0, 1, 0), (0, 0, 1)))
    for i, xc in enumerate(FLOOR_FAN_XC):
        out.append((f"bracket_floor_{i+1}", (xc, SPAN_MID_Y, 0.0), (0, 1, 0), (0, 0, -1)))
    for i, zc in enumerate(FRONT_ZC):
        out.append((f"bracket_front_{i+1}", (S, SPAN_MID_Y, zc), (0, 1, 0), (1, 0, 0)))
    rad_xc = (S / 2 + P.LEFT_BAR_X + S / 2) / 2                   # 95
    for i, zc in enumerate(RAD_ZC):                               # hat: flanges on the members' inner faces (y 20)
        out.append((f"bracket_rad_{i+1}", (rad_xc, S, zc), (-1, 0, 0), (0, 1, 0)))
    return out


def brackets():
    shapes = {}
    out = {}
    for name, o, xd, zd in bracket_placements():
        kind = name.rsplit("_", 1)[0]
        if kind not in shapes:
            shapes[kind] = bracket_shape(name)
        out.update(one(name, _place(shapes[kind], o, xd, zd)))
    return out


def bracket_footprints(kind, clear=0.3):
    """Bounding boxes (incl. the slide-in flange) that plates / panels must give up."""
    res = []
    for name, o, xd, zd in bracket_placements():
        if not name.startswith(f"bracket_{kind}"):
            continue
        bb = _place(bracket_shape(name), o, xd, zd).bounding_box()
        res.append(box(bb.min.X - clear, bb.min.Y - clear, bb.min.Z - clear, bb.max.X + clear, bb.max.Y + clear, bb.max.Z + clear))
    return res
