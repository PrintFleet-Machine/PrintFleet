# v17 full machine: 7'11" frame, 6'0.5" print height (2026-12-08)

## Latest version: v17
- **GIF:** `V17 Full Machine.gif` (3.6 MB, 239 frames).
- **Side view GIF:** `V17 Side View.gif` (2.6 MB). It is the same study seen square from the side.
- **What it shows:**
  - The same flow as v16b: 10 drones on the loop, the rig swap on the parked drone, the serviced drone driving out, and the next drone switching into the bay.
  - The frame is now taller and both tracks are pushed to the top.
- **Goal met:** a 6' part fits standing. The max print height is **6'0.5"** in a **7'11"** frame, so it fits an 8' room with 1" to spare.

## Max drone count: v17-14 (2026-12-08)
- **GIFs:** `V17-14 Full Machine.gif` (3.9 MB) and `V17-14 Side View.gif` (3.0 MB). **CAD:** `V17-14 Full Machine.sc`.
- **Max is 14 drones on the loop + 1 in the service bay** (v17 has 10 + 1). It is the same frame with the same checks:
  - 0 print-run slowdowns
  - 0.0" worst clearance
  - top speed 4.72× print speed
  - the loop closes
- **Why not more:** at 14, both queue columns (C1 and C4) are packed full. At 15 and 16 the queue backs up past the front bend onto the print run and slows it, which breaks the hard rule.
  - Any extra drone has to queue somewhere other than these two columns: a taller frame, a third column, or the attic.
- **Flow change needed for deep queues:** in `gen_flow_v17.py`, a late drone could only catch up to 2× its scheduled speed. In the queue columns that schedule is very slow, so the checker jammed at 14 even though the track had room.
  - `gen_flow_v17max.py` adds `VCAP=48`: catch-up is capped at 48 mm/frame, the same top speed v17 already reaches.
  - Run: `python gen_flow_v17max.py "<temp dir>" N=14 M=6 W0=100000 WU=1600 GPAD=14 VCAP=48`, then `build_full_v17.py` and `v17_all`.
  - `GPAD=14` (was 9) adds 5 mm of following gap so that a corner pair clears.
- **Swap timing at 14:** the rig swap is frames 2–55. The serviced drone waits for a gap, leaves at frame 71 and merges at 87. The next drone is parked by frame 126.

## Height stack (top down)
| Layer | v16b | v17 |
|---|---|---|
| Frame top to overhead drone top | 1.8" | **0"** (flush; no beam over the drone path) |
| Overhead drone top to its tube | 6.3" | 6.3" |
| Overhead tube to print-run tube | 10.6" (drone + ½") | **10.3"** (drone + ¼") |
| Print-run tube to drum bottom | 3.8" | 3.8" |
| Drum to part top | 0.4" | 0.4" |
| **Max print height** | **5'5.7"** | **6'0.5"** |
| Shelf top at its lowest | 4.8" | **1.7"** |
| **Frame height** | **7'9.4"** | **7'11.0"** |

- The overhead tube is at 7'4.7" and the print-run tube is at 6'6.4".
- The shelf top travels from 1.7" to 6'1.3". The lift screws top out at 6'4.6", just under the print-run backing beam.
- **Clearances:**
  - Between an overhead drone and a print-run drone, the real bodies are ¼" apart. The flow check allows 5 mm (0.2") there.
  - Everywhere else the flow keeps the old ½" box.

## What changed from v16b
- **Top beams:** the v16 mid top beam over the drone path is gone. The frame is tied across at the front posts, the back posts, the attic front and the shelf store. The tracks hang from top beams outboard of the drones.
- **Shelf lift reworked so the shelf reaches the floor:**
  - All 4 lead screws run full height and stop under the print-run backing beam.
  - Short nuts ride above the nut arms, so the shelf plate can drop to the base.
  - Each screw turns in a bottom bearing on a floor plate. A GT2 pulley sits under it, belted to a NEMA17 hung beside it (72 mm offset).
  - The motors can't go on top: the tracks now take the top of the frame.
- **Flow:** the rig swap is given 2 more frames before drone B leaves (it was cut short). 0 print-run slowdowns, worst clearance 0.0" beyond the box, top speed 4.72× print speed, and the loop is 20'1.4".
- **Unchanged:** the 8-head rig (final), the drone, the depth (floor 6'2.5", top 7'6.5") and the width (5'5.8").

## Open item: the switch graze (also in v16b)
- When the bay switch opens, the middle of the **Switch Straight** piece swings 4 mm (0.16") into the parked drone A, for frames 94–100. In v16b the same touch is 7.9 mm.
- **What was tried:**
  - Swinging the piece ±60° and ±90°, or the other way round: it still touches, because it pivots at its middle.
  - A later park: it made the touch worse.
- **Possible fixes, not done yet (this would grow the switch):**
  - pivot the straight at one end, or
  - slide it out sideways instead of swinging it, or
  - park A 1" further back.
- Drone 5 also touches the engaged straight by 2 mm at frames 221–237. That is most likely its wheels on the tube, which is intended.

## Checks
- **Clash sweep:**
  - Drone 1 clears the transfer shelf, rail stages 2 and 3, and the utility drone over the whole study.
  - The drone in the rig swap could not be swept: too many bodies for one check. Its path is unchanged from v16b.
- **Not swept yet:** the lift screws, top beams and front beam against the frame. The utility drone sits under the front beam with 119 mm (4.7") of room. There is no render of the shelf at its lowest yet.

## Files
- **CAD:**
  - `V17 Full Machine.sc`: the assembly, with the study "V17 Flow + Rig Swap".
  - `V17 Base.sc`: the frame.
  - `V17 *.sc`: the frame groups.
  - The drone and rig are the v16 files (`../v16/EMT Drone v16.sc`, `../v16/V16 Print Rig.sc`).
- **Scripts:**
  - `v17_geo.py` (all heights; run it alone to print the stack).
  - `gen_flow_v17.py`: run as `python gen_flow_v17.py "<temp dir>" N=10 M=6 W0=100000 WU=800`.
  - `build_full_v17.py`.
  - Then batch `v17_parts_all`, `v17_Base`, then `v17_all`.
