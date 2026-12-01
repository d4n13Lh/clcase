# Assembly guide

Step-by-step build of the case. This guide is being written section by section; so far it covers **1. Frame** (2026-12-01). The other sections (panels, PSU, sled, cooling, wiring) follow the order in PLAN.md §8.

**Part names** are the model's names (`cad/frame.py`, `build/report.md`, BOM.md).

**Directions** are in design coordinates:
- x runs front to rear;
- y runs from the left (PSU side) to the window side;
- z runs up.

The real case has its window on the right.

## 1. Frame

### 1.1 Profiles and machining

The frame has 20 profiles (2020, black anodised), cut square to length (±0.1 mm). The table was taken from the model on 2026-12-01; the build's cut list (`build/report.md`, BOM.md) is the reference if anything changes. Only the three blind joints (1.2) need machining.

| Profile | Length (mm) | Machining |
|---|---|---|
| `post_front_left` | 470 | none |
| `post_front_right` | 470 | none |
| `post_rear_right` | 470 | 2 access holes (blind joints of the right depth rails) |
| `post_rear_left` | 278 (starts above the PSU) | none |
| `post_front_bar` | 430 | none |
| `post_left_bar` | 430 | none |
| `post_tray_front` | 430 | none |
| `post_tray_rear` | 258 | none |
| `rail_x_bottom_left` | 390 | none |
| `rail_x_bottom_right` | 390 | M5 tap, rear end |
| `rail_x_top_left` | 390 | none |
| `rail_x_top_right` | 390 | M5 tap, rear end |
| `rail_x_bottom_tray` | 390 | M5 tap, front end |
| `rail_x_top_tray` | 390 | none |
| `rail_y_bottom_front` | 240 | 1 access hole (blind joint of the bottom tray rail) |
| `rail_y_top_front` | 240 | none |
| `rail_y_top_rear` | 240 | none |
| `rail_y_bottom_rear` | 260 (runs into the rear-left corner) | none |
| `rail_x_psu_left` | 220 | none |
| `rail_psu_top` | 110 | none |
| **Total** | 6.89 m | 3 tapped ends, 3 access holes |

**Access holes:**
- Ø5 mm, through the receiving profile, starting from the face opposite the joint.
- On the slot centre, in line with the butting rail's axis: 10 mm from the end for the two in `post_rear_right`.
- A printed drill jig keeps them on centre. Or order them drilled with the cutting.

### 1.2 Joint method

**27 joints: hidden L connectors in the slots.** Each L connector has one leg in each profile's slot, on a face the two profiles share flush, and is held by grub screws. No drilling or tapping. I checked every joint for a shared face whose slots are free at the joint: no panel screws, T-nuts, fan-bracket hooks, cradle tongues, LED strips or light inserts within 30 mm, with legs up to 30 mm. At 13 joints both shared faces are free, so a second connector on the other side adds stiffness. That's recommended at the box corners.

**3 joints: blind joints**, where both shared faces' slots are taken:
1. Screw an M5 button-head screw (ISO 7380) into the tapped end, leaving its head standing proud so it fits the slot channel. Check the length on an offcut first; it depends on the supplier's profile.
2. Slide the head into the receiving profile's slot from an open end. The head is Ø 9.5 mm and the slot opening 6.2 mm, so it can't go in through the opening.
3. Tighten with a 3 mm hex key through the access hole.

**Faces** below are named in design coordinates:

| Face | Points |
|---|---|
| front | −x |
| rear | +x |
| left | −y, toward the PSU side |
| window-side | +y |
| underside | −z |
| top | +z |

| # | Joint (butting profile into receiving profile) | Method | Connector face |
|---|---|---|---|
| 1 | `post_rear_left` into `rail_psu_top` | L | front |
| 2 | `rail_x_bottom_left` into `post_front_left` | L ×2 possible | left or window-side |
| 3 | `rail_x_bottom_left` into `rail_y_bottom_rear` | L ×2 possible | underside or top |
| 4 | `rail_x_bottom_right` into `post_front_right` | L | left |
| 5 | `rail_x_bottom_right` into `post_rear_right` | **blind** | (inner slot: floor-fan bracket hook; outer slot: window LED strip and light insert) |
| 6 | `rail_x_top_left` into `post_front_left` | L ×2 possible | left or window-side |
| 7 | `rail_x_top_left` into `post_rear_left` | L | window-side |
| 8 | `rail_x_top_right` into `post_front_right` | L ×2 possible | left or window-side |
| 9 | `rail_x_top_right` into `post_rear_right` | **blind** | (inner slot: top-fan bracket hook; outer slot: window LED strip and light insert) |
| 10 | `rail_y_bottom_front` into `post_front_left` | L ×2 possible | front or rear |
| 11 | `rail_y_bottom_front` into `post_front_right` | L ×2 possible | front or rear |
| 12 | `rail_y_top_front` into `post_front_left` | L ×2 possible | front or rear |
| 13 | `rail_y_top_front` into `post_front_right` | L ×2 possible | front or rear |
| 14 | `rail_y_top_rear` into `post_rear_left` | L | front |
| 15 | `rail_y_top_rear` into `post_rear_right` | L | front |
| 16 | `rail_y_bottom_rear` into `post_rear_right` | L | front |
| 17 | `post_tray_front` into `rail_x_bottom_tray` | L | left |
| 18 | `post_tray_front` into `rail_x_top_tray` | L | left |
| 19 | `rail_x_psu_left` into `post_left_bar` | L ×2 possible | left or window-side |
| 20 | `rail_x_psu_left` into `rail_psu_top` | L ×2 possible | underside or top |
| 21 | `post_tray_rear` into `rail_psu_top` | L | front |
| 22 | `post_tray_rear` into `rail_y_top_rear` | L | front |
| 23 | `rail_x_top_tray` into `rail_y_top_front` | L | underside |
| 24 | `rail_x_top_tray` into `rail_y_top_rear` | L | underside |
| 25 | `rail_x_bottom_tray` into `rail_y_bottom_front` | **blind** | (underside: floor-tile bolts; top: a printed part) |
| 26 | `rail_x_bottom_tray` into `rail_y_bottom_rear` | L | top |
| 27 | `post_front_bar` into `rail_y_bottom_front` | L ×2 possible | front or rear |
| 28 | `post_front_bar` into `rail_y_top_front` | L ×2 possible | front or rear |
| 29 | `post_left_bar` into `rail_x_bottom_left` | L ×2 possible | left or window-side |
| 30 | `post_left_bar` into `rail_x_top_left` | L | window-side |

**Before ordering**, confirm two things on the actual connector:
- **Leg length:** at most 30 mm, the length this check assumed.
- **How it goes in:** does it drop in through the slot opening, or slide in from a slot end? If it slides in, follow the order below for every joint. If it drops in, the order matters only for the blind joints and the PSU cradle.

Keep the connector slots free of T-nuts later. Panel screws and brackets were checked against today's positions.

Assemble the frame **lying down** on a flat table. During assembly, profiles slide both along their length and sideways.

**Before starting, have the PSU cradle printed** (`psu_supports`). It's hooked in during step 5 and can't be added afterwards.

### 1.3 Order

The order is written in terms of heads: the button heads of the blind joints, and of the L connectors if they slide in from slot ends. With drop-in connectors, the steps that slide a profile onto a connector just mean placing it.

1. **Left frame**
   1. Slide the head on the front end of `rail_x_psu_left` into the rear slot of `post_left_bar`, from the bar's end.
   2. Join `post_left_bar` between `rail_x_bottom_left` and `rail_x_top_left`: its two end heads go into those rails' slots.
2. **Rear-left corner**
   1. Slide `post_rear_left` along its length onto the rear head of `rail_x_top_left`. The head enters at the post's top end.
   2. Slide `rail_psu_top` sideways onto the rear head of `rail_x_psu_left` and the bottom head of `post_rear_left`. Both enter at its free left end.
3. **Front**
   1. Build the front frame: `post_front_bar` between `rail_y_bottom_front` and `rail_y_top_front`.
   2. Slide `post_front_left` along its length onto all four heads on the left front: the front ends of `rail_x_bottom_left` and `rail_x_top_left`, and the left ends of the two front width rails.
4. **Rear rails**
   1. Slide `rail_y_bottom_rear` sideways onto the rear head of `rail_x_bottom_left`. The head enters at the rail's free left end.
   2. Lower `rail_y_top_rear` onto `post_rear_left`. Its left head enters the post's slot at the top.
5. **PSU cradle and rear tray post**
   1. Hook the PSU cradle into `rail_x_bottom_left` and `rail_y_bottom_rear`.
   2. Slide `post_tray_rear` sideways along the lower slot of `rail_y_top_rear` until its bottom head enters `rail_psu_top` at its free right end.
6. **Tray frame**
   1. Assemble `post_tray_front` between `rail_x_bottom_tray` and `rail_x_top_tray`.
   2. Slide the whole tray frame in sideways from the right. Its four end heads enter the slots of the front width rails (front ends) and of `rail_y_bottom_rear` and `rail_y_top_rear` (rear ends), at their open right ends.
   3. On the way, `rail_x_bottom_tray` pushes onto the cradle's third tongue.
7. **Right posts, last**
   1. Hold `rail_x_bottom_right` and `rail_x_top_right` in place.
   2. Slide `post_front_right` and `post_rear_right` along their length onto every head on the right side.
8. **Square and tighten**
   1. Set the profiles that are positioned only by sliding. Printed gauges help:

      | Profile | Position |
      |---|---|
      | `post_left_bar` | x 170 |
      | `post_front_bar` and both tray rails | y 90 |
      | `post_tray_front` | x 190 |
      | `rail_x_psu_left` and `rail_psu_top` | z 172 |

   2. Check the diagonals.
   3. Tighten the L connectors' grub screws, and the 3 blind joints through their access holes.

**Tighten before any panel goes on.** The panels cover the connectors' faces and the access holes, so retightening later means taking panels off.

**External angle brackets** aren't needed. If you add any, 7 of the 16 inner corner positions collide with parts (design review, FRAME-02).
