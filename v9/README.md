# v9 "front attic + columns" layout (2026-12-06)

A new project. v8 and v7 are untouched.

## Loop order
1. The print run leads to a 180° front bend that goes up and over into the overhead return.
2. The overhead return runs to the back.
3. C1 runs down and carries the service switch, with a stub out to the station.
4. A bottom U-turn leads to C2 (up).
5. A top U-turn leads to C3 (down).
6. A bottom U-turn leads to C4 (up), which steps up into the print run.

## Shelves
- Empty shelves are stored in a front attic overhang (like a U-Haul over the cab), in front of the front-bend drones.
- The bottom shelf slides back under the front bend (10 mm under the drones) onto the lift.
- It locks in, lowers while printing, then drops to the floor. The next shelf follows.
- The rails over the lift flip down once a shelf is on the lift.

## Print run slope
- A pivot is at the back hanger and a fine screw adjuster (M8x0.5, micro up/down) is at the front hanger.
- This sets the downhill slope, from back to front, for speed and drone spacing.
- Which end is the pivot can be swapped.

## Key sizes
- Height 7'11" (unchanged).
- Floor depth 7'6.9"; top depth with the attic 9'7.4"; width 5'5.8".
- Overhead return to print run: 7.9" (v8 had 11.8"). The freed space went to print height.
- Print plane 5'10.5" (v8 5'6.6"); max print height about 5'5.7".
- Column pitch: 7.2" (C4/C3, C2/C1) and 13.7" (C3/C2).
- Loop 33'0.2"; print run 2'2.8".
- 19 drones plus 1 service drone; columns 11.5" apart in time.

## Checked by math only
- Worst body clearance is 1.4 mm beyond a 1/2" box.
- No switch-rule breaks.
- The print run is never disturbed.
- Loop closes at 0.0 mm.

No CAD interference check has been run against the frame.

## Files
- `v9_geo.py`, `gen_flow_v9.py` (`--check`), `build_full_v9.py`: run in that order with the SolidCraft temp folder as the output.
- `.sc` files: Base, the 3 switch parts, Print Shelf, EMT Drone v9, V9 Full Machine (motion study "V9 Flow").
- `V9 Smooth Flow.gif`; `renders/`.
