"""One universal fan bracket for every fan.

Bracket: a 190 x 136 x 5 mm plate (PETG-CF) lying flat on two 2020 members
whose faces are 150 mm apart (slot centres 170 mm apart). ONE end SLIDES INTO
the aluminium: a flange over the member's far face with a tongue that slides
into that face's slot. The OTHER end is screwed (M5 button head into a
drop-in T-nut, head in a counterbore, slotted hole for the 2 mm slide). So
only the reachable end needs a tool. Both fan patterns (124.5 mm for 140
fans, 105 mm for 120 fans); fans are fixed to the bracket at the bench.

  top (2)       on the top faces of the rails, in pockets under the continuous
                top plate: slides in at the tray rail, screwed at the right top
                rail; fan below (top cover + top plate off)
  floor (2)     under the bottom faces, in pockets on top of the continuous
                floor plate: slides in at the tray rail, screwed at the right
                bottom rail; fan above (tip the case, bottom plate + floor plate off)
  front (3)     on the rear faces: slides in at the front bar, screwed at the
                right front post; fan behind (from the window side)
  radiator (3)  on the OUTER faces of the front-left post and the left bar (in
                the left panel's hollow): slides in at the left bar, screwed at
                the front-left post; radiator just inside the frame, fans on its
                inner side; radiator screws through the bracket (left panel off)

Mesh panels: see cad/meshpanel.py (they belong to the covers).
"""

from build123d import Location, Plane, Pos

from . import params as P
from .shell import FAN_YC, FLOOR_TOP_FAN_XC, H, MESH, S, W, box, cyl, one

# --- bracket -----------------------------------------------------------------------
BR_L, BR_W, BR_T = 190.0, 136.0, 5.0
BR_SLOT = 85.0               # screw end: M5 slot at +85 along the length
HOOK_T, HOOK_TONGUE, HOOK_DEPTH = 2.5, 2.0, P.PROFILE / 2   # slide-in end: flange thickness, tongue reach, slot centre depth
BR_OPEN = 64.0               # opening half-width (square 128)
BR_GUSSET = 97.0             # corner gussets where |x| + |y| >= this
H140, H120 = P.FAN140_HOLES / 2, P.FAN120_HOLES / 2
PIN = 4.6

FAN = P.FAN140
FAN_X0 = tuple(xc - FAN / 2 for xc in FLOOR_TOP_FAN_XC)           # x 130, 270
SPAN_MID_Y = (P.TRAY_Y - S / 2 + W - S / 2) / 2                   # y 185 (= FAN_YC)

# fan positions that follow from the brackets
TOP_FAN_Z0 = H - P.FAN140_T                                       # 445: fan below the bracket (z 470..475)
FLOOR_FAN_Z0 = 0.0                                                # fan above the bracket (z -5..0)
FRONT_FAN_X0 = S + BR_T                                           # 25: fan behind the bracket (x 20..25)
RAD_FAN_Y0 = P.RAD_Y0 + P.RAD_T                                   # 27: fans on the radiator's inner face
RAD_PITCH = (P.RAD_L - 3 * 120) / 2 + 120
FRONT_ZC = [P.PROFILE + 5 + i * FAN + FAN / 2 for i in range(3)]  # 95, 235, 375
RAD_ZC = [P.RAD_Z0 + 60 + i * RAD_PITCH for i in range(3)]


def universal_bracket():
    """Local frame: length along x (centred), width along y, plate z 0..BR_T,
    the aluminium members on the -z side. Slide-in end at -x, screw end at +x."""
    from build123d import Polyline, extrude, make_face
    p = box(-BR_L / 2, -BR_W / 2, 0, BR_L / 2, BR_W / 2, BR_T)
    # opening: 128 square minus the corner gussets (|x| + |y| >= 97)
    g = BR_GUSSET
    pts = [(BR_OPEN, -(g - BR_OPEN)), (BR_OPEN, g - BR_OPEN), (g - BR_OPEN, BR_OPEN), (-(g - BR_OPEN), BR_OPEN),
           (-BR_OPEN, g - BR_OPEN), (-BR_OPEN, -(g - BR_OPEN)), (-(g - BR_OPEN), -BR_OPEN), (g - BR_OPEN, -BR_OPEN)]
    p -= extrude(make_face(Polyline(*pts, close=True)), amount=BR_T + 2).moved(Location((0, 0, -1)))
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
    return p


def _place(part, origin, x_dir, z_dir):
    return Location(Plane(origin=origin, x_dir=x_dir, z_dir=z_dir)) * part


def bracket_placements():
    """(name, origin, local x direction (-x = slide-in end), local z (away from the members))."""
    out = []
    for i, x0 in enumerate(FAN_X0):
        xc = x0 + FAN / 2
        out.append((f"bracket_top_{i+1}", (xc, SPAN_MID_Y, H), (0, 1, 0), (0, 0, 1)))
        out.append((f"bracket_floor_{i+1}", (xc, SPAN_MID_Y, 0.0), (0, 1, 0), (0, 0, -1)))
    for i, zc in enumerate(FRONT_ZC):
        out.append((f"bracket_front_{i+1}", (S, SPAN_MID_Y, zc), (0, 1, 0), (1, 0, 0)))
    rad_xc = (S / 2 + P.LEFT_BAR_X + S / 2) / 2                   # 95
    for i, zc in enumerate(RAD_ZC):
        out.append((f"bracket_rad_{i+1}", (rad_xc, 0.0, zc), (-1, 0, 0), (0, -1, 0)))
    return out


def brackets():
    b = universal_bracket()
    out = {}
    for name, o, xd, zd in bracket_placements():
        out.update(one(name, _place(b, o, xd, zd)))
    return out


def bracket_footprints(kind, clear=0.3):
    """Bounding boxes (incl. the slide-in flange) that plates / panels must give up."""
    res = []
    b = universal_bracket()
    for name, o, xd, zd in bracket_placements():
        if not name.startswith(f"bracket_{kind}"):
            continue
        bb = _place(b, o, xd, zd).bounding_box()
        res.append(box(bb.min.X - clear, bb.min.Y - clear, bb.min.Z - clear, bb.max.X + clear, bb.max.Y + clear, bb.max.Z + clear))
    return res
