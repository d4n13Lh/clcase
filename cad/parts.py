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
    slot_w, slot_d = 6.2, 6.0
    for dx, dy, w, h in [
        (0, s / 2 - slot_d / 2, slot_w, slot_d),
        (0, -s / 2 + slot_d / 2, slot_w, slot_d),
        (s / 2 - slot_d / 2, 0, slot_d, slot_w),
        (-s / 2 + slot_d / 2, 0, slot_d, slot_w),
    ]:
        sec -= Pos(dx, dy) * Rectangle(w, h)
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
