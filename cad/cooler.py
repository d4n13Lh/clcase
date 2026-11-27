"""be quiet! Silent Loop 2 360 (see params): radiator, pump block, tubes.

Radiator vertical on the left wall, tube tank at the bottom; the fans sit side
by side over the 360 mm core (19 mm tank below, 15 mm above). The tubes leave
the tube tank toward the inside of the case, beside the bottom fan. The pump's
fitting side faces the board's top edge (down in the case); its swivel elbows
point toward the window, and the tubes run forward and down to the tank, low in
front of the board and under the GPU, clear of the GPU support pillar. Fitting
positions are estimated from photos.
"""

from build123d import Align, Bezier, Box, Circle, Cylinder, Plane, Pos, Rot, Vector, Wire, sweep

from . import params as P

MIN3 = (Align.MIN,) * 3
CEN = (Align.CENTER, Align.CENTER, Align.MIN)
SURF_Y = P.TRAY_Y + P.TRAY_T + P.STANDOFF + P.BOARD_T     # board's component side
RAD_FIT_X = (P.RAD_X0 + 0.35 * P.RAD_W, P.RAD_X0 + 0.55 * P.RAD_W)   # tube fittings across the tank (front, rear)
RAD_FIT_Z = P.RAD_Z0 + P.RAD_TANK_TUBE / 2
RAD_FIT_Y1 = P.RAD_Y0 + P.RAD_T + 9.0                      # fitting ends
PUMP_FIT_DX = (-17.0, 16.0)                                # elbows along the fitting side (from the block centre)
PUMP_FIT_N = 38.0                                          # elbow height above the board
ELBOW_R, ELBOW_OUT = 7.0, 8.0


def _box(x0, y0, z0, x1, y1, z1):
    return Pos(x0, y0, z0) * Box(x1 - x0, y1 - y0, z1 - z0, align=MIN3)


def socket_xz():
    return P.BOARD_REAR_X - P.SOCKET_FROM_REAR, P.BOARD_Z0 + P.SOCKET_FROM_IO_EDGE


def rad_fan_z0(i):
    """Bottom edge of radiator fan i: side by side over the core, above the tube tank."""
    return P.RAD_Z0 + P.RAD_TANK_TUBE + i * P.RAD_FAN_PITCH


def radiator():
    """(core + tanks as one block, the two tube fittings on the tube tank's inner face)"""
    x0, y0, z0 = P.RAD_X0, P.RAD_Y0, P.RAD_Z0
    rad = _box(x0, y0, z0, x0 + P.RAD_W, y0 + P.RAD_T, z0 + P.RAD_L)
    y1 = y0 + P.RAD_T
    fit = None
    for x in RAD_FIT_X:
        f = Pos(x, y1, RAD_FIT_Z) * Rot(X=-90) * Cylinder(8.0, RAD_FIT_Y1 - y1, align=CEN)
        fit = f if fit is None else fit + f
    return rad, fit


def _elbow_z():
    """Height (z) of the elbows' outlets: middle of the fittings below the body."""
    sz = socket_xz()[1]
    return sz - P.PUMP_SIZE / 2 - P.PUMP_FIT / 2


def _unit(v):
    v = Vector(*v)
    return v / v.length


# swivel elbows on the pump's lower side: outlets turned diagonally toward the
# front so the tubes bend gently (tightest bend ~47 mm). Tube A (front elbow, inner
# path) goes to the radiator's rear fitting, tube B (rear elbow, outer path) to the
# front fitting, so they never cross (>= 5 mm apart).
PUMP_OUT_DIR = ((-1.0, 1.0, 0.0), (-0.6, 1.0, 0.0))
TUBE_VIA = (   # (point, direction of travel, handle length) between the elbow and the fitting
    [((190.0, 188.0, 58.0), (-1.0, -0.45, -0.15), 60.0)],
    [((200.0, 212.0, 64.0), (-1.0, -0.3, -0.12), 70.0), ((96.0, 118.0, 46.0), (-0.55, -1.0, -0.05), 30.0)],
)
TUBE_HANDLES = ((40.0, 45.0), (50.0, 35.0))   # at the elbow / at the fitting


def _elbows():
    """(centre, outlet direction) per elbow, front one first."""
    sx = socket_xz()[0]
    return [(Vector(sx + dx, SURF_Y + PUMP_FIT_N, _elbow_z()), _unit(d)) for dx, d in zip(PUMP_FIT_DX, PUMP_OUT_DIR)]


def pump():
    """(80 x 80 x 54 body centred on the socket, two swivel elbows on its lower side)"""
    sx, sz = socket_xz()
    h = P.PUMP_SIZE / 2
    body = _box(sx - h, SURF_Y, sz - h, sx + h, SURF_Y + P.PUMP_H, sz + h)
    fit = None
    for c, d in _elbows():
        e = Pos(c.X, c.Y, sz - h - P.PUMP_FIT) * Cylinder(ELBOW_R, P.PUMP_FIT, align=CEN)
        e += Plane(origin=c, z_dir=d) * Cylinder(ELBOW_R - 0.5, ELBOW_OUT, align=CEN)
        fit = e if fit is None else fit + e
    return body, fit


def _tube_paths():
    fits = [Vector(x, RAD_FIT_Y1, RAD_FIT_Z) for x in RAD_FIT_X]          # front, rear
    ends = (fits[1], fits[0])                                              # A -> rear, B -> front
    paths = []
    for (c, d), via, (k0, k3), p3 in zip(_elbows(), TUBE_VIA, TUBE_HANDLES, ends):
        nodes = [(c + d * ELBOW_OUT, d, k0)] + [(Vector(*q), _unit(t), k) for q, t, k in via] + [(p3, Vector(0, -1, 0), k3)]
        segs = [Bezier(pa, pa + da * ka, pb - db * kb, pb) for (pa, da, ka), (pb, db, kb) in zip(nodes, nodes[1:])]
        paths.append((Wire(segs), nodes[0][0], d))
    return paths


def tubes():
    """Two sleeved tubes, pump elbow -> radiator fitting."""
    out = []
    for wire, p0, d in _tube_paths():
        out.append(sweep(Plane(origin=p0, z_dir=d) * Circle(P.AIO_TUBE_D / 2), path=wire))
    return out


def tube_lengths():
    return [w.length for w, _, _ in _tube_paths()]
