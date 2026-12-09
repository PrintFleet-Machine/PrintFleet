# v16 full machine: 8-head rig, 10 drones, rig swap back (2026-12-07)

## Latest version: v16b (10 drones, serviced drone drives out)
- **GIF:** `V16 Full Machine.gif` (1.9 MB, 120 frames, every other frame of the 240-frame study).
- **Side view GIF:** `V16 Side View.gif` (1.4 MB). Same study, square from the side; the service bay is bottom right.
- **What it shows:**
  - 10 drones on the loop (was 8) plus 1 drone in the service bay. The frame did not change.
  - Frames 2–55: the rig swap on the parked drone (about 5 s, 2 carriers).
  - Frames 59–76: the serviced drone drives out of the bay and merges into a gap in the loop.
  - Frames 78–115: the next drone due for service switches off the loop into the bay. The switch arms are back to straight at frame 116.
  - The GIF loops seamlessly: the next swap starts where it began.
- **Queueing is allowed.** With 10 drones some wait in the down column (up to about 28 frames behind their slot) while the printing drone finishes. The print run is never slowed: 0 slowdowns on it.
- **Fixed 2026-12-07: axle length.** Earlier v16 builds stretched the hang axle and drive shaft by the drum scale factor instead of shifting them. They ran from about −1'7.8" to 5'8.2" (x −502 to 1733 mm), so each end stuck out about 1'4" past its tube and went through the down columns, posts and belt strips. Now the axle runs from the left truck hub to the right one (x −34 to 1265 mm, inside the tubes at −90 / 1321), and the shaft ends just past the pinions. The drone, the full machine and both GIFs are rebuilt. The 8-drone GIFs below (`V16-8 …`) still show the old long axle.
- **Checks:** worst clearance 0.0" beyond the ½" box, no switch-rule breaks, loop closes to 0.0 mm, top speed 4.72× print speed. Clash checks at frames 0, 20, 47, 66, 74, 90, 100 and 110 show only wheels on tubes and the switch pivots; no drone, carrier or rig hits anything. After the axle fix, frames 30 and 74 were rechecked: no axle or shaft contact. Only the power brushes and truck idlers touch the tubes.
- **Changed in the swap path:** the used rig now stays on the station fixture at the end. An earlier try lifted it on to ready rack 2, but it would pass through ready rack 1's rails. At the loop restart the back column jumps (used rig on the fixture becomes the fresh rig on rack 2); that stands in for the refill and re-heat time.
- **Not in this GIF:** the shelf transfer (it is in the v16 8-drone GIFs below).
- **Scripts:** `gen_flow_v16b.py` (run `python gen_flow_v16b.py "<temp dir>" N=10 M=6 W0=100000 WU=800`, then `build_full_v16.py`). `gen_flow_v16.py` is the 8-drone version, unchanged.

## Previous: v16 with 8 drones
- **GIFs:** `V16-8 Full Machine.gif` and `V16-8 Side View.gif`.
- **GIF (now `V16-8 Full Machine.gif`):** 2.3 MB, 239 frames. 8 print drones run the shelf-transfer flow, then the rig swap runs on the drone in the service bay (frames 97–150).
- **Side view GIF (now `V16-8 Side View.gif`):** 2.4 MB. This is the same study, seen square from the side.
- **CAD:**
  - `V16 Full Machine.sc`: the assembly, with the study "V16 Flow + Rig Swap".
  - `EMT Drone v16.sc`: one drone (180 bodies). Its joints are Drum Spin, Truck Turn L/R and Head 1–8 X.
  - `V16 Print Rig.sc`: the spare rig. `V16 Rig Carrier.sc`: one rig carrier (there are 2 in the assembly).
  - `V16 *.sc`: the frame groups (Base, Transfer Shelf, Shelf Stack, Rail Stages, Switches, Rotating Corner).
- **Scripts:** `v16_geo.py`, `build_drone_v16.py`, `gen_flow_v16.py`, `build_full_v16.py`, plus `station_v16.txt` (the service-station block). Run each with `"<SolidCraft temp dir>"`.

## The print rig (final, never remodel)
- There are 4 rails at -55°, -25°, +25° and +55° around the drum, with 2 heads per rail: 8 heads in all.
- Each head has its own X motor and travels ±7.7" from its home spot, so each pair covers the full drum length.
- 8 spools of ¼ kg (5.5" × 7/8") sit on one shaft at the right end, each with an extruder beside it.
- Spools are loaded per job so they all run out together. Any head can print any material.

## Heating and cooling
- A 24-zone wedge heater sits at the nip.
- A chill roller (about 1" across, water-cooled) rides the print after the nip, and an air knife follows it.
- Load cells sit on the backing beam: one under the pivot hanger and one at the tilt-screw end.

## Rig swap (back in)
- 2 rig carriers run on a Y-Z gantry in the black box.
- Carrier A lifts the used rig off its V-block seats by the lift lugs. Carrier B comes in high from behind and sets a serviced rig on the seats.
- The used rig goes onto the station fixture. The station has:
  - a service roller and lifts
  - a purge chute and a remnant bin
  - a refill comb
  - 8 filament encoders and 8 cutters
  - a check camera
  - 8 master spools that refill the rig spools
- Serviced rigs wait on 2 ready racks above the fixture.

## What changed from v15
| | v15 | v16 |
|---|---|---|
| Print drones | 20 | 8 |
| Heads per drone | 1 rail | 8 (4 rails × 2) |
| Spools per drone | 2 × 1 kg | 8 × ¼ kg |
| Drum | 1 m long | 7.6" × 32.7" |
| Loop length | 32'11.3" | 19'6.5" |
| Height | 7'8.9" | 7'9.4" (+½") |
| Floor depth | 7'5.1" | 6'2.5" (−14.6") |
| Top depth | 8'8.9" | 7'6.8" (−14.1") |
| Width | 5'5.8" | 5'5.8" |
| Rig swap | not animated | animated, 2 carriers |

- Columns C2 and C3 are gone. The queue now uses only C1 and C4.
- The height grew by ½" for the backing-beam load cells.

## Checks
- **Flow:** 0 transfer conflicts and 0.0" worst clearance beyond the ½" box; the loop closes. Top speed is 4.72× print speed.
- **Static clash check at frame 0:** no new clashes. The hits left are the same intended contacts as in v15: track joints, brushes on the tubes, lead screws in their nuts, and fix-it drone internals. The check ran out of time with about a third of the pairs unchecked.
- **Swap clash check:** the carriers and the spare rig clear everything at frames 100, 108, 116, 124, 132, 140 and 148.

## Not yet modeled
- The fix-it drone's storage track still has no belt.
- The chill-roller water lines and the air-knife hose are not drawn.
