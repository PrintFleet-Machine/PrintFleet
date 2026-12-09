# v10 "low service bay + utility drone" (2026-12-06)

A new project. v9 and older versions are untouched.

## Latest version (update 2026-12-06)
- Utility drone cut to half height (5.5" tall, was 10.6"): the bottom half is gone (posts trimmed, tubes and trays moved up).
- Attic is back to **10 shelves**. The stack clears the utility drone by 5".
- Frame growth corrected: the frame grew **9.8" at the back** (black box + the loaded rig carrier waiting behind the bay), not at the attic.
- **GIF:** `V10 Smooth Flow.gif` (side view from the right / service side, 160 frames, about 2.4 MB).
- **Stills:** `renders/V10 Side.png` and `renders/V10 Three Quarter.png`.
- **Full model:** `V10 Full Machine.sc`, which has the motion study "V10 Flow".

## What changed from v9
**Print run**
- The pivot stays at the back.
- The adjustable front end sits on telescoping conduit.

**Service bay**
- One bay, as low as possible, on the C1 stub.
- Only the front and the right side need to be reachable.
- Support tabs (red, shown retracted) kick in under the parked drone.
- After that, the right stub section ("Bay Gate R", red) swings out sideways on a vertical hinge pin at its front end.
- Everything above the bay is the **black box** (translucent dark box). It holds automated rig service, and its contents are not designed yet.

**Rig swap (in the GIF at frames 102-155, about 5 s at real speed)**
1. The drone pulls into the bay and parks.
2. Rig Carrier 1 comes down, grabs the rig, releases it, and lifts it 15.7" up into the black box.
3. Rig Carrier 2 is already holding a fresh rig. It comes over, mounts the rig, locks it and lets go.
4. The drone leaves.

Notes on the rigs and carriers:
- Rigs stay on a carrier the whole time and are never set down.
- In the next cycle the two carriers swap roles, so the GIF loops seamlessly.
- Spools are on the right (service) side.
- A spare rig is shown.

**Utility drone**
- It prints and corrects the part. It has no drum, so it is smaller than a print drone.
- It is stored on a dead-end track above the front attic at the overhead height.
- To let it in or out, the top corner (rise, high arc and leg) rotates 90° clockwise about the pivot at the overhead level.
- All drones stop while it is out. When it is back, the corner rotates 90° counter-clockwise and printing resumes. This is an accepted exception to the no-stop rule.
- The rotating corner, the pivot shafts and bearings, and the rotary actuator are modeled. The corner is shown in its printing position (static).

## Key sizes
- Height: 7'11" (unchanged).
- Top depth with the attic: 10'5.3". v9 was 9'7.4". The back posts moved **9.8" back** for the black box and the waiting rig carrier. Floor depth 8'4.7" (v9 7'6.9").
- Width over the corner actuator: 5'7.8". v9 was 5'5.8".
- Attic: 10 shelves; the half-height utility drone sits 5" above the stack.
- Drones: 19 print drones, 1 service drone and 1 utility drone.
- Option (not modeled): drop queue columns C2 and C3 -> 9 print drones, depth 21" shorter (floor 6'7.7", top 8'8.3").
- Bay park: the drone underside is 11.7" above the floor.

## Not checked or not done
- Clearances were checked by math only: drone to drone 1.4 mm, black box margin 2.3", hovering carrier 0.6". No CAD interference check was run.
- The gate swing, the support tabs and the corner rotation are modeled but not animated.
- `build_drone_v10.py` still has the old lug and spool sizes. The `.sc` drone files have the current ones.

## Build order
Use the SolidCraft temp folder as the output folder:
1. `v10_geo.py`
2. `gen_flow_v10.py`
3. `build_full_v10.py`
4. Run `v10_all.json`
