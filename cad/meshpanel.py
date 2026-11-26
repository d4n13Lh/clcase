"""Mesh panels: printed separately, attached only to a cover piece (never to the case).

Every intake cover holds its own fine-mesh panel directly behind its slots,
so taking the cover off brings the mesh with it, and no air reaches a fan
without passing the mesh. The covers print outer face on the bed, so the
panel's seat is open upward while printing: rails rise from the skin and
their 45° dovetail faces print without supports.

Panel: frame (rim, 3.6 mm) + two crossed bar layers (0.6 mm bars, 2 mm pitch,
1.4 mm openings) on the face that lies against the skin; prints mesh down.
Bevelled (45°) edges slide under the covers' dovetail rails; ONE M3 screw
stops each panel.

  A  189 x 213  top cover halves (2), rear bottom plate half (1): both long
               edges bevelled, slides out through the cover's seam face; end
               block at the outer end: horizontal M3 into an insert in the top
               cover's end wall, or vertical M3 from below through the bottom
               plate into the block's insert
  B  178 x 213  front bottom plate half (shorter: clear of the front feet)
  C  148 x 140  fin cover, one per front fan (3): one bevelled edge slides 6 mm
               into the dovetail at the window side; countersunk M3 through the
               other rim into an insert in the fin cover's tie bar
  D  148 x 140  PSU intake in the left panel's hollow: C + a tab that lies on
               a boss beside the panel (M3 into a short insert)

Local frame: u, v in plane (centred), w = 0 is the mesh face (against the
skin), the frame goes to w = T toward the inside.
"""

from build123d import Compound, Location, Plane, Polyline, extrude, make_face

from .shell import MESH, box, cyl, one

T = 3.6                       # panel thickness
LAYER, BAR, PITCH = 1.0, 0.6, 2.0
GAP = 0.3                     # sliding clearance at the dovetails
RAIL_W = 3.0                  # dovetail rail wall at its base
TRAVEL = 6.0                  # short slide for C / D (drop in, slide under the dovetail)
BLOCK = (8.0, 24.0, 6.5)      # end block of A / B (along u, along v, height)
BLOCK_HOLE_W = 4.5            # horizontal M3 clearance hole height in the block
INSERT_D, INSERT_L = 4.0, 5.7  # M3 heat-set insert hole
INSERT_SHORT = 4.0             # short M3 insert (boss / thin walls)
TAB = (18.0, 16.0, 2.0)       # D: tab beyond the -u end (length, width, thickness)
TAB_HOLE = 12.0               # D: tab hole / boss centre distance beyond the -u edge
BOSS_D = 9.0

SPECS = {
    #        u      v     rim_u rim_v bevels          extras
    "A": dict(u=189.0, v=213.0, ru=8.0, rv=8.0, bevel=("+v", "-v"), block=True),
    "B": dict(u=178.0, v=213.0, ru=8.0, rv=8.0, bevel=("+v", "-v"), block=True),
    "C": dict(u=148.0, v=140.0, ru=8.0, rv=4.0, bevel=("+u",), csk=True),
    "D": dict(u=148.0, v=140.0, ru=8.0, rv=4.0, bevel=("+u",), tab=True),
}


def mesh_rect(kind):
    """(u0, v0, u1, v1) of the open mesh area, local."""
    s = SPECS[kind]
    return (-s["u"] / 2 + s["ru"], -s["v"] / 2 + s["rv"], s["u"] / 2 - s["ru"], s["v"] / 2 - s["rv"])


def _prism_uw(pts_uw, v0, v1):
    """Prism from a (u, w) polygon, extruded along v from v0 to v1."""
    f = make_face(Polyline(*[(u, v0, w) for u, w in pts_uw], close=True))
    return extrude(f, amount=v1 - v0, dir=(0, 1, 0))


def _prism_vw(pts_vw, u0, u1):
    f = make_face(Polyline(*[(u0, v, w) for v, w in pts_vw], close=True))
    return extrude(f, amount=u1 - u0, dir=(1, 0, 0))


def _bevel_cut(edge, s):
    """Removes the 45° bevel (full thickness) on one edge: narrower at w = T."""
    hu, hv = s["u"] / 2, s["v"] / 2
    if edge in ("+u", "-u"):
        tri = [(hu, -0.01), (hu + 5, -0.01), (hu + 5, T + 1), (hu - T - 1, T + 1)]
        if edge == "-u":
            tri = [(-a, w) for a, w in tri]
        return _prism_uw(tri, -hv - 1, hv + 1)
    tri = [(hv, -0.01), (hv + 5, -0.01), (hv + 5, T + 1), (hv - T - 1, T + 1)]
    if edge == "-v":
        tri = [(-a, w) for a, w in tri]
    return _prism_vw(tri, -hu - 1, hu + 1)


def _frame(kind):
    s = SPECS[kind]
    hu, hv = s["u"] / 2, s["v"] / 2
    u0, v0, u1, v1 = mesh_rect(kind)
    f = box(-hu, -hv, 0, hu, hv, T) - box(u0, v0, -1, u1, v1, T + 1)
    long_u = s["u"] >= s["v"]
    for k in (-1, 1):                                    # two cross ribs across the long side (behind the mesh)
        if long_u:
            f += box(k * s["u"] / 6 - 1.5, v0, 2 * LAYER, k * s["u"] / 6 + 1.5, v1, T)
        else:
            f += box(u0, k * s["v"] / 6 - 1.5, 2 * LAYER, u1, k * s["v"] / 6 + 1.5, T)
    for e in s["bevel"]:
        f -= _bevel_cut(e, s)
    if s.get("block"):                                   # end block at -u: horizontal hole (-v side), insert from the mesh face (+v side)
        bu, bv, bh = BLOCK
        f += box(-hu, -bv / 2, 0, -hu + bu, bv / 2, bh)
        f -= cyl("x", (-hu + bu / 2, -6.0, BLOCK_HOLE_W), 1.7, bu + 2)
        f -= cyl("z", (-hu + bu / 2, 6.0, INSERT_L / 2 - 0.01), INSERT_D / 2, INSERT_L)
    if s.get("csk"):                                     # countersunk M3 through the -u rim, head at w = T
        cu = -hu + s["ru"] / 2
        f -= cyl("z", (cu, 0, T / 2), 1.7, T + 2)
        f -= cyl("z", (cu, 0, T - 0.9), 3.2, 1.8)
    if s.get("tab"):                                     # tab on the -u rim, lying on a boss on the cover
        tl, tw, tt = TAB
        f += box(-hu - tl, -tw / 2, T, -hu + s["ru"] - 1, tw / 2, T + tt)
        f -= cyl("z", (-hu - TAB_HOLE, 0, T + tt / 2), 1.7, tt + 2)
    return f


def panel_model(kind):
    """Model form (fit checks, render): frame + a 2 mm sheet where the mesh is."""
    u0, v0, u1, v1 = mesh_rect(kind)
    return _frame(kind) + box(u0 - 0.5, v0 - 0.5, 0, u1 + 0.5, v1 + 0.5, 2 * LAYER)


def panel_print(kind):
    """Print form: frame + two crossed bar layers as separate overlapping
    bodies (the slicer merges them). Prints mesh face down."""
    u0, v0, u1, v1 = mesh_rect(kind)
    bodies = [_frame(kind)]
    a = u0 - 0.5
    while a < u1 + 0.5 - BAR:
        bodies.append(box(a, v0 - 0.5, 0, a + BAR, v1 + 0.5, LAYER))
        a += PITCH
    a = v0 - 0.5
    while a < v1 + 0.5 - BAR:
        bodies.append(box(u0 - 0.5, a, LAYER, u1 + 0.5, a + BAR, 2 * LAYER))
        a += PITCH
    return Compound(children=bodies)


# --- cover-side features (local frame of the panel in its final position) ----

def dovetail(kind, edge, lo, hi):
    """Rail wall with the 45° dovetail face over one bevelled edge, running
    from lo to hi along the edge."""
    s = SPECS[kind]
    if edge in ("+u", "-u"):
        a = s["u"] / 2 + GAP
        poly = [(a, 0), (a + RAIL_W, 0), (a + RAIL_W, T), (a - T, T)]
        if edge == "-u":
            poly = [(-x, w) for x, w in poly]
        return _prism_uw(poly, lo, hi)
    a = s["v"] / 2 + GAP
    poly = [(a, 0), (a + RAIL_W, 0), (a + RAIL_W, T), (a - T, T)]
    if edge == "-v":
        poly = [(-x, w) for x, w in poly]
    return _prism_vw(poly, lo, hi)


def tab_boss(kind):
    """D: boss under the tab (skin to w = T - 0.1) with a short M3 insert."""
    s = SPECS[kind]
    cu = -s["u"] / 2 - TAB_HOLE
    b = cyl("z", (cu, 0, (T - 0.1) / 2 - 1.5), BOSS_D / 2, T - 0.1 + 3)
    return b, cyl("z", (cu, 0, T - 0.1 - INSERT_SHORT / 2 + 0.01), INSERT_D / 2, INSERT_SHORT)


def place(part, origin, u_dir, w_dir):
    return Location(Plane(origin, x_dir=u_dir, z_dir=w_dir)) * part


# --- where the panels go ---------------------------------------------------------

def placements():
    """(name, kind, origin (mesh-face centre), u_dir, w_dir)."""
    from . import exterior as E
    zs = E.Z_TOP - E.TOP_SKIN
    out = [
        ("mesh_panel_top_1", "A", (E.TOP_PANEL_X[0], E.MESH_YC, zs), (1, 0, 0), (0, 0, -1)),
        ("mesh_panel_top_2", "A", (E.TOP_PANEL_X[1], E.MESH_YC, zs), (-1, 0, 0), (0, 0, -1)),
        ("mesh_panel_bottom_1", "B", (E.BOTTOM_PANEL_X[0], E.MESH_YC, E.Z_BOT + E.BOTTOM_T), (1, 0, 0), (0, 0, 1)),
        ("mesh_panel_bottom_2", "A", (E.BOTTOM_PANEL_X[1], E.MESH_YC, E.Z_BOT + E.BOTTOM_T), (-1, 0, 0), (0, 0, 1)),
    ]
    from .brackets import FRONT_ZC
    from .shell import FAN_YC
    for i, zc in enumerate(FRONT_ZC):
        out.append((f"mesh_panel_front_{i+1}", "C", (E.FRONT_PANEL_X, FAN_YC, zc), (0, 1, 0), (1, 0, 0)))
    out.append(("mesh_panel_psu", "D", E.PSU_PANEL_C, (1, 0, 0), (0, 1, 0)))
    return out


def kind_of(name):
    for n, k, *_ in placements():
        if n == name:
            return k
    return None


def placed(name, part):
    for n, k, o, u, w in placements():
        if n == name:
            return place(part, o, u, w)
    raise KeyError(name)


def panels():
    cache, out = {}, {}
    for name, kind, o, u, w in placements():
        if kind not in cache:
            cache[kind] = panel_model(kind)
        out.update(one(name, place(cache[kind], o, u, w), MESH))
    return out


def mesh_area_world(name, w0=-50.0, w1=50.0):
    """Box of a placed panel's open mesh area, extended along w (coverage checks)."""
    kind = kind_of(name)
    u0, v0, u1, v1 = mesh_rect(kind)
    return placed(name, box(u0, v0, w0, u1, v1, w1))
