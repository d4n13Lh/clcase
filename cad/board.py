"""ASUS TUF Gaming X670E-Plus, simplified (no small parts).

Layout traced from the ASUS top-down product render scaled to 305 x 244 mm
(6.85 px/mm, about +/- 2 mm), the same source as the socket and hole
positions in params.py. Heights above the PCB are estimates.

Built in board coordinates: u = from the rear (I/O) edge, w = from the top
(EPS) edge, n = up from the PCB's component side, then placed inverted on the
sled. Returns several bodies so the render can give each its material:

  motherboard              PCB with the 9 mounting holes
  motherboard_heatsinks    I/O cover, VRM, M.2 and chipset heatsinks
  motherboard_trim         logo plates, lettering, slot latches (grey)
  motherboard_metal        AM5 retention frame, armoured x16 slot, battery
  motherboard_connectors   DIMM and PCIe slots, power, SATA and headers (black)
  motherboard_caps         gold audio capacitors
  motherboard_led          the TUF light strip on the front edge
"""

from build123d import (
    Align, Box, Color, Cylinder, Polyline, Pos, Rot, Text, extrude, make_face, mirror, Plane,
)

from . import params as P

MIN3 = (Align.MIN, Align.MIN, Align.MIN)
SURF_Y = P.TRAY_Y + P.TRAY_T + P.STANDOFF + P.BOARD_T     # component side of the PCB (design y)

# heights above the PCB (estimates)
H_IO, H_VRM, H_M2, H_CHIP = 34.0, 30.0, 9.0, 11.0
H_DIMM, H_PCIE, H_POWER = 9.0, 11.3, 13.0
IO_COVER_W = 158.0          # the I/O cover runs from the top edge to here
IO_DEPTH = 8.0              # the port block (io_shield) at the rear edge: the I/O cover and its trim start behind it


def b(u0, w0, u1, w1, h, n0=0.0):
    return Pos(u0, w0, n0) * Box(u1 - u0, w1 - w0, h, align=MIN3)


def pg(pts, h, n0=0.0):
    return Pos(0, 0, n0) * extrude(make_face(Polyline(*pts, close=True)), amount=h)


def cz(u, w, r, h, n0=0.0):
    return Pos(u, w, n0) * Cylinder(r, h, align=(Align.CENTER, Align.CENTER, Align.MIN))


def text(s, u, w, size, h, n0, rot=0.0):
    """Lettering as seen on the board (reads left to right along u). The board
    frame (u, w, n) is mirrored against the picture (w runs down), so the
    letters are mirrored here; the export mirror (assembly.to_world) makes them
    read correctly again."""
    t = extrude(Text(s, font_size=size, align=(Align.MIN, Align.MIN)), amount=h)
    t = mirror(Rot(Z=rot) * t, Plane.XZ)
    return Pos(u, w, n0) * t


def to_design(part):
    """Board frame -> design frame: x = BOARD_REAR_X - u, y = SURF_Y + n, z = BOARD_Z0 + w."""
    return Pos(P.BOARD_REAR_X, SURF_Y, P.BOARD_Z0) * (Rot(Z=180) * (Rot(X=90) * part))


def slot(u0, w0, u1, w1, h):
    """Connector body with a groove along it."""
    s = b(u0, w0, u1, w1, h)
    cw = (w0 + w1) / 2
    return s - b(u0 + 1.5, cw - 0.8, u1 - 1.5, cw + 0.8, h, n0=3.0)


def motherboard():
    pcb = b(0, 0, P.BOARD_W, P.BOARD_L, P.BOARD_T, n0=-P.BOARD_T)
    for fr, ft in P.BOARD_HOLES:
        pcb -= cz(fr, ft, 1.98, 4, n0=-2)

    # --- heatsinks (dark grey) ---
    hs = pg([(IO_DEPTH, 0), (18, 0), (40, 14), (40, IO_COVER_W), (IO_DEPTH, IO_COVER_W)], H_IO)   # I/O cover
    left = b(40, 14, 72, 150, H_VRM)                                           # VRM, along the I/O cover
    for w in (33.0, 57.0, 81.0, 105.0, 130.0):
        left -= b(39, w - 0.8, 73, w + 0.8, 8, n0=H_VRM - 8)
    top = b(80, 3, 171, 33, H_VRM) + b(60, 12, 82, 33, H_VRM)                # VRM, along the top edge
    for u in (92.0, 111.5, 130.5, 149.5):
        top -= b(u - 0.8, 2, u + 0.8, 34, 8, n0=H_VRM - 8)
    hs += left + top
    hs += pg([(61, 150.5), (178, 150.5), (178, 173), (55, 173), (55, 157)], H_M2)          # M.2_1 (PCIe 5.0)
    hs += pg([(41, 194.5), (220, 194.5), (220, 227.5), (100, 227.5), (95, 238), (42, 238),
              (33, 229), (33, 202)], H_CHIP)                                               # chipset + M.2_2
    hs += pg([(47, 255), (229.5, 255), (235, 261), (235, 277), (47, 277)], H_M2)            # M.2_3 / M.2_4
    hs += b(3, 256, 22, 278, 4)                                                            # audio cover
    for k in range(12):                                                                    # solid caps beside the socket
        hs += cz(85.4, 38.7 + k * 6.75, 2.7, 8)

    # --- trim (grey): logo plates, lettering, latches ---
    trim = b(IO_DEPTH + 1, 36, 37, 128, 0.6, n0=H_IO)                         # logo plate on the I/O cover
    trim += text("TUF GAMING", 17, 125, 5.5, 0.4, H_IO + 0.6, rot=90)
    trim += b(IO_DEPTH + 1, 4, 30, 7, 0.4, n0=H_IO)                           # hatch marks
    trim += text("TUF", 130, 221, 20, 0.5, H_CHIP)
    trim += text("GAMING", 172, 212.5, 8.5, 0.5, H_CHIP)
    trim += text("GET TUF. GAME TOUGH", 172, 220, 3.2, 0.5, H_CHIP)
    trim += b(172, 214, 216, 214.6, 0.5, n0=H_CHIP)
    trim += text("M.2 PCIe 5.0", 128, 160, 3.4, 0.4, H_M2)

    # --- metal: AM5 frame + lever, armoured x16 slot, battery ---
    metal = b(101.5, 55, 155, 123, 7) - b(108, 62, 148.5, 116, 7, n0=3)
    metal += Pos(158, 64, 4) * Rot(X=-90) * Cylinder(1.0, 62, align=(Align.CENTER, Align.CENTER, Align.MIN))
    metal += slot(41.3, 178.5, 131, 188.7, H_PCIE)                            # PCIEX16_1 (riser plugs in here)
    metal += cz(35, 268, 10, 3.2)

    # --- connectors (black plastic) ---
    con = b(41, 0, 58.5, 9.6, H_POWER) + b(61, 0, 79, 9.6, H_POWER)           # 2 x 8-pin EPS
    con += b(233, 56, 243.4, 110, H_POWER)                                    # 24-pin
    for i, c in enumerate((185.0, 194.5, 204.0, 213.0)):                      # 4 x DDR5: A1 / B1 black, A2 / B2 grey
        dimm = b(c - 3.2, 20, c + 3.2, 158, H_DIMM) - b(c - 0.7, 21, c + 0.7, 157, H_DIMM, n0=3)
        if i % 2:
            trim += dimm
        else:
            con += dimm
        trim += b(c - 3.2, 14, c + 3.2, 20, H_DIMM + 4) + b(c - 3.2, 158, c + 3.2, 163, H_DIMM + 2)
    con += slot(41.3, 241, 80, 248.5, H_PCIE)                                 # PCIEX4
    con += slot(41.3, 282.5, 131, 290, H_PCIE)                                # PCIEX16_2
    trim += b(131, 177.5, 147, 189.5, 9) + b(131, 282, 147, 290.5, 9)         # x16 latches
    con += b(233, 195, 244, 227, 15)                                          # SATA, right-angled, stacked
    con += b(152, 296, 167, 303, 9) + b(169, 296, 184, 303, 9)                # SATA at the bottom edge
    con += b(173, 2, 205, 7, 7)                                               # fan headers
    con += b(233, 113, 239, 128, 9) + b(232, 133, 240, 155, 9)                # front USB-C / USB 3 headers
    for u0, u1 in ((55, 76), (101, 146), (186, 242)):                         # bottom-edge headers
        con += b(u0, 295, u1, 302, 9)
    con += b(17, 213, 30, 226, 1.4)                                           # super I/O chip

    caps = None
    for u, w in ((26, 280), (19.7, 286.5), (26, 287), (19.7, 294), (26, 294), (19.7, 301), (26, 301)):
        c = cz(u, w, 3.0, 10)
        caps = c if caps is None else caps + c

    led = b(240.5, 224, 244, 268, 1.5)

    out = {}
    for name, part, color in (
        ("motherboard", pcb, Color(0.05, 0.06, 0.05)),
        ("motherboard_heatsinks", hs, Color(0.16, 0.16, 0.17)),
        ("motherboard_trim", trim, Color(0.45, 0.46, 0.47)),
        ("motherboard_metal", metal, Color(0.75, 0.75, 0.77)),
        ("motherboard_connectors", con, Color(0.03, 0.03, 0.03)),
        ("motherboard_caps", caps, Color(0.8, 0.62, 0.25)),
        ("motherboard_led", led, Color(1.0, 0.45, 0.05)),
    ):
        d = to_design(part)
        d.label, d.color = name, color
        out[name] = d
    return out


# rear I/O as seen from the rear: (w0, w1, n0, n1) per port, positions estimated
# from the ASUS I/O photo
IO_PORTS = [
    (12, 27, 2, 8), (12, 28, 12, 20),                          # HDMI, DisplayPort
    (33, 47, 2, 8), (33, 47, 10.5, 16.5),                      # 2 x USB 10G
    (54, 64, 2.5, 6), (52, 66, 10.5, 16.5),                    # USB-C, USB
    (73, 83, 2.5, 6), (71, 85, 10.5, 16.5), (70, 86, 19, 32),  # USB-C 20G, USB 10G, 2.5G LAN
    (94, 108, 2, 8), (94, 108, 10.5, 16.5), (94, 108, 19, 25), (94, 108, 27.5, 33.5),   # 4 x USB
    (117, 127, 3, 8),                                          # BIOS flashback button
]
IO_JACKS = [(122, 18), (122, 28), (136, 8), (136, 18), (136, 28)]   # audio (w, n)


def io_shield():
    """Pre-mounted I/O shield as the rear-panel check sees it: the ATX aperture
    area (158.75 x 44.45, from 3.81 mm below the board's top surface), 8 mm deep
    inside the board edge, with the ports recessed into its rear face."""
    y0 = SURF_Y - P.IO_BELOW_TOP
    x1 = P.BOARD_REAR_X
    s = Pos(x1 - IO_DEPTH, y0, P.BOARD_Z0) * Box(IO_DEPTH, P.IO_H, P.IO_L, align=MIN3)
    s -= Pos(x1 - IO_DEPTH - 1, SURF_Y - P.BOARD_T, P.BOARD_Z0 - 1) * Box(IO_DEPTH + 2, P.BOARD_T, P.IO_L + 2, align=MIN3)   # the PCB runs through
    for w0, w1, n0, n1 in IO_PORTS:
        s -= Pos(x1 - 1.5, SURF_Y + n0, P.BOARD_Z0 + w0) * Box(2, n1 - n0, w1 - w0, align=MIN3)
    for w, n in IO_JACKS:
        s -= Pos(x1 - 1.5, SURF_Y + n, P.BOARD_Z0 + w) * Rot(Y=90) * Cylinder(3.0, 2, align=(Align.CENTER, Align.CENTER, Align.MIN))
    s.label, s.color = "io_shield", Color(0.55, 0.57, 0.6)
    return s
