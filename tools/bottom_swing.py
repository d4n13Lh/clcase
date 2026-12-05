"""Check that each half of the bottom plate's filter swings on, and that the
floor fan modules come out downward with the filter off.

Run:  uv run python tools/bottom_swing.py

Fitting: hook the window edge's tongue into the skirt's groove with the half
tilted down, then swing it up about its window-side bottom edge until the
magnets take it. This turns each half (frame + mesh) about that edge from
30 deg to 0 in 0.5 deg steps and reports anything it meets on the way: the
floor tiles (skirt, groove, closed ends), the feet and the floor fan
brackets. Two pivots: the half's own edge
and the skirt's inner face it rests against.

Fan service: with the filter off, each floor fan on its bracket slides 2 mm
toward the tray and drops 45 mm in 1 mm steps, past the floor tiles (incl.
their closed ends) and the feet.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from build123d import Axis  # noqa: E402

from build123d import Pos  # noqa: E402

from cad import brackets, exterior as E, params as P, shell  # noqa: E402

STEP, MAX = 0.5, 30.0
MIN_VOL = 0.05                       # mm³: below this it's tessellation noise


def bbox_hit(a, b):
    ba, bb = a.bounding_box(), b.bounding_box()
    return not (ba.max.X <= bb.min.X or bb.max.X <= ba.min.X or ba.max.Y <= bb.min.Y
                or bb.max.Y <= ba.min.Y or ba.max.Z <= bb.min.Z or bb.max.Z <= ba.min.Z)


def main():
    base = E.base_parts()
    fixed = {n: p for n, p in base.items() if n.startswith("foot")}
    fixed.update(E.floor_plate())
    fixed.update({n: p for n, p in brackets.brackets().items() if n.startswith("bracket_floor")})
    halves = sorted(n for n in base if n.startswith("bottom_plate_"))
    ok = True
    for name in halves:
        half = base[name] + base[name.replace("bottom_plate", "mesh_bottom")]
        edge = (half & E.box(-1000, -1000, E.Z_BOT - 1, 1000, 1000, E.Z_BOT + E.BOTTOM_T)).bounding_box().max.Y
        skirt = E.WIN_GROOVE[2] - 0.2                         # the skirt's inner face below the groove (y 260.8)
        for py in (edge, skirt):
            ax = Axis((0, py, E.Z_BOT), (1, 0, 0))
            hits = {}
            for k in range(int(MAX / STEP) + 1):
                a = k * STEP
                q = half.rotate(ax, a) if a else half
                for n, f in fixed.items():
                    if not bbox_hit(q, f):
                        continue
                    i = q & f
                    v = i.volume if i is not None else 0.0
                    if v > MIN_VOL:
                        hits.setdefault(n, []).append((a, v))
            where = f"pivot y {py:.1f}"
            if not hits:
                print(f"{name}, {where}: clear from {MAX:.0f} deg to 0")
                continue
            ok = False
            for n, h in sorted(hits.items()):
                print(f"{name}, {where}: meets {n} at {h[0][0]:.1f}..{h[-1][0]:.1f} deg (max {max(v for _, v in h):.1f} mm³)")
    print("bottom plate swings on: " + ("ok" if ok else "BLOCKED"))

    below = {n: p for n, p in fixed.items() if not n.startswith("bracket_floor")}
    out_ok = True
    for i, x0 in enumerate(brackets.FLOOR_FAN_X0):
        mod = brackets.brackets()[f"bracket_floor_{i+1}"] + E.box(x0, shell.SIDE_FAN_Y0, brackets.FLOOR_FAN_Z0,
                                                                 x0 + P.FAN140, shell.SIDE_FAN_Y0 + P.FAN140, brackets.FLOOR_FAN_Z0 + P.FAN140_T)
        hits = {}
        for dz in range(0, 46):
            q = Pos(0, -2.0, -dz) * mod
            for n, f in below.items():
                if bbox_hit(q, f):
                    i_ = q & f
                    if i_ is not None and i_.volume > MIN_VOL:
                        hits.setdefault(n, []).append(dz)
        for n, h in sorted(hits.items()):
            print(f"floor fan {i+1}: meets {n} {h[0]}..{h[-1]} mm down")
        out_ok &= not hits
    print("floor fans come out downward: " + ("ok" if out_ok else "BLOCKED"))
    return 0 if ok and out_ok else 1


if __name__ == "__main__":
    sys.exit(main())
