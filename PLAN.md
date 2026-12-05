# Custom 3D-Printed Gaming PC Case — Plan

Status: **Phase 6 – full design modelled** (every part with fixings, print orientation and assembly path; the build checks collisions, hull, bed fit and support). Next: test prints (Phase 5) and the open items in §8.
Last updated: 2026-11-29

How to read this file: §0 is the current design at a glance; §3–§8 are kept current. The dated sections at the end are a design log: later entries supersede earlier ones (superseded points are marked).

---

## 0. Current design (2026-11-29)
- **Case** 465 × 298 × 533 mm (≈ 73.9 L), concept **D-open**: inverted ATX on the left wall, window on the right. The design coordinates are mirrored on export (`assembly.to_world`), so the real case has the window on its right.
- **Frame:** 2020 slot-6 aluminium, 19 pieces, 6.82 m (4 × 470, 3 × 430, 6 × 390, 1 × 258, 4 × 240, 1 × 90); every member touches ≥ 2 others. No aluminium visible from outside or through the window.
- **Airflow:** in 3 × 140 front + 2 × 140 floor; out radiator 3 × 120 (left panel) + 2 × 140 top. All 10 fans on printed brackets (side variant top / floor, hat variant front, narrow hat variant radiator).
- **Dust filters:** mesh printed into the front plate (slicer modifier), the bottom plate (floor filter on magnets on its bar grid, window edge on a tongue in a skirt groove, between the floor tiles' closed ends) and the two top covers (bar mesh under the slots). The PSU intake in the left panel has none yet.
- **Front:** exchangeable magnetic cover over the 10 mm front plate (6 block-magnet pairs: 4 pull its rim straight back onto the top fan plate and the floor tiles, 2 in the plate's side edges with a 0.75 mm preload offset), in five designs (`cad/covers.py`): **fins** (17 blades), **hex**, **slots**, **facets** and **cubes** (all-open isometric cubes with a lit cube as the button; built into the STLs and the BOM since 2026-11-30, ticked in Blender and shown in the README). Every design brings its own power button at the same spot: a plunger (2 mm proud) in the cover pressing a Cherry MX2A Blue key switch held behind the plate, lit by 2 addressable LEDs on their own ARGB header. `build/report.md` compares the designs; `tools/render_covers.py` renders them.
- **Top:** 10 mm top fan plate on the rails, two magnetic top covers (12 magnet pairs), top light line. **Vents** on the top, left and rear: rounded slots 10 × 40 mm in a plain grid (`exterior.vent_slots`); the whole flat top, 2 columns over the radiator.
- **Left panel:** 4 tiles, 16 countersunk M5 into the frame's outer slots; prints standing on its front / rear edge. **Carry grip** in its top edge (PSU side, near the centre of mass): the fingers curl round the top left rail inside a printed cup; a light line above it.
- **Window:** one removable module (4 mm acrylic VHB-bonded into a printed ring; 2 snap pegs, 4 magnet pairs). Light lines along the window's rear and bottom edge, the top and the grip, lit by 5 V COB LED strips on the frame (the top strip in a channel in the top fan plate, its lead through a slot at its front end).
- **Rear:** 4 panel tiles, the PSU bracket and the GPU carrier, all countersunk M5; rear I/O aperture per ATX.
- **Board sled:** two PETG-CF tiles, glued + 4 dowels; stands on the bottom tray rail, 5 × M5 into the tray posts; brass standoffs; 6 vent slots in the upper tile above the board. Comes out through the window opening with all fans in place (`tools/sled_path.py`).
- **GPU:** vertical, contacts up, in a printed PETG-CF carrier (4-position slot bay) bolted to two posts, plus a **GPU rest** under its front (bolted into the front tray post, through the lower tray strip's GPU window). Riser not chosen yet.
- **Cooler:** Silent Loop 2 360, radiator vertical with the tube tank at the bottom; tubes from the pump forward and down into the tank.
- **Cable board** above the PSU on the tray posts' left faces: PWM fan hub and ARGB hub bays, tie slots for straps and zip ties.
- **PSU:** Dark Power 12 on a printed PETG-CF rear bracket and a cradle captured by the frame (tongues in three bottom rails' slots, no screws, no pad; PSUs up to 220 mm, keep-out zone checked); the frame and the motherboard are earthed by bond wires from the PSU housing (the bracket and the tray are printed).
- **Base:** 4 floor tiles (with the skirt) bolted to the rails, floor beam, lift-out floor covers, 4 solid printed feet, the bottom plate (removable filter between the floor tiles' closed front and rear ends).
- **Model:** `uv run python -m cad.assembly` → `build/report.md` (cut list, clearances, collisions, hull / frame checks, power button, every printed part with print size and support area, test coupons), STLs in print orientation incl. the test coupons ([TESTPRINTS.md](TESTPRINTS.md)), STEP, GLB. `blender -b --python tools/blender_scene.py` → `build/case.blend` (parts grouped by module, hideable). All parts fit the 256 mm bed; no collisions.

---

## 1. Goal

Design and print a custom case for my gaming PC. It should fit my exact hardware, cool well, hold up mechanically over years of heat and load, and look the way I want.

---

## 2. Research summary

### 2.1 Prior art (for reference and inspiration; check each license before reusing anything)
- **Corsair Open Frame (ATX/ITX)**: tray split into parts for beds of 206×206 mm or larger. [Printables 1273381](https://www.printables.com/model/1273381-3d-printable-open-frame-pc-case)
- **MODCASE Evolution / Hyper**: fully printed, ITX to mATX (about 18 L), plus a compact ATX version. [Printables 680197](https://www.printables.com/model/680197-ultra-compact-pc-case-4-sizes-included-modcase-evo), [MakerWorld 1740435](https://makerworld.com/en/models/1740435-modcase-hyper-compact-atx-pc-case)
- **FLOW**: full-size ATX, PETG-CF panels. [MakerWorld 2805299](https://makerworld.com/en/models/2805299-flow-full-size-atx-pc-case)
- **ATX case for 180×180 mm printers**: no supports, M3 heat-set inserts (4.6 mm holes), butterfly joints. [Printables 900406](https://www.printables.com/model/900406-atx-pc-case-180-x-180-mm-print-volume)
- **Kubic ITX**: fork-friendly, about 1.5 kg of filament. [Hackster](https://www.hackster.io/news/the-3d-printable-kubic-pc-case-takes-its-inspiration-from-next-apple-and-nintendo-eb9aace0bcfc)
- **Melty1**: 8.1 L SFF, slight warping over the GPU hotspot reported. [builds.gg](https://builds.gg/slapkev/melty1-3d-printed-custom-8-1-l-case-29485)
- **Magnetic-panel printed case template**. [Tom's Hardware](https://www.tomshardware.com/pc-components/pc-cases/builder-customizes-3d-printed-pc-case-with-worthwhile-upgrades-premium-3d-printing-template-with-magnetically-attached-panels-boasts-ease-of-use-customizability-and-design-flair)

### 2.2 Materials
| Material | Use for | Notes |
|---|---|---|
| PLA | Prototypes and fit tests only | Creeps and softens near GPU/CPU exhaust. Not for the final case |
| PETG / PETG-CF | Most panels, brackets, accents | Common default. Easy on open printers. CF gives a matte finish that hides layer lines |
| ASA / ABS | Load-bearing frame, motherboard tray, GPU support, anything in the exhaust path | Better heat and creep resistance. Needs an enclosed printer and ventilation |

- Reported PETG softening points vary (about 70–85 °C). Air inside a closed case can exceed 60 °C.
- **Creep under sustained load + heat** is the real risk, more than instant melting.

### 2.3 Design lessons from other builders
- Don't thread screws into bare plastic. Use **brass heat-set inserts (M3)**, captive nuts, or metal standoffs pressed into printed bosses. Leave thick walls around holes.
- **Split large parts** to fit the bed and join them with dovetails, dowel pins, butterfly keys, or embedded nuts.
- Printed parts **shrink and flex**, so design clearances deliberately and **print test pieces** of critical interfaces early.
- Keep printed walls away from the GPU backplate, PSU exhaust, and radiator outlet.
- Check **cable lengths** (PCIe riser, front-panel USB) and screw types.
- Filament: ITX takes about 0.7–1.5 kg. ATX takes several kg.

### 2.4 Standard dimensions (to verify against official specs before modelling)
| Item | Dimension |
|---|---|
| ATX board | 305 × 244 mm |
| Micro-ATX board | 244 × 244 mm |
| Mini-ITX board | 170 × 170 mm |
| Rear I/O cutout | 158.75 × 44.45 mm |
| PCIe slot pitch | 20.32 mm (0.8") |
| ATX PSU | 150 × 86 × 140 mm (length varies) |
| SFX PSU | 125 × 63.5 × 100 mm |
| SFX-L PSU | 125 × 63.5 × 130 mm |
| Fan hole spacing | 120 mm fan: 105 mm · 140 mm fan: 124.5 mm |

Authoritative sources to collect: ATX spec (standoff positions), SFX/SFX-L spec, PCI Express CEM spec (bracket geometry), component manufacturer drawings and STEP files.

---

## 3. Requirements (to be filled in during walkthrough)

Current case (reference / fallback): be quiet! Silent Base 802 (large mid-tower).

### 3.1 Hardware inventory
| Component | Model | Key dimensions / notes |
|---|---|---|
| Motherboard | ASUS TUF Gaming X670E-Plus (AM5) | **ATX, 305 × 244 mm** → ATX standoff pattern, 7 slot positions. **Non-WiFi** variant (no antenna connectors to route). Pre-mounted I/O shield: confirmed for the WiFi variant, check that the non-WiFi board has it too |
| CPU socket position | (on the TUF X670E-Plus) | Measured from the ASUS top-down render scaled to 305 × 244 mm (±2 mm): socket centre **91 mm from the top (EPS) edge, 128 mm from the rear (I/O) edge**. PCIe x16_1 centre line 184 mm from the top edge. 2× 8-pin EPS along the top edge 41–79 mm from the rear. 24-pin on the front edge 56–110 mm from the top. Inverted: the top edge becomes the bottom. The whole layout (heatsinks, slots, connectors) is traced in `cad/board.py`; heights are estimates |
| CPU | AMD Ryzen 9 7900X | 170 W TDP, ~230 W PPT. Runs hot by design (boosts until 95 °C) |
| CPU cooler | be quiet! Silent Loop 2 **360 mm** (3× Silent Wings 3 120 mm PWM) | Radiator **394 × 120 × 27 mm**, **52 mm with fans** (official). Along the length: **15 mm far tank (fill port) + 360 mm core (3 fans side by side, 120 pitch) + 19 mm tube tank** (be quiet! dimension drawing). Tubes ~400 mm, leaving the tube tank **perpendicular to the radiator face**. Cooling block **94.5 × 80 × 54 mm** (80 mm square body + two 90° swivel fittings on one side). Needs one ≥ ~400 mm long wall (top, front, or side) with a 3×120 fan pattern (105 mm hole spacing). Plan ~410 mm internal length on that wall |
| GPU | ASUS TUF Gaming Radeon RX 6800 XT OC (TUF-RX6800XT-O16G-GAMING) | **320 × 140.2 × 57.8 mm** (ASUS official; retailers list 310–330 mm, so measure the real card). **2.9-slot**: plan for 3 slots plus air gap. **2× 8-pin** PCIe power on the top edge, so leave about 35–40 mm above the card for bent cables. About 300 W board power. ASUS recommends a 750 W PSU. 3 axial fans, open fin stack: heat goes into the case (and partly through the backplate cutout), so the case needs strong airflow. Weight not published by ASUS: one review-based figure says **1727 g** (unverified; reference 6800 XT 1501 g, XFX Merc 319 1787 g). Design the GPU mount for **2.5 kg** (future cards) |
| PSU | be quiet! Dark Power 12 1000 W (80+ Titanium) | **ATX, 175 × 150 × 86 mm** (official). Longer than the 140 mm ATX baseline. Fully modular: leave about 30–40 mm behind it for connectors and cable bends → plan a ~215 mm deep PSU bay. 135 mm fan: needs a clear intake (bottom vent with filter, or fan-up into the case). Standard 4× 6-32 UNC ATX mounting holes on the back face. Weight ~2.3 kg (unverified): needs a solid mount, not cantilevered from printed plastic alone |
| RAM | Corsair Vengeance DDR5 2 × 16 GB | Height doesn't matter with an AIO (~35 mm standard, ~45 mm RGB) |
| Storage | Samsung 980 Pro (M.2 NVMe) | Mounts on the board → **no drive cages** (confirmed: no other drives) |
| Fans | **Inventory:** 3× Silent Wings 3 120 mm on the AIO radiator (**to be replaced by 3× 120 mm RGB PWM fans** with high static pressure for radiator use, lighting plug matching the 140s) + **6× 140 mm RGB case fans** (replaced the stock Pure Wings 2; **140 × 25 mm** (same size), **4-pin**. 4-pin PWM fan connector. Fan speed and lighting both controlled via ASUS software (Armoury Crate / Aura Sync) through motherboard headers. Lighting connector type (3-pin ARGB 5 V or 4-pin RGB 12 V) not yet known: check the cable when wiring) | Placement and direction are **not fixed**: decided from scratch in D5/D6. Requirements: dedicated intake *and* exhaust paths, filtered intakes, slightly positive pressure, cool air fed directly to the GPU, hot GPU/CPU air removed without passing over the other. Not all 6 fans have to be used. Need fan headers or a hub: 9 fans + pump will likely exceed the board's fan and RGB headers → plan space for PWM/ARGB splitters or hubs (and verify the header count on the board) |
| Other | PCIe riser cable (to buy) | Needed for vertical GPU mount. PCIe 4.0 minimum, prefer a PCIe 5.0-rated riser for future GPUs. **Not chosen yet** (§8): the path from the board's x16 slot to the card is ~136 mm + bends; the Lian Li PW-PCI-520X (200 mm) is ~25 mm too long for it |

Upgrade headroom (decided):
- **Design GPU envelope: 360 L × 150 H × 4 slots (~80 mm thick)**, plus ~40 mm cable clearance at the power connector edge
- Future GPUs may use a **12V-2x6 (12VHPWR)** connector: the Dark Power 12 has none natively, so leave room for an adapter or a new cable
- **Vertical GPU mount required** (see D3)
- Storage: M.2 only, no 2.5"/3.5" bays

### 3.2 Printer and materials
- Printer model: **Bambu Lab X1 Carbon (X1C)**
- Build volume: **256 × 256 × 256 mm** → anything larger must be split (ATX tray 305 × 244 mm, panels of ~450+ mm, 394 mm radiator wall). Keep parts ≤ ~250 mm for margin
- Enclosed: **yes** (passive chamber heating, no active chamber heater) → ASA/ABS printable. PC and PA-CF possible with care
- Hardened steel nozzle: **yes** → CF/GF-filled filaments (PETG-CF, ASA-CF, PA-CF) OK
- Materials I can print reliably: **PLA, PETG, ASA, CF variants, TPU (flexible)**
- Multi-material / AMS: **2× AMS** (up to 8 filaments) → multi-colour accents, translucent RGB sections, logos/inlays
- TPU options: vibration-dampening fan gaskets, rubber feet, cable grommets, PSU pads, panel edge seals

### 3.3 Use and environment
- Left side of the case: **free space** (radiator intake possible)
- Placement: **mostly floor, but must also look/work good on a desk** → good from all viewing angles incl. from above. Floor: bottom intake needs feet height (≥ ~25 mm) + easily removable filter (carpet/dust). **Show side: right** (window on the right panel)
- Priorities: **temperatures > compactness > silence** (confirmed). Compact where possible, never at the cost of airflow
- Transport: **should be portable** → integrated handle(s), frame stiff enough to lift by the handle when fully loaded (GPU, PSU, AIO = several kg). GPU and PSU locked down for transport
- Pets / dust situation: no pets, normal dust → standard fine-mesh filters on intakes

### 3.4 Aesthetic goals
- Size target: **mid-tower is acceptable** (~40–50 L), smaller if temps allow
- Style: **faceted cyber (decided)** after reviewing three mockups (`styles.html`): chamfered edges with a large front-top facet, hex mesh front angled toward the window, thin neon green light lines along facets, near-frameless window, recessed handle slot, angled feet. More features may be added later
- Window / visible internals: **acrylic window** (see D10)
- Colours: **black base + one super bright accent colour** (**neon green**). Black ASA/ASA-CF or PETG-CF for the body, accent via AMS (inlays, edges, grilles, logos) or as separate accent parts. Fluorescent/neon filaments are an option (very bright, glow under UV). Check heat resistance of the accent filament if used on hot parts
- **No aluminium visible** (requirement): the 2020 skeleton must be fully hidden, from outside and through the window.
  - Outer skins cover all 12 frame edges. Printed corner caps cover the corner connectors.
  - Window bezel: the acrylic opening is inset so posts and rails stay behind the printed bezel.
  - Profiles visible through the window (tray post, GPU-mount post, left rails across the open front-left zone): printed clip-on sleeves/covers (COVER_T = 2 mm) in body colour.
  - Handle: **removed (v3.1)**; back as a **carry grip on the PSU side** (2026-11-29, see below): a lit pocket under the top left rail.
  - Frame width +5 mm (FRAME_W 280) so the fan rows clear the post covers. Case now 465 × 298 × 533 mm (≈ 73.9 L); the model supersedes the concept page's numbers.
- **RGB case fans should be visible** (requirement): fan faces visible through a window, open mesh, or cut-outs. Possibly translucent filament / diffusers. Plan ARGB cabling: headers or controller

---

## 4. Decisions (to be made during walkthrough)

| # | Decision | Options | Choice | Rationale |
|---|---|---|---|---|
| D1 | Form factor | ITX / mATX / ATX | **ATX** | Set by the existing ASUS TUF X670E-Plus board |
| D2 | Layout | Classic tower / sandwich (riser) / dual-chamber / open frame / other | **Dual-chamber**: PSU, hubs, and cable slack in the rear chamber behind the motherboard tray. Main chamber: board, vertical GPU, radiator, intake fans. **Inverted ATX**: board on the left wall of the main chamber, rotated 180° (rear I/O at bottom rear, CPU low), window on the right. PC always stands to the user's right. AIO tube length (400 mm) vs. radiator position: checked, the modelled route uses 292 / 367 mm | **Constraint: right-side window** → the board's components must face right. With rear I/O kept at the back, this means an **inverted ATX layout** (board on the left wall, rotated 180°: rear I/O at bottom rear, CPU low). Alternatives: I/O facing front (rarely sensible) or GPU-only showcase on the right. Vertical GPU via riser makes the inversion easy |
| D3 | GPU orientation | Horizontal (slot) / vertical (riser) / both supported | **Vertical only** (no horizontal slot support) | Frees the layout from the 7-slot rear bracket area. Riser cable needed. Vertical needs ≥ ~40 mm gap between GPU fans and the side panel (or a vented panel), which adds case width |
| D4 | Frame approach | Fully printed / hybrid (2020 extrusion, rods, or sheet metal skeleton + printed panels) | **Hybrid: 2020 aluminium skeleton** (Nut 6 B-type, black) + printed panels, tray, mounts | Carries the GPU, PSU and radiator loads (no handle since v3.1). Printed parts are mostly unloaded, which allows PETG. Corner joints: metal connectors, optionally with printed neon green caps |
| D5 | Cooling | Air / AIO (size) / custom loop. Airflow direction | AIO 360 (existing). **Concept D-open (decided)**: AIO 360 radiator vertical, tubes down, on the left wall of the main chamber's front-left zone, **exhaust** through the left panel, 3× RGB 120 PWM fans on the inside (visible through the window). Asymmetric front with control column | See concepts.html |
| D6 | Fan configuration | Placement and direction of 6× 140 mm + AIO 3× 120 mm. Intake / exhaust balance | **In:** 3× 140 front (decided) + 2× 140 floor. **Out:** radiator 3× 120 (left) + 2× 140 top. ~balanced | GPU-heat baffle at GPU front end to keep flow-through air away from the radiator. Tune curves to favour front intake. Silent Wings 3 become spares | Previous case used 3 front in, 2 bottom, 1 rear out (reference only) |
| D7 | Dust filtration | None / slide-out / magnetic | **Mesh printed into the parts with the openings:** front plate (slicer modifier), bottom plate (= floor filter, hangs on magnets), top covers (two crossed bar layers under the slots). PSU intake: open item | Nothing loose to lose; each mesh covers its whole panel, so no air bypasses it |
| D8 | Front I/O | Ports, power button, LED | **Decided (2026-11-27, replaces the micro-switch design):** no front ports for now. Power button top left in the fin cover: a **slim chamfered island** (14 × 50 mm, flush with the fin fronts so the cover prints flat) around one fin guides a **slim plunger** (5.4 × 30 mm, **2 mm proud**: clicks at 1.4 mm, the island stops the finger at 2.0). Translucent PETG core with a **black sleeve** (2nd material): only the front face glows. **Cherry MX2A Blue** (MX2A-E1NW, clicky) clipped into a printed holder behind the front plate; the plunger rests on its stem pressed in 0.8 mm (no rattle, its flange closes the guide gap to light) and the switch is the end stop (bottoms out at 3.2 mm). A retainer in the island's back keeps the plunger in with the cover off. **2 × WS2812D-F5** addressable LEDs above / below the switch on their **own ARGB Gen2 header**; no dedicated power LED (F_PANEL PWR_LED unused: set the lighting off in sleep / soft-off so lit = running). Light-tight: solid plate around the button, openings inside the island. No wiring in the removable cover. Switch → F_PANEL PWR_SW | Ports can be added later |
| D9 | Panel attachment | Screws / magnets / snap-fit / tool-less | **Decided:** window = one removable module (acrylic VHB-bonded into a printed ring; snap pegs at the bottom, magnet pairs at the top, tip out and lift; see 2026-11-27); left panel = 16 countersunk M5 into the exposed outer slots; front cover (exchangeable) = 6 pairs of N52 block magnets pulling it back onto the case, located by its rim round the front plate (see 2026-11-30); top covers = N52 magnets + locating pins; front plate = M5 button heads in counterbores; rear panel tiles, PSU bracket and GPU carrier = countersunk M5; bottom plate (floor filter) = magnets (the slide-out drawer was dropped) | Must stay secure when the case is carried. All panels also hide the aluminium |
| D10 | Window | None / acrylic / tempered glass | **Acrylic** | Light, cuttable to any shape (laser-cut service or DIY), not limited by bed size. 3–4 mm thick. **Clear.** Bonded with clear VHB tape into a printed ring (no holes), the ring held by magnets + snap pegs. Light lines under its edge zone, lit by LED strips in the profile slots. Scratches easily, so keep the protective film on until final assembly |
| D11 | Cable management | PSU shroud, tie points, grommets | **Dual chamber:** PSU and cable slack in the rear chamber; neon green grommet strips (3 slots each) in front of the sled; EPS pass-through below and header pass-through above the board; CPU backplate cut-out. Tie points: open | |
| D12 | Materials per part | Frame / tray / panels / accents | **PETG** for printed parts (best colour range). Black PETG or PETG-CF body, neon green (fluorescent) PETG accents, translucent PETG light inserts, TPU for pads/feet. **PETG-CF** for the loaded parts: GPU carrier, PSU bracket, fan brackets, floor beam, feet, sled tiles | PETG is fine because the aluminium carries the loads. The GPU carrier and the PSU bracket are printed (PETG-CF) but short and bolted straight to the frame (carrier: 4 × M5 into two posts + the front support; PSU: 4 × 6-32 + 6 × M5). Keep ≥ 10 mm from the GPU backplate/heatsink; radiator exhaust air (~40–45 °C) through the left panel is OK for PETG |
| D13 | Fastening standard | M3 inserts everywhere? Insert size? Screw lengths | **Decided:** M5 + slot-6 T-nuts for anything on the frame; M3 brass heat-set inserts for print-to-print; **brass standoffs** on the printed tray (M3 × 6 female-female, held by M3 × 8 countersunk screws from the back; 2026-11-27, replaced the printed 6.35 mm bosses) | The PSU bracket is printed: the frame is earthed by a **bond wire** (PSU screw → frame T-nut), not through the bracket |
| D14 | Part joining | Dovetail / dowel / butterfly / screws | **Decided:** tiles ≤ 256 mm, each screwed to the frame where it can be (seams on frame members); glued seams always get connectors (steel dowels Ø3 / Ø4, ribs), never butt joints alone | Real retention and location for every part |
| D15 | CAD toolchain | Fusion / Onshape / FreeCAD / CadQuery / build123d | **build123d (Python), written by Claude** in `cad/`. Exports STEP (inspect/tweak in Fusion), GLB (view/render in Blender, Blender MCP) | All dimensions in `cad/params.py`. `uv run python -m cad.assembly` builds, checks collisions/clearances, writes `build/`. `blender -b --python tools/blender_scene.py` builds the review scene (`build/case.blend`); `tools/render_preview.py` quick previews; `uv run python tools/sled_path.py` checks the sled's removal path |
| D16 | Feet / handle / extras | | **Carry grip on the PSU side** (2026-11-29: lit pocket under the top left rail, cup screwed into the rail); TPU feet on the flat bottom | Carry with the grip and a hand under the window side's bottom edge |

---

## 5. Phases

### Phase 1 – Requirements
- [x] Fill in hardware inventory (§3.1) with exact models
- [ ] Collect dimensions / drawings / STEP models for every component
- [x] Record printer capabilities (§3.2)
- [x] Record use, environment, and aesthetic goals (§3.3–3.4) (open: style details)

### Phase 2 – Concept
- [x] Decide D1–D6, D12
- [x] Sketch concepts → `concepts.html` (A: front 360 rad intake + 2×140 floor in + 2×140 top out, 455×280×480 mm ≈ 61 L · B: top rad exhaust + 3×140 front + 2×140 floor in, 455×280×500 mm ≈ 64 L). · C: A + 120 mm tray fan exhausting via rear chamber and left-panel vent (same size as A). · D: radiator **vertical, tubes down**, on the left panel at the front of a 105 mm rear chamber (intake, own exhaust via rear-chamber top). PSU behind it at the rear bottom (no overlap). 3×140 front + 2×140 floor in, 2×140 top out, 455×285×500 mm ≈ 65 L (≈ 62 L with 2 front fans). Left side of the case has free space. · D-open (variant): as D, but the tray stops at the board's front edge, so the radiator zone is part of the main chamber. Radiator as **exhaust** (pulls front-zone air, out the left panel), RGB 120s visible through the window, 5 in / rad + 2 out. CPU breathes case air with some GPU heat. **→ Decided: D-open** (best design; temps expected acceptable, verify in Phase 9)
- [x] Pick one concept → **D-open** (455 × 285 × 500 mm, ≈ 65 L)

### Phase 3 – Toolchain and references
- [x] Decide D15 and set up the project structure (and git) → build123d + uv, repo on `main`
- [x] Verify dimensions: board, socket/connectors (from ASUS render), GPU (ASUS spec), PSU, radiator (be quiet! spec). Pump and fan details accepted as estimates: the pump sits in open space and the fans are standard 140/120 × 25 mm; the lighting plug is only checked when wiring
- [x] Component reference geometry: board traced from the ASUS render (`cad/board.py`), AIO per the be quiet! drawing and spec (`cad/cooler.py`), GPU, PSU and fans as envelopes from the spec sheets (`cad/assembly.py`). Estimates left: board component heights, AIO fitting positions, riser ends

### Phase 4 – Critical interfaces
- [x] Motherboard sled (`cad/printed.py`): see "Sled ready for production (2026-11-27)". PSU rear face flush with the frame rear (x 430); the rear tray post stands on a short member above the PSU
- [x] Rear I/O cutout (ATX aperture) and PCIe bracket area (GPU carrier: slot bay, tab screws from below, tongue lip)
- [x] PSU mount and power inlet (printed rear bracket + cradle)
- [x] Fan / radiator mounting patterns (fan brackets, both patterns; radiator variant)
- [x] Front I/O: no ports for now (D8); power button + switch mount done
- [~] Insert bosses and joint designs (D13, D14): done in the model; to verify with the coupons

### Phase 5 – Test prints
All test prints (13: files, what each decides, pass criteria) and the log of results: **[TESTPRINTS.md](TESTPRINTS.md)**. Status: 0 of 13 done.

### Phase 6 – Full design
- [x] Complete model v1 (`cad/shell.py`, `cad/printed.py`): 62 printed parts, all ≤ 256 mm, no collisions. Base (floor plate, skirt with side inlets, TPU feet, slide-out filter drawer), top (fan plate on the rails, magnetic cover with vents, neon green handle), front (3 fan tiles on an extra 2020 post, control column with ports + light strip, slotted grille), left panel (radiator + PSU vents), window (4-piece bezel, 400 × 440 × 4 mm acrylic), rear panel (I/O, GPU, PSU openings, vents, bracket pockets), radiator frame, PSU cradle + TPU pads, GPU support pillar, sleeves on visible posts. Metal placeholders: PSU rear bracket, vertical GPU bracket, riser, front I/O module
- [x] Styling pass v2, faceted cyber (`cad/exterior.py`): every outer part cut from one faceted hull (30 mm front-top facet, 10 mm profile chamfers, 4 mm side-outline chamfers); hex-mesh front grille with a 9 mm facet toward the window; hex vents on top and rear; light-line inserts (column edge, top window-side edge, window rear + bottom under the acrylic, handle pocket); near-frameless window (acrylic 426 × 460 × 4 mm on 4 corner standoffs with neon green caps, black bezel behind); recessed handle pocket above the rear chamber (tub bolted to the top-left rail, alu flat bar in the lip); chamfered TPU feet. 74 printed parts, all ≤ 256 mm, no collisions
- [~] Fixings pass: done for the fan brackets, panels, base, window, PSU / GPU mounts, sled and earthing (bond wire); open: front cover joints, corner caps, sleeve clips, hub mount, connectors on the remaining glued parts (§8)
- [ ] Airflow paths, filters, cable routing
- [x] Clearance / interference check against component models (collision check in every build; sled removal path in `tools/sled_path.py`)
- [~] Print orientation and support review for every part: orientations chosen per part, support area in the report; parts still over 30 cm² are listed there (fan brackets, floor tiles, PSU cradle, GPU pillar, two front cover tiles)
- [ ] BOM: filament estimate, inserts, screws, magnets, I/O module, fans, riser

### Phase 7 – Prototype
- [ ] PLA prototype (full or partial / scaled)
- [ ] Assembly test with real hardware (power off)
- [ ] Revise

### Phase 8 – Final build
- [ ] Print final parts in chosen materials (D12)
- [ ] Install inserts and assemble
- [ ] Build the PC into the case

### Phase 9 – Validation
- [ ] Stress test (CPU + GPU) and log component temperatures
- [ ] Measure case surface temperature near hotspots (GPU, PSU exhaust)
- [ ] Noise check
- [ ] Re-inspect for creep / warping after 2–4 weeks
- [ ] Revise parts as needed

---

## 6. Bill of materials
**[BOM.md](BOM.md)**, generated from the model by every build (`cad/bom.py`): frame and cut list, every screw by size and length with where it goes, T-nuts, inserts, dowels, magnets, electrical and lighting, window, consumables (filament as a solid-model upper bound), all printed parts with material and print size, what is already owned, open items and suppliers. `build/report.md` → BOM check confirms that every modelled hardware part is listed and the counts match.

---

## 7. Risks and mitigations
| Risk | Mitigation |
|---|---|
| Heat creep / warping near GPU or PSU | ASA/ABS for hot and load-bearing parts. Keep air gaps. Direct exhaust out of the case |
| GPU sag / heavy GPU stressing printed parts | Metal-backed slot bracket area, support brace, or vertical mount |
| Stripped screw holes | Heat-set inserts everywhere screws are removed repeatedly |
| Dimensional inaccuracy | Test coupons. Parametric clearances. Calibrate printer |
| Poor airflow / high temps | Plan intake/exhaust paths early. Validate with stress tests |
| Electrical safety (shorts, PSU) | Use proper standoffs. Mount the PSU securely. Keep all PSU internals in its own metal housing |
| Large-part warping during printing | Split parts. Enclosure for ASA/ABS. Brims |
| Weak joints between split parts | Test joint designs. Place splits away from high-stress areas. Dowels / ribs on every glued seam (D14) |
| Frame / board not earthed (printed PSU bracket, printed tray) | Bond wires from a PSU housing screw to a frame T-nut and to a motherboard mounting hole |

---

### Bottom plate: filter between the floor tiles' closed ends (2026-12-05)
- **Problem:** the filter couldn't be fitted. It goes on by hooking its window-edge tongue into the skirt's groove and swinging up, but from ~4° the holes of the two window-side feet ran into the feet's bases (0.5 mm clearance), and straight up the rigid tongue can't pass the skirt wall.
- **Now:** the removable filter covers only x 37–396.35 (`BOTTOM_FILTER_X`, 2 halves, mesh), so it goes round no foot. Beside it the **floor tiles are closed down to the skirt's bottom edge** (solid, 10 mm, under the front and rear rails); the feet bolt through them as before and their bases bear on them; the M5s into the front and rear rails go in through Ø10.6 bores. The rear end starts 1.5 mm behind floor fan 2 (it comes out downward) and 1.5 mm in front of the rear feet's bases. (A first version on 2026-12-04 had separate end strips clamped by the feet; dropped: the closed ends do the same with two fewer parts, and the rear strip sat in floor fan 2's way out.)
- **Tongue:** a 0.8 mm chamfer on its top outer edge (`WIN_TONGUE_CH`): without it, the tongue grazed the groove's top edge (~0.2 mm) between 7° and 15°.
- **Check:** `tools/bottom_swing.py` swings each half from 30° to 0 about its window-side bottom edge (and about the skirt face it rests on): clear of the floor tiles, feet and floor brackets; and drops each floor fan module (2 mm toward the tray, then 45 mm down) past the floor tiles and feet: clear.
- **Magnets:** the filter's front and rear rim nodes sit 8 mm inside its ends (x 45 / 388); nodes next to a floor-tile bolt or cradle screw are skipped. 9 pairs; 6 in the plate only (the rear end and the window edge are under the floor fan brackets, no tile above). The rear end is held by the pair at y 28 and the tongue at the window-side corner.

### Floor fans 15 mm forward (2026-12-04)
- **All 4 feet alike:** the rear floor fan reached the rear rail (x 410), so `foot_4` (rear, window side) was notched round the fan and its bracket and had to come off before that fan could be lowered out. The floor fans now sit at x 115–395 (`shell.FLOOR_FAN_XC`, centres 185 / 325), clear of the rear feet (x 398–428); `base_parts` asserts that no foot reaches a floor fan or its bracket. The top fans stay at x 130–410 (`TOP_FAN_XC`), so floor and top fans are 15 mm apart in x.
- **Follow-ups:** the floor beam ends 1 mm in front of fan 1 (x 55–114, was 55–129; its rear M5s x 120 → 104), the floor covers split between the fans at x 255 (was 270), one floor-tile seam dowel x 125 → 92 (the old spot is in the bracket opening now). The floor tiles keep 4.3 mm webs between the bracket opening and foot_4's hole and 4.4 mm to the tray-rail bolt's counterbore (x 105).

### Design review fixes (2026-12-01, see DESIGN_REVIEW.md)
- **Left top strip trimmed at x 430** (PRINT-01): its last 5 mm over the rear panel now belong to the rear panel (`rear_panel_2`), as on the window side, so `left_panel_4` is 250 mm tall instead of 255. The build checks heights against 250 (`BED_Z`, Bambu Studio's X1C profile; the spec volume is 256).
- **Rear tray post and PSU rail on the slot centres** (FRAME-01): `TRAY_POST_REAR_X` 408.2 → 410, so both are centred on the slots they butt into (rear face flush at x 430) and standard 2020 joint hardware fits. The 1.8 mm bosses on the rear panel, GPU carrier and PSU bracket are gone (6 × M5×12 → M5×10); the sled's rear screws and the cable board follow (x 420 / 430). Sled path re-checked: clear, rear screws reached with the key tilted 6°+ as before.
- **PSU to the side, cable channel behind the sled** (FRAME-03, INT-01; option 3 of three: a cable trough under the board and a 25 mm wider case were the others): the PSU sits 5 mm from the left panel (`PSU_Y0`, air for its fan), which leaves a 17.5 mm channel between it and the sled's ribs (`RIB_D_PSU` 3.5 → 1.5): the CPU power cables run from the PSU's front face along it and through the existing EPS cut-out, hidden. The rear-left corner post now starts above the PSU (z 192) on the rail above the PSU, which runs to the left side; the bottom rear rail runs on into the corner. No upright in that corner below z 192: the PSU bracket and the screwed panels brace it (owner's decision). The left-panel screw on that post moved from z 120 to 215; the PSU bracket's holes and opening follow the PSU; the cradle is unchanged.
- **Left rail above the PSU, radiator brackets hook like the side brackets**: a new 2020 rail (`rail_x_psu_left`, 220 mm, x 190–410, z 172–192) runs from the left bar's rear face to the rail above the PSU, so the rear-left side is a closed rectangle again (left bar, top-left rail, rear-left post, this rail) after the corner post was shortened. To free the left bar's rear face, the radiator brackets no longer wrap round the bar: like the top / floor brackets their bar-side wall lies on the bar's near face with a tongue in that face's slot (no flange over the bar); the 2 mm slide room moved to the post side; still one M5 each at the front-left post.
- **Top-fan-plate seam magnets kept** (PRINT-02): the seam rows at y 140 / 220 stay, because they may be useful when no fans are mounted.

### Power button after test print T05 (2026-11-30)
- **No press at rest** (`MX_PRELOAD` 0.8 → 0): pressed 0.8 mm the switch's click didn't reset (clicked once only); with 0.8 mm of shims it clicked every time, about when the button is flush. The button stays 2.0 mm proud; the cube button is fingertip-sized, so the click just past flush is fine. Designs without the spring now rest loose on the stem (no preload): they'd need a spring too.
- **Return spring** (`ButtonShape.spring`, the cubes button): compression spring wire 0.4 × outer 7.5 × 12 mm free (inner ≥ 6.4, solid ≤ 4) round the tail, in a 6 mm groove in the plunger's back, seated on the retainer: 10 mm at rest (holds the button on its seat), 8 at the finger stop, 6 at the retainer. Off-centre the button rubbed in the island and the switch alone couldn't push it back.
- **Retainer cap** (cubes): a 0.8 mm lid on the island's walls (shortened 0.8 mm, flush with the cover's back) and a 0.7 mm plug part in the flange pocket (line to line, 0.3 mm lead-in), held by friction, removable. The plug was hard to align and keep flush. The spring pushes the cap out when the cover is off: its grip has to hold that (T05 reprint).
- **Holder pocket:** a 1 mm deep pocket in the plate's back (0.1 mm clearance, holder corners chamfered 0.6) locates the holder; the holder grew 1 mm at the front so the switch keeps its position; LED flange seats and insert holes moved to the pocket floor (LEDs 1 mm further forward, 0.3 mm inside the plate's front).

### Power button: measured switch, wider tail hole (2026-11-30)
- **Switch measured** (MX2A Blue): housing 6.4 mm above the mounting face, stem 3.3 mm above the housing, so the stem tip is 9.7 mm above it (estimate was 10.2). The switch moves 0.5 mm forward (holder 1.7 mm thick, its 1.5 mm web unchanged); the tail end stops 0.5 mm in front of the housing at the finger stop, so the tail never enters the switch in use.
- **Tail hole Ø 8** (`TAIL_HOLE_D`, was Ø 6.2): the tail in the plate's hole is the only fit between the cover and the plate; 1.3 mm all round now covers the cover's play on its rim (0.2 mm) plus print error. The report checks the play and the tail-to-housing gap. A redesign with the stem standing 3.3 mm out of the plate (flat-backed button, switch clipped in from the front) was considered and dropped: the wider hole gives enough play and the stem stays hidden with the cover off.

### Front cover magnets (2026-11-30)
- **Problem:** the 4 corner pairs (10 × 5 × 3 blocks in the front plate's top and bottom edges) pulled vertically, across the direction the cover comes off; top and bottom cancelled, so the cover was held only by the pairs' sideways grip and the friction of its weight on the plate's top edge. The cover's and the plate's pockets sat at the same depth, so a seated pair gave no force at all: tolerance decided whether the cover sat tight or a fraction proud, and the power button's switch spring (stem pressed in 0.8 mm) pushed it forward. Nothing held the sides.
- **A swing-on top hook was dropped:** the cover's rim sits flush against the top fan plate and the top covers (x 0), so tipping the bottom out would push the top of the rim ~0.6 mm into them (or need a visible gap at the top seam).
- **Now 6 pairs** (`exterior.cover_mag_pairs`, shared by every cover design): **4 pull the rim straight back** onto the fixed parts behind it, right at the visible seam: 2 into the top fan plate's front edge (y 30 / 250, z 475) and 2 into the floor tiles' front (y 95 / 185, z −5); **2 sideways** in the front plate's side edges at z 235 (left and window side), their cover pockets **0.75 mm forward** of the plate's (`COVER_MAG_PRELOAD`), so they still pull the cover back when it is seated. All pockets have ≥ 1.5 mm of skin; clear of the plate screws, the top plate's bolts and cover magnets, the floor bolts, feet and seam (y 110) and the cover's tile seams. The front plate's mesh now runs into its top and bottom corners (pads only round the side magnets). Off: pull forward 10 mm, as before. Test T14 (`coupon_cover_magnets`) checks the offset pair; T10 the straight pull.

### Carry grip, top light strip, I/O shield (2026-11-29)
- **Sled vents**: 6 of the 10 × 40 mm slots (2 rows of 3) in the upper tile's free band above the board (x 255–391, z 399–425), between the two top ribs, the middle rib in a normal 8 mm gap; the top exhaust fans draw air from the pocket above the PSU through them. Visible through the window round the riser.
- **Base fixings on a grid**: magnets sit where a bar of the bottom plate (x 105 / 320, y 100 / 180) or its seam (x 210) meets the rim, none at the inner crossings: 9 pairs (plate + floor tile) and 3 in the plate only under the floor fan brackets (partners for a closed floor), 21 disc magnets. Front and rear mirror each other: M5 at y 80 / 140 / 200 on the rails' lines, magnets at y 100 / 180 between them (the extra rear M5 at y 98 is gone); the tray-rail M5s at x 40 / 105. The window edge, where no tile is above the plate, hangs on a 1.6 mm tongue on a 3 mm upstand that slides into a groove in a rib along the skirt's inside (45° underside, prints without support): hook that edge in, swing the plate up. No magnet pockets in the fan brackets any more. The magnets are modelled (Hardware > Small parts) and counted by the BOM check.
- **GPU rest replaces the support pillar** (`shell.gpu_rest`): the pillar stood on the floor beam through floor cover 1. Now one PETG-CF part carries the card's bottom edge (backplate side) near its front, ~255 mm in front of the bracket (cards from ~260 mm reach it): a base block behind the lower tray strip and the sled tile lies on the front face of post_tray_front, 2 × M5 in counterbores into T-nuts in that face's slot (runs the full height, so the rest is clamped at the card's height); the arm leaves through the lower strip's **GPU window** (its upper cable slot: the strip keeps two equal slots, 79.5 mm, z 55–134.5 and 154.5–234, the upper one ending where cards 120–150 mm tall have their bottom edge, z 180–234; cables pass beside and below the arm) to a square saddle with an M4 × 20 adjuster from below (insert, 10 mm travel) and a 2 mm TPU liner. Loads: ~11 N for the current card, ~17 N for a 2.5 kg / 360 mm card, 1.2 MPa at the arm's root (≈ 6 MPa at a 5 g knock) against ~35–45 MPa along the layers: it prints on its front face so the arm lies in the layers; the strip carries nothing. The strip's top screw moved to z 168 (under the window). The rest comes off (2 × M5) before the sled slides out. Removed: pillar, cradle, 3 pads, 4 × M4, M6 adjuster and inserts, the floor beam's web and inserts, cover 1's cut-out. Only the rest's arm sits in the cable space under the card (expected; most cards have their power plugs further back: check on the real card, T07).
- **PSU cradle built into the frame** (`shell.psu_supports`): its 4 M5 went sideways into the rails' inner slots with the heads inside the cradle, under the PSU, out of reach. Now it has no screws at all: straight tongues (5.6 mm, 2.5 mm into the slot, like the fan brackets' hooks) along three sides go into the inner slots of the left and tray bottom rails and the front-face slot of the rear bottom rail. It goes in while the frame is assembled: hook the left tongue into the left rail, slide it back along that slot into the rear rail, push the tray rail onto the third tongue, bolt the tray rail's ends (to take it out again: loosen the tray rail). The front edge is free and the cradle reaches to post_tray_front (x 210), so PSUs up to 220 mm fit and sit on it (a front lip / screw there would have capped them at 212 mm). The TPU pad is gone: the cradle (open-top tray, 3 mm floor, 4 mm walls and ribs) is flush with the rail tops and the PSU stands directly on it, held by its rear bracket as before. Prints upright: support 76 → 13 cm² (only under the tongues' 2.8 mm ledges). **PSU length:** the sled's lower ribs were full depth (12 mm) in front of the current 175 mm PSU, which capped it at ~178 mm; they are now shallow (3.5 mm) over the whole length of the longest PSU (`PSU_MAX_L` = 220 mm, front face at post_tray_front), and a keep-out zone `psu_max_zone` (220 × 86 × 150) is checked against every part on each build (Blender: Envelopes).
- **Cable board** (`shell.cable_board`): a 4 mm PETG-CF plate, 238 × 168 mm, flat on the left faces of post_tray_front and post_tray_rear (x 190–428, y 86–90), from the PSU rail's top (z 192, its rear corner sits on the rail) up to z 360, so the sled's header pass-through and vents stay free; 4 × M5 button heads into T-nuts in the posts' left slots. On its face (left-panel side): bays for a PWM fan hub (ARCTIC Case Fan Hub, 86 × 56 × 14) and an ARGB hub (Delock 64128, 90 × 48 × 16), standing side by side, each located by 4 corner stops (5 mm) and held by a 20 mm hook-and-loop strap through a slot pair above / below it (the plugs on the long sides stay free); round them a grid of 5 × 16 mm tie slots (15 × 28 mm pitch) for zip ties and 12 mm hook-and-loop ties. Prints back face down, no supports. Hubs modelled as envelopes (Blender: Hardware > Hubs), on the BOM with straps and ties.
- **Carry grip on the PSU side** (handle back after v3.1): a pocket in the left panel under the top left rail, x 200–310 (near the centre of mass, x ~230; clear of the left bar), 110 × 34 mm, 40 mm deep. The fingers go in under the rail and curl ~18 mm up behind it (a hook under the rail alone is too little for the weight): a closed L-shaped printed cup (`grip_cup`, PETG-CF) round the rail's underside and inner face, so the hand wraps a ~27 mm bar (rail + 4 / 3 mm walls); 55 mm deep from the panel's face; 2 × M5 × 8 countersunk up into the rail's bottom slot; the load goes into the aluminium. Loaded case ~16.5 kg, centre of mass ~120 mm in from the grip: one-handed it hangs tilted ~25°, so carry with the other hand under the window side's bottom edge. **Light line** above it: COB strip (120 mm) in the rail's outer slot, translucent T insert (`light_grip`) in the panel, lead out through a groove in the panel's inner face behind the pocket; the panel's rear top screws moved to x 330 / 395.
- **Top light strip**: a 7.5 × 1.5 mm channel in the top fan plate (strips up to 7 mm wide), 9 mm free width under the light line in the top cover (was 5.8; baffle and slots moved 1.5 mm in, rim 3.3 mm), and a 14 × 10 mm slot at the strip's front end (x 26–40) for its lead and plug, beside the top right rail (replaces the Ø6 hole). The top strip stays 360 mm (a 400 mm strip would put its lead over the front top rail or the rear top fan).
- **I/O shield** rendered streaky: the board's I/O cover and the PCB ran into the port block and ended flush with its rear face. The I/O cover and its trim now start behind the 8 mm port block, and the PCB's thickness is cut out of it.
- **Vents: rounded slots 10 × 40 mm** (neutral to every front cover; replace the slanted parallelogram slots) on the top, the left panel and the rear (and the GPU carrier): rows 16 mm apart (6 mm webs), 8 mm gaps, straight walls with sharp edges (a 1 mm chamfer was tried and dropped: not modern enough), whole slots only in a plain grid (the same number in every row), lengths stretched up to 15 % to fill a field; narrow fields get shorter slots. Top: the whole flat top, across the case, 5 rows (slots ~39 mm), the columns starting at the seam's 36 mm magnet stripe on both sides; the first bar layer of the printed mesh bridges the 10 mm slot width. Left panel: front to back (vertical walls when it prints standing: no more 45° bevels), 2 columns over the radiator, 3 over the PSU intake; the rows are anchored on the horizontal tile seam so it lies in a normal web (even spacing behind the AIO); the seam dowels at the radiator moved to x 38 (the field's edge) and x 95 (between its two slot columns), clear of the slots. Rear: the same grid for now (its own design is on the TODO list). T11 coupon moved to the top field's corner by the stripe.
- **Earthing**: two bond wires from a PSU housing screw: to a frame T-nut and to a motherboard mounting hole (the bracket and the tray are printed); both in the BOM.
- **Renders**: the PSU's rear face as on the Dark Power 12 (review photos): a column at the inlet end with the IEC C14 inlet next to the fan side and the rocker switch beside it, vent slots over the rest; fans show their motor struts; fan brackets black.

## 8. TODO (later)
- [~] **Assembly guide** (2026-11-29; started 2026-12-01 in ASSEMBLY.md with the frame: hidden L connectors in the slots at 27 joints, blind joints at 3, the order checked against all 30 joints): step-by-step build order with renders, starting with the frame. Parts that must go in while the frame is assembled: the PSU cradle (left rail → slide into the rear rail → tray rail onto its tongue). Then T-nuts, brackets, sled, panels, in the order the model allows.
- [ ] **Rear vents: a design of their own** (2026-11-29): the rear gets a unique vent approach, not the slot grid of the top and left panel. For now it uses the same 10 × 40 mm slot grid.
- [ ] **Alternative front cover designs** (2026-11-29: drafts built; angled, waves and louvres dropped): `cad/covers.py`. A design (`CoverDesign` in `COVER_DESIGNS`) supplies its face (`face(zone)`, `finish(cover)`) and its **button shape** (`ButtonShape`: island and plunger outlines, e.g. `chamfered_outline(w, h, ch)`). Shared: the mount (edge round the plate, edge magnets), the tile seams (patterned designs keep 6 mm solid bands over them, V-grooved), and the button's **position** (`BUTTON_YC`, `BUTTON_Z`) and mechanics (x stack, switch, LEDs, everything on the plate). A `ButtonShape` also sets the flange growth, how deep the island starts, the retainer screws and optional lit windows (then the LEDs light the windows and the plunger is one opaque part), black marks in the plunger's face, and a plug retainer. Lit parts (flange pocket, windows) must stay in the light envelope `BUTTON_W` × `BUTTON_Z` = 33 × 50 mm (asserted); the plate's solid pad is it + 3 mm. Drafts: **fins** (built in until 2026-11-30), **hex** (flat-top hex holes, 16 mm row pitch, 2.5 mm webs, on a grid with a cell on the button and mirror-symmetric about the cover's centre (6 columns to the middle, 23 half rows; zones 2 % narrower than regular), so all borders match; **zigzag seams** through the web middles (the vertical one winds round the centre column, the z seams step over the cells near z 165 / 305), no cell split, glue faces 1.25 mm each side; the button is one cell, a black hex plunger with a 1 mm flange; the cells above and below are **lit windows** over the two LEDs (translucent inserts glued in, against the plate); the retainer is a black bar glued into the cover's back over that column of 3 cells, with holes for the LEDs' light, so every cell stays open), **slots** (one lattice of the vents' slanted slots, 10 × 40.7 mm, three rows per tile height with the 6 mm row webs on the z seams (no slot split between upper and lower tiles), and a **zigzag vertical seam** up the middle of the slanted web nearest the centre (y 137–149) and across the middle of the row webs, so no slot is split at all (glue faces half a web, ~2.7 mm); partial slots at the frame; the button is a lit slot of the lattice with a 2.3 mm flange so it still covers both LEDs, glued retainer), **facets** (6 cells split by diagonals, V-grooved; triangles over the fans slotted as chevrons, 3 solid, pointed button), **cubes** (all-open isometric cubes: pointy-top hexagons split into top / left / right faces by 2.5 mm webs, every face open, ~73 % open; grid symmetric about the middle of the width, rows placing the middle height between two rows; seams zigzag along the web middles; the button is the whole cube on it, lit, its inner Y printed black in its face, 1 mm flange, retainer = a plug glued into the back of the flange pocket). `build/report.md` → Front cover designs compares open area over the fans, tile size, support and the button checks. `FRONT_COVER` picks the one built into the case (STLs, BOM); in Blender each design is a sub-collection of Case > Front cover (tiles + button) to tick.
- [ ] **Front cover joints:** the cubes cover's 6 tiles are glued only for the first print (decided 2026-11-30): its seams zigzag along the 2.5 mm webs (glue faces 1.25 mm each side, 20 mm deep), no room for dowels in the pattern. Fallback if the glue fails: 6 steel dowels Ø3 × 16 where the seams cross the solid rim, almost straight there (top and bottom at y ≈ 140, sides at z ≈ 177 / 293; rim 10 mm deep, 7.8–28 mm wide); the middle of the vertical seam (tiles 2 / 5) has no rim crossing. (The fins idea was the hidden ribs made locally taller at the z seams.)
- [x] **Front cover magnets** (2026-11-30): 6 pairs, 4 pulling the rim straight back, 2 sideways with a preload offset (see the log). Test T14.
- [~] **Mesh test coupon** (TESTPRINTS T03, T11): T03 done 2026-12-04: gyroid **35 %** (25 % and 35 % printed, picked in front of a running fan). Also a top-cover corner (3 slots + the 2-layer bar mesh) to check that the first bar layer bridges the 7 mm slots cleanly.
- [ ] **PSU mesh:** same approach as the front, floor and top (mesh printed into the part with the openings, covering the whole panel); the left panel's PSU intake has none yet.
- [ ] **Floor intake area:** with the skirt's side inlets closed, the floor fans breathe only through the 15 mm gap under the skirt (~18 000 mm² vs ~25 000 mm² of fan area); check temperatures, else taller feet.
- [ ] **Connectors on the other glued multi-piece parts.**
- [ ] **Sled vs the real board** (TESTPRINTS T13): print a 1:1 paper or 1 mm printed template of the 9 standoff holes and the I/O shield outline, lay it on the board before printing the tiles (positions are from the ASUS render, ±2 mm; the spacing matches ATX). Measure the I/O cover's height (model: 34 mm, estimate).
- [ ] **Print planning:** order, materials, slicer settings per part.
- [ ] **PSU flexibility (other PSUs):** the frame fixes one position (86 × 150 face in a 90 × 152 window: rear-left post, bottom rail, PSU rail, tray); the bracket is the adapter (fixed 6 × M5 frame grid, PSU side printed). Any ATX PSU fits the current bracket; up to 175 mm long as is, ~185 mm with the tray ribs in front of it trimmed. Other form factors (SFX / SFX-L) = their own bracket. Front clamp with slotted holes for 140–185 mm.
- [x] **More room PSU ↔ tray** (2026-12-01: done by moving the PSU to the side, 17.5 mm channel; was 4 mm): moving the tray right gains at most ~7 mm (GPU to window 47.4, min 40) and moves tray, board, GPU mount, fan rows. (An inset mount with 19 mm was tried and dropped, commit 54e5dc5.)
- [ ] **Radiator screws:** confirm the cooler's thread / length.
- [ ] **AIO fittings:** check on the cooler where the tube fittings sit on the radiator's tube tank and on the pump block, and the tube OD (model: from photos, 13 mm); re-route the tubes if needed.
- [ ] **Riser choice:** the path from the board's x16 slot (z 239) to the card's slot (slot board underside z 374) is ~136 mm + bends. The Lian Li PW-PCI-520X (200 mm) is ~25 mm too long for it: plan a fold, or pick a ~150 mm riser (GLOTRENDS / JEYI).
- [ ] **Riser adapter:** measure the chosen riser's slot end (holes, PCB outline, cable exit, thickness under the PCB), design the adapter plate onto the carrier arm's M3 inserts (arm underside z 385.75, riser slot board z 374.15–375.75), fit the cable loop; check that the GPU's slot lines up with the card (x16 contacts x 289–373).
- [ ] **Window module test** (TESTPRINTS T12): print a ring corner with 2 magnet pairs and a snap peg; check the pull (tips out by hand, stays put when bumped) and the peg's fit in the post slot.
- [ ] **LED strips:** measure the bought strip's width / thickness (must pass the 6.2 mm slot opening, ≤ ~6 mm) and size the insert stems and the top strip's seat from it.
- [ ] **GPU fit check** (TESTPRINTS T07): real card's lowest point vs. the GPU rest's saddle, and where its power plugs sit (clear of the rest's arm); bracket/tab with a printed test piece of the carrier's bay corner.
- [x] **Power button switch** (2026-11-30): MX2A Blue measured: housing 6.4 mm above its mounting face, stem 3.3 mm above the housing (`MX_STEM_H` 9.7, was 10.2 estimated); click a little over half way (datasheet 2.2 of 4.0 mm).
- [ ] **BOM:** CH/DE supplier for every item.

## 9. Sources
- https://www.positioniseverything.net/3d-print-an-entire-pc-case/
- https://hackaday.com/2021/06/12/3d-print-an-entire-pc-case
- https://hackaday.com/2025/12/26/3d-printed-pc-case-focuses-on-ease-of-access
- https://all3dp.com/2/3d-printed-pc-case-computer/
- https://www.corsair.com/it/en/explorer/diy-builder/how-tos/3d-printable-open-frame-pc-build-everything-you-should-know/
- https://evezone.evetech.co.za/build-lab/how-to-print-a-gpu-anti-sag-brace-for-your-graphics-card
- https://jisaku.com/posts/3d-printing-pc-parts-material
- https://www.tomshardware.com/features/pc-form-factor-basics
- https://www.wikipedia.org/wiki/ATX

## Requirements review – 2026-11-25 (status 2026-11-27 in brackets)

Automated review against the requirements. Fixed already: model was mirrored
(window on the left) – export now mirrors design coordinates so the window is
on the case's right; front corner gaps; facet 30→24; grille/rear/PSU vents no
longer show frame members; floor cover extended over the front bottom rail.

Still open, in priority order:
1. Frame still visible through the window: `post_rear_right` front face, bottom-right rail under the bezel lip, rear bottom rail, left rails and `post_front_left` in the open radiator zone → more sleeves / bezel lip. [Mostly resolved: sleeves, rail covers, hat brackets over the left bar, window module ring; re-check in renders.]
2. Floor intake starved: 5 mm ground clearance, side inlets ≈3 100 mm² vs ≈26 000 mm² fan area → shorter skirt on taller feet, bigger inlets; add a magnetic front filter. [Partly: 35 mm feet, 15 mm open gap under the skirt, bottom plate = filter; still a TODO in §8.]
3. Radiator frame has nothing to bolt to → vertical 2020 member or flanges to the rails, 105 mm fan pattern. [Resolved: `post_left_bar` + radiator hat brackets.]
4. Hardware: PSU rests on printed parts (D12) → metal floor support; EPS pass-through opens onto the PSU; GPU pillar misses a 320 mm card and the GPU bracket has one anchor; RAM envelope missing (GPU clearance ≈3 mm, unverified); rear I/O and GPU cut-outs leave a 0.25 mm web; front I/O module does not cover the lower ports. [Resolved: PETG-CF PSU bracket + cradle on the frame (D12), GPU carrier on two posts + front pillar, carrier replaces the GPU cut-out, no front ports. RAM not modelled: with an AIO only one tube passes over the slots, 65 mm above the board (~20 mm over 45 mm RGB modules).]
5. Printability: tray-strip M3 inserts (5.7 mm) in a 5 mm plate; front column is a 15 mm solid slab; 2 mm bezel rims. [Resolved: short inserts, no column, window ring redesigned.]
6. Fixings pass (see Phase 6), incl. left thumbscrews off slot centre (z 458 vs 460), panel seams at x 215 / z 235 not over frame members (D14), LED channels too shallow for 5 mm strips. [Resolved: screwed left panel, dowelled seams, LED strips in the profile slots; remaining items in §8.]
7. Style vs mockup: bigger chamfers, bolder front hex, chunky feet with shadow gap, fewer window lines, black tray strips. [Design v3 restyled it; the tray strips stayed neon green.]
8. BOM: CH/DE supplier for every item, not just the frame. [Open, §8.]
9. Phase 4 text says PSU rear face x 408; params use 430. [Fixed: x 430.]

## Design v3 – 2026-11-25

- Front: exchangeable **fin cover** = a **fully flat** 25 mm slab over the whole front (no front facet or front chamfers) in the style of the MODCASE HYPER: **tapered frame** (4 mm at the face, 6 mm at the back) and **17 thin vertical blades** (3 mm thick, ~13 mm gaps, 25 mm deep, 2 mm behind the frame face). Every gap is open to the back: dust mesh over the fans (fan glow shows through), dark solid frame elsewhere. 8 magnets sit on pads on hidden back ribs, held by 6 magnets on a fixed **front frame** that carries a **fine dust mesh** over the fans. Cover tiles are bonded into one piece.
- Power button = slim lit plunger in a chamfered island in the front cover (D8); no front ports for now. Control column removed.
- Hull = side ∩ front ∩ plan profiles with per-edge chamfers: front-top facet 36, other side-profile corners 30, top edges 24–26, bottom 23–25, front verticals 20–25, rear verticals 18–20 mm.
- Front and rear are **fully flat** (no chamfers on their edges); the chamfers run along the top, bottom and side edges.
- To make room: left panel 10 mm, rear panel 5 mm (flat), top cover 18 mm (all hollow with rims), feet 35 mm (15 mm open intake gap under a skirt that follows the bottom facets). Front panel 34 mm for the deep fins. Case now **469 × 298 × 526 mm ≈ 73.5 L** (was 455 × 293 × 506; now 465 × 298 × 533). The floor filter drawer now sits behind the cover (take the cover off to pull it) — superseded: no drawer, the bottom plate is the floor filter.
- Vents: slanted parallelogram slots (MODCASE-style cutouts) across the whole flat top (clear of the light line; a fine dust mesh sheet lies under all top slots, in a 0.6 mm rebate on the top fan plate — superseded: the mesh is printed into the top covers), the full bottom plate (solid pads under the feet; feet sit fully on the flat bottom, inside the chamfers), left side (radiator exhaust, PSU intake) and rear. Inner floor is open over the two floor fans (fans fully exposed); narrow strips keep the bottom rails hidden, only whole slots placed in the free areas clear of openings, bracket pockets and frame members.
- Build checks: collisions, parts outside the hull, bed fit.
- Vent fields stop at every print seam: a 16 mm solid band (8 mm each side) gives a clean glue face (bottom plate, top cover, left panel, rear panel). Skirt side inlets use small slanted slots.
- **Handle removed** (grip recess, light line and the cut-outs in the top cover, top fan plate and mesh); slots now run across the full top.
- **Top cover in 2 pieces** (222 × 248 mm each): it is only the flat top; the top-edge chamfer strips belong to the left panel and the window bezel, so those seams sit on the chamfer edges.
- **Magnetic top cover**: 12 magnet pairs (10×3 mm in bosses under the cover, 10×2 mm in the 3 mm top fan plate) along the front edge, both sides of the centre seam (36 mm solid stripe) and the rear edge; 6 per cover half. Lift a half off to clean its mesh (now printed into each half).

## Motherboard sled (2026-11-25) — superseded by "Sled ready for production (2026-11-27)"

- The motherboard tray is now a **sled**: fit the board (and CPU, cooler block, RAM) at the desk, then slide the sled in and fix it with **6 M5 thumbscrews into drop-in T-nuts**, all outside the board footprint: front tray post 1× below / 2× above the board, rear tray post 2× above the board, plus a **rear foot** bolted along x into the rear bottom rail's front face (reach it with the rear floor-fan carrier removed).
- Rear I/O plugging loads: board → I/O shield → rear panel, plus the rear foot and the rear-post fixings.
- **Ribs** (3 mm, 12 mm deep) on the rear-chamber side between the posts stiffen the sled; only 3.5 mm deep where the PSU sits right behind it.
- Two printed halves (split z 240) bonded permanently into one sled (now glue + 4 steel dowels).
- Frame: the floating front fan post was removed (front fan carriers span the two front corner posts); the front tray post is anchored by two 90 mm stubs from the left rails. Frame total 5.79 m; the build now checks that every member touches ≥ 2 others.



## Universal fan bracket + mesh inlays (2026-11-26)

**One bracket for all 10 fans** (`cad/brackets.py`): printed PETG-CF plate 190 × 136 × 5 mm, both fan patterns (124.5 mm for 140 fans, 105 mm for 120 fans), opening 128 mm square with corner gussets. **One end slides into the aluminium** (flange over the member's far face, tongue into its slot); **the other end is screwed** (1 × M5 button head in a counterbore, slotted ±2 mm for the slide). Fans are fixed to the bracket at the bench. It screws flat onto two 2020 members whose faces are 150 mm apart; the fan sits on whichever side suits the place. Extra aluminium makes every span 150 mm: `rail_x_top_tray`, `rail_x_bottom_tray` (x 20–410, y 90–110), `post_front_bar` (x 0–20, y 90–110), `post_left_bar` (x 170–190, y 0–20). The old tray-post stubs are gone; frame 7.2 m.

### Assembly, per location
| Fans | Bracket lies on / held by | Located by | In and out |
|---|---|---|---|
| Top 2 × 140 | top faces of the rails, in pockets under the continuous 10 mm top plate; slides in at the tray rail, screwed at the right top rail | tongue in the tray rail's slot | magnetic top cover off, unscrew the top plate, unscrew 1, slide back, lift bracket + fan out |
| Floor 2 × 140 | under the bottom faces, in pockets on top of the continuous 10 mm floor plate; slides in at the tray rail, screwed at the right bottom rail | tongue in the tray rail's slot | tip the case, unscrew the 4 feet (bottom plate + floor inlays come off), unscrew the floor plate, unscrew 1, slide, bracket + fan drop out |
| Front 3 × 140 | rear faces; slides in at the front bar, screwed at the right front post; fan behind it (x 25–50) | tongue in the front bar's slot | from inside (window side): unscrew 1 near the window, slide, take bracket + fan out |
| Radiator 3 × 120 | the hat bracket in a narrower variant (119.6 mm, so three fit the 120 mm fan pitch; since 2026-11-27): at the left bar it hooks like the side brackets (wall on the bar's near face, tongue in its slot; since 2026-12-01), flange on the front-left post's inner face (M5 from inside), plate flush with the frame's outer left face, radiator behind it (y 5–32), fans on its inner face | tongue in the left bar's rear-face slot | from inside: front fan brackets + GPU out, unscrew 3, slide, radiator + fans out to the window side (rare: AIO swap). Radiator fans alone: from inside, nothing else out |

Fans attach to the bracket with self-tapping fan screws or silicone pins; radiator: the cooler's long screws (thread still to confirm).

### Mesh inlays (2–3 per side, covering the side) — superseded: all meshes are printed into their parts (top: 2026-11-27)
Printed frame (8 mm rim, 3.6 mm, 2 cross ribs) + two crossed layers of 0.6 mm bars, 2 mm pitch (1.4 mm openings), printed face down. No magnets: each sits in a pocket or rim and the cover over it holds it.
| Side | Inlays | Located by | Held by |
|---|---|---|---|
| Top | 2 × 162 × 236 (side by side, gap at the seam for the top cover magnets) | rebates in the top plate | press ribs under the top cover |
| Bottom | 2 × 162 × 236 (same part as top) | 2 mm rim on the bottom plate | gravity; they come off with the bottom plate |
| Front | 3 × 250 × 146 | pockets in the front cover | the fin cover in front |

**Front cover** (replaces the cassette): 5 mm plate directly on the frame's front faces (no spacers), 8 × M5 button heads into front-face slots (each of its 4 tiles has ≥ 2, so no glue), solid behind the mesh except openings over the 3 fans; the screws sit under the inlays. Fin cover magnets moved to the cover's side borders and the bands between the inlays.

**Other:** filter drawer removed (bottom inlays replace it); PSU's front edge rests on the bottom tray rail (cradle narrowed); sled bottom edge reaches down in front of the bottom tray rail with 3 M5 into its front face (rear foot gone; both superseded 2026-11-27: the sled stands on the rail, no edge screws); printed covers hide the new aluminium in the window view (top tray rail front zone, left bar sides; each 2 × M5); feet back to 4 corners (x 10 / 420, y 43 / 237), bolted through the bottom plate into the rails. Case 465 × 298 × 528 mm.

**To buy (at the time; the current list is §6):** 8 steel dowel pins Ø3 × 16 mm (front plate seams); +1.6 m 2020 (4 members), drop-in T-nuts + M5 button heads: brackets 20, front cover 8, sled 9, covers 10, top plate/floor plate as before; 28 silicone pins or fan screws; no filter magnets.

### Brackets internal, feet into the frame (2026-11-26)
- The brackets are internal parts again: **continuous 10 mm top plate** over the top brackets (pockets underneath, openings only over the fans; the inlay rebates are gone since the top mesh is printed into the covers) and **continuous 10 mm floor plate** under the floor brackets (pockets on its upper side, inside the skirt). Case height 533 mm.
- **Feet:** each foot is **one solid printed block** (PETG-CF, 100 % infill), 30 × 40 mm at the floor, 26 × 36 mm above the bottom plate, straight up to the front/rear bottom rail; inset from the front/rear faces (bolt 8 mm from the block's outer end); M5 from below into a T-nut, head under a pressed-in TPU pad. The bottom plate and floor plate have block-sized cut-outs; the bottom plate rests on the blocks' 2 mm step (unscrew the feet to remove it). The rear-right block is notched in its top 5 mm around the rear floor fan's bracket (still 17 × 36 mm on the aluminium). Load path floor → pad → solid block → aluminium.
- **Vents:** the slot fields on the top cover and the bottom plate share the same x range (38–392 mm); the 4 top/bottom mesh inlays are now 162 × 236 mm at matching positions.
- **Sled:** now also screwed along its top edge into the top tray rail's front face (3 × M5), in addition to the bottom edge (3) and both posts (5). Superseded 2026-11-27: only the 5 post screws, the sled stands on the bottom tray rail.

### Front: mesh printed into the front plate (2026-11-26)
Replaces the 3 front mesh inlays and their pockets.
- **Front plate** (`mesh_cover_front_1..6`, 10 mm, on the frame's front faces): the front **4 mm is the dust mesh over the whole face**, 6 mm solid behind it with Ø 132 openings over the 3 fans. Small solid pads only in front of the 4 edge magnets (12 × 7 mm at the corners) and round holes for the 12 screw heads and the switch window.
- **Tile seams** at y 100 and z 165 / 305 (between the fans): every fan opening lies whole in one tile. Tiles 100 or 180 × 140–165 mm, no glue.
  - **y 100** is the centre of the vertical front bar: both tiles rest on it, and its 3 M5 screws (z 60 / 245 / 410) have half a counterbore in each tile, so each head clamps both edges. Every tile has ≥ 2 screws.
  - **z 165 / 305:** 2 steel dowels Ø3 × 16 mm per seam (y 30 / 75 left, y 120 / 262 right; 8 in total) in the 6 mm solid back layer, 8 mm into each tile; teardrop holes (point to the back) so they print face down without a bridge. They keep the edges in plane.
  - **Assembly bottom up:** screw the bottom tile, slide the next one down along the frame onto its dowels, screw it; removal top first.
  - Counterbore step stays a flat ring (≈ 2.5 mm bridge, fine on the X1C): the screw head bears on it, so no 45° cone there.
- **Fin cover tile seams** moved to z 165 / 305, on the hidden ribs (glue faces); y 140 stays (inside a blade).
- **Fan brackets:** round Ø 128 opening, 4 mm corner chamfers, 1 mm chamfer on the outer top edges.

**Printing the plate tiles (Orca / Bambu Studio):** load `mesh_cover_front_N.stl`, then add `mesh_cover_front_N_mesh_modifier.stl` to the same object as a **modifier** (it lands exactly on the mesh volume, z 0–4, mesh face on the bed). Modifier settings: wall loops 1, top shell layers 0, bottom shell layers 0, sparse infill pattern **gyroid** (decided 2026-11-28), density **35 %** (test T03, 2026-12-04). The rest of the plate prints solid as usual. The wall loop matters: the mesh runs to every tile edge, so that one wall closes the edges the cover's rim slides on and the seam faces (with 0 walls they would be raw gyroid).

**Test first:** `coupon_mesh.stl` (64 × 64 × 4 mm) + `coupon_mesh_modifier.stl` (the whole 64 × 64: the mesh runs to the edges as on the tiles; same settings). Two gyroid copies, 25 % and 35 %, held in front of a running fan: 35 % chosen (2026-12-04). The bottom plate (`bottom_plate_N_mesh_modifier.stl`) uses the same settings.

### Front fan brackets: hat profile (2026-11-26)
- The 3 front brackets are a **hat-profile variant** (`front_bracket()` in `cad/brackets.py`). The flanges on the rear faces of the front bar and the right post, the tongue at the slide-in end and the slotted M5 at the post are unchanged.
- The **fan plate sits forward between the two members**, its front flush with the frame's front (x 0–5, directly behind the front plate). Side walls run along the members' inner faces: 2.4 mm on the bar side (2.3 mm gap for the 2 mm slide travel), 4.0 mm on the post side (0.3 mm gap).
- The **front fans move 20 mm forward**: x 5–30 instead of 25–50.
- **Print:** one piece, the fan plate's front face on the bed (STL already oriented), **supports under the two flanges** (hidden part).
- Mounting is unchanged: fan onto the bracket at the bench, set it on the rear faces, slide 2 mm toward the front bar, tighten the M5 at the post.

### PSU bracket (2026-11-26)
- **Printed bracket** (`psu_bracket`, PETG-CF, 5 mm) flush in the rear panel's lower corner on the left-panel side (x 430–435, y −10..112, z −3..197); replaces the steel-bracket placeholder.
- **PSU:** 4 × No. 6-32 countersunk, standard ATX positions (ATX12V design guide, Fig. 4: rear view fan side up, from bottom-left (6, 80), (144, 80), (6, 16), (120, 6)). Installed fan to the left panel, so the AC inlet is low. Opening with 4 mm margin plus solid pads around the screws.
- **Frame:** 6 × M5 countersunk on a 2 × 3 grid: rows z 10 (rear bottom rail) / z 182 (PSU rail, via a 2 mm boss to its rear face at x 428.2), columns y 10 (rear-left post) / 55 / 100.
- **Rear panel:** seam moved to y 112 (10 mm of panel left of the I/O opening for the shield flange; now y 108.3, it follows the ATX aperture), left column split at z 340 above the bracket → 4 tiles + the bracket; tiles come off without releasing the PSU.
- **PSU in/out from the rear:** panel tile(s) off, 6 M5 out, PSU + bracket slide out; bracket to PSU at the bench.
- Prints rear face down (countersinks as 45° cones).

### GPU mount (2026-11-27)
Card positions from the PCIe CEM r2.0 (Fig. 6-2, 6-4, 6-16): card edge 16.15 above the slot board, bracket tab underside 100.36 above the card edge, tab bent **outward** 11.43 (screw 5.08 out, 2.84 beyond the PCB's back side), slot pitch 20.32, x16 contacts 47.4–131.4 from the bracket's outer face.
- **GPU (flipped 2026-11-27):** the real case is the mirror of the design coordinates (window right, inverted board), so a vertical card with fans to the window and ports at the rear has its **gold contacts at the top**. Card top edge (contacts) z 358, current card's bottom edge z 217.8 (150 mm space down to z 208); power connectors at the bottom, 40 mm cable space below (cables turn sideways ~32 mm above the CPU pump). Bracket outer face at x 420.5 (9.5 mm in front of the frame rear) so the outward tab lies inside the rear panel.
- **Slot bay, 4 positions** (y 152.6–232.0 since the 6 mm standoffs): a card always fills the window-side positions (fans 47 mm from the window); a ≤ 3-slot card's backplate is ~50 mm from the board, which the riser's fold needs. Unused positions get `gpu_slot_cover` blanks. 4-slot cards would need a shorter riser.
- **`gpu_carrier`** (PETG-CF, one piece, rear face down on the bed, 200 × 160 × 155): rear plate flush in the rear panel (y 88–289, z 240–400, 25 mm of panel above the I/O opening) with 4 × M5 countersunk into post_tray_rear (boss) and post_rear_right, the bay wall block running on to post_rear_right; bay opening z 265–359; bracket tabs at the BOTTOM under the bay's rail (z 257.6) in a pocket of the plate, M3 inserts from below + M3 × 6 button heads from below (hex key beside the card; position 0 only above the I/O stack); tongue at the top behind a lip; arm over the card (z 386–398, 47 mm under the top fans) with 9 M3 inserts in its underside for the riser adapter; slant vents between the board and the card.
- **Riser:** runs up from the board's x16 slot (z 239) between the board and the card's backplate to the slot hanging under the arm (slot board z 374): ~136 mm + bends (`riser_path_zone` kept free). The riser length is still open (§8). Riser ends are envelopes until the riser is measured; 4-slot cards would sit in the riser's path.
- **Front support (superseded 2026-11-29 by the GPU rest):** `gpu_support_pillar` on the floor beam in front of floor fan 1 (4 × M4), `gpu_support_cradle` slides on it (square fit) and is set by an M6 screw (3 mm travel); TPU pad + side liners (`gpu_support_pad_*`) hold the card sideways for transport. Cards from ~316 mm sit fully on it; other thicknesses get new liners. Under the card's bottom edge (z 217.8).
- **Rear panel:** tiles re-split around the carrier: left column seam at z 400 (carrier top), right column below (z −3..240) / above (z 400–480) the carrier.
- **GPU in:** window off; hold the card 8 mm below its final place, push it rearward (tabs slide under the rail into the pocket, tongue under the lip), lift it into the riser slot, 2–4 button heads from below; set the front cradle. Out: reverse.

### Base rework + side fan brackets (2026-11-27)
Validation found floating / unfastened parts (floor covers, skirt, bottom plate on one edge), floor-plate tiles with 0–1 bolts held by 50–400 mm² butt-glue joints, the GPU pillar standing on a loose 2 mm cover, and the floor brackets' screw ends reaching into the skirt. Now: everything bolted to the aluminium, nothing glued, nothing floating.
- **Side fan brackets (top + floor):** `brackets.side_bracket` — screwed on the tray rail, hooked into the INNER side slot of the right rail (2 mm flange between fan and rail), so the bracket stays inside the frame (y 90–260) and the right rail's underside stays free. Top/floor fans sit 2.3 mm off the tray (fan pattern shifted) so the bracket unhooks by sliding 2 mm toward the tray. Magnet pockets on the floor brackets' undersides hold the bottom plate.
- **Floor tiles (`floor_plate_1–4`)** = 10 mm floor + skirt printed together (upside down, no supports), seams x 180 / y 110 (x in line with the left panel's seam; was 250), 7 steel dowels, 13 × M5 from below into the front, rear and tray rails (the bottom chamfers sit under the side rails' slots, so no bolts there); the skirt walls act as L-beams front ↔ rear; the left band also hangs on the PSU cradle (2 × M3). No tile under the floor fans: the brackets close the floor.
- **Fan service from below:** bottom plate off, loosen one M5, slide the fan module 2 mm toward the tray, lower it (no foot in the way since 2026-12-04). Top fans: top cover + top plate off, same slide, lift.
- **Bottom plate = floor filter** (`bottom_plate_1/2` + `mesh_bottom_1/2`, mesh printed in like the front plate, exported with a modifier STL): 4 mm, straight edges at the skirt's narrowest opening, ribs + bars on a 6 mm frame, hangs on magnet pairs; since 2026-12-05 it lies between the floor tiles' closed front and rear ends, so it goes round no foot and comes off by hand. The skirt's side inlets are closed (they bypassed the filter); the loose floor inlays are gone.
- **Floor beam** (PETG-CF) on the tray rail's and right bottom rail's tops (4 × M5 from above), web between the rails: carries the GPU pillar (4 × M4 into inserts) and the covers' front edge. Pillar x 108–128; cards from ~316 mm reach the cradle.
- **Floor covers:** split between the fans (x 255), ribs + snap pegs on the rails' tops, the tray side on a 4 mm ledge of the lower tray tile (z 25–28, x 178–409; since 2026-11-27 a separate screwed strip, `tray_ledge`), one TPU pad on floor fan 1's front corner (between the beam and the ledge); they don't rest on the fans. Lift out by hand (cover 1 around the pillar; the front-left cover only with the radiator out).
- **PSU cradle:** bolted into the left and tray rails' side slots (hex key through slots in its top), prints upside down. (Superseded 2026-11-29: captured by the frame, see "PSU cradle built into the frame".)
- Checked in the model: no collisions, nothing outside the hull, all parts single solids and within the bed; removal paths of both floor fan modules, both top fan modules, both bottom plate halves and the main floor covers are free.

### Loose parts fixed (2026-11-27)
- **Rear panel tiles:** had no fixings at all → 13 × countersunk M5 into the rear posts, the rear bottom / top rails and post_tray_rear (via bosses), 3–4 per tile.
- **Left panel:** the bottom hooks from D9 were never modelled → 4 hooks into the left bottom rail's outer slot (neck through the opening, head behind the lower lip; lift 1.5 mm to unhook), the 2 top thumbscrews moved onto the slot centre (z 460), 3 dowels across the tile seams (bonded panel).
- **psu_pad_top removed:** the PSU is held by its rear bracket (4 × 6-32, bracket 6 × M5), like in any case; the pad only filled the 2 mm gap to the PSU rail. No front clamp needed.
- **psu_pad_bottom:** in a 1 mm recess of the cradle top, 3 TPU pegs pressed into holes. (Removed 2026-11-29: the PSU stands on the cradle.)
- **Floor covers:** real snap pegs (split, barbs under the slot lips) instead of plain pins; they stay put when the case is tilted and pull out by hand.
- **floor_cover_pad_1:** TPU peg pressed into a blind hole in cover 1. **gpu_support_pad_1–3:** press-in pegs into the cradle's floor and lips.
- **GPU bracket tongue:** a lip on the carrier in front of the tongue (z 223–231.5); the tongue drops behind it when the card is lowered into the riser slot.
- **Grommet strips:** the screw flange only touched the strip along an edge → joined into the strip's back.
- Checked: no collisions, every printed part one solid, left panel can't be pulled off until lifted, floor covers held by their pegs.

### Radiator hat brackets + screwed left panel (2026-11-27)
- **Radiator brackets = the front hat bracket** (one part for all 6; since the AIO correction a narrower variant, see the last section): flanges on the inner faces of the left bar and the front-left post, plate flush with the frame's outer left face; radiator 5 mm further in (y 5–32), fans y 32–57. The outer faces of the post and the bar are free; `cover_left_bar` removed (the hat walls hide the bar). The universal bracket is no longer used.
- **Left panel:** 4 tiles split on the left bar (x 180) and at z 245, each screwed with countersunk M5 into the exposed outer slots (front-left post, left bar — 4 shared screws on the seam —, rear-left post, left bottom / top rails), 16 screws. No glue: the horizontal seam has 4 mm ribs inside with dowels, the bar seam 2 dowels in the solid strip over the bar. The radiator screws' heads sit in the panel's hollow. Supersedes the hooks + thumbscrews (D9).
- Trade-off accepted: the radiator (AIO swap) now comes out to the inside, after the front fan brackets and the GPU.

### Window module, light lines, standing side panels (2026-11-27)
- **Top fan plate:** 3 mm × 45° chamfer on both side top edges, filled by the window bezel and the left panel: their chamfer strip necked down to 1.4 mm at the plate's corner, now 3.5 mm (the M5 counterbores keep 1.7 mm).
- **Window = one removable module** (`window_bezel_1–4` + `acrylic_window`): the acrylic (no holes) is bonded with 0.5 mm clear VHB into the ring's 4.5 mm rebate, flush outside, 3.5 mm of ring behind it. The 4 ring pieces are glued into one ring; the bonded acrylic splices the seams, Ø3 dowels where the ring is thick enough (top strip and bottom rim at the x 215 seam). The ring stands on the skirt's top edge, 2 snap pegs (as on the floor covers) at the bottom corners go into the right posts' outer slots (z 20), and 4 pairs of 10 × 5 × 3 mm block magnets (ring rim above the acrylic ↔ top fan plate's edge, z 473) hold the top. **Off:** tip the top out, lift. The 4 corner standoff screws and caps are gone.
- **Window-side top chamfer:** its last 5 mm over the rear panel (x 430–435) belong to the rear panel now, so the ring's rear-top piece stands flat on its rear end.
- **Light lines, all three lit** by 5 V addressable COB LED strips, 5 mm wide (ARGB header, green in Aura); no wiring in removable parts:
  - **Window rear + bottom:** the LED strips lie on the floor of the profile slots (rear right post x 420, z 45–440; right bottom rail z 10, x 30–400). The translucent inserts are Ts glued into the ring, their stems in the slot openings (they also locate the module). The lines moved onto the slot centres (rear 6 mm back, bottom 4 mm down). The leads leave at the rear-bottom corner through grooves on the ring's back into the case. The LEDs stay on the frame when the module comes off.
  - **Top:** LED strip on the fixed top fan plate (y 253.8–258.8, lead down through a Ø6 hole at x 120), the insert a T through the cover's skin, 11 mm above it; a baffle wall in the cover keeps the light out of the slots.
- **Print orientation (STL export):** printed parts are mirrored before export, so the face on the bed is chosen by geometry now:
  - **Left panel + window ring stand on their front / rear edge**, so their layer lines run like the front cover's. The left panel's hollow got 45° ends and its vent slots run through the skin at 45° (same outline outside), so they print without supports. The two bottom ring pieces are one STL (`window_bezel_bottom_pair`): standing back to back, their bottom bands (190 mm tall fins in print) tied every 25 mm by breakaway ties.
  - **Top covers** lie on their outer face.
  - **Everything else** lies on whichever of its two large faces needs less support. This fixes the parts that were exported upside down (left panel, top covers, top fan brackets, pads, slot cover).
  - The report lists the support area per part and every part over 30 cm².

### Top mesh printed into the top cover (2026-11-27)
- The two loose top mesh inlays didn't filter everything: the slots along the edges and the seam sat over their solid 8 mm rims, and the fan openings were bare between the inlays (x 200–230) and past the rear one (x 392–406), so air reached the slots through the cover's hollow unfiltered.
- **Now the mesh is part of each top cover** (`mesh_top_1/2` in the model): two crossed layers of 0.6 mm bars at a 2 mm pitch (1.4 mm openings, 1.2 mm thick) right under the 4 mm skin, over the cover's whole hollow (x 10–417, y 21–252, up to the light line's baffle). The cover prints outer face down: the first layer (bars along x) bridges the 7 mm slots, the second (along y) rests on it. The bars are separate bodies in the STL, merged by the slicer.
- Removed: the inlays, their rebates in the top fan plate (full 10 mm over the bracket pockets again) and the press ribs in the cover. The slot field runs to y 250 again.

### Sled ready for production (2026-11-27)
The production check found the sled couldn't get into the case (468 mm tall vs the 430 mm window opening), its 6 edge screws sat behind the fans, the seam had no connectors and each tile needed ~500 cm² of support. Reworked:
- **Height and fixing:** the bottom skirt, the top extension and their 6 edge screws are gone. The sled is 416 mm tall (z 20–436), **stands on the bottom tray rail** (its bottom rib on the rail's top face sets the height) and is held by **5 × M5 into the tray posts** (front post z 42 / 385 / 425, rear post z 385 / 425), all outside the board. The rear ones sit behind post_rear_right: a ball-end hex key at 6–10° reaches them (checked).
- **Ribs** start at x 232, so the sled can slide 20 mm along the post faces; the x-rib above the board moved to z 390 (the header pass-through cut the old one), one added at z 70, the x 340 rib moved to 345.5 between the CPU and EPS cut-outs.
- **Seam:** glued, plus 4 steel dowels Ø4 × 20 in bosses behind the plate (x 238 / 290 / 347 / 400).
- **No supports:** brass standoffs (M3 × 6 F-F, countersunk M3 × 8 from the back, flush) instead of printed bosses; the floor-cover ledge is a separate L strip (`tray_ledge`, 3 × M3 into short inserts), the floor covers notched around its flange. Both tiles print board face down (support: see the report). Grommet-strip inserts are the short type.
- **Rear I/O:** the panel's aperture now follows ATX (bottom edge 3.81 mm below the board's top surface; it was 2.8 mm too high for a real shield), +0.5 mm all round; the rear panel seam moved with it.
- **Take the sled out** (window module, GPU, carrier, floor covers 1/2 off; pump unscrewed and parked on its tubes; cables off): undo the 5 screws, slide the sled 20 mm forward (I/O out of the panel), lift 7 mm, pull it out through the window opening between the floor fans (z 25) and the top fans (z 445), 2 mm clear of both. All fans, brackets, plates and the PSU stay in. In: the reverse — set it on the rail, slide it rearward (I/O shield into the aperture), screw. `uv run python tools/sled_path.py` checks the path and the rear-post screw reach.
- **Earthing:** a bond wire from a PSU screw to a frame T-nut (D13).
- **Material:** print the tiles in PETG-CF (behind the board's VRM and socket; stiffer, less creep).
- The 6 mm standoffs lower the board 0.35 mm against the old 6.35 mm; everything placed from the board moved with it (GPU bay, rear I/O, riser).
- Test coupons (`coupon_inserts`, `coupon_sleeve_*`, `coupon_mesh` + modifier) are exported again with the STLs (the export was lost in the window-module commit).
- **Motherboard model:** `cad/board.py` traces the TUF X670E-Plus from the ASUS render (I/O cover, VRM, M.2 and chipset heatsinks, AM5 frame, DIMM / PCIe slots, power, SATA, headers, audio caps, TUF light), heights estimated; the I/O shield has the ports recessed in its rear face.
- Cosmetic: the sled's top edge (z 436) leaves a 9 mm slit under the top fans (z 445).

### AIO dimensions corrected, tubes modelled (2026-11-27)
- The radiator fans were spread over the whole 394 mm (137 mm pitch), so the bottom fan covered the tube tank. Per the be quiet! dimension drawing they sit side by side over the 360 mm core: 19 mm tube tank at the bottom (z 30–49), fans z 49–409, 15 mm fill-port tank on top. The three radiator hat brackets follow (120 pitch); they are a narrower variant (119.6 mm, 105 mm pattern only, rounded-square opening over the fins) so they don't overlap.
- Pump block from the spec (80 × 80 × 54 + fittings to 94.5) instead of the 72 × 72 × 70 guess; fitting side toward the board's top edge (down in the case), elbows turned diagonally toward the front.
- **Tubes** (`cad/cooler.py`, `aio_tube_1/2`): from the pump's elbows forward and down, under the GPU and clear of its support pillar (~5 mm), into the tube tank beside the bottom radiator fan (~2.6 mm). Lengths 292 / 367 mm of 400, tightest bend ~47 mm, ≥ 5 mm apart. The fitting positions on the tank and the block are estimated from review photos: check them on the cooler.
- Sled service: the pump is parked on its tubes (tools/sled_path.py treats both as moved out of the way).

### Power button: MX key switch, ARGB lit (2026-11-27)
Validation found the micro-switch button could not work: the plunger stopped 5 mm short of the D2F-01 (its flange hit the plate after 2 mm), the switch was not mounted, the plunger fell out of the removed cover and rattled, and light would have leaked into the plate's mesh and the neighbouring fin gaps. The D2F also allows only 0.25 mm of overtravel against a ±0.3 mm operating point, so a fixed stop could never hit it reliably.
- **Switch:** Cherry MX2A Blue (2.2 mm to the click, 4 mm travel, 25 / 50 / 60 cN). A key switch is its own end stop and has 1.8 mm beyond the click, so nothing needs adjusting. It clips into the 1.5 mm web of `button_switch_holder` (14 mm cutout), screwed to the plate's back with 2 × M3 into short inserts; the top housing sits in a 16 mm cavity behind the plate's solid front.
- **Plunger** (`light_power_button` + `power_button_sleeve`): 2 mm proud of the flush island, 0.6 mm front chamfer, translucent core with a 0.8 mm black side sleeve (2 materials, printed front face down). Flange with a 40° tapered front seats in a matching taper (light seal, centring); a round Ø5.4 tail (like a keycap stem) rests on the stem pressed in 0.8 mm. Click at 1.4 mm, island stop at 2.0, switch bottoms out at 3.2, retainer at 4.0.
- **Retainer** (`button_retainer`): 1.5 mm plate flush in the island's back, 2 × M2 countersunk self-tapping, windows for the light and the tail.
- **Light:** 2 × WS2812D-F5 in stepped bores above / below the switch (flanges clamped by the holder, legs through slots), own ARGB header, no power LED. The front plate has no mesh infill within 3 mm of the island; the openings sit ≥ 3 mm inside the island and inside the plunger's flange (checked in `report.md`).
- **Checks** (`report.md` → Power button): the plunger is moved in the model (seated at rest, free over 4 mm, held by the retainer), the tail meets the stem, the openings sit inside the island / flange.
- **Test prints:** `coupon_mx_cutouts`, `coupon_button_island`, `coupon_button_plate` (TESTPRINTS T04, T05).
- **Open:** the MX stem height is an estimate (10.2 mm): measure the switch and set `MX_STEM_H` (§8).
