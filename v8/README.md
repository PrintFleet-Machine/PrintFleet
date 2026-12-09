# v8 "attic" layout (2026-12-06)

A new project. v7 is untouched.

## Loop order
1. The print run leads to a 180° front bend that goes up and over into the overhead return.
2. The overhead return runs to the back, to the down column.
3. The down column holds the service switch.
4. Then the zigzag rows: F1 → B2 → F3 → B4 → F5.
5. The F5 (top) row is about 2' under the overhead return.
6. Then the step up at the print area, and into the fixed print run.

The shelf lowers under the print run. Stored shelves sit in the "attic" between the overhead return and F5. The far-right column is the service column, with one station on a stub tube off the 2-part switch.

## Key sizes
- 9' deep, 5'5.8" wide, 7'11" tall
- Loop 34'9.8"; print run 2'2.8"
- Max print height about 5'2"
- 5 rows, 18 drones plus 1 service drone; rows 13.3" apart in time

## Files
- `v8_geo.py`: shared geometry.
- `build_full_v8.py`: writes the part JSONs and the assembly JSON.
- `gen_flow_v8.py`: smooth-flow timetable and checks (`--check`); writes the drone, setup and study JSONs.
- `.sc` files: Base, the 3 switch parts, Print Shelf, EMT Drone v8, and V8 Full Machine (with motion study "V8 Flow").
- `V8 Smooth Flow.gif`, plus a small version; `renders/`.

## Checked by math only
- Worst body clearance is 2.7 mm beyond a 1/2" box.
- No switch-rule breaks.
- The print run is never disturbed.
- Loop closes at 0.0 mm.

No CAD interference check has been run against the frame.
