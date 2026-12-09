# Mini test loop (2026-12-07)

## Latest: stepped test plan, 5 build-on steps (2026-12-08, 2D drawings only)
See `Stepped Test Plan.md` and `drawings/Stepped Test - All Steps.png` (one PNG per step too).
Every step bolts onto the one before; the frame, shelf, drum and drone from step 1 stay to the end.

| Step | Proves | Adds | Total |
|---|---|---|---|
| 1 | Layer transfer (straight track, 1 drone, 1 head, tether, used Ender 3 donor) | $940 | $940 |
| 2 | Strength + support (2nd head, 48 V heat, chill, sensors, pull tester) | $685 | $1,625 |
| 3 | The loop (bends, columns, top run, 2-pole power rail; tether off) | $160 | $1,785 |
| 4 | Heavy heads, thick layers | $435 | $2,220 |
| 5 | Drones 2 and 3, nose to tail | $490 each | $3,200 |

About $3,680 with a 15% first-build margin.

**Power change (2026-12-08):** drones no longer take power from brushes on the EMT tubes. A 2-pole rail (+48 V and return, copper strips in a printed carrier beside the right tube) and one collector shoe per drone carry it; the tubes are only earth-bonded. Sections below written before this still say brushes/tubes.

## Update 2026-12-08: heavy heads and train options (docs only, not modeled)
- **Heavy head pair (+$435):** 2 ultra-high-flow hot ends with 1.2 mm nozzles on a swappable carriage plate. Tests melt rate, 0.4–0.8 mm layer bond, and sag (tests #20–#23).
- **Train options:** 2nd drone (+$490) tests the drone-to-drone hand-off; 3rd drone (+$490) tests a steady train (#24, #25). No entry ramp: with no queue, drones come off the normal bends with a wider gap than v18's 10.4"; the loop stays as it is.
- **Totals:** 1 drone $1,790 → with heavy heads $2,225 → 2 drones $2,715 → 3 drones $3,205. Everything with the pull tester and 15% margin is about $3,850.
- Details: `Demo Loop Parts List.md` (sections 2i, 5) and `Demo Loop Test Plan (draft).md`.

## Latest model: demo loop test rig (2026-12-07)
- **GIFs:** `Demo Loop.gif` (1.7 MB) and `Demo Loop Side View.gif` (0.6 MB). 1 drone goes round the loop.
- The mini loop turned into a rig that measures every open "if". Same frame, no growth.
- **Centrepiece: measured, adjustable down-force at the nip.**
  - The 2 Z screws push the bed through 4 die springs on guide pins (about 340 lb/in total).
  - 4 load cells under the bed read total force, left/right and entry/exit balance.
  - Force mode (hold a set force, 4.5–72 lbf) or gap mode (hard stop, fixed layer thickness).
  - Z travel about 5.0".
- 48 V copper bus bars on the apply run, with a spring shoe on the drone, feed the nip heater (up to about 1.5 kW).
- Chill roller and air knife after the nip, drum camera, IR sensors, drum encoder.
- Head mount with 25° and 55° detents.
- Steel backing angles on the apply-run tubes.
- Separate bench tool: `Demo Pull Tester.sc` (pulls printed test bars apart to measure layer bond).
- Plan, test order and costs: `Demo Loop Test Plan (draft).md`. Added cost about $770 (+$140 for the tester); full list in `Demo Loop Parts List.md`.
- Files: `Demo Loop.sc`, `Demo Loop Anim.sc` (study "Demo Loop"), `Demo Anim Frame.sc`, `Demo Drone Body/Trucks/Head.sc`. Built by `build_demo.py` and `build_demo_anim.py`.

## Previous version: belt drive v2 (2026-12-07)
- **GIF:** `Mini Loop.gif` (0.5 MB), rebuilt for the belt drive.
- The hang axle goes through the drum on the tube centre line. The drone no longer shifts between runs or hangs low.
- 3-wheel truck kept: pinion plus grooved top and bottom idlers. The truck turns in place about the axle.
- A GT2 belt runs the full loop, on a strip clipped to the tube's inboard side. The printed 3" bends carry the belt channel.
- Registration works all round the loop, so the separate belt lock is gone.
- **Both spools on the RIGHT axle end** (service side). The truck drive motor is on the LEFT end.
- Built by `build_mini.py` and `build_mini_anim.py` (same commands as below).

## Previous version (v1, shaft off the tube)
- **GIF:** `Mini Loop.gif` (2026-12-07, 0.9 MB, 7 s loop).
  - 2 drones go round the loop, half a lap apart.
  - The heads print on the drum everywhere except the bottom (apply) run, including the columns and bends.
  - The drone body hangs level (gondola). The trucks turn with the track.
  - The plywood shear panels are hidden in the animation only. They stay in the real build.
  - Files:
    - `Mini Loop Anim.sc`: the assembly, with the study "Mini Loop".
    - `Mini Anim Frame.sc`, `Mini Anim Drone Body/Trucks/Head.sc`: its parts.
    - Built by `python build_mini_anim.py "<SolidCraft temp dir>"`.
  - On the columns the drone sticks out past the frame: about 5" at the front and 8" at the back. It hits nothing, but keep that space clear on the bench.
- **Stills** in `renders/`:
  - `mini_three_quarter.png`: the whole rig.
  - `mini_drone.png`: a close-up from above.
  - `mini_side.png`: a side view.
- **Price:** `Parts List and Cost.md`.
  - About $1,020 for 1 drone and $1,450 for 2 (3" bends are 3D printed).
  - The frame is about $160 of 2x4 and plywood.
  - The file also covers the support-material options and the test plan.
- **CAD:**
  - `Mini Test Loop.sc`: frame, track, Z stage and drone A.
  - `Mini Drone B.sc`: drone B.
  - `Mini Test Loop Assembly.sc`: both, with a slider joint "Drone B along top run".
- **Build script:** `python build_mini.py "<SolidCraft temp dir>"` writes `mini_frame.json` and `mini_droneB.json`.

## What it is
A cut-down v14 that tests every risky idea at about 1/7 of the cost of the 5-drone prototype:
- **print while moving**
- carrying the layer around a loop with columns and 3" bends
- applying it with heat and pressure
- 24 V power through the EMT
- Wi-Fi control
- the belt lock

It sits on a bench: **2'6.9" wide × 4'3.7" deep × 3'0.7" tall**.

## Key sizes

| | |
|---|---|
| Track | 3/4" EMT, 2 tubes 1'10.8" apart, one closed loop 10'0.4" long per tube |
| Loop shape | front column up, top (print) run, back column down, bottom (apply) run; 3" bends |
| Top (print) run | 3'5.7" up (tube centre) |
| Bottom (apply) run | 2'2.0" up (tube centre) |
| Drum | 7.6" OD (same as v14) × 8.7" long, so an 8" print width |
| Drone | 2 hotends (build and support), ESP32 board, 6-zone nip heater, 3-wheel trucks as in v14 |
| Shelf | Ender-type 235 mm heated bed with an 8"×8" PEI surface, on a Z stage with 2 T8×2 self-locking screws |
| Nip height | 1'0.1" (drum bottom on the apply run = the highest part top) |
| Z travel | 6.2" |
| Power | 24 V, 600 W supply. Left tube +, right tube −. Graphite brushes and a small buffer on each drone |

**Two drones pass each other.** While drone A is applying, drone B can sit on the top run and print over it:
- drone B's lowest point is 790 mm (2'7.1")
- drone A's truck top is 694 mm (2'3.3")
- so there is 3.8" of clearance.

## What it proves (the gates, in order)
1. **Drum transfer** (the v14 gate):
   - the layer stays on the drum for the trip around the loop
   - at least 95% releases onto the part
   - the bond is at least 50% of normal FDM strength
   - it holds ±0.1 mm over 10 layers
2. **Print while moving:** the heads print on the drum while the drone runs back and forth on the top run. Compare this with printing while parked.
3. **Loop:** the trucks climb the columns and pass the 3" bends with the layer on board. The brushes keep power through the bends (the buffer covers any gaps).
4. **Registration:** the belt lock on the apply run puts each layer within 0.1 mm of the one before.
5. **Support:** see the test plan in `Parts List and Cost.md`.
6. **Two drones** (optional): passing, queueing and Wi-Fi job hand-off.

**If gate 1 fails, stop and rethink the layer-transfer idea before spending more.** If it passes, the full v14 design is worth pitching.

## Checks run in SolidCraft (interference)
- **Nothing touches between the two drones.**
- No drone touches the frame other than its brushes on the EMT. Those overlap about 34 mm³, which is the preload.
- The drive tires don't overlap the tubes.
- **Fixed during the build:**
  - The MOSFET board was inside the drum. It moved outside the drum.
  - The drive bracket hit a side bar.
  - The drum belt and motor pulley went through the bracket. The bracket is now two bars with the belt running between them.
- **Overlaps left on purpose** (normal for this kind of model):
  - axles in drums, pulleys and bearings
  - the shaft in hubs and bevels
  - saddles on the tubes
  - the faceted bend segments
  - Z screws in nuts
  - belts on pulleys
  - the nozzle in its heater block

## Frame choice
2x4s with a 3/4" plywood deck and 1/2" plywood shear panels:
- very stiff for the money
- easy to change
- about the same cost as an EMT frame with printed corners, which is much more flexible

Details are in the parts list.

---
Full machine: see `../v14/README.md`. Whole-project summary for another AI: `../Project Brief for AI.md`.
