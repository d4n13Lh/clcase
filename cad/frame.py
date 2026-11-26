"""2020 aluminium skeleton: a box frame plus mounting members.

Posts run the full height; depth and width rails sit between the posts
(screwed into tapped profile ends). Returns the profiles and a cut list.
"""

from . import params as P
from .parts import profile_2020

S = P.PROFILE


def build_frame():
    D, W, H = P.FRAME_D, P.FRAME_W, P.FRAME_H
    parts = []

    # 4 corner posts, full height
    for name, x, y in [
        ("post_front_left", 0, 0), ("post_front_right", 0, W - S),
        ("post_rear_left", D - S, 0), ("post_rear_right", D - S, W - S),
    ]:
        parts.append(profile_2020(name, H, "z", (x, y, 0)))

    # depth rails (X), between front and rear posts
    for name, y, z in [
        ("rail_x_bottom_left", 0, 0), ("rail_x_bottom_right", W - S, 0),
        ("rail_x_top_left", 0, H - S), ("rail_x_top_right", W - S, H - S),
    ]:
        parts.append(profile_2020(name, D - 2 * S, "x", (S, y, z)))

    # width rails (Y), between left and right posts
    for name, x, z in [
        ("rail_y_bottom_front", 0, 0), ("rail_y_bottom_rear", D - S, 0),
        ("rail_y_top_front", 0, H - S), ("rail_y_top_rear", D - S, H - S),
    ]:
        parts.append(profile_2020(name, W - 2 * S, "y", (x, S, z)))

    # tray supports: two vertical members behind the tray (D-open: tray only behind the board)
    parts.append(profile_2020("post_tray_front", H - 2 * S, "z",
                              (P.TRAY_POST_FRONT_X, P.TRAY_Y - S, S)))
    # rear tray post stands on a short member above the PSU, so the PSU can sit flush at the rear
    parts.append(profile_2020("rail_psu_top", P.TRAY_Y - S, "y",
                              (P.TRAY_POST_REAR_X, S, P.PSU_RAIL_Z)))
    parts.append(profile_2020("post_tray_rear", H - S - (P.PSU_RAIL_Z + S), "z",
                              (P.TRAY_POST_REAR_X, P.TRAY_Y - S, P.PSU_RAIL_Z + S)))

    # fan bracket members: every fan bracket spans 150 mm between two member
    # faces (slot centres 170 mm apart), see cad/brackets.py
    #  - tray-line rails top and bottom (also anchor the front tray post; the
    #    PSU's front edge rests on the bottom one)
    parts.append(profile_2020("rail_x_top_tray", D - 2 * S, "x", (S, P.TRAY_Y - S, H - S)))
    parts.append(profile_2020("rail_x_bottom_tray", D - 2 * S, "x", (S, P.TRAY_Y - S, 0)))
    #  - front bar (front fans span it <-> the right front post)
    parts.append(profile_2020("post_front_bar", H - 2 * S, "z", (0, P.TRAY_Y - S, S)))
    #  - left bar (radiator fans span the front-left post <-> it)
    parts.append(profile_2020("post_left_bar", H - 2 * S, "z", (P.LEFT_BAR_X, 0, S)))

    # GPU mount: vertical member at the rear, beside the GPU on the window side,
    # for a metal vertical-GPU bracket
    gpu_y1 = P.TRAY_Y + P.TRAY_T + P.STANDOFF + P.BOARD_T + P.GPU_GAP_TO_BOARD + P.GPU_MAX_T
    parts.append(profile_2020("post_gpu_mount", H - 2 * S, "z", (D - S, gpu_y1 + 4, S)))

    cut = {}
    for p in parts:
        bb = p.bounding_box()
        length = round(max(bb.size.X, bb.size.Y, bb.size.Z), 1)
        cut[length] = cut.get(length, 0) + 1
    return parts, cut
