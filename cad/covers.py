"""Front cover designs: the exchangeable cover in front of the front plate.

The cover is the front 20 mm of the hull (exterior.cover_zone): a flat slab
with chamfered corners, held by magnet pairs in the edge running back round
the front plate (exterior.cover_mag_pairs), printed face down in 6 glued
tiles. Every design shares:

- the mount: the edge running back round the front plate, its magnets
- the tiles: seams at FRONT_SPLIT_Z (z 165 / 305) and SEAM_Y (middle of the
  width); every design needs glue faces there behind its face
- the power button's position and mechanics (exterior: button_centre(), the
  x stack, everything on the plate)

A design (CoverDesign) supplies:
  face(zone)    -> the cover zone with the design cut / added, before the mount
  finish(cover) -> cuts made after the mount and the button island (e.g.
                   grooves that also run over the edge)
  button        -> its ButtonShape (exterior): plunger and island outlines,
                   flange growth, island depth, retainer screws, lit windows
                   (lit parts inside the BUTTON_W x BUTTON_Z envelope)
  tiles         -> optional: the 6 tiles' (y, z) outlines, its own seams
                   (e.g. through the pattern's webs); default the straight
                   cuts at SEAM_Y and FRONT_SPLIT_Z
The island is added after face(), so a face may cut through its spot.

FRONT_COVER picks the design built into the case (STLs, BOM, report checks),
SHOWN_COVER the one ticked in the Blender scene; cad/assembly.py exports the
others for the Blender scene and compares them all in the report ("Front cover
designs").
"""

import math
from collections import namedtuple
from functools import lru_cache, reduce

from build123d import Compound, Kind, Polyline, Pos, Rot, extrude, loft, make_face, offset

from . import params as P
from .exterior import (
    BUTTON_W, BUTTON_Z, CH_BL, CH_BR, CH_TL, CH_TR, COVER_BACK, FIN_DEPTH, FRONT_SPLIT_Z,
    GUIDE_CLEAR, ISLAND_W, MAG_POS, MAGNET, PLATE_GAP, PLATE_GAP_BOTTOM, PLUNGER_H, PLUNGER_W, RIM_LEAD_IN, RIM_RELIEF, SLIM_BUTTON, X_RETAINER, Z_BOT, Z_TOP, ButtonShape,
    _chamfered, button_centre, button_cover_cuts, button_light, button_plunger, button_retainer, chamfered_outline, cover_mag_pairs,
    cover_zone, fins, hull, light, slot_outline,
)
from .shell import H, W, X_F, Y_L, Y_R, box, cyl, one, split

CoverDesign = namedtuple("CoverDesign", "face finish button tiles", defaults=(None,))
FRONT_COVER = "cubes"         # the design built into the case (COVER_DESIGNS): STLs, BOM, report checks
SHOWN_COVER = "cubes"         # the design ticked in the Blender scene (and so in the README renders)

SEAM_Y = (Y_L + Y_R) / 2      # the tiles' vertical seam (y 139)
COVER_FRAME = 4.0             # frame width at the front face
COVER_FRAME_BACK = 6.0        # frame width at the back (subtle taper)
X0, X1 = X_F - 5, X_F + FIN_DEPTH + 5   # pattern cutters run through the whole depth
SEAM_GROOVE = 1.0             # 90° V-groove (2 wide, 1 deep) across the cover at its seams
SEAM_W = 6.0                  # solid band over each seam in the patterned designs (glue faces, 3 mm each side)


def _seam_groove(z, front=True):
    """V-groove cutter around the cover's front and side faces at height z
    (front=False: the side faces only)."""
    g = SEAM_GROOVE
    def prism(pts, d, amount):
        return extrude(make_face(Polyline(*pts, close=True)), amount=amount, dir=d)
    c = None
    if front:
        c = prism([(X_F - g, Y_L - 5, z - 2 * g), (X_F + g, Y_L - 5, z), (X_F - g, Y_L - 5, z + 2 * g)], (0, 1, 0), Y_R - Y_L + 10)
    for y, sgn in ((Y_L, 1), (Y_R, -1)):
        side = prism([(X_F - 5, y - sgn * g, z - 2 * g), (X_F - 5, y + sgn * g, z), (X_F - 5, y - sgn * g, z + 2 * g)], (1, 0, 0), -X_F + 10)
        c = side if c is None else c + side
    return c


def _groove_line(p0, p1):
    """V-groove cutter on the cover's front face along the line p0 -> p1 ((y, z))."""
    g = SEAM_GROOVE
    (ya, za), (yb, zb) = p0, p1
    length = math.hypot(yb - ya, zb - za)
    tri = make_face(Polyline((X_F - g, -2 * g), (X_F + g, 0.0), (X_F - g, 2 * g), close=True))   # (x, across) sketch
    prism = Pos(0, 0, -length / 2) * extrude(tri, amount=length)                                  # along z, centred
    ang = math.degrees(math.atan2(zb - za, yb - ya)) - 90.0
    return Pos(0, (ya + yb) / 2, (za + zb) / 2) * (Rot(X=ang) * prism)


@lru_cache(maxsize=1)
def cover_opening():
    """Tapered opening inside the cover's frame (COVER_FRAME at the face,
    COVER_FRAME_BACK at the back): every pattern is clipped to it."""
    outline = make_face(Polyline(*_chamfered(Y_L, Z_BOT, Y_R, Z_TOP, CH_BL, CH_BR, CH_TR, CH_TL), close=True))

    def at_x(face, x):                       # (y, z) sketch -> plane x = const
        return Pos(x, 0, 0) * (Rot(Z=90) * Rot(X=90) * face)

    f_front = offset(outline, amount=-COVER_FRAME)
    f_back = offset(outline, amount=-COVER_FRAME_BACK)
    inner = loft([at_x(f_front, X_F), at_x(f_back, X_F + FIN_DEPTH + 2)])
    inner += Pos(X_F - 10, 0, 0) * (Rot(Z=90) * Rot(X=90) * extrude(f_front, amount=10))
    return inner


def _opening_poly(d):
    """The cover's outline (y, z) inset by d, as a convex polygon."""
    c = [ch - d * (2 - 2 ** 0.5) for ch in (CH_BL, CH_BR, CH_TR, CH_TL)]
    return _chamfered(Y_L + d, Z_BOT + d, Y_R - d, Z_TOP - d, *c)


def _inside(poly, pts):
    """All points inside the convex polygon (counter-clockwise)?"""
    n = len(poly)
    for i in range(n):
        (ax, ay), (bx, by) = poly[i], poly[(i + 1) % n]
        if any((bx - ax) * (py - ay) - (by - ay) * (px - ax) < 0 for px, py in pts):
            return False
    return True


def _yz_prism(face, x0=X0, x1=X1):
    """(y, z) sketch face -> prism along x from x0 to x1."""
    return Pos(x0, 0, 0) * (Rot(Z=90) * Rot(X=90) * extrude(face, amount=x1 - x0))


def _union(parts):
    """Disjoint cutter solids as one compound: a single boolean instead of fusing them one by one."""
    return Compound(children=list(parts))


def _rect(y0, z0, y1, z1):
    return make_face(Polyline((y0, z0), (y1, z0), (y1, z1), (y0, z1), close=True))


def _clip_cells(faces, w=SEAM_W, min_area=2.0, min_size=0.0, y_band=True, z_band=True):
    """(y, z) cutter faces -> one compound of prisms along x, clipped in 2D to
    the frame opening (COVER_FRAME, straight through) with the seam bands left
    solid (y_band / z_band False: no band over SEAM_Y / the z seams, for a
    design with seams of its own). Only the faces that cross the frame or a band get a 2D boolean.
    Pieces smaller than min_area, or thinner than min_size across their
    bounding box, are dropped (no slivers)."""
    poly = _opening_poly(COVER_FRAME)
    frame = make_face(Polyline(*poly, close=True))
    bands = ([(SEAM_Y - w / 2, Z_BOT - 10, SEAM_Y + w / 2, Z_TOP + 10)] if y_band else []) + \
            ([(Y_L - 10, z - w / 2, Y_R + 10, z + w / 2) for z in FRONT_SPLIT_Z] if z_band else [])
    out = []
    for f in faces:
        if not _inside(poly, [(v.X, v.Y) for v in f.vertices()]):
            f = f & frame
        bb = f.bounding_box() if f is not None else None
        for b in bands:
            if bb is not None and not _clear(b, bb.min.X, bb.min.Y, bb.max.X, bb.max.Y):
                f = f - _rect(*b)
                bb = f.bounding_box() if f is not None and f.faces() else None
        if f is None:
            continue
        for q in f.faces():
            qb = q.bounding_box().size
            if q.area > min_area and min(qb.X, qb.Y) >= min_size:
                out.append(_yz_prism(q))
    return _union(out)


def _island_box(shape, m=3.0):
    """(y0, z0, y1, z1) of the design's button island grown by m: patterns of cells stop short of it."""
    b = shape.island(m).bounding_box()
    return b.min.X, b.min.Y, b.max.X, b.max.Y


def _clear(bb, y0, z0, y1, z1):
    """Rectangle (y0, z0, y1, z1) clear of the box bb?"""
    return y1 <= bb[0] or y0 >= bb[2] or z1 <= bb[1] or z0 >= bb[3]


def _tiles_from(left, lowers):
    """The 6 tiles' (y, z) outlines in split() order (left bottom, middle,
    top, then right): `left` = the region left of the vertical seam,
    `lowers` = the regions below each z seam (bottom to top)."""
    big = _rect(Y_L - 60, Z_BOT - 60, Y_R + 60, Z_TOP + 60)
    bands = [lowers[0], lowers[1] - lowers[0], big - lowers[1]]
    right = big - left
    return [left & b for b in bands] + [right & b for b in bands]


def _grooved_seams(cover):
    for z in FRONT_SPLIT_Z:
        cover -= _seam_groove(z)
    return cover - _groove_line((SEAM_Y, Z_BOT - 5), (SEAM_Y, Z_TOP + 5))


# --- fins: the MODCASE HYPER-style front ---------------------------------------
RIB_Z = (165.0, 305.0)        # hidden ribs at the back of the fins: between the front fans (openings end 161 / 301, start 169 / 309)
RIB_T = 5.0                   # rib / magnet pad thickness at the middle of a fin gap (10 x 3 magnet: 1.8 mm behind)
FIN_T = 3.0                   # thin blades, like the MODCASE HYPER front
FIN_SLOT = (P.CASE_W - 8.0 - 17 * FIN_T) / 18   # 17 blades, 18 gaps filling the frame opening
FIN_INSET = 0.0               # blade fronts flush with the frame face: the cover prints face down, flat on the bed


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


def _fins_face(zone):
    """Vertical blades over the whole cover, open to the back (the dust mesh
    over the fans or the dark solid plate shows behind every gap). Hidden back
    ribs tie the blades at the tile seams (glue faces); the y seam lies inside
    the middle blade; the button's island is a slim bar round the blade at
    BUTTON_YC."""
    assert min(abs(g1 + FIN_T / 2 - button_centre()[0]) for _, g1 in _fin_gaps()) < 1e-6, "no blade at BUTTON_YC"
    cover = zone
    inner = cover_opening()
    field = fins("x", Y_L + COVER_FRAME, Y_R - COVER_FRAME, Z_BOT - 10, Z_TOP + 10, X_F - 5, X_F + FIN_DEPTH + 5,
                 slot=FIN_SLOT, pitch=FIN_SLOT + FIN_T, along="v")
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


# --- hex: the hex grille of the faceted-cyber style mockup ---------------------
# Flat-top cells (so they stack straight up), on a grid with a cell on the
# button and mirror-symmetric about the cover's centre, so all borders show the
# same partial cells: 6 columns from the button to the middle of the width, 23
# half rows from the button to the middle of the height. That makes the zones
# (cell + half the web round it) HEX_STRETCH as wide as regular hexagons
# (about 2 % narrower); the webs stay HEX_WEB all round.
HEX_WEB = 2.5
HEX_COL = (SEAM_Y - button_centre()[0]) / 6                                   # column to column (y); every other column half a row up
HEX_PITCH = 2 * (button_centre()[1] - (Z_BOT + Z_TOP) / 2) / 23               # cell to cell up a column (z)
HEX_R = HEX_PITCH / 3 ** 0.5                                                  # a regular zone's corner radius
HEX_STRETCH = HEX_COL / (1.5 * HEX_R)


def _hex_zone(y, z):
    """The zone of the cell centred at (y, z): a flat-top hexagon HEX_PITCH tall."""
    rs, h = HEX_R * HEX_STRETCH, HEX_PITCH / 2
    return make_face(Polyline((y + rs, z), (y + rs / 2, z + h), (y - rs / 2, z + h), (y - rs, z), (y - rs / 2, z - h),
                              (y + rs / 2, z - h), close=True))


def _hex_cell(y, z, g=0.0):
    """The hole of the cell centred at (y, z) (its zone less half a web), grown by g."""
    return offset(_hex_zone(y, z), amount=g - HEX_WEB / 2, kind=Kind.INTERSECTION).face()


def _hex_column(g):
    """The zones of the button's cell and of the two window cells above and
    below it as one outline, grown by g."""
    yf, zc = button_centre()
    rs, h = HEX_R * HEX_STRETCH, HEX_PITCH / 2
    right = []
    for dz in (-HEX_PITCH, 0.0, HEX_PITCH):                    # up the right side: bottom corner, side corner, top corner
        right += [(rs / 2, dz - h), (rs, dz)]
    right.append((rs / 2, HEX_PITCH + h))
    pts = [(yf + y, zc + z) for y, z in right] + [(yf - y, zc + z) for y, z in reversed(right)]
    return offset(make_face(Polyline(*pts, close=True)), amount=g, kind=Kind.INTERSECTION).face()


# The button is one cell of the grid: a black hex plunger (its guide is exactly
# a cell), the cells above and below are lit windows over the two LEDs. The
# retainer is a black bar glued into the cover's back over that column of
# three cells (onto the windows' backs and the webs), with holes for the LEDs'
# light and the tail; the windows end at its front. No screws, so every cell
# round the button stays open.
HEX_BUTTON = ButtonShape(
    plunger=lambda g: _hex_cell(*button_centre(), g - GUIDE_CLEAR),
    island=lambda g: _hex_column(g + HEX_WEB / 2 - 0.5),   # 0.5 mm inside the webs round the column: adds nothing visible
    grow=1.0,                                     # 1 mm flange: 1.5 mm walls to the neighbouring cells
    screws=(),
    windows=tuple((lambda dz: lambda g: _hex_cell(button_centre()[0], button_centre()[1] + dz, g - 0.05))(dz)
                  for dz in (HEX_PITCH, -HEX_PITCH)))


def _hex_centres():
    """(i, j, y, z) of every cell on and round the cover (column i, row j)."""
    yf, zc = button_centre()
    for i in range(-int((yf - Y_L) / HEX_COL) - 3, int((Y_R - yf) / HEX_COL) + 4):
        for j in range(int((Z_BOT - zc) / HEX_PITCH) - 3, int((Z_TOP - zc) / HEX_PITCH) + 4):
            yield i, j, yf + i * HEX_COL, zc + j * HEX_PITCH + (HEX_PITCH / 2 if i % 2 else 0.0)


def _hex_tiles():
    """Seams along the middle of the webs (every cell's zone belongs to one
    tile). The vertical seam winds up the centre column, round each cell's
    right and left side in turn (across the flats between them), so it stays
    on the middle; each z seam runs over the top of the highest cell below it
    in every column. Glue faces: half a web (1.25 mm) each side."""
    yf, _ = button_centre()
    rs, h = HEX_R * HEX_STRETCH, HEX_PITCH / 2
    cells = list(_hex_centres())
    i0 = round((SEAM_Y - yf) / HEX_COL)
    path = []
    for n, (_, _, y, z) in enumerate(sorted((c for c in cells if c[0] == i0), key=lambda c: c[3])):
        side = 1 if n % 2 == 0 else -1
        path += [(y + side * rs / 2, z - h), (y + side * rs, z), (y + side * rs / 2, z + h)]
    left = make_face(Polyline(*path, (Y_L - 60, path[-1][1]), (Y_L - 60, path[0][1]), close=True))
    lowers = []
    for zseam in FRONT_SPLIT_Z:
        top = []
        for i in sorted({c[0] for c in cells}):
            y = yf + i * HEX_COL
            zt = max(c[3] for c in cells if c[0] == i and c[3] < zseam) + h      # top of the highest cell below the seam
            top += [(y - rs / 2, zt), (y + rs / 2, zt)]
        lowers.append(make_face(Polyline(*top, (top[-1][0], Z_BOT - 60), (top[0][0], Z_BOT - 60), close=True)))
    return _tiles_from(left, lowers)


def _hex_face(zone):
    """Every cell through, the button's cell left solid here (its guide makes
    it a cell again); cells at the frame cut off there."""
    cells = [_hex_cell(y, z) for i, j, y, z in _hex_centres() if (i, j) != (0, 0)
             and Y_L - HEX_COL < y < Y_R + HEX_COL and Z_BOT - HEX_PITCH < z < Z_TOP + HEX_PITCH]
    return zone - _clip_cells(cells, y_band=False, z_band=False)


# --- cubes: an all-open isometric cube pattern ---------------------------------
# Pointy-top hexagons (the cubes), each split into its top, left and right
# face by webs from the centre to three corners (a cube seen from above);
# every face is open, only the 2.5 mm webs remain. The grid has a cube on the
# button and is mirror-symmetric about the middle of the width: 5 half cubes
# from the button to it; the rows put the middle of the height halfway
# between two rows (13 half rows from the button), so the top and bottom
# borders cut the cubes alike. Cubes CUBE_RZ tall (half), 0.4 % taller than
# regular.
CUBE_WEB = 2.5
CUBE_HW = (SEAM_Y - button_centre()[0]) / 5                                   # half a cube's width
CUBE_ROW = 2 * (button_centre()[1] - (Z_BOT + Z_TOP) / 2) / 13                # row to row
CUBE_RZ = CUBE_ROW / 1.5                                                      # centre to top corner


def _cube_corners(y, z):
    """The corners at 30, 90, 150, 210, 270, 330° of the cube centred at (y, z)."""
    hw, r = CUBE_HW, CUBE_RZ
    return {a: (y + dy, z + dz) for a, (dy, dz) in
            {30: (hw, r / 2), 90: (0, r), 150: (-hw, r / 2), 210: (-hw, -r / 2), 270: (0, -r), 330: (hw, -r / 2)}.items()}


def _cube_faces(y, z):
    """The cube's top, left and right faces (rhombi, the webs' middles as edges)."""
    v, c = _cube_corners(y, z), (y, z)
    return [make_face(Polyline(c, v[30], v[90], v[150], close=True)),
            make_face(Polyline(c, v[150], v[210], v[270], close=True)),
            make_face(Polyline(c, v[270], v[330], v[30], close=True))]


def _cube_outline(y, z, g=0.0):
    v = _cube_corners(y, z)
    f = make_face(Polyline(*[v[a] for a in (30, 90, 150, 210, 270, 330)], close=True))
    return f if g == 0 else offset(f, amount=g, kind=Kind.INTERSECTION).face()


def _cube_centres():
    """(i, j, y, z) of every cube on and round the cover (row j)."""
    yf, zc = button_centre()
    for j in range(int((Z_BOT - zc) / CUBE_ROW) - 2, int((Z_TOP - zc) / CUBE_ROW) + 3):
        for i in range(-int((yf - Y_L) / (2 * CUBE_HW)) - 2, int((Y_R - yf) / (2 * CUBE_HW)) + 3):
            yield i, j, yf + 2 * i * CUBE_HW + (CUBE_HW if j % 2 else 0.0), zc + j * CUBE_ROW


def _cube_marks(g):
    """The button cube's three inner webs (a Y), to print black in its face."""
    yf, zc = button_centre()
    v, w = _cube_corners(yf, zc), CUBE_WEB / 2
    bars = []
    for a in (30, 150, 270):
        dy, dz = v[a][0] - yf, v[a][1] - zc
        L = math.hypot(dy, dz)
        ny, nz = -dz / L * w, dy / L * w
        bars.append(make_face(Polyline((yf + ny, zc + nz), (v[a][0] + ny, v[a][1] + nz), (v[a][0] - ny, v[a][1] - nz),
                                       (yf - ny, zc - nz), close=True)))
    return bars[0] + bars[1] + bars[2]


# The button is the whole cube on it, lit: the plunger is the cube (its guide
# exactly the cube's outline hole), its inner webs printed black in its
# face, so it glows as three faces. A 1 mm flange (1.5 mm walls to the
# neighbouring holes); the retainer is a cap (plug part in the back of the
# flange pocket, lid on the shortened walls, friction fit); a return spring
# round the tail (T05, 2026-11-30).
CUBE_BUTTON = ButtonShape(
    plunger=lambda g: _cube_outline(*button_centre(), g - CUBE_WEB / 2 - GUIDE_CLEAR),
    island=lambda g: _cube_outline(*button_centre(), g + CUBE_WEB / 2 - 0.25),
    grow=1.0,
    screws=(),
    marks=_cube_marks,
    plug=True,
    spring=True)


def _cubes_face(zone):
    """Every face open (less half a web round it), the button cube left solid
    here (its guide makes it a hole again); faces at the frame cut off there."""
    holes = []
    for i, j, y, z in _cube_centres():
        if (i, j) == (0, 0) or not (Y_L - 2 * CUBE_HW < y < Y_R + 2 * CUBE_HW):
            continue
        holes += [offset(f, amount=-CUBE_WEB / 2, kind=Kind.INTERSECTION).face() for f in _cube_faces(y, z)]
    return zone - _clip_cells(holes, min_area=15.0, min_size=3.0, y_band=False, z_band=False)


def _cubes_tiles():
    """Seams along the web middles: every face goes to the tile its centroid
    lies in (left of SEAM_Y or right; below z 165, 305 or above), so the
    seams zigzag along face edges near the straight cuts. The top faces of
    the cubes on the middle line go left and right in turn, so the vertical
    seam winds evenly round it. Glue faces: half a web (1.25 mm) each side."""
    groups = [[] for _ in range(6)]
    for _, j, y, z in _cube_centres():
        for f in _cube_faces(y, z):
            c = f.center()
            band = 0 if c.Y < FRONT_SPLIT_Z[0] else 1 if c.Y < FRONT_SPLIT_Z[1] else 2
            left = c.X < SEAM_Y - 1e-6 or (abs(c.X - SEAM_Y) <= 1e-6 and (j // 2) % 2 == 0)
            groups[(0 if left else 3) + band].append(f)
    return [reduce(lambda a, b: a + b, g) for g in groups]


# --- slots: the slanted slots of the top / bottom / side vents ----------------
# Rows: three per tile height (the z seams 140 mm apart), the 6 mm webs
# between rows centred on the z seams, so no slot is split across two tiles.
SLOT_PITCH = (15.5, (FRONT_SPLIT_Z[1] - FRONT_SPLIT_Z[0]) / 3)   # along y, along z (webs 5.5 / SEAM_W)
SLOT_W, SLOT_H, SLOT_SLANT = 10.0, SLOT_PITCH[1] - SEAM_W, 12.0  # parallelogram slot: width, height, lean over its height
SLOT_Z0 = FRONT_SPLIT_Z[0] + SLOT_PITCH[1] / 2                   # a row's centre
SLOT_ROW_B = round((button_centre()[1] - SLOT_Z0) / SLOT_PITCH[1])   # the button's row
SLOT_DZ = SLOT_Z0 + SLOT_ROW_B * SLOT_PITCH[1] - button_centre()[1]  # its centre relative to the button
# The button is one slot of the lattice (a lit slanted bar, its guide exactly a
# slot, SLOT_DZ off the button's centre to stay in its row). Its flange grows
# 2.3 mm so it still covers both LEDs where the slant moves the slot 4 mm off
# them; the island stays 0.5 mm inside the webs round it; the retainer is
# glued (no room for screws next to the flange pocket).
SLOT_BUTTON = ButtonShape(
    plunger=lambda g: _slot(g - GUIDE_CLEAR),
    island=lambda g: _slot(g + 4.8),
    grow=2.3,
    screws=())


def _slot(g):
    return slot_outline(SLOT_W, SLOT_H, SLOT_SLANT, SLOT_DZ)(g)


def _slots_face(zone):
    """One lattice of slanted slots over the whole face, rows between the z
    seams, a column on the button: slots at the frame and the middle seam band
    are cut off there (partial slots fill the edges), the button's slot is
    left solid here (its guide makes it a slot again)."""
    yf, _ = button_centre()
    pu, pv = SLOT_PITCH
    cells = []
    for j in range(int((Z_BOT - SLOT_Z0) / pv) - 2, int((Z_TOP - SLOT_Z0) / pv) + 3):
        for i in range(-int((yf - Y_L) / pu) - 3, int((Y_R - yf) / pu) + 3):
            if i == 0 and j == SLOT_ROW_B:
                continue
            u = yf + i * pu - (SLOT_W + SLOT_SLANT) / 2
            v = SLOT_Z0 + j * pv - SLOT_H / 2
            if u + SLOT_W + SLOT_SLANT < Y_L or u > Y_R or v + SLOT_H < Z_BOT or v > Z_TOP:
                continue
            cells.append(make_face(Polyline((u, v), (u + SLOT_W, v), (u + SLOT_W + SLOT_SLANT, v + SLOT_H),
                                            (u + SLOT_SLANT, v + SLOT_H), close=True)))
    return zone - _clip_cells(cells, min_area=20.0, min_size=4.0, y_band=False)


def _slots_seam():
    """The region left of the slots' vertical seam: a zigzag up the middle of
    the slanted web nearest the cover's centre in every row and across the
    middle of the row webs, so no slot is split (glue faces: half a web, about
    2.7 mm, each side)."""
    yf, _ = button_centre()
    pu, pv = SLOT_PITCH
    i = round((SEAM_Y - yf) / pu - 0.5)                       # the web column whose middle is nearest SEAM_Y
    yb = yf + i * pu + (pu - SLOT_SLANT) / 2                  # its middle at a row's bottom
    pts = []
    for j in range(int((Z_BOT - SLOT_Z0) / pv) - 2, int((Z_TOP - SLOT_Z0) / pv) + 3):
        v = SLOT_Z0 + j * pv - SLOT_H / 2                     # the row's bottom
        pts += [(yb, v - SEAM_W / 2), (yb, v), (yb + SLOT_SLANT, v + SLOT_H), (yb + SLOT_SLANT, v + SLOT_H + SEAM_W / 2)]
    pts += [(Y_L - 50, pts[-1][1]), (Y_L - 50, pts[0][1])]
    return make_face(Polyline(*pts, close=True))


def _slots_tiles():
    """Zigzag vertical seam; the z seams are straight, in the row webs."""
    return _tiles_from(_slots_seam(), [_rect(Y_L - 60, Z_BOT - 60, Y_R + 60, z) for z in FRONT_SPLIT_Z])


def _slots_finish(cover):
    for z in FRONT_SPLIT_Z:                                   # the z seams lie in row webs: grooves on the sides only
        cover -= _seam_groove(z, front=False)
    return cover


# --- facets: big triangles, V-grooves on their edges, slotted over the fans ----
FACET_INSET, FACET_SLOT, FACET_PITCH = 3.0, 4.0, 7.0   # slots: inset from the triangle edges, width, pitch
POINTED_BUTTON = ButtonShape(chamfered_outline(PLUNGER_W, PLUNGER_H, 2.0),             # pointed ends, like a stretched hex
                             chamfered_outline(ISLAND_W, BUTTON_Z[1] - BUTTON_Z[0], 6.0))


def _facet_triangles():
    """[(vertices, perforated, slot direction (dy, dz))]: the 2 x 3 cells
    between the seams, each split by a diagonal (alternating). Perforated:
    every triangle in the fans' column and those of the other column that
    touch the seam (the fans' edge); the rest stay solid (one holds the button).
    The slots run along the diagonal in one triangle and mirrored in the other,
    so the two read as separate facets (chevrons across the diagonal)."""
    ys, zs = [Y_L, SEAM_Y, Y_R], [Z_BOT] + list(FRONT_SPLIT_Z) + [Z_TOP]
    out = []
    for c in range(2):
        for r in range(3):
            y0, y1, z0, z1 = ys[c], ys[c + 1], zs[r], zs[r + 1]
            if (c + r) % 2 == 0:                      # diagonal (y0, z0) -> (y1, z1)
                tris = [((y0, z0), (y1, z0), (y1, z1)), ((y0, z0), (y1, z1), (y0, z1))]
                d = (y1 - y0, z1 - z0)
            else:                                     # diagonal (y0, z1) -> (y1, z0)
                tris = [((y0, z1), (y1, z0), (y1, z1)), ((y0, z0), (y1, z0), (y0, z1))]
                d = (y1 - y0, z0 - z1)
            for k, t in enumerate(tris):
                touches_seam = sum(1 for q in t if abs(q[0] - SEAM_Y) < 1e-6) == 2
                out.append((t, c == 1 or touches_seam, d if k == 0 else (d[0], -d[1])))
    return out


def _facet_lines():
    """Inner edges of the triangles: the seams and the diagonals."""
    ys, zs = [Y_L, SEAM_Y, Y_R], [Z_BOT] + list(FRONT_SPLIT_Z) + [Z_TOP]
    lines = []
    for c in range(2):
        for r in range(3):
            y0, y1, z0, z1 = ys[c], ys[c + 1], zs[r], zs[r + 1]
            lines.append(((y0, z0), (y1, z1)) if (c + r) % 2 == 0 else ((y0, z1), (y1, z0)))
    return lines


def _facets_face(zone):
    """Slots parallel to each perforated triangle's diagonal, inset
    FACET_INSET from its edges (so every edge keeps >= 6 mm of solid for the
    grooves and the seams' glue faces) and clear of the frame."""
    frame = make_face(Polyline(*_opening_poly(COVER_FRAME_BACK + 1.5), close=True))
    isl = _island_box(POINTED_BUTTON, 3.0)
    keep_out = make_face(Polyline((isl[0], isl[1]), (isl[2], isl[1]), (isl[2], isl[3]), (isl[0], isl[3]), close=True))
    cells = []
    for tri, perforated, (dy, dz) in _facet_triangles():
        if not perforated:
            continue
        area = (offset(make_face(Polyline(*tri, close=True)), amount=-FACET_INSET) & frame) - keep_out
        if area is None or area.area < 1:
            continue
        ln = math.hypot(dy, dz)
        ux, uz = dy / ln, dz / ln                         # along the slots
        nx, nz = -uz, ux                                  # across
        cy = sum(q[0] for q in tri) / 3
        cz = sum(q[1] for q in tri) / 3
        L = 700.0
        for k in range(-60, 61):
            oy, oz = cy + nx * k * FACET_PITCH, cz + nz * k * FACET_PITCH
            h = FACET_SLOT / 2
            strip = make_face(Polyline((oy - ux * L - nx * h, oz - uz * L - nz * h), (oy + ux * L - nx * h, oz + uz * L - nz * h),
                                       (oy + ux * L + nx * h, oz + uz * L + nz * h), (oy - ux * L + nx * h, oz - uz * L + nz * h),
                                       close=True))
            piece = strip & area
            if piece is None:
                continue
            for f in piece.faces():
                if f.area > 15.0:
                    cells.append(_yz_prism(f))
    return zone - _union(cells)


def _facets_finish(cover):
    for z in FRONT_SPLIT_Z:
        cover -= _seam_groove(z)
    cover -= _groove_line((SEAM_Y, Z_BOT - 5), (SEAM_Y, Z_TOP + 5))
    for p0, p1 in _facet_lines():
        cover -= _groove_line(p0, p1)
    return cover


COVER_DESIGNS = {
    "fins": CoverDesign(_fins_face, _fins_finish, SLIM_BUTTON),
    "hex": CoverDesign(_hex_face, lambda c: c, HEX_BUTTON, _hex_tiles),
    "slots": CoverDesign(_slots_face, _slots_finish, SLOT_BUTTON, _slots_tiles),
    "facets": CoverDesign(_facets_face, _facets_finish, POINTED_BUTTON),
    "cubes": CoverDesign(_cubes_face, lambda c: c, CUBE_BUTTON, _cubes_tiles),
}


def _rim_lead_in():
    """45° lead-in on the rim opening's back edge (x -RIM_RELIEF), RIM_LEAD_IN
    deep, at the top and the sides (the bottom has PLATE_GAP_BOTTOM of clearance)."""
    y0, y1, z0, z1 = -PLATE_GAP, W + PLATE_GAP, -PLATE_GAP_BOTTOM, H

    def outline(x, d):                       # the opening at x, grown by d at the top and the sides
        f = make_face(Polyline((y0 - d, z0), (y1 + d, z0), (y1 + d, z1 + d), (y0 - d, z1 + d), close=True))
        return Pos(x, 0, 0) * (Rot(Z=90) * Rot(X=90) * f)

    xb, e = -RIM_RELIEF, 0.5                 # the rim's back face; run on past it
    return loft([outline(xb - RIM_LEAD_IN, 0), outline(xb + e, RIM_LEAD_IN + e)])


def _cover_mount(cover):
    """The edge running back round the front plate (flush with the sides, top
    and bottom; its back face RIM_RELIEF short of x 0) and the magnet pockets in
    it (cover_mag_pairs): in its back face, facing the top fan plate and the
    floor tiles, and in its side faces, facing the plate's side edges."""
    cover += (hull() & box(COVER_BACK - 0.01, Y_L - 10, Z_BOT - 10, -RIM_RELIEF, Y_R + 10, Z_TOP + 10)) \
        - box(COVER_BACK - 1, -PLATE_GAP, -PLATE_GAP_BOTTOM, 1, W + PLATE_GAP, H) - _rim_lead_in()
    for _, c, _, _, _ in cover_mag_pairs():
        cover -= c
    for y, z in MAG_POS:
        cover -= cyl("x", (COVER_BACK - MAGNET[1] / 2 + 0.01, y, z), MAGNET[0] / 2, MAGNET[1])
    return cover


def front_cover(design=None):
    """Exchangeable front cover (held by magnets) in the given design
    (COVER_DESIGNS; default FRONT_COVER), split into its tiles, with the
    design's power button plunger and retainer."""
    d = COVER_DESIGNS[design or FRONT_COVER]
    yf, _ = button_centre()
    for f in button_light(d.button):
        b = f.bounding_box()
        assert (b.min.X >= yf - BUTTON_W / 2 - 1e-6 and b.max.X <= yf + BUTTON_W / 2 + 1e-6
                and b.min.Y >= BUTTON_Z[0] - 1e-6 and b.max.Y <= BUTTON_Z[1] + 1e-6), "lit part outside the BUTTON_W x BUTTON_Z envelope"
    cover = _cover_mount(d.face(cover_zone()))
    island, cut = button_cover_cuts(d.button)                 # power button: island, guide, flange seat, retainer recess
    cover += island
    cover -= cut
    for w in d.button.windows:                                # lit windows: holes for the inserts (0.05 clearance)
        cover -= _yz_prism(w(0.05), X_F - 1, COVER_BACK + 1)
    cover = d.finish(cover)
    if d.tiles is None:
        out = split("front_cover", cover, ys=[SEAM_Y], zs=FRONT_SPLIT_Z)   # y: centre of the case; z on the seams
    else:                                                     # the design's own seams
        out = {}
        for f in d.tiles():
            p = cover & _yz_prism(f, X_F - 20, 20)
            if p is None or p.volume < 1:
                continue
            out.update(one(f"front_cover_{len(out) + 1}", p))
    core, sleeve = button_plunger(d.button)
    if d.button.windows:                                      # the LEDs light the windows: the plunger is one opaque part
        out.update(one("power_button", core + sleeve))
        for i, w in enumerate(d.button.windows):              # translucent inserts, glued in, against the plate
            out.update(light(f"light_button_{i + 1}", _yz_prism(w(0), X_F, X_RETAINER)))   # the retainer behind them
    else:
        out.update(light("light_power_button", core))                          # translucent: lit by the LEDs behind
        out.update(one("power_button_sleeve", sleeve))                         # black side walls, printed with it
    out.update(one("button_retainer", button_retainer(d.button)))
    return out
