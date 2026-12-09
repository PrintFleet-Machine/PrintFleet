# v11 "back shelf store + thin utility drone" (2026-12-06)

A new project. v10 and older versions are untouched.

## Latest version (2026-12-06)
- **Top depth 9'0.9"** (v10 10'5.3", 16.4" shorter). Floor depth 8'7.4". Height 7'11". Width 5'5.8".
- **GIF:** `V11 Smooth Flow.gif` (side view from the right / service side, 160 frames, about 2.4 MB).
- **Stills:** `renders/V11 Side.png`, `renders/V11 Three Quarter.png`.
- **Full model:** `V11 Full Machine.sc` (motion study "V11 Flow"), in the SolidCraft temp folder.

## What changed from v10
- **Shelf store moved to the back**: 10 empty shelves stacked behind the C1 down column, directly above the black box.
  - The black box is shorter: it stops 3.1" under the bottom stored shelf (it no longer goes to the roof).
  - The bottom stored shelf sits at the transfer height (its top at the print plane), like v10.
  - Two lead screws (Tr12x3) step the stack down one shelf after each transfer.
- **Shelf transfer**: the drones in C1..C4 open a one-shelf gap at the transfer height, two **telescoping rails** (3 stages) shoot forward to the print area, the shelf rolls across, the rails retract.
- **Front attic is gone** except a small one for the utility drone, only 5.4" beyond the front posts.
- **Utility drone is thin, not short**: 6" deep (spool turned perpendicular). It parks 1.4" in front of the track start, clear of the corner swing.
- The back grew **2.75"** vs v10 (store sits 0.6" behind the C1 drones).
- Kept: 19 print drones (C1-C4), service bay + rig carriers, rotating top corner.

## Not checked or not done
- Not animated: the gap opening, rail extension, shelf transfer, stack step-down, corner rotation. Rails are shown stowed.
- Clearances by math only: the shelf passes under the C2-C3 top U-turn and under the print-run drones (about 0.4" margin); rig carriers stay below the black box top. No CAD interference check.
- The drone schedule that opens the one-shelf gap is not worked out.

## Build order
Use the SolidCraft temp folder as the output folder:
1. `v11_geo.py`
2. `gen_flow_v11.py`
3. `build_full_v11.py`
4. Run `v11_Base.json`, `v11_parts_all.json`, then `v11_all.json` (rollback off).
