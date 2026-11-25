"""All case dimensions in one place (millimetres).

Coordinate system (frame coordinates):
  X = depth, 0 at the FRONT face of the aluminium frame, increasing to the rear
  Y = width, 0 at the LEFT face of the frame (rear-chamber side), increasing to
      the right (window side)
  Z = height, 0 at the BOTTOM of the frame (top of the feet), increasing upward

Values marked ESTIMATE are not measured yet; see PLAN.md "To measure".
"""

# --- Outer shell -----------------------------------------------------------
FEET_H = 25.0           # feet below the frame
PANEL_SIDE = 5.0        # left panel / window assembly thickness outside the frame
PANEL_FRONT = 20.0      # front panel + grille depth in front of the frame
PANEL_REAR = 5.0        # rear panel behind the frame
PANEL_TOP = 5.0         # top panel above the frame

# --- Aluminium frame (2020, slot 6 B-type) ---------------------------------
PROFILE = 20.0
COVER_T = 2.0           # printed sleeve / cover over any profile visible from inside
FRAME_D = 430.0         # X
FRAME_W = 280.0         # Y (+5 so the fan rows clear the post covers)
FRAME_H = 470.0         # Z

CASE_D = PANEL_FRONT + FRAME_D + PANEL_REAR      # 455
CASE_W = 2 * PANEL_SIDE + FRAME_W                # 285
CASE_H = FEET_H + FRAME_H + PANEL_TOP            # 500

# --- Chambers (Y) -----------------------------------------------------------
TRAY_Y = 110.0          # left face of the motherboard tray
TRAY_T = 5.0
TRAY_X0 = 180.0         # D-open: tray starts here; front-left zone is open main chamber
MAIN_FLOOR_Z = 30.0     # top of the floor-fan zone / floor grille

# --- Motherboard: ASUS TUF X670E-Plus, ATX, inverted ------------------------
BOARD_L = 305.0         # along Z (I/O edge at the bottom)
BOARD_W = 244.0         # along X
BOARD_T = 1.6
STANDOFF = 6.35
BOARD_REAR_X = 428.0    # rear edge of the board
BOARD_Z0 = MAIN_FLOOR_Z + 25.0   # bottom edge of the board (the I/O edge, inverted)
# Positions measured from the ASUS product render (top-down, 2400 px, scaled to
# 305 x 244 mm = 6.84 px/mm), accuracy about +/- 2 mm. "Top edge" = the edge with
# the EPS connectors, which is the BOTTOM edge in the inverted layout.
SOCKET_FROM_IO_EDGE = 90.0     # socket centre from the top (EPS/I-O) edge
SOCKET_FROM_REAR = 130.0       # socket centre from the rear (I/O) edge
PCIE1_FROM_TOP = 184.0         # x16 slot (PCIEX16_1) centre line from the top edge
EPS_FROM_REAR = (41.0, 73.0)   # 2x 8-pin EPS along the top edge
ATX24_FROM_TOP = (57.0, 124.0) # 24-pin along the front edge
# I/O shield opening
IO_L = 158.75           # along Z
IO_H = 44.45            # along Y (away from the board)

# --- Cooler: be quiet! Silent Loop 2 360 ------------------------------------
PUMP_SIZE = 72.0        # pump block footprint (square), generous envelope, not measured (accepted)
PUMP_H = 70.0           # height above the board, generous envelope, not measured (accepted)
RAD_L = 394.0           # radiator length (vertical, tubes down)
RAD_W = 120.0
RAD_T = 27.0
FAN120_T = 25.0
RAD_X0 = 50.0           # front edge of radiator
RAD_Z0 = MAIN_FLOOR_Z   # bottom (tube end) of radiator

# --- GPU envelope (vertical, riser) ----------------------------------------
GPU_MAX_L = 360.0       # along X
GPU_MAX_H = 150.0       # along Z
GPU_MAX_T = 80.0        # along Y (4-slot)
GPU_NOW = (320.0, 140.2, 57.8)   # ASUS TUF RX 6800 XT OC: L x H x T, ASUS spec sheet, 2.9 slots
GPU_NOW_MASS = 1.73     # kg, one review-based figure (1727 g); reference 6800 XT 1.50, XFX Merc 1.79
GPU_DESIGN_MASS = 2.5   # kg, design load for the GPU mount (future high-end cards)
GPU_GAP_TO_BOARD = 30.0  # PCB to GPU backplate                    ESTIMATE
GPU_Z0 = MAIN_FLOOR_Z + 185.0
GPU_CABLE_CLEAR = 40.0  # above the top edge for 8-pin / 12V-2x6 cables

# --- PSU: be quiet! Dark Power 12 1000 W ------------------------------------
PSU_L = 175.0           # along X
PSU_W = 150.0           # along Z (standing on its side)
PSU_H = 86.0            # along Y, fan faces the left panel
PSU_CABLE_CLEAR = 35.0  # modular connectors in front of the PSU

# --- Fans -------------------------------------------------------------------
FAN140 = 140.0
FAN140_T = 25.0
FAN_Y0 = 115.0          # main-chamber fan rows: exactly fill the 140 mm between tray (115) and right posts (255)

# --- Clearances -------------------------------------------------------------
WINDOW_GAP_MIN = 40.0   # GPU fans to window
