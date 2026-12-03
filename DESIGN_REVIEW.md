# Design review — 2026-12-01

Review of the whole case as modelled at commit `5e3907e`: cubes front cover built in, power button after test print T05 (print 2 works). Nothing else has been printed yet.

## Scope and method

**Review plan.** Six areas, each reviewed against the owner's design rules and general engineering:
- Owner's rules:
  - every part has real retention, location and an insertion path;
  - at least 1.5 mm of skin round pockets;
  - connectors on glued seams;
  - mesh over the whole panel;
  - light only through the inserts;
  - every part ≤ 256 mm;
  - the chosen print orientations.
- General engineering: strength, fit, airflow, serviceability, electrical safety, docs against code, and what the build's checks miss.

| Area | Prefix | Main sources | Depth |
|---|---|---|---|
| Frame, structure, load paths | FRAME | `frame.py`, `brackets.py`, `shell.py`, `params.py` | full; the run hit a usage limit and was completed from its saved work |
| Outer panels and retention | PANEL | `exterior.py` (everything except the front) | **light**: the dedicated reviewer never finished; panel issues found by the other reviewers are collected here, plus one targeted check |
| Front plate, cover, power button | FRONT | `exterior.py` (front, button), `covers.py`, `coupons.py` | full; the run hit a usage limit and was completed from its saved work |
| Inside, airflow, servicing | INT | `board.py`, `cooler.py`, `printed.py`, `shell.py`, `tools/sled_path.py` | full |
| Printability and test prints | PRINT | `build/report.md`, `build/stl`, `TESTPRINTS.md`, all part modules | full |
| Electrical, BOM, docs, checks | DOC | `bom.py`, `assembly.py`, `PLAN.md`, `README.md`, `BOM.md` | full |

**How it ran:**
- Parallel reviewers read the code, docs and current build output. Their probes were short and read-only; nobody rebuilt.
- Each finding is marked:
  - *Verified*: checked by code, a probe or the report;
  - *Judgment*: an engineering estimate.
- These key front and frame claims were re-checked against the code while merging:
  - the 1.8 mm grid offset;
  - the cap's 0.4 mm grip band;
  - the cap's 60° rotational fit;
  - the tail's 0.7 mm past the housing at full travel;
  - the mesh-modifier wall contradiction.
- Duplicates across areas are merged under one ID, with the other IDs in brackets.

**Severity scale:**

| Severity | Meaning |
|---|---|
| Critical | won't work as designed |
| Major | likely to fail, or to force a reprint or rework |
| Minor | worth fixing |
| Note | observation |

## Summary

The design is mature where it has been tested: the power button now works (T05 print 2), the sled really comes out, and the load paths mostly put the aluminium in compression. The open risks are concentrated in:
1. fits between large printed parts with very small clearances;
2. a few geometry errors the build's checks can't see (heights, pockets in holes, joints off the profile grid);
3. a frame joint method that hasn't been chosen;
4. the cable and wiring plan;
5. documentation that lags behind the code.

| Severity | Count |
|---|---|
| Critical | 1 |
| Major | 9 |
| Minor | 26 |
| Note | 6 |

**Fix before printing the large parts:**

| # | Finding | Why first |
|---|---|---|
| 1 | PRINT-01 `left_panel_4` is 255 mm tall; Bambu's printable height is 250 | the slicer refuses it |
| 2 | FRAME-01 the rear tray post and PSU rail sit 1.8 mm off the profile grid | two joints can't be made with standard 2020 hardware |
| 3 | FRAME-03 the PSU has 0.5 mm to the sled's ribs | it likely won't slide in; fixing it later means reprinting a 252 × 220 tile |
| 4 | PRINT-02 4 of the 12 top-fan-plate magnet pockets lie in the fan openings | magnets with no home; the top-cover seams are weakly held |
| 5 | FRONT-01 the cover's 0.2 mm rim gap round a hand-located 6-tile plate | the 1.2–1.5 kg cover may not go on |
| 6 | PRINT-04 light-insert channels have 0.05–0.1 mm clearance | the inserts won't seat flush |
| 7 | INT-01 the EPS pass-through faces the PSU 4 mm away | the CPU power cable has no hidden route |
| 8 | FRAME-02 the joint system: through-bolts are ruled out | sets the cut/tap order and the build order |

## Findings

### Frame and structure

**FRAME-01 The rear tray post and the PSU rail sit 1.8 mm off the frame grid** — Major
- **Where:** `params.py:47` (`TRAY_POST_REAR_X = 408.2`), `frame.py:42-45`, the 1.8 mm bosses (`bom.py:24` `BOSS`).
- **Evidence (Verified, code and probe):**
  - `rail_psu_top` (x 408.2–428.2) butts against `post_rear_left` (x 410–430), 1.8 mm off its slot and bore centre.
  - `post_tray_rear`'s top end is 1.8 mm off `rail_y_top_rear`'s centre.
  - A blind joint or end connector needs the M5 on the slot centre. The frame check only tests contact, not alignment.
- **Recommendation:**
  - Set `TRAY_POST_REAR_X = 410` and delete the three bosses (`BOSS` = 0; the 6 rear M5×12 become M5×10).
  - Knock-ons: the sled's rear screws move to x 420, and `CB_X` ends at 430. Re-run `tools/sled_path.py`.
  - Add an alignment check: each tapped end's axis on the receiving face's slot centre line (±0.2).
- **Effort:** S

**FRAME-02 Joint system: through-bolts are ruled out, and blind joints set the build order** — Major
- **Evidence (Verified, geometry and probe):**
  - Crossing bolts:
    - At all 8 box corners, and at 3 T-nodes at y 100, two bolts would cross in the post's core.
    - Five of the six frame faces are covered flush by printed parts, with no room for bolt heads.
  - Blind joints:
    - A button head in the tapped end slides into the receiving slot, with a Ø5 access hole for the key; this fits at every node.
    - The heads must enter from open slot ends, which fixes the order members go in.
    - The PSU cradle has to be hooked in before the tray "H" goes on.
  - Corner brackets: 7 of the 16 standard angle positions collide with parts.
- **Recommendation:**
  - Decide on blind joints for all 29 ends, or on hammer-head end connectors (confirm with the supplier).
  - Order the profiles cut and tapped; print a drill jig for the access holes and setting gauges for members that are only positioned by sliding.
  - Write the frame build order into the assembly guide.
  - Fix BOM line 18 (the joint screw description) and drop the corner connectors, or keep only the 9 free positions.
- **Effort:** M

**FRAME-03 The PSU has 0.5 mm to the sled's ribs and 0 mm to the rear-left post** — Major
- **Where:** `printed.py:48` (`RIB_D_PSU = 3.5`), `exterior.py` `psu_holes`.
- **Evidence (Verified, probe):**
  - The ribs reach y 106.5 and the PSU spans y 20–106, with its left face coplanar with the post.
  - The "4 mm" in PLAN §8 is measured to the tile, not to the ribs.
- **Recommendation:** set `RIB_D_PSU` to about 1.5 and move the PSU's hole pattern +1 mm in y. Add a report line "PSU to sled ribs / post (min 1)".
- **Effort:** S

**FRAME-04 Fan brackets can slide off their tongue, and one screw clamps on a 2 mm floor** — Minor
- **Evidence (Verified, code; arithmetic):**
  - The Ø5.5 slot allows ±2 mm, the same as the 2.0 mm tongue reach.
  - The ISO 7380 head bears on about 22 mm² beside the slot, roughly 70 MPa when tightened, so the floor creeps.
  - Most exposed: the floor brackets and the radiator stack.
- **Recommendation:** shorten the slot to ±0.75 and lengthen the tongue to 3 mm, so the screw shank blocks disengagement and the head bears on about twice the area.
- **Effort:** S

**FRAME-05 The GPU carrier arm is a 125 mm cantilever with its layers across the bending stress** — Minor
- **Evidence:**
  - Verified (geometry): 68.5 × 12 mm section with a sharp step at x 405.5.
  - Judgment (loads): 1.4–2 MPa across the layers if the GPU rest loses contact; more while seating the card.
- **Recommendation:** deepen the arm to 20–22 mm (there is 47 mm of room) and fillet the step, or make the arm a flat-printed bolted bar. The GPU rest must carry the card so the riser slot stays unloaded.
- **Effort:** S

### Outer panels

**PANEL-01 Zero gap at the visible x 0 seam between the front cover and the removable top covers and window module** — Minor [with FRONT-07]
- **Evidence (Verified, probe):**
  - The top covers, the window module and the left panel all start at exactly x 0.0, flush against the front cover rim's back face.
  - The cover is also located on the plate face at x −10, so it rests on two planes 10 mm apart (FRONT-07).
  - The window ring's front face slides along the rim's back face every time the module tips out.
  - A part printed 0.2 mm long in x blocks the cover or the window.
- **Recommendation:** relieve the rim's back face by 0.3 mm (x −0.3). The plate face becomes the only depth reference, the seam shows an even shadow line, and nothing scrapes. The back magnet pairs still pull across 0.5 mm.
- **Effort:** S

**PANEL-02 Two vents are unfiltered: the PSU intake in the left panel and the rear slots** — Note
- The PSU intake has no mesh; this is already open in PLAN §8.
- The rear slot vents also have no mesh. Whether they let dust in depends on the pressure balance, which the restricted exhausts make uncertain (INT-02).

**Panel issues reported in other areas** (see there):
- PRINT-01 `left_panel_4` height
- PRINT-02 top-plate magnets in the fan openings
- PRINT-04 light-insert channels
- PRINT-06 round dowel holes
- PRINT-07 thin magnet skins (window magnets, top-cover bosses)
- DOC-06 top covers have no locating feature
- DOC-08 LED lead grooves
- DOC-02 window light-insert stems scrape the slot lip during tip-out
- INT-02 restricted exhausts
- INT-05 service access
- INT-06 bottom filter

**Not reviewed in depth:** rear panel tiles, GPU slot covers, PSU bracket retention, the window ring's own seams and stiffness, base skirt details, light leaks at the light lines.

### Front plate, cover and power button

**FRONT-01 A 0.2 mm rim gap is too tight for a 6-tile plate whose outline is set by hand** — Major [PRINT-03]
- **Where:** `exterior.py:156` (`PLATE_GAP`), `covers.py:622-623` (the rim opening is a box with sharp edges), `FRONT_COVER_SCREWS`.
- **Evidence (Verified, code; Judgment):**
  - 4 of the 6 plate tiles are fixed only by screws in vertical slots, so nothing holds them in z except ±0.25 mm at two front-rail screws.
  - The z-seam dowels run along z, so they don't stop the tiles sliding in z either.
  - The glued 518 × 298 cover holds its opening to ±0.3–0.5 at best. PETG-CF shrink alone is 0.5–1.4 mm over 470 mm.
  - T14 tests only the local side-magnet pair.
- **Recommendation:**
  - Locate the plate: Ø3 dowels along y across the y 100 seam, or M5s into the top and bottom front rails in the left tiles.
  - Set `PLATE_GAP` to 0.4–0.5, all of the z clearance at the bottom (the cover hangs on the top edge), and add a 0.8 mm lead-in chamfer on the rim's inner edge.
  - Print the cover last: measure the assembled plate first, and calibrate shrink on a long test bar. Or glue the cover tiles on the mounted plate with 0.2 mm tape shims.
- **Effort:** S

**FRONT-02 The return spring may be too soft for edge presses** — Minor (Major per the reviewer; T05 print 2 works, so it's a watch item)
- **Evidence (Judgment):**
  - Wire 0.4 × Ø 7.5 gives about 0.08–0.12 N/mm: about 0.15–0.3 N at rest, 0.3–0.5 N at the click.
  - The plunger is wider than a fingertip, and an edge press is near the self-locking limit for the guide.
  - The 0.15 mm radial groove clearance may rub after printing.
- **Recommendation:**
  - If edge presses stick: wire 0.5 × Ø 7.5 × 12 mm (about 0.3 N/mm) and a Ø 8.1–8.2 groove.
  - A stiffer spring means the cap must hold about 0.6 N (FRONT-04).
  - Measure the return force on an edge-pressed button.
- **Effort:** S

**FRONT-03 The plunger's rest position has no margin (no press, no gap)** — Minor (watch item)
- **Evidence:**
  - Verified: the tail end and the free stem tip are both at x −9.5.
  - Judgment: six printed or measured dimensions give about ±0.3 mm RSS, so about half of builds land slightly pressed.
- **Recommendation:**
  - If a future build clicks only once, aim for a 0.2–0.3 mm gap (the spring keeps the button seated).
  - The report's `on_stem` check would then need to test for a gap instead of equality.
- **Effort:** S

**FRONT-04 Only a 0.4 mm band of friction holds the cap** — Minor
- **Evidence (Verified):**
  - The plug part is 0.7 mm deep, of which 0.3 mm is the lead-in, so 0.4 mm of straight wall holds it, line to line.
  - The lid has clearance, so it doesn't grip.
  - T05 print 2 found the cap hard to centre so the plunger doesn't rub (kept as it is).
- **Recommendation (if it bothers you later):** 4–6 crush ribs on the plug's flat sides with a shorter lead-in, or a deeper plug part.
- **Effort:** S

**FRONT-05 The cap and the plunger also fit rotated by 60°** — Minor
- **Evidence (Verified):**
  - The cube is only 0.4 % off a regular hexagon (half-width 16.28 against 16.34), well inside the fits.
  - Turned 60°, the cap's LED holes miss the LEDs entirely, and the plunger's black Y shows upside down.
- **Recommendation:** key both parts (a 1 × 1 mm rib in the pocket's top corner with matching notches), or give the cap light openings that work in any orientation (6 holes, or a ring slot).
- **Effort:** S

**FRONT-06 The mesh modifier reaches every tile edge, and two pockets have under 1.5 mm of skin** — Minor [PRINT-03, PRINT-09, DOC-02]
- **Evidence (Verified):**
  - The code comment says the modifier has 0 walls (`exterior.py:733`); README and PLAN say 1 wall.
  - With 0 walls, the plate tiles' edges and seam faces are raw gyroid in the front 4 mm, exactly where the cover's rim slides on.
  - The side cover-magnet pockets reach 1.6 mm into the mesh layer, with solid pads only 1.0 mm beyond them.
  - The T03, T05 and T06 coupons print the mesh region solid, so they don't test this.
- **Recommendation:**
  - Use 1 wall loop in the modifier, or stop the mesh volume 1.5 mm short of every tile edge.
  - Widen the pads round the side magnets to ±2.5 mm.
  - Change the T03 coupon so its mesh runs to its edges.
- **Effort:** S

**FRONT-08 Nothing stops a full press before the switch bottoms out** — Minor
- **Evidence (Verified):**
  - The cube plunger is wider than a fingertip, so presses can reach 4.0 mm.
  - At 4.0 mm the switch bottoms out and the flange meets the cap at the same time (`BUTTON_TRAVEL` = `MX_TRAVEL`).
  - The tail is then 0.7 mm past the switch housing's top. The report's housing check assumes a 2.0 mm finger stop.
- **Recommendation:** set `BUTTON_TRAVEL` to about 3.2 mm so the cap stops the plunger first, and compute the housing check at `BUTTON_TRAVEL` for wide buttons.
- **Effort:** S

**FRONT-09 The other four designs can't take this spring, and without one their buttons sit loose** — Note [DOC-02, DOC-07]
- **Evidence (Verified):**
  - The spring-groove assert fails for fins, facets and slots; only hex fits.
  - With no press at rest, nothing seats their flanges, which also opens the light gap.
  - The report says "ok" for them.
- **Recommendation:**
  - For narrow plungers, a shorter spring seated on the flange's back face.
  - The report should fail any design without a spring.
  - Add a §8 item.
- **Effort:** M

**FRONT-10 Glue-only cover tiles: low risk, one cheap safeguard** — Note
- **Evidence (Judgment):** the static stress on the glue faces is about 0.002 MPa. The real risks are peeling when the cover is pulled off by one tile, drops, and tiles that don't nest.
- **Recommendation:** gap-filling epoxy, glued face down; pull the cover off by its top rim. Optionally model the 6 rim dowel holes now (the recorded fallback), so drilling isn't needed later.
- **Effort:** S

### Inside, airflow and servicing

**INT-01 The EPS pass-through faces the PSU 4 mm away, and nothing on the chamber floor has a hidden route** — Major
- **Evidence (Verified, probe):**
  - The EPS cut (x 349–393, z 34–53) opens onto the PSU (y 20–106): 4 mm, and 0.5 at the ribs.
  - The 2 × 8-pin has to leave through the lower strip slot and run 180–215 mm in full view under the board, across the AIO tubes and the floor fan.
  - The floor-fan leads and the window light-line leads have no hidden route either.
- **Recommendation:** turn `tray_ledge` into a covered cable trough under the board, open under the EPS plugs and the fan headers; or move the pass-through in front of the PSU, which limits the bay to about 205 mm. Remove the dead EPS cut.
- **Effort:** M

**INT-02 The exhausts are heavily restricted** — Minor
- **Evidence (Verified, probe):**
  - Top: slots plus the bar mesh leave about 18–23 % of each Ø 132 fan opening open.
  - Radiator: only 40 % of the core face is open (the field doesn't stretch to the full core).
  - The front cover is 71 % open.
- **Recommendation:** top mesh bars 0.5 mm at 2.5 mm pitch (about 64 % open; re-check T11), let the radiator field stretch, and measure airflow with the coupons.
- **Effort:** S

**INT-03 Fan control and the lighting plan don't add up** — Minor [DOC-04]
- **Evidence (Verified, BOM):**
  - All 10 fans run on one PWM signal, so the radiator and case fans share a curve and D6's intake tuning is impossible.
  - The ARGB hub has 10 ports for 14 loads.
  - The BOM says "3 strips"; there are 4.
  - BOM lines 85 and 266 disagree on which header carries what.
  - The owned 140 mm fans' lighting plug type is unknown.
  - There are no extension leads (450–600 mm runs).
  - Full-white strip current can exceed one SATA plug.
- **Recommendation:**
  - Radiator fans on CPU_FAN through a splitter; top and intake fans on separate headers or the hub.
  - Check the fans' plugs before buying; add extensions; write a current budget or cap brightness.
- **Effort:** S

**INT-04 The radiator draws the GPU's front-end exhaust; the D6 baffle isn't modelled** — Minor
- **Evidence:** Verified geometry: the card's front 55–95 mm sits 116 mm from the radiator fans. Judgment: that's where flow-through cards vent.
- **Recommendation:** in Phase 9, compare temperatures with and without a temporary deflector; add a part only if the difference matters.
- **Effort:** S/M

**INT-05 Three service jobs cost more than PLAN says** — Minor
- **Evidence (Verified):**
  - A top fan swap peels the top LED strip, which crosses both plate seams.
  - Radiator fans 2 and 3 need the GPU out.
  - The hubs and the PSU need the whole left panel off: 16 M5, and its tiles come off as one.
- **Recommendation:** leave the top strip loose in its channel, or make it 3 pieces with plugs; correct the service table; consider thumbscrews on the rear tiles.
- **Effort:** S

**INT-06 Cleaning the bottom filter means tipping a 16.5 kg case** — Minor
- **Recommendation:** runners in the skirt so each half slides out with the case standing, or say so in the guide.
- **Effort:** M

**INT-07 The AIO tubes are modelled 33 and 108 mm shorter than the real 400 mm** — Minor
- **Recommendation:** route both at about 400 mm in the model, so the collision check sees where the slack goes. Warn in the report when a path is much shorter than the tube.
- **Effort:** S

**INT-08 The 220 mm PSU limit counts the body only** — Minor [DOC-06]
- **Evidence:** a 220 mm unit's modular face is flush with the tray post. With 35 mm for the cables, the real maximum is about 185 mm.
- **Recommendation:** add a cable keep-out, or state the limit; align PLAN §8.
- **Effort:** S

**INT-09 Two header groups on the board's top edge sit behind the riser** — Note
- **Recommendation:** plug them before fitting the riser; prefer headers near the F_PANEL corner.

**INT-10 The PCIe cables share the GPU window with the GPU rest (21 × 22 mm left)** — Note
- **Recommendation:** route the PCIe cables first, or narrow the rest's base block.

### Printability and test prints

**PRINT-01 `left_panel_4` is too tall for the X1C in Bambu Studio** — Critical
- **Evidence (Verified, profile and slice):**
  - Bambu Studio's printable height is 250 mm. `left_panel_4` is 255 mm (the top strip's 5 mm stub over the rear panel), and the slicer refuses it.
  - The report's fit check uses 256.
- **Recommendation:**
  - Trim the left top strip at x ≤ D, as on the window side (the rear panel carries the corner). The tile becomes 250 mm and can stand on its rear end like `left_panel_3`.
  - Check heights against 250 in `assembly.py`, and footprints against the X1C's 18 × 28 mm excluded corner.
- **Effort:** S

**PRINT-02 4 of the 12 top-fan-plate magnet pockets fall inside the fan openings** — Major
- **Evidence (Verified, probe):**
  - (203.5 / 221.5, 140 / 220) have no plate material at all.
  - The comment at `exterior.py:191` says the seam rows sit only over the rear chamber; the code puts them on both sides.
- **Recommendation:** seam rows only on solid plate (for example y 40 and 100); update the BOM counts; add an "every pocket in material" check.
- **Effort:** S

**PRINT-04 Light-insert channels have only 0.05–0.1 mm clearance per side** — Major
- **Evidence (Verified, code; Judgment):**
  - Window, top-cover and grip channels: 4.1 for a 4.0 head, 6.0–6.1 for a 5.8–6.0 stem, on parts up to 200 mm long.
  - FDM prints slots narrow and ribs wide.
- **Recommendation:** open the channels to 0.15–0.2 mm per side, and add a light-insert coupon (T15).
- **Effort:** S

**PRINT-05 Front and radiator brackets and the grip cup print with 62–65 cm² of support** — Minor
- **Evidence (Verified):** standing on a long side, the brackets need 6–7.5 cm². The grip cup needs 21 cm² mouth up.
- **Recommendation:** change these orientations.
- **Effort:** S

**PRINT-06 The horizontal dowel holes in the left panel and base are round and have no coupon** — Minor
- **Evidence (Verified):** 15 Ø3.1 holes print horizontally, about 2.8–2.9 mm tall.
- **Recommendation:** teardrops with the tip up in each tile's own print orientation; add a left-panel seam pair to T06.
- **Effort:** S

**PRINT-07 Magnet pockets with skins under 1.5 mm** — Minor
- **Evidence (Verified):** the window magnets in the top fan plate's edge have a 0.4 mm floor; the top-cover bosses have a 1.4 mm wall.
- **Recommendation:** 10 × 4 × 2 blocks for the window pair, or less chamfer; bosses at least Ø 13.4.
- **Effort:** S

**PRINT-08 Test-plan gaps: T02 tests a part that no longer exists, and several risky features have no coupon** — Minor [FRAME-06, DOC-07]
- **Evidence (Verified):**
  - `shell.sleeves()` builds nothing (`post_gpu_mount` is gone), yet T02 and README still test its clearance.
  - No coupon covers:
    - the slot tongues (brackets, cradle);
    - the light inserts;
    - the left-panel and base dowels;
    - the glue-only cover seams;
    - the cover rim's bridges;
    - any standing print.
- **Recommendation:**
  - Repoint T02 to a slot-tongue coupon against real profile.
  - Extend T06 (a cover seam pair, a left-panel seam pair) and add T15 (light inserts).
  - Print `window_bezel_2` as the first standing part.
  - Order: cheap fits first.
- **Effort:** S

**PRINT-09 The support numbers mislead, and the slicer settings the design depends on aren't recorded** — Minor
- **Evidence (Verified):**
  - 45° faces and anchored bridges count as support. The honest list over 30 cm² is the 6 brackets and the grip cup only.
  - Per-part needs differ: the covers need supports off; the brackets and grip need them on.
- **Recommendation:**
  - Use `nz < -0.7072` and report bridges separately.
  - Generate a per-part print table (orientation, supports, brim, walls, modifier).
  - Extend `make_3mf` jobs with per-object settings.
- **Effort:** M

### Electrical, BOM, docs and checks

**DOC-01 The earth bond can't be fitted as specified** — Major
- **Evidence (Verified, code):**
  - PSU end: no seat for a ring terminal at the countersunk 6-32 screws.
  - Board end: the BOM's M3 × 6 bottoms out in the 6 mm standoff; an M3 × 5 would fit.
  - Frame end (Judgment): a T-nut on anodised slot lips is not a reliable bond.
- **Recommendation:**
  - PSU end: the terminal under a PSU housing screw, or a pocket and wire slot in the bracket.
  - Frame end: M5 with a serrated washer into a tapped profile end.
  - Board end: an M3 × 5, or drop that wire.
  - Add an acceptance test: under 0.1 Ω from the IEC earth pin to every frame member.
- **Effort:** S

**DOC-02 The build checks no clearances, no insertion paths and no pocket skins** — Major
- **Evidence (Verified):**
  - A collision is an overlap over 1 mm³, so touching parts pass.
  - `tools/sled_path.py` isn't run by the build (README says it is).
  - The window module's light-insert stems scrape the slot lip during tip-out (21–37 mm³ at 2–4°).
  - Nothing enforces rule 2, the 10 mm thermal clearance, mesh coverage or light leaks.
- **Recommendation:**
  - A path check driven by a table: window, top covers, front cover, fan modules, bottom plate, PSU.
  - A pocket-skin check: grow each pocket 1.5 mm and look for missing material.
  - Minimum gaps for removable parts.
  - The cover table should fail designs without a spring.
- **Effort:** S–M

**DOC-03 The BOM check covers about a quarter of the bought pieces, and screw lengths are typed twice** — Minor
- **Evidence (Verified):**
  - About 334 of ~441 pieces (M5 screws, T-nuts, inserts and more) aren't modelled, so they can't be checked.
  - Counterbore depths are repeated in `bom.py`, so a changed counterbore doesn't change the screw length.
- **Recommendation:** generate thin screw, T-nut and insert bodies from the hole lists, and share counterbore constants between the geometry and the BOM.
- **Effort:** M

**DOC-05 BOM content: one wrong line, several small parts missing** — Minor
- **Evidence (Verified):**
  - The glue line still includes the button retainer, which is now a friction cap.
  - Missing:
    - magnet adhesive and a polarity map;
    - the riser adapter's screws;
    - a DXF of the acrylic;
    - the button LEDs' capacitors and series resistor.
  - Fan screws 5 × 10 are short.
- **Recommendation:**
  - Fix the glue line (exclude `plug`).
  - Add the missing items and generate a polarity table.
  - Use 5 × 12 fan screws.
- **Effort:** S

**DOC-06 Docs that contradict the code** — Minor
- **Evidence (Verified):**
  - D8 still describes the slim fins button (0.8 mm press, screwed retainer).
  - D9 claims locating pins for the top covers; none exist, which leaves a rule 1 question.
  - D11 says "tie points: open".
  - D16 says TPU feet.
  - Phase 5 still says 13 tests, 0 done.
  - The list of parts over 30 cm² of support is outdated.
  - The mesh coupon item says 7 mm slots.
  - §8 still gives the PSU limit as 175/185.
  - README:
    - the sled path is "checked every build";
    - "dowels on every glued seam";
    - a dead link;
    - "not printed yet".
  - Code comments are stale: the plunger "pressed in", the top plate "3 mm".
  - The 2026-11-29/30 log entries sit under §7.
- **Recommendation:** rewrite D8; fix D9, either with real locating features or by saying how the covers are located; fix the rest; move the dated entries into the log.
- **Effort:** S

**DOC-07 Open items missing from §8** — Minor
- **Evidence (Verified):** not tracked in §8:
  - springs for the other cover designs;
  - the sleeves decision;
  - the frame joint system (only in BOM §11);
  - the earth bond;
  - a light-line test print.
  The Phase 6 lines are stale.
- **Recommendation:** add these items and tick or trim the stale lines.
- **Effort:** S

**DOC-08 LED strip leads: pinch points, and bare strip ends in earthed slots** — Minor
- **Evidence:**
  - Verified: the leads run in 2 mm grooves under the window ring and the left panel, which clamp onto aluminium.
  - Judgment: a 3-core lead is 4–4.5 mm, so it can get crushed. A cut strip end touching the earthed slot shorts the 5 V.
- **Recommendation:** model the leads as keep-outs; deeper grooves or routing inside the slot; Kapton under strip ends and heat-shrink on joints (add Kapton to the BOM).
- **Effort:** S

**DOC-09 No thermal check** — Note
- **Evidence (Verified, probe):** today the nearest unintended part is `rear_panel_3` at 9.5 mm from the card.
- **Recommendation:** add a report line for the minimum distance from the GPU, the 360 mm GPU envelope and the PSU to printed parts, against 10 mm. In Phase 9, log temperatures behind the VRM and at the carrier.

## Themes across areas

1. **Fits between large printed parts are drawn too tight for FDM.** Examples:
   - the cover rim (0.2 mm on 470 mm);
   - the light-insert channels (0.05–0.1);
   - the PSU to the ribs (0.5);
   - the zero-gap x 0 seam.

   The cure is the same everywhere: more clearance where nothing visible depends on it, one datum per part, and lead-ins.
2. **The build's checks prove less than "no collisions" suggests.** Insertion paths, pocket skins, clearances, alignment to the profile grid and print height aren't checked, and that is where reprints will come from (DOC-02, PRINT-01, PRINT-02, FRAME-01).
3. **Wiring and cable routing are the least designed part:**
   - the EPS route;
   - fan curves and hub ports;
   - the earth bond;
   - lead grooves;
   - extensions.
4. **The docs drift from the code** after a day of fast changes (DOC-06, DOC-07).
5. **The test plan targets the right risk class but misses some features:**
   - slot tongues;
   - light inserts;
   - standing prints;
   - glue-only seams.

## Recommended action plan

**Before printing any large part:**
1. PRINT-01: trim the left top strip; height check at 250.
2. FRAME-01: tray post on the grid.
3. FRAME-03: PSU clearance.
4. PRINT-02: top magnets.
5. FRONT-01 / PANEL-01:
   - locate the plate;
   - `PLATE_GAP` 0.4–0.5 with a lead-in;
   - relieve the rim's back face 0.3 mm.
6. PRINT-04: insert channels, plus coupon T15.
7. FRONT-06: one mesh wall setting; pads round the side magnets.
8. Add a pocket-skin check and an "in material" check (DOC-02), then fix what they find (PRINT-07).

**Before assembly:**
9. FRAME-02: choose the joint system; build order; drill jig and gauges.
10. INT-01: cable trough or a new pass-through.
11. DOC-01: earth bond hardware and test.
12. INT-03: fan headers, hub ports, extensions, current budget.

**Soon (cheap):**
- Orientation and dowel fixes: PRINT-05, PRINT-06.
- Test plan: PRINT-08.
- Button keying: FRONT-05.
- `BUTTON_TRAVEL`: FRONT-08.
- Bracket slot: FRAME-04.
- BOM fixes: DOC-05.
- Docs: DOC-06, DOC-07.

**Watch in testing:**
- FRONT-02, -03, -04: button return force, rest margin, cap grip.
- INT-02 / INT-04: airflow and temperatures in Phase 9.
- FRAME-05: GPU arm.

## Strengths

- Print orientation, support and bed fit are worked out in code per part, and coupons are cut from the real parts in their print orientation.
- The power button is now proven by test (T05 print 2), and the report turns its lessons into numbers:
  - tail play;
  - tail-to-housing distance;
  - spring lengths.
- The main loads put the aluminium in compression (grip, feet, PSU, sled). The closed box is braced by screwed panels on five sides.
- The sled really comes out with every fan, the PSU and the radiator in place (`tools/sled_path.py`).
- The AIO is plumbed correctly: the tank is the loop's high point.
- No wiring runs into removable panels. The BOM is generated from the model, and its M5 lengths follow the clamp rule.
- Every intake mesh covers its whole panel, and the front and top meshes take seconds to clean.

## Open questions and measurements

- **Real parts to measure:**
  - The PSU's width and hole positions (FRAME-03).
  - The owned 140 mm fans' lighting plugs and lead lengths.
  - The COB strip's current and cut pitch.
  - Where the GPU's power plugs are.
  - Which headers sit behind the riser.
- **Test prints:**
  - A slot-tongue coupon on real profile.
  - A frame corner with the chosen joint and the drill jig.
  - A light-insert coupon.
  - A first standing print (`window_bezel_2`).
  - A glued cover-seam pair.
  - Airflow through the mesh coupons (anemometer, with a pass threshold).
- **Assembled plate:** measure its outline against 280.4 × 470.4 before printing the cover, and calibrate PETG-CF shrink.
- **Button:**
  - The return force on an edge press.
  - Whether a 0.2–0.4 mm press still resets the click.
  - Whether the spring shows through the core when lit.
- **Phase 9:**
  - CPU and coolant temperature at full GPU load, with and without a deflector.
  - Temperatures behind the VRM and at the GPU carrier.
  - The earth resistance.

## Status

| Finding | Status | Date |
|---|---|---|
| PRINT-01 `left_panel_4` height | Fixed: the left top strip ends at x 430, `rear_panel_2` carries the corner; heights checked against 250 | 2026-12-01 |
| FRAME-01 tray post and PSU rail off the slot centres | Fixed: `TRAY_POST_REAR_X` 410, bosses removed, sled path re-checked | 2026-12-01 |
| FRAME-03 PSU 0.5 mm to the sled ribs | Fixed: PSU moved to the side (5 mm from the left panel), ribs 1.5 mm, 17.5 mm channel | 2026-12-01 |
| INT-01 no hidden EPS route | Fixed: the CPU power cables run in the channel between the PSU and the sled to the existing EPS cut-out; rear-left post starts above the PSU | 2026-12-01 |
| (follow-up to option 3) rear-left corner stiffness | New rail from the left bar to the rail above the PSU; radiator brackets hook on the bar's near face so its rear face is free | 2026-12-01 |
| FRAME-02 joint system and build order | Decided: hidden L connectors in the slots at 27 joints, blind joints at 3 (all 30 checked for free flush slots); order and per-joint faces in ASSEMBLY.md section 1 | 2026-12-01 |
| PRINT-02 top-plate seam magnets in the fan openings | Kept by decision: they may be useful when no fans are mounted | 2026-12-01 |
| FRONT-01 cover rim gap | Partly fixed: the rim's opening has 0.5 mm at each side, none above the plate (the cover hangs on it) and 1.0 mm below; 0.8 mm 45° lead-in on its back edge at the top and the sides. The floor magnet pair moved 0.5 mm down to keep 1.9 mm of skin to the opening. The side magnet pairs now pull across 0.7 mm instead of 0.4 (T14 tests them). Correction to the finding: the three front-bar screws sit on the y 100 seam, half a hole in each tile, so they already tie the plate's left column to the right one (±0.25 mm per screw); dowels across that seam wait until the assembled plate shows a step. Still to do: measure the assembled plate before printing the cover | 2026-12-03 |
| PRINT-04 light-insert channels | Fixed: `LIGHT_CLEAR` 0.2 mm per side and at each end for all three channel sets (top cover, window lines, grip); depths unchanged, so each insert's shoulder still bears on the channel's step (at least 0.5 mm wide with the insert pushed to one side) and no light gets round the head; the rear window groove keeps its 0.45 mm wall to the channel. New test print T15 (`coupon_light_channels`, `coupon_light_inserts`) covers the three ways the channels print, which also closes the light-insert gap in PRINT-08. Checked against the code: the finding's widths are right (heads 4.1 for 4.0; stems 6.0 for 5.8 in the window and grip, 6.1 for 6.0 in the top cover). It missed the ends: 0.05 mm at the closed ends, on lines up to 395 mm long, most laid in two pieces. Major is rated too high: a channel that prints narrow means reprinting a few-gram insert thinner, not the panel (Minor) | 2026-12-03 |
| FRONT-06 mesh modifier and the side-magnet pockets | Fixed. Checked against the code: the "0 walls" comment was wrong, but PLAN's printing instructions (and README) already said 1 wall, which closes the tile edges and seam faces, so the edges were only at risk if sliced from the comment. The comment now says 1 wall and why; PLAN says why the wall matters. The pads round the side-magnet pockets were 1.0 mm above and below the pocket (it reaches 1.6 mm into the mesh layer), now 2.5 mm. The T03 coupon's mesh runs to its edges like the tiles', so it tests that wall. The bottom plate isn't affected: its mesh sits inside a 6 mm solid frame. T05, T06 and T14 still print the mesh layer solid, but what they test (button pad, dowels in the solid layer, magnet pocket in its pad) is solid in the part too | 2026-12-03 |
| PANEL-01 (+ FRONT-07) zero gap at the x 0 seam | Fixed: `RIM_RELIEF` 0.3 mm, the rim's back face at x −0.3 with its back magnet pockets and lead-in moved with it, so the plate face is the cover's only depth stop and nothing touches the rim's back face (was 2,500–5,000 mm² per part). Checked against the code first: the finding is right for the top covers, window module, left panel, top fan plate and floor tiles. It overstated "blocks the cover" (a long part only holds the cover forward) and the top covers (nothing behind them). It missed the window module's rear end, a zero-gap butt on the rear panel at x 430: the bezel now ends at x 429.7, top chamfer strip included, so it has 0.3 mm at each end and rubs neither face. The back magnet pairs now pull across 0.5 mm (side pairs 0.7 since FRONT-01): T10 checks the pull through those gaps; T14's offsets updated. Left as is: the left panel's rear end on the rear panel (screwed, doesn't move) | 2026-12-03 |
