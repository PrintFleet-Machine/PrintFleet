# v14 "real mechanisms" (2026-12-07)

## Latest version
- **GIFs:**
  - `V14 Full Machine.gif`: 3/4 view of the shelf transfer and the rig swap, 120 frames.
  - `V14 Truck.gif`: the new 3-wheel truck lifted off the EMT.
  - `V14 Rig Swap.gif`: rig swap close-up.
- **Stills:** in `renders/`.
- **Reports in this folder:**
  - `Feasibility Report.md`: the verdict, risks and bug list. **Read this first.**
  - `Rough Parts List and Cost.md`: the 5-drone prototype and the full machine.
  - `physics_check.py` and `physics_check_output.txt`: the layer-application and engineering numbers.

## What changed from v13
- **Truck (each side of every drone):**
  - A 40 mm (1.6") urethane drive tire on the **inboard** face of the 3/4" EMT, driven from the cross shaft through a bevel pair.
  - Two 22 mm (7/8") idlers on the **top and bottom** of the tube.
  - A GT2 pulley on the drive axle. It meshes with a fixed belt on the print run, which is the **belt lock**. The axle floats 0.5 mm on springs so the tire unloads there.
  - The **outboard** side of the tube stays clear for the brackets.
- **Brackets:**
  - Printed insulating saddles grip only the outboard part of the tube.
  - Hanger posts sit 1.9" outboard of the tube centre.
  - The v13 under-tube hanger feet are gone.
- **Power:**
  - 48 V DC through the EMT itself: left tube +, right tube −.
  - 2 graphite brushes per side, plus a battery buffer on each drone.
  - Feeder lugs at 6 places: overhead, C1, C3, step-up, print run and bay stub.
  - The copper strips are gone.
- **Heater:** a 24-zone nip IR heater about 39" wide. Only the zones over material switch on. Two nip preload springs give about 300 N.
- **Print run tilt:**
  - A 2×1×1/8" steel backing beam runs outboard of each tube.
  - The pivot is at the entry (back) and the screw and motor are at the exit (front).
  - A 1/2" EMT sleeve sits inside both tubes at the exit joint.
- **Store and lift:**
  - 4 staggered store screws: the front pair is short and starts higher.
  - The back lift screws are mirrored shorter, with long half nuts open to the outboard side.
- **Rig service station** (inside the black box):
  - Fixture with servo latches and spool drive dogs.
  - Purge chute and remnant bin, rotating brass brush, silicone wiper.
  - PEI test-line plate checked by a camera.
  - 2 master spools with encoders, cutters and level-wind guides.
  - Ready rack for 3 spare rigs.
- **Unchanged:** frame size, loop (33'0"), print run (2'2.8"), top depth 9'0.9".

## Build order (SolidCraft)
1. `python build_drone_v14.py <SolidCraft temp>`, then run `drone_v14.json`. This gives `EMT Drone v14.sc`.
2. `python build_full_v14.py <SolidCraft temp>`.
3. Run the batches in this order: `v14_Base.json`, then **`v14_parts_all.json`** (required), then `v14_all.json`. This gives `V14 Full Machine.sc` with the motion study "V14 Shelf Transfer".
4. `python gen_flow_v14.py` writes the flow and the rig swap keys (frames 102–155).

The models are saved in the SolidCraft temp folder. `EMT Drone v14 Truck Demo.sc` there has the exploded "Truck Lift" view.

## Checks run
- **Seven clash sweeps over the whole motion study.** They covered the shelf transfer, the rig swap, both bends, the columns and the print run. No real clashes were found:
  - 118 truck/track contacts are rolling contact. The largest is 11 mm³ (an idler on the faceted bend model).
  - The screw/nut overlaps are threads modelled as solid blocks.
  - One 1.19 mm³ nozzle/drum touch on Drone 1:20 after the swap. That is a calibration item (see the bug list).
- **Physics:** `physics_check_output.txt`.

---
Older versions: see `../v13/README.md` and earlier.
