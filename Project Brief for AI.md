# 3D Print Fleet: project brief for another AI (2026-12-07)

This is a summary for an AI model that is new to the project. It should be enough to judge the current design and to propose **competing designs**. All sizes are in feet and inches unless they are small (mm).

---

## 1. The goal in one paragraph
The goal is a garage-size 3D printer that prints large parts (up to about 24" × 24" footprint, several feet tall) much faster than a single printer can, using many cheap print heads at once, and that runs unattended for long stretches.

The owner's plan:
1. Design the whole machine in CAD.
2. Build only a cheap proof of concept.
3. Pitch the design to a maker/YouTuber-engineer to build the full machine.

Price matters a great deal, and the build must suit DIY makers: no laser cutting, commodity parts, 3D-printed parts, EMT conduit, wood or extrusion.

## 2. The core idea (what makes it different)
**Offset printing for FDM:**
- Many **drones** ride around a closed track loop.
- Each drone carries a **drum**: a turned aluminum tube, 7.6" OD, with a PEI/Kapton skin.
- Each drone also carries 2 print heads (build and support) and 2 spools.
- **The heads print one layer onto the drum while the drone travels and waits in the queue.** This is the key point: printing happens in parallel, in transit.
- At the **print run** (the apply section), the drone rolls its drum across the part. A zoned IR heater and nip pressure (~300 N) heat and press the layer, and transfer it from the drum onto the top of the part.
- Many drones take turns, so the part grows by one layer per drone pass.
- Throughput scales with the number of drones. The print run is the only shared bottleneck.

**Rules the owner has set (treat as requirements unless a competing design argues clearly against them):**
- The heads stay on the drone and print during travel. Moving the heads to a fixed station printing straight onto the part was rejected: "it would make the concept pointless".
- Nothing stops the line while printing. Never require emptying drones out of a section of the loop.
- Drones hang from one pivot above their centre of gravity, so they self-level like a gondola through every bend.
- Price matters most. The build must suit DIY makers: no laser cutting; EMT conduit, 2x4/plywood or V-slot, and printed parts.
- Sizes in imperial units.

## 3a. Newest: v16b 8-head rig, 10 drones, rig swap back (2026-12-07)
- The print rig is **final, never remodel**: 4 rails at ±25°/±55°, 2 heads per rail (8 heads), and 8 spools of ¼ kg on the right end. Spools are loaded per job so they all run out together. Any head can print any material.
- There are 10 print drones on the loop plus 1 in the service bay (v16b; the first v16 had 8). The frame did not change. The drum is 7.6" across and 32.7" long; the loop is 19'6.5".
- The frame is 7'9.4" tall, 6'2.5" deep at the floor, 7'6.8" deep at the top, and 5'5.8" wide.
- Heating and cooling: a 24-zone wedge heater, a chill roller, an air knife, and load cells on the backing beam.
- The rig swap is back: 2 rig carriers, a spare rig, a station fixture, 2 ready racks, and 8 master spools that refill the rig. See `v16/README.md`.
- v16b flow: after its rig swap (~5 s) the serviced drone drives out of the bay and merges into the loop, and the next drone switches in. Drones may queue and wait (in the down column); only the print run must never slow down.

## 3b. Previous: v15 belt drive (2026-12-07)
- The hang axle goes through the drum on the tube line; the 3-wheel trucks turn in place.
- The drive is a pinion on the axle tip, on a belt that runs the full track. Both spools are on the right; the motor is on the left.
- The frame is now 7'8.9" tall, 7'5.1" deep at the floor and 8'8.9" deep at the top. It holds 20 drones (v14: 19).
- The overhead return barely shrank. See `v15/README.md`.
- The mini test loop uses the same drive (GT2 belt).

## 3. Previous full design (v14)
- **Frame:**
  - width 5'5.8", height 7'11"
  - floor depth 7'11.3", top depth 9'0.9"
- **Track:**
  - two 3/4" EMT tubes, one per side, forming a single closed loop about 33' long
  - 3" bends (3D-printed corners in the mini; a roller jig was the v14 plan)
  - parts of the loop: queue columns (C1–C4), a front up column, an overhead return and a print run 2'2.8" long
- **Drone:**
  - one cross shaft that is both the hanging pivot and the drive axle
  - a **3-wheel truck** on each tube: a urethane drive tire on the inboard face (driven through a bevel gear), and idlers on top and bottom; the outboard face is left clear for brackets
  - an ESP32 with Wi-Fi
  - weight 4–6 kg empty
- **Power:**
  - 48 V DC through the EMT tubes themselves (left +, right −)
  - graphite brushes, and a battery buffer on each drone
- **Registration:** on the print run, a fixed GT2 belt (teeth out) meshes with a pulley on each drone's drive shaft. This **belt lock** gives every drone the same position reference.
- **Print run:**
  - a steel backing beam
  - it **tilts** (pivot at the entry, screw at the exit) so a train of drones can print back to back on a slightly downhill run
  - a 24-zone nip heater: only the zones over material switch on
- **Shelves:**
  - 24"×24", carried on lead-screw lifts (T8×2, self-locking)
  - finished shelves are moved by telescoping rails to a store at the back (4 staggered screws)
  - the operator removes parts at the front
- **Service bay:**
  - low, at the front
  - a "black box" automated station swaps a drone's whole **print rig** (heads, spools, rails) in ≤10 s, using 2 rig-carrier drones
  - spent rigs are refilled and cleaned off-line
- **Fix-it drone:** a small drone without a drum. It prints straight onto the part like a gantry printer, to patch bad layers.
- **Cost (rough):**
  - 5-drone prototype: about $7.2k
  - full machine (20 drones): about $18.9k
- **Model files:** CAD in SolidCraft, under `3D Print Fleet/v14/`. Read its `README.md`, `Feasibility Report.md` and `Rough Parts List and Cost.md`.

### Throughput figures used
- 0.4 mm nozzle, 0.2 mm layers, about 12–15 mm³/s per hotend.
- A 24"×24" layer at 25% fill takes about 12.5 min per drone.
- With 19 drones, about 0.72"/h of height (about 2 kg/h of PLA at full flow).

## 4. Feasibility (gated odds)

**Gate 1: does drum-to-part layer transfer work at all?** This is the one real unknown. The odds that the transfer bonds and releases cleanly in a bench test are about 30–40%. The bench test asks:
- Does a printed layer stay on the drum for about 12 minutes?
- Does at least 95% of it release onto the part?
- Is the bond at least 50% as strong as normal FDM layer adhesion?
- Does registration stay within ±0.1 mm over 10 layers?

Its sub-risks:
- re-melting a cold layer evenly through its thickness in a short nip
- thin features and isolated dots peeling off
- the drum skin wearing out
- accuracy over many layers: the ±0.1 mm part is about 15–20% likely on the first try

**Gate 2: once the transfer works, does the machine work?** The moving machinery (trucks, bends, columns, lifts, rig swap) is about 70% likely after normal iteration. Power through the EMT is about 75%.

**Known fixes** (engineering items, not counted in the odds):
- runout of the turned drum
- a jig for the 3" bends
- brush current at the heater peak
- self-locking tilt screws
- sag of the backing beam
- probing the nozzle gap after a swap
- jumpers across the EMT couplings

## 5. Next step: the mini test loop (modeled 2026-12-07)
- One EMT loop (10'0.4" per tube): up one column, across the top (print run), down the other column, then the bottom (apply) run over a motorized Z shelf.
- An 8"-wide drum with the real 7.6" diameter.
- 1–2 drones, 24 V power through the tubes.
- A frame of 2x4s and plywood, 2'6.9" × 4'3.7" × 3'0.7" (tall).
- Cost: about $1,020 for 1 drone, about $1,450 for 2. The 3" bends are 3D-printed corners, not bent tube.
- It tests gate 1 first, then printing while moving, the bends, power, the belt lock and support material.
- Files: `3D Print Fleet/Mini Test Loop/` (`README.md`, `Parts List and Cost.md`).
- **Demo loop (modeled 2026-12-07):** the mini made into a test rig, same frame. Spring stack + 4 load cells set and measure nip force (4.5–72 lbf, force or gap mode), a 48 V bus bar feeds the heater, chill roller, cameras, IR, encoder, 25°/55° head mount, and a separate pull tester. About $1,790 for 1 drone (`Demo Loop Parts List.md`). See `Demo Loop Test Plan (draft).md`.

**Support material** is open:
- reusable (same material, regrind with a future grinder/extruder), or
- dissolvable (PVA/BVOH in water, HIPS in limonene), which enables print-in-place gears and joints

Testing decides how much support is needed and where. A layer arrives already solid, so overhang rules may differ from a normal printer.

## 6. How the design got here (main turns)
| Version | Main change |
|---|---|
| v1–v5 | Conveyor-tower ideas. Drones pulled by chains/belts. Up to about 20 ft long. |
| v6 | Kinematic storyboard: 600×600 mm bed, walkway, rewind refill. |
| v7 | "Real mechanisms": drones lose their own drive (chains, timing screw, racks). Then **self-driving drones on a passive EMT track** (2026-12-03). |
| v8–v9 | Overhead return, zigzag queue columns, attic shelves. |
| v10–v12 | Low service bay with a rig swap, a fix-it drone, a back shelf store, front posts removed. |
| v13 | Shelf transfer animated. Drones queue in the columns during a transfer. |
| v14 | Real 3-wheel trucks, 48 V through the EMT, the zoned heater, the tilt, the rig station. |

Rejected along the way (reconsider only with a strong reason):
- heads on a shared shuttle
- rewind refill (too slow and synchronous)
- on-edge shelf racks
- drone actuators to sync the drum
- pausing printing in bends

## 7. What a competing-design chat should do
Judge alternatives against the same goal: a large build volume, high throughput, a DIY build, low cost and unattended runs. Give each alternative gated odds (what single test decides it) instead of one multiplied number.

**Directions worth considering:**
1. **Print farm with automation.** Many cheap printers with plate ejection or a belt-printer handoff. It is proven tech, but the part size is limited to one printer's bed. Can large parts be split into printed segments and joined?
2. **Multi-head gantry.** One large bed with 4–16 independent heads on shared or separate gantries (IDEX/MIDEX style, or toolheads on one beam), printing different regions of the same layer. No layer transfer is needed.
3. **Belt printer.** An endless Z, with several heads in a row along the belt.
4. **Fixed stations printing onto flexible spring-steel sheets.** The sheets are carried to a single shared nip. It is the same transfer risk with simpler moving parts, and it was looked at in v7.
5. **Pellet extruder** on a large gantry (much higher flow per head, cheap material). Fits the owner's grinder/extruder plan.
6. **Robot arm(s)** on a rail, or a cable robot.
7. **Hybrids:** keep the drum-fleet idea but change the transport, for example a rotary carousel instead of a vertical loop.

**For each direction, compare:**
- cost for about the same throughput (kg/h, or height per hour over 24"×24")
- largest part
- unattended run time and failure handling
- DIY difficulty
- the single biggest unknown and the cheapest test for it

**Inputs the owner cares about:**
- printing armor-scale parts with moving joints (support material matters)
- a planned filament grinder/extruder, so reusable scrap is a plus
- a garage-size machine about 8' tall
- a clear, honest pitch

---
**File map:** `3D Print Fleet/` contains one folder per version (`v6`…`v14`) and `Mini Test Loop/`. The newest docs are in `v14/` and `Mini Test Loop/`. CAD is in SolidCraft (`.sc`), with Python build scripts.
