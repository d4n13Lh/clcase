"""One universal fan bracket for every fan, and one mesh inlay design (2-3 per side).

Bracket: a 190 x 136 x 5 mm plate (PETG-CF) that screws flat onto two 2020
members whose faces are 150 mm apart (slot centres 170 mm apart), with two
M5 button heads into drop-in T-nuts. It carries both fan patterns (124.5 mm
for 140 fans, 105 mm for 120 fans). The fan sits on whichever side suits the
location; the same part is simply flipped.

  top (2)       on the top faces of rail_x_top_tray + right top rail, fan below
                (reach: magnetic top cover off)
  floor (2)     under the bottom faces of rail_x_bottom_tray + right bottom
                rail, fan above (reach: tip the case, bottom plate off)
  front (3)     on the rear faces of post_front_bar + right front post, fan
                behind (reach: from inside)
  radiator (3)  on the inner faces of the front-left post + post_left_bar;
                fan inside, radiator outside, clamped by the long radiator
                screws through fan + bracket (reach: from inside)

Mesh inlay: 139 x 146 x 3.6 mm frame with a printed two-layer bar mesh on
its visible face (prints face down). Seven identical parts, 2-3 per side of
the case (left and rear vents get none): 3 front (in the
front cover's pockets, held by the fin cover), 2 top (on the top brackets,
pressed down by ribs under the top cover), 2 floor (on the bottom plate,
inside a rim; they come out with the plate). No magnets.
"""

from build123d import Location, Plane, Pos

from . import params as P
from .shell import FAN_YC, FLOOR_TOP_FAN_XC, H, MESH, S, W, box, cyl, one

# --- bracket -----------------------------------------------------------------------
BR_L, BR_W, BR_T = 190.0, 136.0, 5.0
BR_SLOT = 85.0               # M5 slot positions (+-) along the length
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
RAD_FAN_Y0 = S + BR_T                                             # 25: fan inside the bracket (y 20..25)
RAD_PITCH = (P.RAD_L - 3 * 120) / 2 + 120
FRONT_ZC = [P.PROFILE + 5 + i * FAN + FAN / 2 for i in range(3)]  # 95, 235, 375
RAD_ZC = [P.RAD_Z0 + 60 + i * RAD_PITCH for i in range(3)]


def universal_bracket():
    """Local frame: length along x (centred), width along y, z 0..BR_T."""
    p = box(-BR_L / 2, -BR_W / 2, 0, BR_L / 2, BR_W / 2, BR_T)
    # opening: 128 square minus the corner gussets (|x| + |y| >= 97)
    from build123d import Polyline, extrude, make_face
    g = BR_GUSSET
    pts = [(BR_OPEN, -(g - BR_OPEN)), (BR_OPEN, g - BR_OPEN), (g - BR_OPEN, BR_OPEN), (-(g - BR_OPEN), BR_OPEN),
           (-BR_OPEN, g - BR_OPEN), (-BR_OPEN, -(g - BR_OPEN)), (-(g - BR_OPEN), -BR_OPEN), (g - BR_OPEN, -BR_OPEN)]
    p -= extrude(make_face(Polyline(*pts, close=True)), amount=BR_T + 2).moved(Location((0, 0, -1)))
    for hh in (H140, H120):                                       # both fan patterns
        for sx in (-1, 1):
            for sy in (-1, 1):
                p -= cyl("z", (sx * hh, sy * hh, BR_T / 2), PIN / 2, BR_T + 2)
    for sx in (-1, 1):                                            # M5 slots (+-2 mm along the length)
        x = sx * BR_SLOT
        p -= box(x - 2, -P.M5_CLEAR / 2, -1, x + 2, P.M5_CLEAR / 2, BR_T + 1)
        for dx in (-2, 2):
            p -= cyl("z", (x + dx, 0, BR_T / 2), P.M5_CLEAR / 2, BR_T + 2)
    return p


def _place(part, origin, x_dir, z_dir):
    return Location(Plane(origin=origin, x_dir=x_dir, z_dir=z_dir)) * part


def bracket_placements():
    """(name, origin, length direction, normal) for all 10 brackets."""
    out = []
    for i, x0 in enumerate(FAN_X0):
        xc = x0 + FAN / 2
        out.append((f"bracket_top_{i+1}", (xc, SPAN_MID_Y, H), (0, 1, 0), (0, 0, 1)))
        out.append((f"bracket_floor_{i+1}", (xc, SPAN_MID_Y, -BR_T), (0, 1, 0), (0, 0, 1)))
    for i, zc in enumerate(FRONT_ZC):
        out.append((f"bracket_front_{i+1}", (S, SPAN_MID_Y, zc), (0, 1, 0), (1, 0, 0)))
    rad_xc = (S / 2 + P.LEFT_BAR_X + S / 2) / 2                   # 95
    for i, zc in enumerate(RAD_ZC):
        out.append((f"bracket_rad_{i+1}", (rad_xc, S, zc), (1, 0, 0), (0, 1, 0)))
    return out


def brackets():
    b = universal_bracket()
    out = {}
    for name, o, xd, zd in bracket_placements():
        out.update(one(name, _place(b, o, xd, zd)))
    return out


def bracket_footprints(kind, clear=0.3):
    """Boxes the plates must give up where top / floor brackets lie."""
    res = []
    for name, o, xd, zd in bracket_placements():
        if not name.startswith(f"bracket_{kind}"):
            continue
        x, y, z = o
        res.append(box(x - BR_W / 2 - clear, y - BR_L / 2 - clear, z - 1, x + BR_W / 2 + clear, y + BR_L / 2 + clear, z + BR_T + 1))
    return res


# --- mesh inlays (2-3 per side, covering the side) ------------------------------
# top / bottom: 4 identical, 181 x 236 (two side by side, gap at the centre seam
# for the top-cover magnets); front: 3 identical, 250 x 146, stacked
IN_T = 3.6
IN_RIM = 8.0
MESH_BAR, MESH_PITCH, MESH_LAYER = 0.6, 2.0, 1.0
IN_POCKET = IN_T + 0.1
TB_SIZE = (181.0, 236.0)                      # (along x, along y)
FR_SIZE = (146.0, 250.0)                      # (along z, along y)
TB_Y = (22.0, 258.0)                          # inside the top cover's rims / the flat bottom
TOP_INLAY_X = [(18.0, 199.0), (231.0, 412.0)]         # clear of the seam magnet bosses (x 206 / 224)
FLOOR_INLAY_X = [(22.0, 203.0), (227.0, 408.0)]       # clear of the foot spacer posts
FRONT_INLAY_Y = (15.0, 265.0)
FRONT_INLAY_Z = [(4.0, 150.0), (164.0, 310.0), (324.0, 470.0)]   # bands between carry the fin-cover magnets


def _inlay_frame(u_len, v_len):
    u, v, r = u_len / 2, v_len / 2, IN_RIM
    f = box(-u, -v, 0, u, v, IN_T) - box(-u + r, -v + r, -1, u - r, v - r, IN_T + 1)
    for k in (-1, 1):                                             # two cross ribs across the long side
        if u_len >= v_len:
            f += box(k * u_len / 6 - 1.5, -v, 2 * MESH_LAYER, k * u_len / 6 + 1.5, v, IN_T)
        else:
            f += box(-u, k * v_len / 6 - 1.5, 2 * MESH_LAYER, u, k * v_len / 6 + 1.5, IN_T)
    return f


def mesh_inlay(u_len, v_len):
    """Model form (for fit checks and the render): frame + a 2 mm panel where
    the mesh is. Local frame: u along x, v along y (centred), visible face at
    z = 0, frame up to z = IN_T."""
    u, v, r = u_len / 2, v_len / 2, IN_RIM
    return _inlay_frame(u_len, v_len) + box(-u + r - 0.5, -v + r - 0.5, 0, u - r + 0.5, v - r + 0.5, 2 * MESH_LAYER)


def mesh_inlay_print(u_len, v_len):
    """Print form: frame + two crossed bar layers (0.6 mm bars, 2 mm pitch,
    1.4 mm openings) as separate overlapping bodies; the slicer merges them.
    Print face down (mesh on the bed)."""
    from build123d import Compound
    u, v, r = u_len / 2, v_len / 2, IN_RIM
    bodies = [_inlay_frame(u_len, v_len)]
    a = -u + r - 0.5
    while a < u - r + 0.5 - MESH_BAR:
        bodies.append(box(a, -v + r - 0.5, 0, a + MESH_BAR, v - r + 0.5, MESH_LAYER))
        a += MESH_PITCH
    a = -v + r - 0.5
    while a < v - r + 0.5 - MESH_BAR:
        bodies.append(box(-u + r - 0.5, a, MESH_LAYER, u - r + 0.5, a + MESH_BAR, 2 * MESH_LAYER))
        a += MESH_PITCH
    return Compound(children=bodies)


def inlay_size(name):
    for n, size, *_ in inlay_placements():
        if n == name:
            return size
    return None


def inlay_placements():
    """(name, size (u, v), visible-face centre, u direction, normal into the frame side)."""
    out = []
    yc = sum(FRONT_INLAY_Y) / 2
    for i, (z0, z1) in enumerate(FRONT_INLAY_Z):                  # front cover pockets, visible face forward
        out.append((f"mesh_inlay_front_{i+1}", FR_SIZE, (FRONT_COVER_X0, yc, (z0 + z1) / 2), (0, 0, 1), (1, 0, 0)))
    ty = sum(TB_Y) / 2
    for i, (x0, x1) in enumerate(TOP_INLAY_X):                    # on the top plate / brackets, visible face up
        out.append((f"mesh_inlay_top_{i+1}", TB_SIZE, ((x0 + x1) / 2, ty, H + BR_T + IN_T), (1, 0, 0), (0, 0, -1)))
    for i, (x0, x1) in enumerate(FLOOR_INLAY_X):                  # on the bottom plate, visible face down
        out.append((f"mesh_inlay_floor_{i+1}", TB_SIZE, ((x0 + x1) / 2, ty, FLOOR_INLAY_Z), (1, 0, 0), (0, 0, 1)))
    return out


def inlays():
    cache = {}
    out = {}
    for name, size, o, ud, nd in inlay_placements():
        if size not in cache:
            cache[size] = mesh_inlay(*size)
        out.update(one(name, _place(cache[size], o, ud, nd), MESH))
    return out


def inlay_box(name_prefix, grow=0.0, t0=0.0, t1=IN_T):
    """Boxes of the inlays at a location (for pockets / rims / ribs)."""
    res = []
    for name, (us, vs), o, ud, nd in inlay_placements():
        if not name.startswith(name_prefix):
            continue
        local = box(-us / 2 - grow, -vs / 2 - grow, t0, us / 2 + grow, vs / 2 + grow, t1)
        res.append(_place(local, o, ud, nd))
    return res


FRONT_COVER_X0 = P.FRONT_FAN_X0               # front cover x -5..0 (its front face)
FLOOR_INLAY_Z = -17.0                         # top of the bottom plate (exterior.Z_BOT + 3)
