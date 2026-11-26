"""Geometry helpers: 2020 profile and simple reference envelopes for components."""

from build123d import (
    Align, Box, Circle, Color, Cylinder, Location, Part, Pos, Rectangle, Rot,
    extrude,
)

from . import params as P

MIN3 = (Align.MIN, Align.MIN, Align.MIN)


def place_min(part: Part, x: float, y: float, z: float) -> Part:
    """Move a part so its bounding-box minimum corner sits at (x, y, z)."""
    bb = part.bounding_box()
    return part.moved(Location((x - bb.min.X, y - bb.min.Y, z - bb.min.Z)))


def block(name: str, size, at, color) -> Part:
    """Axis-aligned box with its min corner at `at`."""
    b = Pos(*at) * Box(*size, align=MIN3)
    b.label = name
    b.color = Color(*color) if isinstance(color, tuple) else Color(color)
    return b


def profile_2020(name: str, length: float, axis: str, at) -> Part:
    """Simplified 2020 slot-6 profile along `axis`, min corner at `at`."""
    s = P.PROFILE
    sec = Rectangle(s, s)
    # T-slot (slot 6, B-type): 6.2 mm opening through 1.8 mm lips, cavity
    # behind (modelled 8.4 mm wide so the core stays joined; real ~11 mm)
    op, lip, cav, depth = P.SLOT_OPEN, P.SLOT_LIP, P.SLOT_CAVITY_MODEL, P.SLOT_DEPTH
    for ang in (0, 90, 180, 270):
        r = Rot(Z=ang)
        sec -= r * Pos(0, s / 2 - lip / 2) * Rectangle(op, lip + 0.02)
        sec -= r * Pos(0, s / 2 - lip - (depth - lip) / 2) * Rectangle(cav, depth - lip)
    sec -= Circle(2.1)
    p = extrude(sec, amount=length)
    if axis == "x":
        p = Rot(Y=90) * p
    elif axis == "y":
        p = Rot(X=-90) * p
    p = place_min(p, *at)
    p.label = name
    p.color = Color(0.12, 0.12, 0.13)
    return p


def fan(name: str, size: float, thick: float, normal: str, at, rgb=True) -> Part:
    """Fan as a square frame with a round bore and a hub; `normal` is the airflow axis."""
    dims = {"x": (thick, size, size), "y": (size, thick, size), "z": (size, size, thick)}[normal]
    f = Pos(*at) * Box(*dims, align=MIN3)
    c = [a + d / 2 for a, d in zip(at, dims)]
    f -= _axial(normal, c, size / 2 - 3, thick + 2)
    f += _axial(normal, c, size * 0.19, thick)
    f.label = name
    f.color = Color(0.1, 0.1, 0.11)
    return f


def fan_ring(name: str, size: float, thick: float, normal: str, at) -> Part:
    """Glowing RGB ring inside the fan bore (rendered emissive)."""
    dims = {"x": (thick, size, size), "y": (size, thick, size), "z": (size, size, thick)}[normal]
    c = [a + d / 2 for a, d in zip(at, dims)]
    r = _axial(normal, c, size / 2 - 3.5, 3) - _axial(normal, c, size / 2 - 7, 4)
    r.label = f"{name}_ring"
    r.color = Color(0.1, 1.0, 0.2)
    return r


def _axial(normal, c, r, length):
    cy = Cylinder(r, length)
    if normal == "x":
        cy = Rot(Y=90) * cy
    elif normal == "y":
        cy = Rot(X=90) * cy
    return Pos(*c) * cy
