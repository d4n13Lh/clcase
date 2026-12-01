"""All case dimensions in one place (millimetres).

Coordinate system (frame coordinates):
  X = depth, 0 at the FRONT face of the aluminium frame, increasing to the rear
  Y = width, 0 at the LEFT face of the frame (rear-chamber side), increasing
      toward the window side. NOTE: with +X to the rear and +Z up this is a
      left-handed frame; cad.assembly mirrors the model on export so the real
      case has the window on its right (see assembly.to_world).
  Z = height, 0 at the BOTTOM of the frame (top of the feet), increasing upward

Values marked ESTIMATE are not measured yet; see PLAN.md "To measure".
"""

# --- Outer shell -----------------------------------------------------------
FEET_H = 35.0           # frame bottom to floor: 17 mm skirt + 15 mm open intake gap (+3 floor plate)
PANEL_SIDE = 10.0       # left panel outside the frame (room for 25 mm corner chamfers)
PANEL_WINDOW = 8.0      # window side: printed bezel with a rebate for 4 mm acrylic
ACRYLIC_T = 4.0
PANEL_FRONT = 30.0      # 20 mm fin cover + 10 mm front plate (dust mesh printed in) on the frame's front faces
PANEL_REAR = 5.0        # flat rear panel behind the frame
TOP_PLATE_T = 10.0      # continuous top plate on the top rails: pockets underneath for the fan brackets
TOP_COVER_T = 18.0      # magnetic top cover (hollow): slot vents with the dust mesh printed in, top light line
PANEL_TOP = TOP_PLATE_T + TOP_COVER_T
FLOOR_PLATE_T = 3.0     # floor fan plate, under the bottom rails

# --- Aluminium frame (2020, slot 6 B-type) ---------------------------------
PROFILE = 20.0
SLOT_OPEN = 6.2         # 2020 slot 6 B-type: opening (measure your profile, suppliers vary)
SLOT_LIP = 1.8          # lip thickness
SLOT_DEPTH = 5.5        # face to slot bottom as modelled (keeps the core joined; real ~6)
SLOT_CAVITY_MODEL = 8.4 # cavity width as modelled (real ~11 mm)
COVER_T = 2.0           # printed sleeve / cover over any profile visible from inside
FRAME_D = 430.0         # X
FRAME_W = 280.0         # Y (+5 so the fan rows clear the post covers)
FRAME_H = 470.0         # Z

CASE_D = PANEL_FRONT + FRAME_D + PANEL_REAR      # 465
CASE_W = PANEL_SIDE + FRAME_W + PANEL_WINDOW     # 298
CASE_H = FEET_H + FRAME_H + PANEL_TOP            # 533

# --- Chambers (Y) -----------------------------------------------------------
TRAY_Y = 110.0          # left face of the motherboard tray
TRAY_T = 5.0
TRAY_X0 = 178.0         # D-open: main tray tiles start here; front-left zone is open main chamber
TRAY_STRIP_X0 = 145.0   # cable/grommet strip in front of the tray tiles
TRAY_POST_FRONT_X = 190.0   # front tray post (x .. x+20), behind the board
TRAY_POST_REAR_X = 410.0    # rear tray post (above the PSU), its rear face flush with the rear posts at x 430: centred on the
                            # slots it butts into (408.2 put it and the PSU rail 1.8 mm off them: review FRAME-01)
TRAY_SPLIT_Z = 240.0    # tray tiles split horizontally here (glued + 4 dowels into one sled)
INSERT_M3_D = 4.0       # heat-set insert hole (Ruthex M3, verify with coupon)
INSERT_M3_L = 5.7
INSERT_M3S_L = 4.0      # short M3 heat-set insert (<= 4 mm long, same hole): for the 5 mm tray plate
MAIN_FLOOR_Z = 30.0     # top of the floor-fan zone / floor grille

# --- Motherboard: ASUS TUF X670E-Plus, ATX, inverted ------------------------
BOARD_L = 305.0         # along Z (I/O edge at the bottom)
BOARD_W = 244.0         # along X
BOARD_T = 1.6
STANDOFF = 6.0          # brass M3 x 6 female-female standoff, M3 x 8 countersunk from the tray's back (ATX nominal 6.35)
BOARD_REAR_X = 428.0    # rear edge of the board
BOARD_Z0 = MAIN_FLOOR_Z + 25.0   # bottom edge of the board (the I/O edge, inverted)
# Positions measured from the ASUS product render (top-down, 2400 px, scaled to
# 305 x 244 mm = 6.84 px/mm), accuracy about +/- 2 mm. "Top edge" = the edge with
# the EPS connectors, which is the BOTTOM edge in the inverted layout.
SOCKET_FROM_IO_EDGE = 91.0     # socket centre from the top edge (centre of the 54 x 90 mm AM5 holes)
SOCKET_FROM_REAR = 128.0       # socket centre from the rear (I/O) edge
PCIE1_FROM_TOP = 184.0         # x16 slot (PCIEX16_1) centre line from the top edge
EPS_FROM_REAR = (41.0, 73.0)   # 2x 8-pin EPS along the top edge
ATX24_FROM_TOP = (56.0, 110.0) # 24-pin along the front edge (connector body, traced for cad/board.py)
# Mounting holes (from rear edge, from top edge), detected in the render and
# snapped to the ATX inch grid. Board holes are 3.96 mm.
BOARD_HOLES = [
    (32.4, 6.0), (164.7, 6.0), (237.1, 6.0),
    (9.8, 163.5), (164.7, 163.5), (237.1, 163.5),
    (9.8, 287.9), (164.7, 287.9), (237.1, 287.9),
]
# I/O shield opening (ATX 2.2, 3.3.5): 158.75 x 44.45, its bottom edge 3.81 mm
# below the board's top (component) surface
IO_L = 158.75           # along Z
IO_H = 44.45            # along Y (away from the board)
IO_BELOW_TOP = 3.81

# --- Cooler: be quiet! Silent Loop 2 360 ------------------------------------
# be quiet! dimension drawing (V1/21) and spec: radiator 394 = 15 (far tank,
# fill port) + 360 (core: 3 fans side by side, 120 pitch) + 19 (tube tank),
# 120 x 27; cooling block 94.5 x 80 x 54 (80 mm square body, 90 deg swivel
# fittings on one side). Tubes 400 mm, leaving the tube tank perpendicular to
# the radiator face (review photos).
PUMP_SIZE = 80.0        # pump block body, square
PUMP_H = 54.0           # height above the board
PUMP_FIT = 14.5         # fittings beyond the body (94.5 - 80), on the side toward the board's top edge
RAD_L = 394.0           # radiator length (vertical, tubes down)
RAD_W = 120.0
RAD_T = 27.0
RAD_TANK_TUBE = 19.0    # tube-end tank (bottom)
RAD_TANK_FAR = 15.0     # far tank with the fill port (top)
RAD_FAN_PITCH = 120.0
AIO_TUBE_D = 13.0       # sleeved tube, estimated from photos
AIO_TUBE_L = 400.0
FAN120_T = 25.0
RAD_X0 = 35.0           # front edge of radiator (centred between the front-left post and the left bar)
RAD_Y0 = 5.0            # radiator core y 5..32: on the inside of the hat brackets' plates (flush with the frame's outer left face)
LEFT_BAR_X = 170.0      # left bar (x 170..190): radiator brackets span the front-left post <-> it
RAD_Z0 = MAIN_FLOOR_Z   # bottom (tube end) of radiator

# --- GPU envelope (vertical, riser) ----------------------------------------
GPU_MAX_L = 360.0       # along X
GPU_MAX_H = 150.0       # along Z
GPU_MAX_T = 80.0        # along Y (4-slot)
GPU_NOW = (320.0, 140.2, 57.8)   # ASUS TUF RX 6800 XT OC: L x H x T, ASUS spec sheet, 2.9 slots
GPU_NOW_MASS = 1.73     # kg, one review-based figure (1727 g); reference 6800 XT 1.50, XFX Merc 1.79
GPU_DESIGN_MASS = 2.5   # kg, design load for the GPU mount (future high-end cards)
GPU_GAP_TO_BOARD = 30.0  # board to the board-side edge of the slot bay (a 4-slot card's backplate)
# The real case is the mirror of these design coordinates (window on the right,
# inverted board): a vertical card with its fans to the window and its ports at
# the rear has its gold contacts at the TOP. The riser's slot hangs above it.
GPU_EDGE_Z = MAIN_FLOOR_Z + 328.0   # 358: the card's top edge (PCB edge at the gold contacts); the
                                    # riser (length still open, be quiet! 180 mm modelled) runs up from the
                                    # board's x16 slot (z 239) behind the card
GPU_Z0 = GPU_EDGE_Z - 150.0         # 208: bottom of the 150 mm envelope (power connectors, cables below)
GPU_CABLE_CLEAR = 40.0  # above the top edge for 8-pin / 12V-2x6 cables
GPU_BRACKET_X = FRAME_D - 9.5   # 420.5: outer face of the card's I/O bracket (its tab bends outward
                                # and lies inside the rear panel)
GPU_SLOTS = 4                   # slot bay positions; a card sits in the window-side ones
GPU_NOW_SLOTS = 3               # 2.9-slot card -> 3-slot bracket
# PCIe add-in card standard (PCI Express CEM r2.0, Fig. 6-2 / 6-4 / 6-16). Card
# frame: h up from the riser's slot board, t from the PCB's secondary (back) side,
# + toward the backplate; the component side (cooler, fans) is -t.
CEM_EDGE_H = 16.15        # card's bottom edge above the slot board
CEM_TAB_H = 100.36        # underside of the bracket tab above the card's bottom edge
CEM_SHEET = 0.86          # bracket sheet
CEM_TAB_OUT = 11.43       # tab length beyond the bracket's outer face (it bends outward)
CEM_SCREW_OUT = 5.08      # screw centre outside the bracket's outer face
CEM_SCREW_T = 2.84        # screw centre beyond the PCB's secondary side
CEM_BR_T = (4.11, -14.31) # single-slot bracket edges (t)
CEM_PITCH = 20.32         # slot pitch
CEM_OPEN_H = (17.31, 107.21)   # connector opening of the bracket (h)
CEM_BODY_H = 4.62         # bottom of the bracket body; the tongue reaches down to -2.65
CEM_TONGUE_H = -2.65
CEM_FINGERS = (47.4, 131.4)    # x16 contacts, from the bracket's outer face (datum A at 59.05)

# --- PSU: be quiet! Dark Power 12 1000 W ------------------------------------
PSU_L = 175.0           # along X
PSU_W = 150.0           # along Z (standing on its side)
PSU_H = 86.0            # along Y, fan faces the left panel
PSU_Y0 = 5.0            # PSU's left face: 5 mm air for its fan behind the left panel; leaves a cable channel between
                        # the PSU and the sled (EPS route behind the sled). The rear-left post starts above the PSU
                        # (review FRAME-03 / INT-01, option 3, 2026-12-01)
PSU_CABLE_CLEAR = 35.0  # modular connectors in front of the PSU
PSU_REAR_X = 430.0      # PSU rear face flush with the frame rear; rear tray post starts above it
PSU_RAIL_Z = 172.0      # 2020 member above the PSU (y 0..110): PSU top stop, base of the rear-left and rear tray posts
PSU_MAX_L = 220.0       # longest PSU the bay takes: front face at post_tray_front's rear face (x 210); keep-out zone psu_max_zone

# --- Fans -------------------------------------------------------------------
FAN140 = 140.0
FAN140_T = 25.0
FAN140_HOLES = 124.5    # screw pattern (square), 4.3 mm holes in the fan
FAN120_HOLES = 105.0
FAN_SCREW_CLEAR = 4.6   # clearance for standard self-tapping fan screws
M5_CLEAR = 5.5
FAN_Y0 = 115.0          # main-chamber fan rows between tray (115) and right posts (260)
FRONT_FAN_X0 = -10.0    # front face of the 10 mm front plate (x -10..0), which lies on the frame's front faces
FRONT_FAN_POST_X = 23.0 # rear face of the front fan carriers (they span the two front corner posts)
FAN_TILE_T = 3.0

# --- Clearances -------------------------------------------------------------
WINDOW_GAP_MIN = 40.0   # GPU fans to window
