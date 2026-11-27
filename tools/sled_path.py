"""Check that the motherboard sled (with the board on it) comes out of the case.

Run:  uv run python tools/sled_path.py

Service state: window module, GPU + carrier + slot covers + riser, GPU support,
floor covers 1/2 (+ pad) out, pump parked (tubed to the radiator). Everything
else stays in: all fans and brackets, top and floor plates, PSU, radiator.
Path (design coordinates): undo the 5 post screws, slide x -20 along the post
faces, lift z +7, pull out +y through the window opening. Also checks a hex
key on the post screws (the rear ones tilted past post_rear_right).
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from build123d import Align, Box, Cylinder, Pos, Rot  # noqa: E402

from cad import params as P, shell  # noqa: E402
from cad.assembly import SOFT, components, printed_parts  # noqa: E402
from cad.frame import build_frame  # noqa: E402
from cad.printed import SLED_FIX, SLED_LIFT, SLED_SLIDE, sled_hardware  # noqa: E402

MOVING = ("tray_", "motherboard", "io_shield", "standoff", "dowel_tray")
REMOVED = ("window_bezel", "acrylic_window", "light_window", "dowel_window", "win_magnet_bezel",
           "gpu_now", "gpu_carrier", "gpu_slot_cover", "riser_", "gpu_support",
           "floor_cover_1", "floor_cover_2", "floor_cover_pad", "pump", "aio_tube")   # pump parked on its tubes


def bbox_hit(a, b):
    ba, bb = a.bounding_box(), b.bounding_box()
    return not (ba.max.X <= bb.min.X or bb.max.X <= ba.min.X or ba.max.Y <= bb.min.Y
                or bb.max.Y <= ba.min.Y or ba.max.Z <= bb.min.Z or bb.max.Z <= ba.min.Z)


def vol(a, b):
    if not bbox_hit(a, b):
        return 0.0
    r = a & b
    return r.volume if r is not None else 0.0


def main():
    frame, _ = build_frame()
    allp = {f.label: f for f in frame}
    allp.update(components())
    allp.update(printed_parts(frame))
    allp.update(shell.hardware())
    allp.update(sled_hardware())
    moving = {k: v for k, v in allp.items() if k.startswith(MOVING)}
    fixed = {k: v for k, v in allp.items()
             if not k.startswith(MOVING) and not k.startswith(REMOVED) and k not in SOFT}
    print(f"moving: {len(moving)} bodies, fixed: {len(fixed)}")

    def blockers(offset):
        out = set()
        for mk, m in moving.items():
            mm = Pos(*offset) * m
            for fk, f in fixed.items():
                if vol(mm, f) > 0.5:
                    out.add(f"{mk} x {fk}")
        return out

    ok = True
    steps = [(-d, 0, 0) for d in range(0, int(SLED_SLIDE) + 1, 2)]
    steps += [(-SLED_SLIDE, 0, h) for h in range(1, int(SLED_LIFT) + 1)]
    for off in steps:
        b = blockers(off)
        if b:
            ok = False
            print(f"  blocked at {off}: {sorted(b)}")
    print("slide + lift:", "clear" if ok else "BLOCKED")

    # pull-out through the window opening, in 4 mm steps
    out_ok = True
    for dy in range(0, int(P.FRAME_W + 30 - P.TRAY_Y), 4):
        b = blockers((-SLED_SLIDE, dy, SLED_LIFT))
        if b:
            out_ok = False
            print(f"  pull-out blocked at +y {dy}: {sorted(b)}")
    print("pull-out through the window opening:", "clear" if out_ok else "BLOCKED")

    # rear-post screws: hex key (Ø4 shaft) from the head, tilted toward the front
    head_y = P.TRAY_Y + P.TRAY_T + 2.75
    for x, z in SLED_FIX:
        for deg in ((0, 6, 8, 10) if x > 300 else (0,)):
            a = math.radians(deg)
            length = (P.FRAME_W + 30 - head_y) / math.cos(a)
            key = Pos(x, head_y + 1, z) * Rot(Z=deg) * Rot(X=-90) * Cylinder(
                2.0, length, align=(Align.CENTER, Align.CENTER, Align.MIN))
            hit = [fk for fk, f in fixed.items() if vol(key, f) > 0.2]
            post = "rear" if x > 300 else "front"
            print(f"  {post}-post screw z {z:.0f}, key tilted {deg:2d} deg: {'clear' if not hit else hit}")


if __name__ == "__main__":
    main()
