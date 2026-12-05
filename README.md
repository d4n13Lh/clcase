# clcase

**A 3D-printed ATX gaming PC case around a 2020 aluminium frame, modelled in Python with [build123d](https://github.com/gumyr/build123d).**

Faceted "cyber" styling in black PETG-CF with neon green light lines, an inverted board on a removable sled, a vertical GPU, a 360 mm radiator on the side wall and a removable acrylic window. Every part is sized for a 256 mm print bed and has real fixings.

![The case from the window side](docs/images/hero.jpg)

> **Status:** fully modelled, not printed yet. Next: test prints, then the open items in [PLAN.md §8](PLAN.md#8-todo-later).

## Highlights

- **Built around one specific PC**: ASUS TUF Gaming X670E-Plus, Ryzen 9 7900X with a be quiet! Silent Loop 2 360, Radeon RX 6800 XT (room for cards up to 360 mm and 4 slots), be quiet! Dark Power 12 1000 W.
- **465 × 298 × 533 mm (≈ 74 L)**, 87 printed parts. Every part fits a 256 × 256 × 256 mm bed (Bambu Lab X1C).
- **The aluminium carries the load, the plastic dresses it.** A 6.8 m 2020 skeleton carries the GPU, PSU and radiator; printed panels, brackets and covers hide it completely, outside and through the window.
- **Airflow:** 3 × 140 mm front + 2 × 140 mm floor intake; radiator (3 × 120 mm, out through the left panel) + 2 × 140 mm top exhaust. All ten fans sit on printed brackets that slide into the frame and are held by one screw each.
- **Dust filters printed into the panels:** the front plate, the bottom plate and both top covers carry their own fine mesh. Nothing loose to lose.
- **Inverted ATX on a sled:** fit the board, CPU, cooler block and RAM at the desk, set the sled on its rail, slide it back, five screws. It comes out through the window opening with every fan still in place.
- **Cable board** above the PSU, on the tray posts: bays for a PWM fan hub and an ARGB hub (strapped down), tie slots for straps and zip ties.
- **Exchangeable front cover in five designs** (fins, hex, slots, facets, cubes; the renders show the cubes), held by six magnet pairs that pull it straight back onto the case: each brings its own lit power button at the same spot, its seams run through the pattern's webs, and the build compares open area, print support and the button's checks. Swap them in Blender with a tick.
- **Neutral vents:** rounded 10 × 40 mm slots, straight-walled, on the top and the left panel, only where air moves (the rear gets its own design later).
- **Carry grip** on the PSU side: your fingers curl round the top aluminium rail inside a printed cup, with a light line above it.
- **Vertical GPU** in a printed carrier with a four-position slot bay (PCIe CEM geometry), bolted to two frame posts, plus a rest under its front that bolts into the tray post (no pillar).
- **Window module:** 4 mm acrylic bonded into a printed ring; it sits on snap pegs and four magnet pairs. Tip it out and lift it off. Addressable 5 V COB LED strips in the frame's slots light the green lines.
- **Designed for print and assembly:** M5 screws into T-nuts for anything on the frame, heat-set inserts plastic-to-plastic, steel dowels on every glued seam. Print orientations are chosen per part to keep supports to a minimum.
- **Checked on every build:** collisions between all parts, nothing outside the outer hull, bed fit, support area per part, frame connectivity, and the sled's removal path.

## Gallery

| Front | Rear |
|---|---|
| ![Front: exchangeable magnetic cover (cubes design; the lit cube is the power button) over the filtered front plate](docs/images/front.jpg) | ![Rear: I/O, GPU carrier, PSU bracket](docs/images/rear.jpg) |
| **Window off** | **Board sled and cooler** |
| ![Interior with the window module removed](docs/images/interior.jpg) | ![Motherboard sled with the AIO and its tubes](docs/images/sled_cooler.jpg) |

## Front cover options

The front cover is exchangeable (magnets). Every design brings its own power button at the same spot, runs its tile seams through its pattern and is checked on every build ([`cad/covers.py`](cad/covers.py)). In Blender each is a sub-collection of Case > Front cover: tick one.

| Fins | Hex | Slots | Facets | Cubes |
|---|---|---|---|---|
| ![Fins cover](docs/images/cover_fins.jpg) | ![Hex cover](docs/images/cover_hex.jpg) | ![Slots cover](docs/images/cover_slots.jpg) | ![Facets cover](docs/images/cover_facets.jpg) | ![Cubes cover](docs/images/cover_cubes.jpg) |
| 17 vertical blades | Hex cells; the button is one cell, the cells above and below light up | Slanted slots; the button is a lit slot | Triangles with V-grooves, slotted over the fans | Open isometric cubes; the lit cube is the button. Built into the STLs and the BOM, shown in the other renders |

![The aluminium frame with the hardware and the fan brackets](docs/images/frame.jpg)

*Aluminium frame, hardware and fan brackets. The board and the cooler are modelled from the manufacturers' drawings and photos; the GPU, PSU and fans are envelopes.*

## Repository layout

| Path | What it is |
|---|---|
| [`PLAN.md`](PLAN.md) | Requirements, decisions, bill of materials, TODO and the design log. Start with §0 |
| [`TESTPRINTS.md`](TESTPRINTS.md) | Every test print: what it decides, pass criteria, and the log of results |
| [`ASSEMBLY.md`](ASSEMBLY.md) | Assembly guide (so far: the frame, with the joint method and the order that works for all 30 joints) |
| [`DESIGN_REVIEW.md`](DESIGN_REVIEW.md) | Design review of the whole case (2026-12-01): findings by area with severity, themes, action plan |
| [`BOM.md`](BOM.md) | Bill of materials, generated from the model on every build ([`cad/bom.py`](cad/bom.py)) |
| [`cad/params.py`](cad/params.py) | Every dimension in one place (hardware, frame, panels, clearances) |
| [`cad/frame.py`](cad/frame.py) | The 2020 aluminium skeleton and its cut list |
| [`cad/exterior.py`](cad/exterior.py) | The faceted hull and every outer part: front plate, power button, top, left panel, window module, rear panel, base |
| [`cad/covers.py`](cad/covers.py) | The exchangeable front cover and its designs (fins, hex, slots, facets, cubes) |
| [`cad/brackets.py`](cad/brackets.py) | Fan brackets (side, hat and radiator variants) |
| [`cad/printed.py`](cad/printed.py) | The motherboard sled, its hardware, and the synthetic fit-test coupons |
| [`cad/coupons.py`](cad/coupons.py) | Test coupons cut from the real parts (see [`TESTPRINTS.md`](TESTPRINTS.md)) |
| [`cad/shell.py`](cad/shell.py) | Shared helpers, interior mounts (PSU, GPU support, sleeves), bought hardware |
| [`cad/board.py`](cad/board.py), [`cad/cooler.py`](cad/cooler.py) | Simplified motherboard and AIO (radiator, pump, tubes) |
| [`cad/assembly.py`](cad/assembly.py) | Builds everything, runs the checks, writes the report and the exports |
| [`tools/blender_scene.py`](tools/blender_scene.py) | Turns the export into a Blender review scene, with parts grouped so you can hide them |
| [`tools/make_3mf.py`](tools/make_3mf.py) | Bambu Studio project files for print jobs (test prints T03, T05): plates arranged, X1C presets, filaments per part, mesh modifiers with their settings, checked by slicing |
| [`tools/render_covers.py`](tools/render_covers.py) | Renders every front cover design (front and window-side views) for comparison |
| [`tools/sled_path.py`](tools/sled_path.py) | Checks that the sled comes out and its screws can be reached |
| [`tools/bottom_swing.py`](tools/bottom_swing.py) | Checks that each half of the bottom plate's filter swings on past the skirt and feet, and that the floor fans come out downward |
| `concepts.html`, `styles.html` | Early layout concepts and style mockups |

## Building the model

To look at the model without building it, download `case.blend` (Blender scene), `case_assembly.step` and `case_assembly.glb` from the [2026-12-01 snapshot release](https://github.com/d4n13Lh/clcase/releases/tag/snapshot-2026-12-01) (newer snapshots, if any, are on the [releases page](https://github.com/d4n13Lh/clcase/releases)). They lag behind the source; build it for the current state.

You need [uv](https://docs.astral.sh/uv/) (Python 3.12) and, for the renders, [Blender](https://www.blender.org/) (tested with 5.3).

```sh
uv sync
uv run python -m cad.assembly              # ~5 min, then refreshes build/case.blend if Blender is installed (--no-blender skips it)
blender -b --python tools/render_covers.py # optional: renders of every front cover design
uv run python tools/make_3mf.py T05        # optional: Bambu Studio project for a print job -> build/3mf/T05.3mf
uv run python tools/sled_path.py           # optional: sled removal check
uv run python tools/bottom_swing.py        # optional: bottom plate fitting check
```

`cad.assembly` writes to `build/` (git-ignored):

- `report.md`: case size, frame cut list, clearances, collisions, hull and frame checks, and every printed part with its print size and support area
- `stl/`: every printed part in its print orientation, plus mesh modifier STLs and the fit-test coupons
- `case_assembly.step` (CAD) and `case_assembly.glb` (Blender)
- `front_covers/`: the other front cover designs for the Blender scene (Case > Front cover > design: tick one)
- `case.blend`: the Blender review scene (`tools/blender_scene.py`), rebuilt at the end of every run; if it is open in Blender, use File > Revert to load the new one

The model uses design coordinates (x to the rear, y toward the window, z up) and mirrors them on export, so the real case has its window on the right.

## Printing notes

- **Materials:** black PETG-CF for the body and everything that carries load (fan brackets, GPU carrier, PSU bracket, sled, feet); neon green PETG for accents; translucent green PETG for the light inserts; TPU for feet pads and liners.
- **Print the coupons first:** `coupon_inserts` (insert hole sizes), `coupon_sleeve_*` (fit on the 2020 profile), `coupon_mesh` + modifier (mesh pattern and density).
- **Mesh panels:** load `*_mesh_modifier.stl` onto its part as a modifier: 1 wall, no top or bottom layers, gyroid infill at 35 % (test T03).
- **Supports:** the STLs come oriented. The report lists the few parts that still need supports, with the area.
- **Hardware to buy:** see the bill of materials in [PLAN.md §6](PLAN.md#6-bill-of-materials-draft).

Values marked as estimates in `cad/params.py` and PLAN.md (some board heights, the AIO fitting positions, the riser) still need checking against the real parts.

## License

[MIT](LICENSE)
