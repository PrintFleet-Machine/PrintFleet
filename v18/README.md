# v18f: 5 kg spools at the back, right over the drone door (2026-12-08)

![v18f](V18f%20Full%20Machine.gif)

- **Files:** `V18f Full Machine.sc`, `V18f Base.sc`, `V18f Full Machine.gif`, `V18f Side View.gif`, `V18f Spools Over Door.png`, `V18f Door Close-up.png`, built by `build_full_v18f.py` (made from v18d by `patch_v18f.py`).
- **Spools:** the same 8 master spools of 5 kg (12" × 6.5"), outside the right wall as in v18d, but moved **all the way to the back** and stacked **directly over the drone door**.
  - 2 columns × 4 high, on 13.5" spacing. Each spool sits on a 30 mm axle that sticks out from a hanger. You load it from outside and spin on the knob, as in v18d.
  - The hangers hang from one top rail that runs from the C1 post to the back post. They **stop above the door**, so nothing reaches down into the door opening.
- **Heights:**
  - Door top is 1'7.5" (bay drone top + 1").
  - The lowest spool bottom is 1'10.8", **3.3" over the door**.
  - The top spool top is 6'4.1"; the top axle is at 5'10.1" (head height to load); the top rail is at 6'6.7".
- **Feed (short, no dangling lines):**
  - Each line leaves the **bottom** of its spool and heads straight back over its own guide pulley.
  - At the back post, a pulley column turns all 8 lines 90° into the box through a grommet strip.
  - The longest free line is about 1'10" (front column to the pulley column).
  - Inside the box, each PTFE tube runs in its own lane (across, down, then over to the refill comb), so no two tubes cross.
- **Size:** width is **6'3.5"** (same as v18d; core 5'5.8"), **accepted as is**. Depth and height are unchanged.
- **Interference check:** clean. The only contacts are planned ones:
  - The 8 lines and the grommet strip pass through the right rig-station panel, which needs a slot there.
  - 3 PTFE ends touch the refill comb where they plug in.
  - Nothing touches the door, the gate or the bay drone.
- **Kept as branches:** v18e (spools inside, under the black box) stays as an alternative. The drawer idea is parked.
- **Unchanged:** shelves, shelf store, service bay, drum scraper and the core flow.

![v18f side](V18f%20Side%20View.gif)

![v18f spools over door](V18f%20Spools%20Over%20Door.png)

![v18f door close-up](V18f%20Door%20Close-up.png)

# v18e: 5 kg spools moved inside, under the black box (2026-12-08)

![v18e](V18e%20Full%20Machine.gif)

- **Files:** `V18e Full Machine.sc`, `V18e Base.sc`, `V18e Full Machine.gif`, `V18e Side View.gif`, `V18e Spool Pocket.png`, built by `build_full_v18e.py` (made from v18d by `patch_v18e.py`).
- **Spools:** the same 8 master spools of 5 kg (12" × 6.5"), now in **one row inside the frame**. They sit in the empty pocket under the black box, behind the service bay.
  - They rest on a cradle of 2 long 30 mm rollers. No axles.
  - **Loading:** roll a spool in from the back. Dividers keep each spool in its slot.
  - **Feed:** each line comes off the top of its spool through a guide eyelet. Its PTFE tube runs under the box floor, rises at the right side into the rig station, and goes to the refill comb. The v18d pulley column and wall grommets are gone.
- **Heights:** spool bottom is 2.2" off the floor and spool top is 1'2.2". That is **26" lower** than the lowest v18d spool.
- **Size:** width is back to the core **5'5.8"** (v18d was 6'3.5"). Depth (7'11.8" floor, 8'9.4" top) and height are unchanged. The spools add no width, depth or height.
- **Drone pull-out:** the spools start about 2" behind the end of the bay drone (in depth), so the pull-out lane stays clear.
- **Interference check:** none of the new parts hit the machine except at planned spots: the 8 PTFE risers pass through the rig station floor (needs a slot or grommets there) and 3 tube ends touch the refill comb where they plug in.
- **Unchanged:** shelves, shelf store, service bay, drum scraper and the core flow.
- **Open:** the scraper is still shown retracted (not animated).

![v18e side](V18e%20Side%20View.gif)

![v18e spool pocket](V18e%20Spool%20Pocket.png)

# v18d: 5 kg spools outside the right wall + drum scraper (2026-12-08)

![v18d](V18d%20Full%20Machine.gif)

- **Files:** `V18d Full Machine.sc`, `V18d Base.sc`, `V18d Full Machine.gif`, `V18d Side View.gif`, `V18d Spools and Scraper.png`, built by `build_full_v18d.py` (made from v18c by `patch_v18d.py`).
- **Spools:** 8 master spools of 5 kg (12" × 6.5"), hung **outside** the right wall with their faces parallel to the wall.
  - 2 columns × 4 high, on 13.5" spacing (1.5" between spools). Each spool sits on a 30 mm axle that sticks straight out from a hanger.
  - **Loading:** hold the spool by its sides, slide it onto the axle from outside, and spin on the knob (retainer + drag brake).
  - **Stagger:** the front column sits 3/4" higher than the back column. Its filament runs back through the 1.5" gaps between the back spools, so no line touches another spool.
  - **Feed:** every spool unwinds clockwise (seen from outside), off the top, toward the back. Each line passes over its own guide pulley, which keeps it on one straight line.
  - **Pulley column:** all 8 lines reach one vertical column of 40 mm pulleys near the back post. Each pulley turns its line 90° in through a grommet strip in the wall. Inside, PTFE tubes run to the refill comb (now 8 guides + pinch-roller feed drives), then the encoders and cutters as before.
- **Heights:** the lowest spool's bottom is at 2'4"; the top spool's top is at 6'9.2". The bottom rail is at 2'1.6".
- **Drone pull-out:** nothing outside the wall sits below 25" between the C1 post and the back post. The drone still slides out of the bay sideways through the wall, and the gate still swings out. I checked this in the model: no bodies in that window.
- **In-box spool bay removed:** the v18c bay, door, cradles and drive rollers are gone. The black box's right panel is one piece again. Shelves, shelf store and service bay are unchanged.
- **Drum scraper:** a spring-steel blade sits under the drum of a drone parked in the bay. It runs the full drum length and stands 1.8" in front of the axle line.
  - It is shown down, 3/4" below the drum. Two lifts raise it 3/4" against the drum while the drone spins it. Scrapings fall into a tray that slides out the side.
  - **Bad-layer rule:** if a layer doesn't transfer, that drone skips printing, keeps circulating to the bay, gets scraped clean, and goes back into the loop. No rig change is needed.
- **Size:** width is **6'3.5"** to the axle tips (v18c 5'9.8", core 5'5.8"), so **+5.7"** over v18c. Depth and height are unchanged.
- **Open:**
  - The top spools are high (6'9" at the top) to lift a 12 lb spool onto. A step or a lift-assist arm may be needed.
  - The two top filament lines (5'4"–5'5" up) enter above the black box top. Their PTFE tubes drop through the box top beside the shelf store, clear of the shelves.

![v18d side](V18d%20Side%20View.gif)

![v18d spools and scraper](V18d%20Spools%20and%20Scraper.png)

# v18c Print Me: a person instead of the block, 1" layers (2026-12-08)

![v18c Print Me](V18c%20Print%20Me.gif)

- **Files:** `V18c Print Me.sc`, `V18c Print Me.gif`, `V18c Print Me Side.gif`, built by `pm_person.py`, `pm_build.py`, `pm_render.py` and `mkgif_pm.py`.
- **Same machine, same views:** the v18c frame, the 13 drones, their flow and both cameras are unchanged. Only the print changed.
- **The print:** a generic standing person, 5'10" (70") tall, in place of the 32" orange block.
  - It's sliced into **70 layers of 1"** each. Alternate layers are two shades of orange so you can see the slices.
- **Time-lapse:** one drone pass = one layer. After each pass the shelf drops 1". The GIF steps through all 70 layers, then holds on the finished figure.
- **Fits the lift:** with the person done, the shelf top sits 4.2" off the floor. At layer 1 the lift nuts are still below the lift's top stop.
- **Material:** the figure is about 70 L. Solid PLA would weigh about 87 kg. A hollow shell would weigh far less, but either way a full person is well beyond the 8 × 1 kg master spools.
- **Not real yet:** the figure is a stand-in built from ellipsoids. A photo or body scan plus a height would give a real likeness.

![v18c Print Me side](V18c%20Print%20Me%20Side.gif)

# v18c: master spools turned 90° into a side spool bay (2026-12-08)

![v18c](V18c%20Full%20Machine.gif)

- **Files:** `V18c Full Machine.sc`, `V18c Base.sc`, `V18c Full Machine.gif`, `V18c Side View.gif`, `V18c Spool Bay.png`, built by `build_full_v18c.py`.
- **The change:** the 8 master spools (1 kg) are turned 90°.
  - Their axles now run front to back, so each spool face is square to the side wall.
  - Filament leaves the inner edge of each spool and runs straight in to its encoder and cutter, with no twist.
- **Spool bay:** the spools stand out through the right wall of the black box into a bay with a hinged door. Spools are swapped from outside.
  - The layout is still 2 stacks × 4 high. Each spool sits on 2 driven rollers on a cradle.
  - Each stack has 2 posts on the outside.
  - The bay is 14" long × 3'2" tall, on the right side near the back. Its door sits 3" outside the frame posts.
- **Size:** the bay adds **4"** of width, to **5'9.8"** with the door handle (was 5'5.8"). Depth and height are unchanged.
- **Clearances:** no frame post or beam passes through the bay. The black box's right panel is split around the opening.
- **No longer open:**
  - Shelf transfers happen between prints, so the run is clear.
  - Bay entry and exit are scheduling. Only the printing drones and the next few to print have to keep moving smoothly.
- **Everything else** is as in v18b below.

![v18c spool bay](V18c%20Spool%20Bay.png)

![v18c side](V18c%20Side%20View.gif)

# v18b: v18 core + the optional items back where v17 had them (2026-12-08)

![v18b](V18b%20Full%20Machine.gif)

- **Files:** `V18b Full Machine.sc`, `V18b Base.sc`, `V18b Full Machine.gif`, `V18b Side View.gif`, built by `build_full_v18b.py` (+ `opt_v18b.txt`).
- **Core unchanged:** 13 drones nose to tail, 10.4" apart, 45° ramp in, 9.8" run-out, same flow study. Print time stays 13.4 h / 6.7 h.
- **Added back, in v17's places:**
  - **Fix-it attic** at the front top, on its own short EMT track, reached through the rotating corner (orange) at the front bend.
  - **Low service bay** under C1, with its switch (green) on C1, the bay gate and end stops, and a rig carrier.
  - **Black box** above the bay, with the rig service station (fixture, 8 master spools, purge chute, remnant bin, camera), a second rig carrier and the spare rig.
  - **Back shelf store:** 10 shelves on lead screws over the black box, with 3-stage telescoping transfer rails to the print area.
- **Size:** floor depth **7'11.8"** (core alone 5'11.2"), top depth **8'9.4"** with the attic. Height 7'11", width unchanged.
- **One core part moved:** the first overhead hanger moved off the rotating corner. A hanger now holds the corner bearing from the top beam, since v18 has no post there.
- **Checked:** the parked fix-it drone clears the attic beams (top 2336.7 mm vs beam 2373 mm).
- **Not animated:** the bay entry and exit, the corner turn and the shelf transfer.
- **Open:**
  - With drones nose to tail, a shelf transfer needs a gap through C1, C4 and the ramp.
  - The timing of a bay merge into the flow is not modeled.

![v18b side](V18b%20Side%20View.gif)

# v18 core machine: nose-to-tail printing (2026-12-08)

## Print time on v18, 13 drones (2026-12-08)
- **Script:** `print_time_v18.py`.
- **Same model as every earlier estimate:** the 6' body, 0.2 mm layers, 3 walls and 15 mm³/s per head. The solid person has 15% infill (15.4 kg). The hollow suit is walls only (3.1 kg).
- **Each drone:** 8 heads at 75% balance.
- **Speed is the press speed on the print run:** 50 mm/s is 2"/s and 100 mm/s is 3.9"/s.

| Method | Solid person, 50 / 100 mm/s | Hollow suit, 50 / 100 mm/s |
|---|---|---|
| One printer, same head | 230 h / 230 h | 47 h / 47 h |
| Old tower, 8 drones, stops every layer | 47 h / 37 h | 43 h / 28 h |
| v7 train, 20 drones, 1 head each | 17 h / 13 h | 14 h / 7.1 h |
| v17, 10 drones, 16" apart | 21 h / 10.3 h | 21 h / 10.3 h |
| **v18, 13 drones, nose to tail 10.4"** | **13.4 h / 6.7 h** | **13.4 h / 6.7 h** |

- **Speed-up of v18:**
  - vs v17: **1.54×** on everything (16" ÷ 10.4").
  - vs the old tower: 3.5× / 5.5× solid and 3.2× / 4.2× suit.
  - vs one printer: 17× / 34× solid and 3.5× / 7× suit.
- **What sets the speed:** the layer rhythm. A layer lands every 10.4" of press travel: every 5.3 s at 50 mm/s, every 2.6 s at 100 mm/s.
  - With 8 heads, a drone finishes even the biggest layer within its lap. So solid and hollow take the same time.
  - At 100 mm/s about 5% of the solid's layers come close to the limit, which costs under 0.1 h.
- **Travel speed this needs:** drones must average 4.4"/s off the print run at 50 mm/s press, and 8.7"/s at 100 mm/s. The run-out sprint peaks at 3.5× press speed. This is not measured yet.

### Do more drones make it faster?
Only when the press runs faster than 100 mm/s, and only for the solid. Below that, 13 drones already keep the run full. Extra drones would just queue.

| Solid person, 0.2 mm | 13 drones | 16 | 20 | 26 | floor | off-run travel needed |
|---|---|---|---|---|---|---|
| 50 mm/s | 13.4 h | 13.4 | 13.4 | 13.4 | 13.4 | 4.4"/s |
| 100 mm/s | 6.7 h | 6.7 | 6.7 | 6.7 | 6.7 | 8.7"/s |
| 150 mm/s | 5.0 h | 4.6 | 4.5 | 4.5 | 4.5 | 13"/s |
| 200 mm/s | 4.3 h | 3.8 | 3.5 | 3.4 | 3.4 | 17.5"/s |

- **Hollow suit:** 13 drones is already at the floor at every speed: 13.4 / 6.7 / 4.5 / 3.4 h.
- **0.3 mm layers** cut every floor by a third:
  - 50 mm/s: 8.9 h (solid and suit)
  - 100 mm/s: 4.5 h (solid needs 20 drones to reach it; 13 drones give 5.0 h)
  - 200 mm/s: 2.2 h (solid needs about 40 drones; 13 give 3.6 h)
- **What does speed it up:**
  - a faster press speed (the drum test sets this; the demo rig tops out at 61 mm/s today)
  - thicker layers
  - Extra columns only pay off once the press runs at 150 mm/s or more.
- **Shorter drones are ruled out (user, 2026-12-08).**
  - The drone is already about one drum long.
  - Going shorter means smaller drums, or belts. Belts would print on vertical sides and peel layers at a sharp bend.
  - Smaller drums mean more drones per layer, which multiplies cost.
- **Quality vs time:**
  - Slower, finer head work (lower flow, thinner lines) only needs more drones. The time stays the same while the press rhythm holds.
  - Thinner layers do cost time, because the layer count goes up. At 50 mm/s, 0.1 mm layers take about 27 h.

### Thicker layers and bigger nozzles (2026-12-08)
- **Script:** `print_time_layers_v18.py`. Same body and 13-drone train; line width is about 1.1× the nozzle, and each head is capped at its hotend's melt rate.
- **Hotend classes:** standard 15 mm³/s, high-flow (Volcano-class) 30, ultra-high-flow 50.
- **Why do it (user, 2026-12-08):** a 6' part gets sanded anyway, so bond strength and even layers matter more than visible steps. Big nozzles are an option on the same machine: a rig set per nozzle size. Standard 0.4 nozzles at 0.2 mm stay the base build.

| Layer / nozzle, hotend | Layers | 50 mm/s, 13 drones | 100 mm/s, 13 drones | 100 mm/s, floor | Drones to hit floor at 100 |
|---|---|---|---|---|---|
| 0.1 / 0.4, standard | 18,290 | 26.8 h | 13.4 h | 13.4 h | 13 |
| **0.2 / 0.4, standard (base)** | 9,145 | **13.4 h** | **6.7 h** | 6.7 h | 13 |
| 0.3 / 0.6, standard | 6,096 | 9.0 h | 5.1 h | 4.5 h | 18 |
| 0.3 / 0.6, high-flow | 6,096 | 8.9 h | 4.5 h | 4.5 h | 13 |
| 0.4 / 0.6, standard | 4,572 | 6.8 h | 4.4 h | 3.4 h | 22 |
| 0.4 / 0.6, high-flow | 4,572 | 6.7 h | 3.4 h | 3.4 h | 13 |
| 0.6 / 0.8, high-flow | 3,048 | 4.5 h | 2.6 h | 2.2 h | 19 |
| 0.6 / 0.8, ultra-high-flow | 3,048 | 4.5 h | 2.2 h | 2.2 h | 13 |
| 0.8 / 1.2, high-flow | 2,286 | 3.5 h | 2.4 h | 1.7 h | 26 |
| 0.8 / 1.2, ultra-high-flow | 2,286 | 3.4 h | 1.9 h | 1.7 h | 17 |

- Rows are the **solid person**. The **hollow suit** hits the floor with 13 drones in every row: 26.8 / 13.4 / 8.9 / 6.7 / 4.5 / 3.4 h at 50 mm/s, half that at 100.
- **At 50 mm/s, 13 drones are enough for every nozzle**, even standard hotends (0.8 / 1.2 on high-flow is 0.1 h over).
- **At 100 mm/s the hotend decides:** match the hotend to the layer and 13 drones still hit the floor; under-size it and the train spaces out. Extra queue columns (18–26 drones) win the time back, as the user expected.
- **Plastic and feed:**
  - Solid person: 15.4 kg at 0.2, 16.5 kg at 0.4, 19.8 kg at 0.8 (3 walls of a wider line are thicker: 0.05" → 0.08" → 0.15").
  - Suit: 3.1 → 4.4 → 8.4 kg for the same reason. Fewer walls with big nozzles would bring it back.
  - Fleet feed rate tops out about 10.6 kg/h (solid, 0.8 mm, 100 mm/s). Each drone carries 2 kg (8 × ¼ kg), about 2.5 h at that rate, longer than the 1.9 h print. The 40 kg master bay covers two solid prints.
- **Not modeled:** cooling. A thick layer holds more heat and the next one lands 2.6–5.3 s later. The steady-heat design wants warm layers, but too warm sags. This goes on the drum-test list, with 0.4 and 0.8 mm layers.

## Latest version: v18 core
- **GIFs:**
  - `V18 Core Machine.gif` (3.3 MB): 3/4 view.
  - `V18 Side View.gif` (1.3 MB): side view, front of the machine on the left.
- **CAD:** `V18 Full Machine.sc` (13 drones plus the "V18 Nose to Tail" motion study). `V18 Base.sc` is the frame and track only.
- **What it shows:** 13 drones run nose to tail, 10.4" apart on the print run. The print run never slows, by construction.
- **Built on necessity only.** The core has just what back-to-back printing needs:
  - clear space above and below the print area
  - a 45° ramp into the print run (teal in the GIF)
  - a flat run-out after it (green in the GIF)
  - the overhead return
  - 2 columns
  - the shelf lift
- **Left out for now (optional, to fit into the leftover space next):**
  - the shelf store
  - the fix-it drone and where it is stored
  - the service switch, bay and black box

## Exit change: flat run-out, not a 45° liftoff
- **Entry: 45° ramp, as planned.** It runs from the top of C4 down onto the print run. It works because a ramp drone's forward speed never drops below print speed, so it never closes on the tail of the drone ahead.
- **Exit: flat run-out, not a 45° liftoff.** My earlier test said a 45° liftoff clears. That test was wrong: it did not hold the overhead return at the frame top.
  - With the return pinned flush under the 7'11" top, a drone climbing a 45° exit passes under drones already on the return. The two only clear when they are 10.2" apart front to back, which needs about 45" of travel per slot. That does not fit.
- **Used instead: your other option.** The print run extends by a 9.8" flat run-out. The finished drone sprints away (up to 3.5× print speed) and then makes the normal front 180 up to the return.

## Sizes
| Item | v17 | v18 core |
|---|---|---|
| Frame height | 7'11" | 7'11" (same) |
| Max print height | 6'0.5" | 6'0.5" (same) |
| Shelf top at its lowest | 1.7" | 1.7" (same) |
| Core depth (post to post, outside) | about 4'8.3" | **5'11.2"** (+9.8" front, +5" back) |
| Width | 5'5.8" | 5'5.8" (same) |
| Print run | – | 2'1.8" |
| Loop length | – | 22'4.3" |
| Drones | 10 (max 14) | **13**, nose to tail |
| Drone spacing on the print run | queued | **10.4"** (body 9.7") |

- v18 depth is the core only. The optional items will add to it, or will fit into space the core leaves free.

## How the sizes were picked (sweeps)
The clearance check uses each drone inside a box with ½" of clearance all round.

| Change | Worst clearance | Result |
|---|---|---|
| Run-out 0" | −2.1" (−53.9 mm) | clash at the exit |
| Run-out 5.9" | −0.19" (−4.9 mm) | clash |
| **Run-out 9.8"** | OK | **used** |
| Entry ramp 0" | −1.4" (−34.7 mm) | clash at the entry |
| Entry ramp 2.4" | −1 mm | clash |
| **Entry ramp 4.7"** | OK | **used** |
| Column pitch 10.2" | −2.4 mm | clash in the bottom U |
| **Column pitch 10.4"** | OK | **used** |

- **13 drones:** the columns then run at 1.8× print speed with drones 18.3" apart. At 12 the columns would need 3.4×. At 11 it is impossible.
- **Throughput is the same for any count that keeps the run full:** one drone enters every 26 frames. 13 is the fewest that does it comfortably.
- **Clearances:**
  - About 5 mm beyond the ½" box everywhere, except one pair.
  - The overhead drone over the print-run drone has 1.35 mm, by design. This is the fixed ¼" gap from v17.
- **Loop check:** the loop closes to 0.002 mm.

## Not checked yet
- In CAD, the lift screws and hangers against the ramp drones. On paper they are clear: the lift screws sit outside the drones' sideways range, and the hangers are 1.4" clear of the overhead tube.
- The grip joints (truck turn) report "not grounded" when they are set before the travel joints exist. The study drives them afterwards, the same as in v17.

## Feasibility (gated)
- **Drum test passes:** the drum proof of concept is still the gate. v18 does not change it.
- **If it passes:** v18 adds 2 fixable risks, listed separately and not multiplied in:
  - the drive belt and pinion through two 45° bends at the ramp
  - the 3.5× sprint on the run-out, reached within 4.7" of travel; the truck motor torque for it is not sized yet

## Files and how to run
| File | What it does |
|---|---|
| `v18_geo.py` | track geometry and pieces; env overrides `V18_EXT`, `V18_RAMP`, `V18_PAWAY` |
| `flow_core_v18.py` | speed profile and clash check |
| `gen_flow_v18.py` | drones, joints and motion study |
| `build_full_v18.py` | frame, track, tilt and lift; writes `v18_Base.json` and `v18_all.json` |

1. `python gen_flow_v18.py "<temp dir>" N=13 M=9`
2. `python build_full_v18.py "<temp dir>"`
3. In SolidCraft, batch `v18_Base.json`, then `v18_all.json`.
