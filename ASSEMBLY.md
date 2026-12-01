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

The frame has 20 profiles (2020, black anodised), cut square to length. Order them cut and tapped from the supplier (±0.1 mm). The table was taken from the model on 2026-12-01; the build's cut list (`build/report.md`, BOM.md) is the reference if anything changes.

| Profile | Length (mm) | Ends to tap M5 | Access holes (joints it receives) |
|---|---|---|---|
| `post_front_left` | 470 | 0 | 4 |
| `post_front_right` | 470 | 0 | 4 |
| `post_rear_right` | 470 | 0 | 4 |
| `post_rear_left` | 278 (starts above the PSU) | 1 (bottom) | 2 |
| `post_front_bar` | 430 | 2 | 0 |
| `post_left_bar` | 430 | 2 | 1 |
| `post_tray_front` | 430 | 2 | 0 |
| `post_tray_rear` | 258 | 2 | 0 |
| `rail_x_bottom_left` | 390 | 2 | 1 |
| `rail_x_bottom_right` | 390 | 2 | 0 |
| `rail_x_top_left` | 390 | 2 | 1 |
| `rail_x_top_right` | 390 | 2 | 0 |
| `rail_x_bottom_tray` | 390 | 2 | 1 |
| `rail_x_top_tray` | 390 | 2 | 1 |
| `rail_y_bottom_front` | 240 | 2 | 2 |
| `rail_y_top_front` | 240 | 2 | 2 |
| `rail_y_top_rear` | 240 | 2 | 2 |
| `rail_y_bottom_rear` | 260 (runs into the rear-left corner) | 1 (right end) | 2 |
| `rail_x_psu_left` | 220 | 2 | 0 |
| `rail_psu_top` | 110 | 0 | 3 |
| **Total** | 6.89 m | **30** | **30** |

**Tapped ends.** Tap M5 in every end that butts against another profile. The three full-height corner posts and `rail_psu_top` keep plain ends.

**Access holes** (one per joint, 30 in total):
- Ø5 mm, through the receiving profile, starting from the face opposite the joint.
- On the slot centre, in line with the butting profile's axis. For a joint at a profile's end, that is 10 mm from the end.
- A printed drill jig keeps them on centre.

### 1.2 Joint method: blind joints

1. Screw an M5 button-head screw (ISO 7380) into the tapped end, leaving its head standing proud so it fits the slot channel. Check the head-in-slot fit on an offcut first; the screw length depends on the supplier's profile.
2. Slide the head into the receiving profile's slot.
3. Set the position.
4. Tighten with a 3 mm hex key through the access hole.

**Every head has to enter a slot from an open end.** The head is Ø 9.5 mm and the slot opening is 6.2 mm, so it can't go in through the opening. That rule fixes the order below.

Assemble the frame **lying down** on a flat table. During assembly, profiles slide both along their length and sideways.

**Before starting, have the PSU cradle printed** (`psu_supports`). It's hooked in during step 5 and can't be added afterwards.

### 1.3 Order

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
   3. Tighten all 30 joints through the access holes.

**Tighten before any panel goes on.** Every access hole ends up under a panel. Retightening later means taking panels off.

**Corner connectors** (BOM) aren't needed with blind joints. If you add any, 7 of the 16 inner corner positions collide with parts (design review, FRAME-02).
