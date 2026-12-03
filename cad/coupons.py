"""Test coupons cut from the real parts (see TESTPRINTS.md).

`cut_coupons(printed)` returns, per coupon, its pieces in design
coordinates: (rotation, part, extra bodies). The rotation is either the name
of the printed part the piece is cut from (it prints the way that part
prints) or an explicit Rot. cad/assembly.py turns each piece into world
coordinates, applies the rotation and lays the pieces of one coupon side by
side in one STL. Coupons that are not cut from a part (inserts, sleeves, mesh,
MX cutouts, magnets) are in cad/printed.py.
"""

from build123d import Rot

from . import exterior as E
from . import params as P
from . import printed as PR
from . import shell
from .shell import box


def _bb_overlap(a, b):
    ba, bb = a.bounding_box(), b.bounding_box()
    return not (ba.max.X <= bb.min.X or bb.max.X <= ba.min.X or ba.max.Y <= bb.min.Y
                or bb.max.Y <= ba.min.Y or ba.max.Z <= bb.min.Z or bb.max.Z <= ba.min.Z)


def _piece(printed, prefix, win, also=None):
    """(part name, part ∩ win) for the part named prefix* with the most volume
    inside win; `also`: its mesh volume (same suffix), printed with it as solid."""
    best = None
    for n, p in printed.items():
        if not n.startswith(prefix) or not _bb_overlap(p, win):
            continue
        cut = p & win
        v = cut.volume if cut is not None else 0.0
        if best is None or v > best[2]:
            best = (n, cut, v)
    assert best and best[2] > 1.0, f"no {prefix}* part in the coupon window"
    n, cut, _ = best
    if also:
        cut += printed[n.replace(prefix, also)] & win
    return n, cut


def cut_coupons(printed):
    out = {}
    yf, zc = E.button_centre()

    # T05 power button: the island block of the fin cover, the front plate around the switch
    hz = (E.BUTTON_Z[1] - E.BUTTON_Z[0]) / 2 + 2
    win = box(E.X_F - 1, yf - E.BUTTON_W / 2 - 0.5, zc - hz, E.COVER_BACK + 1, yf + E.BUTTON_W / 2 + 0.5, zc + hz)
    n, c = _piece(printed, "front_cover_", win)
    out["coupon_button_island"] = [(n, c, [])]
    win = box(E.FRONT_IN - 1, yf - 18, zc - hz, 3, yf + 18, zc + hz)
    n, c = _piece(printed, "mesh_cover_front_", win, also="mesh_front_")
    out["coupon_button_plate"] = [(n, c, [])]

    # T06 dowels: both sides of a front plate z seam (Ø3) and of the sled seam (Ø4)
    pieces = []
    dy, dz = E.FRONT_DOWELS[0]
    for z0, z1 in ((dz - 18, dz), (dz, dz + 18)):
        n, c = _piece(printed, "mesh_cover_front_", box(E.FRONT_IN - 1, dy - 12, z0, 1, dy + 12, z1), also="mesh_front_")
        pieces.append((n, c, []))
    dx, zs = PR.SEAM_DOWEL_X[1], P.TRAY_SPLIT_Z
    for name, z0, z1 in (("tray_lower", zs - 18, zs), ("tray_upper", zs, zs + 18)):
        win = box(dx - 14, P.TRAY_Y - PR.RIB_D - 1, z0, dx + 14, P.TRAY_Y + P.TRAY_T + 1, z1)
        pieces.append((name, printed[name] & win, []))
    out["coupon_dowels"] = pieces

    # T07 GPU carrier: the bay for the current card's positions (rail, tab pocket,
    # inserts, lip, tongue) and the end wall, full height
    k0 = P.GPU_SLOTS - P.GPU_NOW_SLOTS
    yb0 = shell.GPU_BAY_Y0
    yb1 = yb0 + P.CEM_BR_T[0] - P.CEM_BR_T[1] + (P.GPU_SLOTS - 1) * P.CEM_PITCH
    win = box(P.GPU_BRACKET_X - 16, yb0 + k0 * P.CEM_PITCH - 4, E.GPU_CARRIER_Z[0] - 1, E.X_R + 1, yb1 + 12, E.GPU_CARRIER_Z[1] + 1)
    out["coupon_gpu_bay"] = [("gpu_carrier", printed["gpu_carrier"] & win, [])]

    # T08 rear I/O aperture with an 8 mm frame (clear of the vents)
    io_y0, io_y1 = E.IO_Y0 - 0.5, E.IO_Y0 + P.IO_H + 0.5
    win = box(P.FRAME_D - 1, io_y0 - 8, P.BOARD_Z0 - 9, E.X_R + 1, io_y1 + 3.5, P.BOARD_Z0 + P.IO_L + 9)
    n, c = _piece(printed, "rear_panel_", win)
    out["coupon_rear_io"] = [(n, c, [])]

    # T09 PSU bracket: the frame round the PSU's rear face with its 4 screw pads
    s, y0 = P.PROFILE, P.PSU_Y0
    win = box(P.FRAME_D - 1, y0 - 6, s - 6, E.X_R + 1, y0 + P.PSU_H + 6, s + P.PSU_W + 6)
    out["coupon_psu_holes"] = [("psu_bracket", printed["psu_bracket"] & win, [])]

    # T11 top cover: the vent field's corner by the seam's magnet stripe: 3 slot columns, a magnet boss, the bar mesh
    x0, x1, y0, y1 = 155.0, E.TOP_SEAM_X + 2.5, 116.0, 186.0
    win = box(x0, y0, E.Z_PLATE - 1, x1, y1, E.Z_TOP + 1)
    n, c = _piece(printed, "top_cover_", win)
    bars = [b & win for b in E.top_mesh_bars(x0, x1) if _bb_overlap(b, win)]
    out["coupon_top_corner"] = [(n, c, [b for b in bars if b is not None and b.volume > 1e-3])]

    # T12 window module: the bezel's front-bottom corner with a snap peg, and one
    # magnet pair (bezel rim + the top fan plate's edge)
    pieces = []
    win = box(E.FRONT_IN - 1, P.FRAME_W - 8, -P.FLOOR_PLATE_T - 1, 40, E.Y_R + 1, 45)
    pieces.append(_piece(printed, "window_bezel_", win) + ([],))
    xm = E.WIN_MAG_X[0]
    win = box(xm - 15, P.FRAME_W - 4, E.WIN_MAG_Z - 18, xm + 15, E.Y_R + 1, E.Z_TOP + 1)   # incl. the plate-chamfer fill
    pieces.append(_piece(printed, "window_bezel_", win) + ([],))
    win = box(xm - 15, P.FRAME_W - 25, P.FRAME_H - 1, xm + 15, P.FRAME_W + 1, P.FRAME_H + P.TOP_PLATE_T + 1)
    pieces.append(_piece(printed, "top_fan_plate_", win) + ([],))
    out["coupon_window"] = pieces

    # T14 front cover side magnets: the cover's left edge round its side pair (pocket
    # COVER_MAG_PRELOAD forward of the plate's) and the front plate's left edge (printed solid)
    z = E.COVER_MAG_SIDE_Z
    pieces = [_piece(printed, "front_cover_", box(E.X_F - 1, E.Y_L - 1, z - 15, 1, -0.1, z + 15)) + ([],),
              _piece(printed, "mesh_cover_front_", box(E.FRONT_IN - 1, -1, z - 15, 1, 16, z + 15), also="mesh_front_") + ([],)]
    out["coupon_cover_magnets"] = pieces

    # T15 light inserts: 30 mm of three channels, one per print situation (the top
    # cover's skin, face down; the window bezel's bottom line, upright in the
    # standing bezel; its rear line, level in it), and the same 30 mm of each insert
    yc, zs0 = E.TOP_LINE_Y, E.Z_TOP - 4.0
    zb, xr = E.WIN_LINE_BOTTOM[0], E.WIN_LINE_REAR[0]
    big = 1e3
    out["coupon_light_channels"] = [
        _piece(printed, "top_cover_", box(100, yc - 7, zs0, 130, yc + 7, E.Z_TOP + 1)) + ([],),
        _piece(printed, "window_bezel_", box(100, P.FRAME_W - 1, zb - 8, 130, E.Y_R + 1, zb + 8)) + ([],),
        _piece(printed, "window_bezel_", box(xr - 8, P.FRAME_W - 1, 300, E.D + 1, E.Y_R + 1, 330)) + ([],)]
    out["coupon_light_inserts"] = [
        _piece(printed, "light_top_", box(100, -big, -big, 130, big, big)) + ([],),
        _piece(printed, "light_window_bottom_", box(100, -big, -big, 130, big, big)) + ([],),
        _piece(printed, "light_window_rear_", box(-big, -big, 300, big, big, 330)) + ([],)]

    # T13 sled template: two frames with standoff posts (the hole pattern is larger than the bed)
    tpl = PR.sled_template()
    out["coupon_sled_template_a"] = [(Rot(X=-90), tpl["a"], [])]    # world: posts point -y -> up
    out["coupon_sled_template_b"] = [(Rot(X=-90), tpl["b"], [])]
    return out
