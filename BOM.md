# Bill of materials

Generated from the model by `uv run python -m cad.assembly` (`cad/bom.py`); edit the model or `cad/bom.py`, not this file. Quantities follow the holes, pockets and parts in the model; `build/report.md` → BOM check confirms that every modelled hardware part is listed here. Screws into the frame are sized for drop-in T-nuts: the clamp + 4 to 5.5 mm.

**Printed parts:** 87 (§9; the report lists 85 print files: the bottom window-ring pieces print as a pair, the plunger's black sleeve with its core). **Bought:** §1-8. **Already owned:** §10. **Open:** §11.

## 1. Frame (2020, slot 6 B-type)

| Item | Qty | Where | Notes |
|---|---|---|---|
| 2020 profile, black anodised, cut to 470 mm | 3 | post_front_left, post_front_right, post_rear_right |  |
| 2020 profile, black anodised, cut to 430 mm | 3 | post_front_bar, post_left_bar, post_tray_front |  |
| 2020 profile, black anodised, cut to 390 mm | 6 | rail_x_bottom_left, rail_x_bottom_right, rail_x_bottom_tray, rail_x_top_left, rail_x_top_right, rail_x_top_tray |  |
| 2020 profile, black anodised, cut to 278 mm | 1 | post_rear_left |  |
| 2020 profile, black anodised, cut to 260 mm | 1 | rail_y_bottom_rear |  |
| 2020 profile, black anodised, cut to 258 mm | 1 | post_tray_rear |  |
| 2020 profile, black anodised, cut to 240 mm | 3 | rail_y_bottom_front, rail_y_top_front, rail_y_top_rear |  |
| 2020 profile, black anodised, cut to 220 mm | 1 | rail_x_psu_left |  |
| 2020 profile, black anodised, cut to 110 mm | 1 | rail_psu_top |  |
| M5 tap in a profile end | 30 | post_front_bar 2, post_left_bar 2, post_rear_left 1, post_tray_front 2, post_tray_rear 2, rail_x_bottom_left 2, rail_x_bottom_right 2, rail_x_bottom_tray 2, rail_x_psu_left 2, rail_x_top_left 2, rail_x_top_right 2, rail_x_top_tray 2, rail_y_bottom_front 2, rail_y_bottom_rear 1, rail_y_top_front 2, rail_y_top_rear 2 | the rails and bars butt against the posts (cad/frame.py); the corner posts' ends stay plain |
| M5 button head, ISO 7380, in each tapped end (blind joint) | 30 | every butt joint (ASSEMBLY.md 1.2) | length to confirm on an offcut of the supplier's profile; tightened through a Ø5 access hole in the receiving profile |
| Corner connectors / angle brackets (D4) | 8 | box corners, optional | not needed with blind joints; 7 of the 16 inner corner positions collide with parts (design review FRAME-02) |

## 2. Screws into the frame (M5, drop-in T-nuts)

| Item | Qty | Where | Notes |
|---|---|---|---|
| M5 × 8 button head, ISO 7380, black | 32 | front plate 12; top fan plate 16; cable board (tray posts' left faces) 4 |  |
| M5 × 12 button head, ISO 7380, black | 10 | floor tiles (from below) 8; GPU rest (front face of post_tray_front, in counterbores) 2 |  |
| M5 × 30 button head, ISO 7380, black | 4 | feet (from below, under the TPU pad) |  |
| M5 × 10 button head, ISO 7380, black | 9 | floor beam 4; sled (tray posts) 5 |  |
| M5 × 6 button head, ISO 7380, black | 13 | fan brackets (one each) 10; rail cover (top tray rail) 2; earth bond (ring terminal) 1 |  |
| M5 × 14 countersunk, ISO 10642, black | 16 | left panel |  |
| M5 × 8 countersunk, ISO 10642, black | 2 | carry grip cup (up into the top left rail) |  |
| M5 × 10 countersunk, ISO 10642, black | 23 | rear panel 13; GPU carrier 4; PSU bracket 6 |  |
| Drop-in T-nut M5, Nut 6 B-type (Hammermutter) | 109 | one per M5 screw above |  |

## 3. Other screws

| Item | Qty | Where | Notes |
|---|---|---|---|
| M3 × 8 countersunk, ISO 10642 | 9 | sled: standoffs from the tray's back |  |
| M3 × 4 pan / button head | 9 | sled: board into the standoffs |  |
| M3 × 6 button head, ISO 7380, black | 12 | sled: grommet strips 6; GPU carrier: bracket tabs / blanking cover (from below) 4; power button: switch holder 2 |  |
| M3 × 6 countersunk, ISO 10642 | 3 | sled: floor-cover ledge |  |
| M3 × 12 button head | 2 | floor tile's left band into the PSU cradle |  |
| M4 × 20 button head | 1 | GPU rest: saddle adjuster (from below) |  |
| 6-32 UNC × 3/8" countersunk | 4 | PSU into the PSU bracket (5 mm plate) |  |
| Fan screws, self-tapping 5 × 10 mm (or silicone fan pins) | 28 | 7 × 140 mm fans onto their brackets |  |
| Radiator screws through a 5 mm plate (thread M3 or 6-32: check the cooler) | 12 | radiator onto its 3 brackets | the cooler's short screws are made for a ~1 mm steel wall: about 3 mm longer, never deeper into the radiator than its own |

## 4. Heat-set inserts, dowels, standoffs, springs

| Item | Qty | Where | Notes |
|---|---|---|---|
| M3 heat-set insert, standard (Ø4 hole, 5.7 mm) | 15 | GPU carrier (4 tab rail, 9 riser adapter) 13; PSU cradle 2 |  |
| M3 heat-set insert, short (Ø4 hole, ≤ 4 mm) | 11 | sled (grommet strips, ledge) 9; power button: switch holder 2 |  |
| M4 heat-set insert (Ø5.6 hole, 8 mm) | 1 | GPU rest saddle |  |
| Steel dowel pin Ø3 × 16 | 27 | front plate seams 8; floor tile seams 7; left panel seams 10; window ring seam 2 |  |
| Steel dowel pin Ø4 × 20 | 4 | sled seam (glued) |  |
| Brass standoff M3 × 6 female-female, 5.5 mm hex | 9 | sled |  |
| Compression spring, wire 0.4 × outer Ø 7.5 × 12 mm free, inner Ø ≥ 6.4, solid ≤ 4 mm, music wire or stainless | 1 | power button: return spring round the plunger's tail | stock size at spring makers (e.g. Gutekunst federnshop.com dimension search); about 0.1–0.15 N/mm |

## 5. Magnets (N52)

| Item | Qty | Where | Notes |
|---|---|---|---|
| Disc magnet 10 × 3 mm | 33 | top covers (bosses) 12; bottom plate ↔ floor tiles (9 pairs) + 3 in the plate under the floor fan brackets (partners for a closed floor) 21 |  |
| Disc magnet 10 × 2 mm | 12 | top fan plate (partners of the covers') |  |
| Block magnet 10 × 5 × 3 mm | 20 | front cover ↔ case (4 pairs pulling it back onto the top fan plate and the floor tiles, 2 in the front plate's side edges) 12; window ring ↔ top fan plate's edge, pairs 8 |  |

## 6. Electrical and lighting

| Item | Qty | Where | Notes |
|---|---|---|---|
| Cherry MX2A Blue key switch, plate mount (MX2A-E1NW) | 1 | power button → F_PANEL PWR_SW |  |
| WS2812D-F5 addressable LED, 5 mm through-hole | 2 | power button (own ARGB Gen2 header) |  |
| 5 V addressable COB LED strip, 5 mm wide (WS2812B type) | 1.25 m | window rear 395 mm, window bottom 370 mm, top 360 mm, grip 120 mm | cut lengths: buy with margin for the cut points; must pass the 6.2 mm slot opening (§8); check the header's current rating |
| 3-pin ARGB extension cable | 1 | power button LEDs → ARGB header |  |
| 3-pin ARGB leads / connectors to chain the 3 strips | 1 set | light lines → one ARGB header |  |
| 2-pin front-panel lead (e.g. a spare case power-switch cable) | 1 | power button → F_PANEL PWR_SW |  |
| Earth bond: 1.5 mm² green-yellow wire with ring terminals | 2 sets | PSU housing (a 6-32 screw, No. 6 terminal) → frame T-nut (M5 terminal), ~15 cm 1; PSU housing (the same 6-32 screw) → motherboard mounting hole near the rear edge (M3 terminal under the board screw: M3 × 6 there), ~40 cm 1 | the board sits on a printed tray: brass standoffs, no path to the chassis otherwise |
| 120 mm RGB PWM fan, high static pressure | 3 | radiator (replace the Silent Wings 3) | same lighting connector as the 140s |
| 140 mm RGB PWM fan (same model as the existing six) | 1 | 7 needed, 6 owned |  |
| PCIe 4.0+ riser cable (PCIe 5.0 preferred) | 1 | vertical GPU | to choose (§8): ~136 mm + bends; modelled as be quiet! Riser Cable 5.0 envelopes |
| PWM fan hub, 10 ports, SATA-powered (e.g. ARCTIC Case Fan Hub, 86 × 56 × 14 mm) | 1 | cable board: 10 fans on one PWM header (the pump on its own) | a hub up to ~90 × 57 mm fits the bay; the strap holds smaller ones |
| ARGB hub, 5 V 3-pin, 10 ports, SATA-powered (e.g. Delock 64128, 90 × 48 × 16 mm) | 1 | cable board: fan rings and light lines on one ARGB header |  |

## 7. Window

| Item | Qty | Where | Notes |
|---|---|---|---|
| Acrylic sheet 4 mm clear, laser-cut 459 × 425 mm to the hull outline, no holes | 1 | window module |  |
| Clear VHB tape 0.5 mm, 12 mm wide (e.g. 3M 4905) | 3.6 m | round the rebate + beside the two light lines |  |

## 8. Consumables

| Item | Qty | Where | Notes |
|---|---|---|---|
| Filament: PETG-CF black | 10.4 kg | printed parts (solid model, upper bound) | the slicer gives the real figure after the test prints |
| Filament: PETG black | 2 g | printed parts (solid model, upper bound) | the slicer gives the real figure after the test prints |
| Filament: PETG neon green | 65 g | printed parts (solid model, upper bound) | the slicer gives the real figure after the test prints |
| Filament: PETG translucent green | 59 g | printed parts (solid model, upper bound) | the slicer gives the real figure after the test prints |
| Filament: TPU black | 11 g | printed parts (solid model, upper bound) | the slicer gives the real figure after the test prints |
| Hook-and-loop strap 20 × 200 mm | 2 | cable board: the hubs |  |
| Hook-and-loop cable ties 12 mm and zip ties ≤ 4.8 mm | 1 set | cable board tie slots, cable runs |  |
| Hook-up wire (AWG 24-26) and heat-shrink | 1 set | power button (switch, 2 LEDs), LED strip joints |  |
| Glue for PETG-CF seams (2-part epoxy or similar) | 1 set | front cover (6 tiles, button retainer), sled tiles, window ring (4 pieces), light-line inserts | type to choose (test with T06) |

## 9. Printed parts (87)

Print orientation, sizes and support: `build/report.md`; STLs in `build/stl/`. Filament totals: §8.

### Base (19)

| Part | Material | Print size (mm) |
|---|---|---|
| bottom_plate_1 | PETG-CF black | 207 × 244 × 10 |
| bottom_plate_2 | PETG-CF black | 222 × 244 × 10 |
| floor_beam | PETG-CF black | 74 × 186 × 8 |
| floor_cover_1 | PETG-CF black | 219 × 160 × 15 |
| floor_cover_2 | PETG-CF black | 158 × 160 × 15 |
| floor_cover_left | PETG-CF black | 152 × 98 × 15 |
| floor_cover_pad_1 | TPU black | 6 × 6 × 4 |
| floor_plate_1 | PETG-CF black | 180 × 112 × 20 |
| floor_plate_2 | PETG-CF black | 180 × 172 × 20 |
| floor_plate_3 | PETG-CF black | 255 × 112 × 20 |
| floor_plate_4 | PETG-CF black | 255 × 172 × 20 |
| foot_1 | PETG-CF black | 35 × 40 × 30 |
| foot_2 | PETG-CF black | 35 × 40 × 30 |
| foot_3 | PETG-CF black | 35 × 40 × 30 |
| foot_4 | PETG-CF black | 35 × 40 × 30 |
| foot_pad_1 | TPU black | 22 × 32 × 3 |
| foot_pad_2 | TPU black | 22 × 32 × 3 |
| foot_pad_3 | TPU black | 22 × 32 × 3 |
| foot_pad_4 | TPU black | 22 × 32 × 3 |

### Fan brackets (10)

| Part | Material | Print size (mm) |
|---|---|---|
| bracket_floor_1 | PETG-CF black | 136 × 172 × 18 |
| bracket_floor_2 | PETG-CF black | 136 × 172 × 18 |
| bracket_front_1 | PETG-CF black | 136 × 192 × 25 |
| bracket_front_2 | PETG-CF black | 136 × 192 × 25 |
| bracket_front_3 | PETG-CF black | 136 × 192 × 25 |
| bracket_rad_1 | PETG-CF black | 172 × 120 × 25 |
| bracket_rad_2 | PETG-CF black | 172 × 120 × 25 |
| bracket_rad_3 | PETG-CF black | 172 × 120 × 25 |
| bracket_top_1 | PETG-CF black | 136 × 172 × 18 |
| bracket_top_2 | PETG-CF black | 136 × 172 × 18 |

### Front cover (9)

| Part | Material | Print size (mm) |
|---|---|---|
| button_retainer | PETG-CF black | 40 × 34 × 2 |
| front_cover_1 | PETG-CF black | 198 × 165 × 30 |
| front_cover_2 | PETG-CF black | 132 × 165 × 30 |
| front_cover_3 | PETG-CF black | 207 × 165 × 30 |
| front_cover_4 | PETG-CF black | 198 × 165 × 30 |
| front_cover_5 | PETG-CF black | 132 × 165 × 30 |
| front_cover_6 | PETG-CF black | 207 × 165 × 30 |
| light_power_button | PETG translucent green | 36 × 31 × 23 |
| power_button_sleeve | PETG black | printed with light_power_button (2nd material) |

### Front plate (7)

| Part | Material | Print size (mm) |
|---|---|---|
| button_switch_holder | PETG-CF black | 40 × 32 × 3 |
| mesh_cover_front_1 | PETG-CF black | 165 × 100 × 10 |
| mesh_cover_front_2 | PETG-CF black | 140 × 100 × 10 |
| mesh_cover_front_3 | PETG-CF black | 165 × 100 × 10 |
| mesh_cover_front_4 | PETG-CF black | 165 × 180 × 10 |
| mesh_cover_front_5 | PETG-CF black | 140 × 180 × 10 |
| mesh_cover_front_6 | PETG-CF black | 165 × 180 × 10 |

### Interior (6)

| Part | Material | Print size (mm) |
|---|---|---|
| cable_board | PETG-CF black | 240 × 168 × 9 |
| cover_top_tray_rail | PETG-CF black | 110 × 20 × 2 |
| gpu_rest | PETG-CF black | 50 × 94 × 32 |
| gpu_rest_liner | TPU black | 12 × 12 × 2 |
| gpu_rest_saddle | PETG-CF black | 12 × 12 × 20 |
| psu_cradle | PETG-CF black | 202 × 75 × 20 |

### Rear (7)

| Part | Material | Print size (mm) |
|---|---|---|
| gpu_carrier | PETG-CF black | 160 × 200 × 155 |
| gpu_slot_cover_1 | PETG-CF black | 114 × 18 × 13 |
| psu_bracket | PETG-CF black | 200 × 118 × 5 |
| rear_panel_1 | PETG-CF black | 203 × 118 × 5 |
| rear_panel_2 | PETG-CF black | 98 × 118 × 5 |
| rear_panel_3 | PETG-CF black | 243 × 180 × 5 |
| rear_panel_4 | PETG-CF black | 98 × 180 × 5 |

### Left panel (6)

| Part | Material | Print size (mm) |
|---|---|---|
| grip_cup | PETG-CF black | 115 × 58 × 57 |
| left_panel_1 | PETG-CF black | 248 × 10 × 180 |
| left_panel_2 | PETG-CF black | 253 × 26 × 180 |
| left_panel_3 | PETG-CF black | 248 × 10 × 250 |
| left_panel_4 | PETG-CF black | 253 × 26 × 250 |
| light_grip | PETG translucent green | 120 × 12 × 6 |

### Top (10)

| Part | Material | Print size (mm) |
|---|---|---|
| light_top_1 | PETG translucent green | 172 × 6 × 5 |
| light_top_2 | PETG translucent green | 188 × 6 × 5 |
| top_cover_1 | PETG-CF black | 212 × 248 × 18 |
| top_cover_2 | PETG-CF black | 222 × 248 × 18 |
| top_fan_plate_1 | PETG-CF black | 130 × 110 × 10 |
| top_fan_plate_2 | PETG-CF black | 130 × 170 × 10 |
| top_fan_plate_3 | PETG-CF black | 140 × 110 × 10 |
| top_fan_plate_4 | PETG-CF black | 140 × 170 × 10 |
| top_fan_plate_5 | PETG-CF black | 160 × 110 × 10 |
| top_fan_plate_6 | PETG-CF black | 160 × 170 × 10 |

### Window (8)

| Part | Material | Print size (mm) |
|---|---|---|
| light_window_bottom_1 | PETG translucent green | 185 × 6 × 5 |
| light_window_bottom_2 | PETG translucent green | 185 × 6 × 5 |
| light_window_rear_1 | PETG translucent green | 6 × 200 × 5 |
| light_window_rear_2 | PETG translucent green | 6 × 195 × 5 |
| window_bezel_1 | PETG-CF black | printed with its pair |
| window_bezel_2 | PETG-CF black | 253 × 24 × 215 |
| window_bezel_3 | PETG-CF black | printed with its pair |
| window_bezel_4 | PETG-CF black | 253 × 24 × 215 |

### Sled (5)

| Part | Material | Print size (mm) |
|---|---|---|
| tray_ledge | PETG-CF black | 230 × 10 × 6 |
| tray_lower | PETG-CF black | 252 × 220 × 17 |
| tray_strip_lower | PETG neon green | 43 × 210 × 8 |
| tray_strip_upper | PETG neon green | 43 × 196 × 8 |
| tray_upper | PETG-CF black | 252 × 196 × 17 |

## 10. Already owned

| Part | Model |
|---|---|
| Motherboard | ASUS TUF Gaming X670E-Plus (non-WiFi), ATX |
| CPU | AMD Ryzen 9 7900X |
| CPU cooler | be quiet! Silent Loop 2 360 (its fan / radiator screws; its 3 × Silent Wings 3 become spares) |
| GPU | ASUS TUF Gaming Radeon RX 6800 XT OC |
| PSU | be quiet! Dark Power 12 1000 W (modular cables) |
| RAM | Corsair Vengeance DDR5 2 × 16 GB |
| Storage | Samsung 980 Pro M.2 NVMe |
| Case fans | 6 × 140 mm RGB PWM |

## 11. Open items

- PCIe riser: choose one (~136 mm + bends, §8)
- Frame joints: the joint system for the tapped ends, and whether to add corner connectors
- Fan / ARGB hubs: size against the board's headers (10 fans + pump, 3 ARGB headers: light lines, power button, fans)
- Radiator screws: the cooler's thread and a length for the 5 mm bracket plates
- Glue for the glued seams (test with T06)
- Front cover: glue only for the first print; rim dowels if it fails (§8)
- LED strip width: must pass the 6.2 mm slot opening (§8)
- Filament: replace the upper bounds with the slicer's totals

## Suppliers

Frame, T-nuts, screws: DE Dold Mechatronik, Motedis, alu-verkauf.de · CH waerchzueg.ch (buy profile, nuts and joint parts from one system). Electronics: Distrelec (CH), Reichelt (DE).
