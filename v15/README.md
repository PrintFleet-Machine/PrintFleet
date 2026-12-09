# v15 full machine: belt drive (2026-12-07)

## Latest version
- **GIF:** `V15 Full Machine.gif` (2.3 MB, 239 frames). 20 print drones run the shelf-transfer flow.
- **CAD:**
  - `V15 Full Machine.sc`: the assembly, with the study "V15 Shelf Transfer".
  - `EMT Drone v15.sc`: one drone. It has the joints Drum Spin, Truck Turn L/R and Head X.
  - `V15 *.sc`: the frame groups (Base, Transfer Shelf, Shelf Stack, Rail Stages, Switches, Rotating Corner).
- **Scripts:** `build_drone_v15.py`, `gen_flow_v15.py`, `build_full_v15.py`, `v15_geo.py`. Run each with `"<SolidCraft temp dir>"`.

## What changed from v14
- The hang axle goes through the 1 m drum on the tube centre line. The 3-wheel trucks are kept and turn in place.
- A steel-cord PU belt runs the full track. It sits on a strip on the tube's inboard side, and the pinion is on the axle tip.
- The belt lock and the separate print-run belt carrier are removed.
- Both 1 kg spools are on the right (service) end; the drive motor is on the left.
- The nip heater has 24 zones. The power is 48 V.

## Clearances recalculated (v14 → v15)
| | v14 | v15 |
|---|---|---|
| Height | 7'11" | 7'8.9" |
| Floor depth | 7'11.3" | 7'5.1" |
| Top depth | 9'0.9" | 8'8.9" |
| Width | n/a | 5'5.8" |
| Loop length | 33'0.2" | 32'11.3" |
| Print run | 2'2.8" | 2'1.3" |
| Queue pitch in columns | 11.4" | 10.3" (about 10% denser) |
| Column spacing | uneven | 8.7" even |
| Print drones | 19 | 20 |

**The honest result:**
- The columns gained about 10%, which is one more drone.
- The overhead return did **not** get much smaller; the stack is only about 2" lower. Drum diameter sets the tube-to-tube gap, not the old shaft offset. The overhead gap is now 10.1" tube to tube, for drum clearance.
- The real wins are a frame that is 2" lower and 6" shallower, and a drone that no longer shifts between runs.
- Flow check: 0 conflicts, worst clearance 0.5 mm, top speed 4.7× print speed.

## Not yet modeled
- The rig swap is not animated in v15 (the carriers are left out).
- The fix-it drone's storage track has no belt yet.
