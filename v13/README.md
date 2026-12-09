# v13 "shelf transfer animated" (2026-12-06)

A new project. v12 and older versions are untouched. Frame size is the same as v12 (floor 7'11.3", top 9'0.9", height 7'11", width 5'5.8").

## Open items to finalize (2026-12-06, with the user's answers)
1. **Fix-it drone** (renamed from "utility drone"): prints directly onto the part to fix bad layers or patch. It is unrelated to the service bay. It has spools and stays at the front for now.
2. **Lock on the print run:** a fixed timing belt (teeth out), with a pulley on the drive shaft.
3. **Print run tilts:** pivot at the entry, motor(s) at the exit, telescoping sleeve at the exit joint. The angle may change while printing; the run goes flat for the fix-it drone.
4. **Animation:** show the real 3-wheel truck (drive wheel inboard, idlers top and bottom) and check it against the track brackets.
5. **Shelves:** the operator removes finished parts. Shelf storage uses 4 lead screws: the front 2 are shorter and their half nuts taller. The lift is the mirror image: the back 2 screws are shorter, with longer half nuts under the shelf.
6. **Print rigs** are cleaned and refilled automatically (not designed yet).
7. **Power and data:** a power rail plus an on-board battery buffer, and Wi-Fi.
8. **Rough parts list and cost:** see `Rough Parts List and Cost.md` (about $11.5k with used Ender 3 donors).

## Latest version (2026-12-06)
- **GIFs:** `V13 Shelf Transfer 3-4.gif` (3/4 view, 120 frames, about 3.0 MB) and `V13 Shelf Transfer Side.gif` (side view, 240 frames, about 3.2 MB).
- **Stills:** `renders/V13 Three Quarter (shelf rolling).png`, `renders/V13 Side (shelf rolling).png`.
- **Full model:** `V13 Full Machine.sc` (motion study "V13 Shelf Transfer"), in the SolidCraft temp folder.

## The transfer sequence (frames)
| Frames | Step |
|---|---|
| about 8-56 | Drones heading for the shelf band stop in C1-C4 and queue (no drone ever stops on the print run). |
| 56-68 | Two 3-stage telescoping rails extend from the back store to the lift. |
| 68-88 | The bottom stored shelf rolls onto the lift (print area). |
| 88-100 | Rails retract. |
| 102-122 | The shelf stack steps down one shelf (1.3"). |
| 122-219 | Queued drones catch up to their slots. Everything is back on schedule by frame 219. |

## Traffic numbers
- Longest drone delay: about 74 frames (about 1/10 of a lap).
- Three loop sections cross the shelf band: C1, C4, and C2 top + the C2-C3 top U + C3 top (the longest, about 46 frames to cross).
- **Correction:** the C2-C3 top U does NOT clear the shelf band (drone bottom 69.3" vs shelf top 70.5"), so drones there must queue too.
- Drones keep a box-based gap (½" box) while queueing; worst clearance 0.3 mm beyond the box. Zero drone hits on the rails or shelf.
- Catch-up top speed 68 mm/frame (v12: 47), in the bends and overhead.

## Not checked or not done
- The rig swap and the service-bay carriers are static in this study.
- The drive for the rails and the stack step-down is not modeled (only the motion).
- How finished parts leave the lift is not decided.
- No stiffness check (same as v12).

## Build order
Use the SolidCraft temp folder as the output folder:
1. `v13_geo.py`
2. `gen_flow_v13.py` (traffic sim; `--check` prints the queue numbers without asserting)
3. `build_full_v13.py`
4. Run `v13_Base.json`, `v13_parts_all.json` (rollback off), then `v13_all.json` (rollback off).
5. GIFs: scratchpad `mkgif13.py`.
