"""Front cover designs: the exchangeable cover in front of the front plate.

The cover is the front 20 mm of the hull (exterior.cover_zone): a flat slab
with chamfered corners, held by magnets in its edge, printed face down in 6
glued tiles. Every design shares:

- the mount: the edge running back round the front plate, its edge magnets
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
The island is added after face(), so a face may cut through its spot.

FRONT_COVER picks the design built into the case (STLs, BOM, report checks);
cad/assembly.py exports the others for the Blender scene and compares them all
in the report ("Front cover designs").
"""

import math
from collections import namedtuple
from functools import lru_cache

from build123d import Compound, Kind, Polyline, Pos, Rot, extrude, loft, make_face, offset

from . import params as P
from .exterior import (
    BUTTON_W, BUTTON_Z, CH_BL, CH_BR, CH_TL, CH_TR, COVER_BACK, EDGE_MAG, EDGE_MAG_Y, FIN_DEPTH, FRONT_IN, FRONT_SPLIT_Z,
    GUIDE_CLEAR, ISLAND_W, MAG_POS, MAGNET, PLATE_GAP, PLUNGER_H, PLUNGER_W, SLIM_BUTTON, X_RETAINER, Z_BOT, Z_TOP, ButtonShape,
    _chamfered, button_centre, button_cover_cuts, button_light, button_plunger, button_retainer, chamfered_outline,
    cover_zone, fins, hex_outline, hull, light,
)
from .shell import H, W, X_F, Y_L, Y_R, box, cyl, one, split

CoverDesign = namedtuple("CoverDesign", "face finish button")
FRONT_COVER = "fins"          # the design built into the case (COVER_DESIGNS)

SEAM_Y = (Y_L + Y_R) / 2      # the tiles' vertical seam (y 139)
COVER_FRAME = 4.0             # frame width at the front face
COVER_FRAME_BACK = 6.0        # frame width at the back (subtle taper)
X0, X1 = X_F - 5, X_F + FIN_DEPTH + 5   # pattern cutters run through the whole depth
SEAM_GROOVE = 1.0             # 90° V-groove (2 wide, 1 deep) across the cover at its seams
SEAM_W = 6.0                  # solid band over each seam in the patterned designs (glue faces, 3 mm each side)


def _seam_groove(z):
    """V-groove cutter around the cover's front and side faces at height z."""
    g = SEAM_GROOVE
    def prism(pts, d, amount):
        return extrude(make_face(Polyline(*pts, close=True)), amount=amount, dir=d)
    c = prism([(X_F - g, Y_L - 5, z - 2 * g), (X_F + g, Y_L - 5, z), (X_F - g, Y_L - 5, z + 2 * g)], (0, 1, 0), Y_R - Y_L + 10)
    for y, sgn in ((Y_L, 1), (Y_R, -1)):
        c += prism([(X_F - 5, y - sgn * g, z - 2 * g), (X_F - 5, y + sgn * g, z), (X_F - 5, y - sgn * g, z + 2 * g)], (1, 0, 0), -X_F + 10)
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


def _seam_bands(w=SEAM_W):
    """Solid bands over the tile seams (both z seams and SEAM_Y), full depth: glue faces."""
    t = box(X0 - 1, SEAM_Y - w / 2, Z_BOT - 10, X1 + 1, SEAM_Y + w / 2, Z_TOP + 10)
    for z in FRONT_SPLIT_Z:
        t += box(X0 - 1, Y_L - 10, z - w / 2, X1 + 1, Y_R + 10, z + w / 2)
    return t


def _patterned(zone, tool):
    """The cover zone with `tool` (clipped to the tapered opening) cut out, the
    seam bands left solid. For cutters that aren't straight along x (few
    solids: the clip is a 3D boolean)."""
    return zone - ((tool & cover_opening()) - _seam_bands())


def _rect(y0, z0, y1, z1):
    return make_face(Polyline((y0, z0), (y1, z0), (y1, z1), (y0, z1), close=True))


def _clip_cells(faces, w=SEAM_W):
    """(y, z) cutter faces -> one compound of prisms along x, clipped in 2D to
    the frame opening (COVER_FRAME, straight through) with the seam bands left
    solid. Only the faces that cross the frame or a band get a 2D boolean."""
    poly = _opening_poly(COVER_FRAME)
    frame = make_face(Polyline(*poly, close=True))
    bands = [((SEAM_Y - w / 2, Z_BOT - 10, SEAM_Y + w / 2, Z_TOP + 10))] + \
            [(Y_L - 10, z - w / 2, Y_R + 10, z + w / 2) for z in FRONT_SPLIT_Z]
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
        out += [_yz_prism(q) for q in f.faces() if q.area > 2.0]
    return _union(out)


def _island_box(shape, m=3.0):
    """(y0, z0, y1, z1) of the design's button island grown by m: patterns of cells stop short of it."""
    b = shape.island(m).bounding_box()
    return b.min.X, b.min.Y, b.max.X, b.max.Y


def _clear(bb, y0, z0, y1, z1):
    """Rectangle (y0, z0, y1, z1) clear of the box bb?"""
    return y1 <= bb[0] or y0 >= bb[2] or z1 <= bb[1] or z0 >= bb[3]


def _grooved_seams(cover):
    for z in FRONT_SPLIT_Z:
        cover -= _seam_groove(z)
    return cover - _groove_line((SEAM_Y, Z_BOT - 5), (SEAM_Y, Z_TOP + 5))


# --- fins: the MODCASE HYPER-style front (built into the case) ----------------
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
HEX_AF, HEX_WEB = 14.0, 2.5   # hex holes (flat top, so cells stack straight up): across flats, web between them
HEX_PITCH = HEX_AF + HEX_WEB  # cell to cell up a column (z)
HEX_COL = HEX_PITCH * 3 ** 0.5 / 2   # column to column (y); every other column half a cell up


def _hex_column(g):
    """The button's cell and the two window cells above and below it, with
    the webs between them, as one outline (the island), grown by g."""
    yf, zc = button_centre()
    r, h = HEX_AF / 3 ** 0.5, HEX_AF / 2
    right = []
    for dz in (-HEX_PITCH, 0.0, HEX_PITCH):                    # up the right side: bottom flat corner, side corner, top flat corner
        right += [(r / 2, dz - h), (r, dz), (r / 2, dz + h)]
    pts = [(yf + y, zc + z) for y, z in right] + [(yf - y, zc + z) for y, z in reversed(right)]
    base = make_face(Polyline(*pts, close=True))
    return base if g == 0 else offset(base, amount=g, kind=Kind.INTERSECTION).face()


# The button is one cell of the grid: a black hex plunger (its guide is exactly
# a cell), the cells above and below are lit windows over the two LEDs. The
# retainer is a black bar glued into the cover's back over that column of
# three cells (onto the windows' backs and the webs), with holes for the LEDs'
# light and the tail; the windows end at its front. No screws, so every cell
# round the button stays open.
HEX_BUTTON = ButtonShape(
    plunger=hex_outline(HEX_AF - 2 * GUIDE_CLEAR),
    island=lambda g: _hex_column(g + 2.0),        # 0.5 mm inside the webs round the column: adds nothing visible
    grow=1.0,                                     # 1 mm flange: 1.5 mm walls to the neighbouring cells
    screws=(),
    windows=(hex_outline(HEX_AF - 0.1, dz=HEX_PITCH), hex_outline(HEX_AF - 0.1, dz=-HEX_PITCH)))


def _hex_face(zone):
    """Flat-top hex holes on a grid with a cell on the button: every cell
    through, the button's cell left solid here (its guide makes it a cell
    again); the seam bands cut straight through."""
    yf, zc = button_centre()
    r = HEX_AF / 3 ** 0.5
    through = []
    for i in range(-int((yf - Y_L) / HEX_COL) - 2, int((Y_R - yf) / HEX_COL) + 3):
        y = yf + i * HEX_COL
        for j in range(-int((zc - Z_BOT) / HEX_PITCH) - 2, int((Z_TOP - zc) / HEX_PITCH) + 3):
            z = zc + j * HEX_PITCH + (HEX_PITCH / 2 if i % 2 else 0.0)
            if i == 0 and j == 0:
                continue
            through.append(make_face(Polyline(*[(y + r * math.cos(math.radians(60 * k)), z + r * math.sin(math.radians(60 * k)))
                                                for k in range(6)], close=True)))
    return zone - _clip_cells(through)


# --- angled: the fins turned 30° -----------------------------------------------
ANGLE_TILT = 30.0             # the gaps run away from the window going back: from the window side you look along them to the fans


def _angled_face(zone):
    """The fins' blade layout at the face, every gap leaning ANGLE_TILT away
    from the window through the depth (walls 30° off the print's vertical:
    no support). Seam bands across the blades."""
    k = math.tan(math.radians(ANGLE_TILT))
    gaps = []
    for g0, g1 in _fin_gaps():
        pts = [(X0, g0 - k * (X0 - X_F)), (X0, g1 - k * (X0 - X_F)), (X1, g1 - k * (X1 - X_F)), (X1, g0 - k * (X1 - X_F))]
        gaps.append(Pos(0, 0, Z_BOT - 10) * extrude(make_face(Polyline(*pts, close=True)), amount=Z_TOP - Z_BOT + 20))
    return _patterned(zone, _union(gaps))


# --- slots: the slanted slots of the top / bottom / side vents ----------------
SLOT_W, SLOT_H, SLOT_SLANT = 8.0, 38.0, 12.0     # parallelogram slot: width, height, lean over its height
SLOT_PITCH = (13.0, 44.0)                        # along y, along z


def _slots_face(zone):
    """Whole slanted slots, centred in each tile's panel (between the frame
    and the seam bands, like the vents' slant_vents), clear of the frame's
    chamfered corners and the button."""
    m = COVER_FRAME_BACK + 2.0
    poly = _opening_poly(m)
    isl = _island_box(SLIM_BUTTON, 4.0)
    pu, pv = SLOT_PITCH
    cols = [(Y_L + m, SEAM_Y - SEAM_W / 2), (SEAM_Y + SEAM_W / 2, Y_R - m)]
    edges = [Z_BOT + m] + [z for zs in FRONT_SPLIT_Z for z in (zs - SEAM_W / 2, zs + SEAM_W / 2)] + [Z_TOP - m]
    cells = []
    for u0, u1 in cols:
        for v0, v1 in zip(edges[::2], edges[1::2]):
            nu = int((u1 - u0 - SLOT_W - SLOT_SLANT) // pu) + 1
            nv = int((v1 - v0 - SLOT_H) // pv) + 1
            ou = u0 + (u1 - u0 - (SLOT_W + SLOT_SLANT) - (nu - 1) * pu) / 2
            ov = v0 + (v1 - v0 - SLOT_H - (nv - 1) * pv) / 2
            for j in range(nv):
                for i in range(nu):
                    u, v = ou + i * pu, ov + j * pv
                    pts = [(u, v), (u + SLOT_W, v), (u + SLOT_W + SLOT_SLANT, v + SLOT_H), (u + SLOT_SLANT, v + SLOT_H)]
                    if _inside(poly, pts) and _clear(isl, u, v, u + SLOT_W + SLOT_SLANT, v + SLOT_H):
                        cells.append(_yz_prism(make_face(Polyline(*pts, close=True))))
    return zone - _union(cells)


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


# --- waves: blades rippling sideways ------------------------------------------
WAVE_A, WAVE_L = 4.0, 140.0   # amplitude (sideways), wavelength (= the fan pitch)


def _waves_face(zone):
    """The fins' blades, each rippling sideways along z: amplitude
    WAVE_A·|sin| across the width (straight at the frame and the middle
    blade, which holds the y seam), phase zero at the button (the button's
    blade passes through the island's ends). Seam bands across the blades."""
    gaps = _fin_gaps()
    zc = button_centre()[1]

    def amp(y):
        return WAVE_A * abs(math.sin(2 * math.pi * (y - Y_L) / (Y_R - Y_L)))

    zs = [Z_BOT - 10 + 4.0 * i for i in range(int((Z_TOP - Z_BOT + 20) / 4.0) + 1)]
    cells = []
    for i, (g0, g1) in enumerate(gaps):
        a0 = amp(g0 - FIN_T / 2) if i > 0 else 0.0                # blade on the left (none at the frame)
        a1 = amp(g1 + FIN_T / 2) if i < len(gaps) - 1 else 0.0    # blade on the right
        left = [(g0 + a0 * math.sin(2 * math.pi * (z - zc) / WAVE_L), z) for z in zs]
        right = [(g1 + a1 * math.sin(2 * math.pi * (z - zc) / WAVE_L), z) for z in reversed(zs)]
        cells.append(make_face(Polyline(*left, *right, close=True)))
    return zone - _clip_cells(cells)


# --- louvres: horizontal blades tilted down toward the back --------------------
LOUVRE_TILT = 40.0            # the slots run down going back, along a look from above: the fans' glow shows from above
LOUVRE_SLOT, LOUVRE_PITCH = 9.0, 14.0   # slot height at the face, pitch (5 mm blades)


def _louvres_face(zone):
    """Three louvre panels (between the z seams, one per fan) split by the
    middle seam band. Each slot stays inside its panel through the whole depth,
    so the bars over the seams stay solid (glue faces); walls 40° off the
    print's vertical."""
    k = math.tan(math.radians(LOUVRE_TILT))
    drop = k * FIN_DEPTH                          # how far a slot falls from the face to the back
    edges = [Z_BOT + COVER_FRAME_BACK] + [z for zs in FRONT_SPLIT_Z for z in (zs - SEAM_W / 2, zs + SEAM_W / 2)] + [Z_TOP - COVER_FRAME_BACK]
    cells = []
    for lo, hi in zip(edges[::2], edges[1::2]):   # a = slot bottom at the face: lo + drop <= a, a + slot <= hi
        n = int((hi - lo - drop - LOUVRE_SLOT) // LOUVRE_PITCH) + 1
        a0 = lo + drop + (hi - lo - drop - LOUVRE_SLOT - (n - 1) * LOUVRE_PITCH) / 2
        for i in range(n):
            a = a0 + i * LOUVRE_PITCH
            pts = [(X0, a + k * (X_F - X0)), (X0, a + LOUVRE_SLOT + k * (X_F - X0)),
                   (X1, a + LOUVRE_SLOT - k * (X1 - X_F)), (X1, a - k * (X1 - X_F))]
            face = make_face(Polyline(*[(x, 0.0, z) for x, z in pts], close=True))     # (x, z) section
            cells.append(Pos(0, Y_L - 10, 0) * extrude(face, amount=Y_R - Y_L + 20, dir=(0, 1, 0)))
    return _patterned(zone, _union(cells))


COVER_DESIGNS = {
    "fins": CoverDesign(_fins_face, _fins_finish, SLIM_BUTTON),
    "hex": CoverDesign(_hex_face, _grooved_seams, HEX_BUTTON),
    "angled": CoverDesign(_angled_face, _grooved_seams, SLIM_BUTTON),
    "slots": CoverDesign(_slots_face, _grooved_seams, SLIM_BUTTON),
    "facets": CoverDesign(_facets_face, _facets_finish, POINTED_BUTTON),
    "waves": CoverDesign(_waves_face, _grooved_seams, SLIM_BUTTON),
    "louvres": CoverDesign(_louvres_face, _grooved_seams, SLIM_BUTTON),
}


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
    out = split("front_cover", cover, ys=[SEAM_Y], zs=FRONT_SPLIT_Z)   # y: centre of the case; z on the seams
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
