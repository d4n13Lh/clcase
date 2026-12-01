"""2020 aluminium skeleton: a box frame plus mounting members.

Corner posts run the full height (the rear-left one starts above the PSU);
depth and width rails sit between the posts, joined with hidden L connectors
in the slots (three blind joints, BLIND_JOINTS). Returns the profiles and a
cut list.
"""

from . import params as P
from .parts import profile_2020

S = P.PROFILE


# Joint method (ASSEMBLY.md 1.2): hidden L connectors in the slots of a face both profiles share flush, at every
# butt joint except these three (butting, receiving), where both shared faces' slots are taken (fan bracket hooks,
# window LED strips / light inserts, floor bolts): blind joints (tapped end, button head in the receiving slot,
# tightened through an access hole). L_CONNECTOR_SECOND: joints with both shared faces free (checked 2026-12-01).
BLIND_JOINTS = (("rail_x_bottom_right", "post_rear_right"), ("rail_x_top_right", "post_rear_right"),
                ("rail_x_bottom_tray", "rail_y_bottom_front"))
L_CONNECTOR_SECOND = 13


def build_frame():
    D, W, H = P.FRAME_D, P.FRAME_W, P.FRAME_H
    parts = []

    # corner posts, full height; the rear-left one starts above the PSU (on the PSU rail), so the PSU can
    # sit close to the left panel with a cable channel between it and the sled
    for name, x, y in [
        ("post_front_left", 0, 0), ("post_front_right", 0, W - S), ("post_rear_right", D - S, W - S),
    ]:
        parts.append(profile_2020(name, H, "z", (x, y, 0)))
    parts.append(profile_2020("post_rear_left", H - (P.PSU_RAIL_Z + S), "z", (D - S, 0, P.PSU_RAIL_Z + S)))

    # depth rails (X), between front and rear posts
    for name, y, z in [
        ("rail_x_bottom_left", 0, 0), ("rail_x_bottom_right", W - S, 0),
        ("rail_x_top_left", 0, H - S), ("rail_x_top_right", W - S, H - S),
    ]:
        parts.append(profile_2020(name, D - 2 * S, "x", (S, y, z)))

    # width rails (Y), between left and right posts; the bottom rear one runs on into the rear-left corner
    for name, x, z in [
        ("rail_y_bottom_front", 0, 0), ("rail_y_top_front", 0, H - S), ("rail_y_top_rear", D - S, H - S),
    ]:
        parts.append(profile_2020(name, W - 2 * S, "y", (x, S, z)))
    parts.append(profile_2020("rail_y_bottom_rear", W - S, "y", (D - S, 0, 0)))

    # tray supports: two vertical members behind the tray (D-open: tray only behind the board)
    parts.append(profile_2020("post_tray_front", H - 2 * S, "z",
                              (P.TRAY_POST_FRONT_X, P.TRAY_Y - S, S)))
    # the rear tray post and the rear-left post stand on a member above the PSU (from the left side to the
    # tray line), so the PSU can sit flush at the rear
    parts.append(profile_2020("rail_psu_top", P.TRAY_Y, "y",
                              (P.TRAY_POST_REAR_X, 0, P.PSU_RAIL_Z)))
    # left rail above the PSU: from the left bar's rear face to the PSU rail, at its height, so the rear-left
    # side is a closed rectangle again (left bar, top-left rail, rear-left post, this rail)
    parts.append(profile_2020("rail_x_psu_left", P.TRAY_POST_REAR_X - (P.LEFT_BAR_X + S), "x",
                              (P.LEFT_BAR_X + S, 0, P.PSU_RAIL_Z)))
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

    # (no GPU post: the printed GPU carrier bolts to post_tray_rear and post_rear_right)

    assert all(any(p.label == a for p in parts) and any(p.label == r for p in parts) for a, r in BLIND_JOINTS)
    cut = {}
    for p in parts:
        bb = p.bounding_box()
        length = round(max(bb.size.X, bb.size.Y, bb.size.Z), 1)
        cut[length] = cut.get(length, 0) + 1
    return parts, cut
