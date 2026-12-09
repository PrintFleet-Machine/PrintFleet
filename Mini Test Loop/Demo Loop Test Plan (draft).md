# Demo loop: test rig plan (2026-12-07, modeled)

**Modeled 2026-12-07:** `Demo Loop.sc` (the rig), `Demo Pull Tester.sc` (bench tool), `Demo Loop Anim.sc` (study "Demo Loop", 1 drone). GIFs: `Demo Loop.gif`, `Demo Loop Side View.gif`. Built by `build_demo.py` and `build_demo_anim.py`. The frame is unchanged from the mini.

**Changes found while modeling:**
- Z travel is about **5.0"** (not 6.2"): the spring stack and load cells take height under the bed.
- The 4 load cells sit about 2.8" in from the bed's front and back edges, inboard of the spring guide pins (the pins hit them at the corners).
- The head cooling fan is a 4010 (40 mm) to keep the drone top low.
- The 25°/55° detent plates are small discs on the head-carriage side faces, clear of the rig rail.
- Clash check: no clashes left (only intended contacts: screws in the carriage, pins in the floating plate, clips on tubes, brushes on rails).

The demo loop is the mini test loop (1 drone to start), with sensors and adjusters added so that every open "if" gets measured, not guessed. **The frame does not grow.** Everything below fits on the existing loop, the drone or the bench.

---

## 1. The centrepiece: the nip-force, heat and speed rig

### 1a. What force to test
- v14/v16 planned about 300 N on a 32.7" drum, which is about **9.2 N (2.1 lbf) per inch of drum**.
- The same line load on the mini's 8.7" drum is about **80 N (18 lbf)**.
- Test range: **20–320 N (4.5–72 lbf)**, from ¼× to 4× the planned load. Higher pressure is the A1 strength idea, so the top of the range matters.

### 1b. How force is set: Z screws push the shelf through a spring stack
- Today the 2 T8×2 Z screws lift the shelf directly, so the shelf is rigid. With a rigid shelf the force would jump wildly with 0.05 mm of drum runout.
- **New:** a spring stack between the Z carriage and the bed: 4 die springs on guide pins, about **340 lb/in total (60 N/mm)**.
  - 320 N needs about 5.3 mm (0.21") of compression.
  - One microstep of the T8×2 screw is 0.000625 mm, so the force can be set to about 0.04 N.
  - 0.05 mm of drum runout changes the force by only about 3 N (4% at 80 N). The springs let the shelf follow the drum.
- **Two modes, both tested:**
  - **Force mode** (springs live): the firmware drives the screws until the load cells read the target force, then holds it through the pass.
  - **Gap mode** (a hard stop screwed down): the shelf is locked at a fixed height and the layer is squeezed to an exact thickness.
  - Which one gives better layers is itself an open "if".
- The 2 screws can be driven apart, so the left/right force balance can be trimmed.

### 1c. How force is measured
- **4 load cells**, one under each corner of the bed (20 kg bar cells, 2 HX711 boards).
- Together they give:
  - total force
  - left/right split: drum skew, or a sagging tube
  - entry/exit split as the drum rolls across: runout and evenness along the pass
- **Calibration with dead weights:** 5, 10, 25 and 50 lb on the bed before every test day.

### 1d. Backing for the apply run (a bug found while planning)
- **Corrected after modeling:** the tube is held by saddles about 15" (390 mm) apart, not a full 3' span. A bare ¾" EMT tube between saddles sags about **0.04 mm at 80 N** and about **0.15 mm at 320 N**. Fine at the planned load, but past the ±0.1 mm limit at the top of the force range.
- The backing angle below is still wanted for the high-force tests (it is in the model).
- **Fix:** a steel angle (1½" × 1½" × ⅛") along the **outboard** face of each tube on the apply run, clipped to the tube every 4". The outboard face is already kept clear for brackets, so the trucks are untouched.
- The test also measures what is left: a dial indicator on the tube at mid-span under full force.

### 1e. Heat
- The 6-zone nip heater stays. Each zone gets a thermocouple, and **2 IR sensors** look at:
  - the joint just before the nip
  - the drum skin just after it
- Heater power follows pass speed (A2), set as energy per square inch, not watts.
- **Power problem found while planning:**
  - A full A3 wedge on the mini (0.8" × 8" at 190–260 W/in²) is **1.2–1.7 kW**.
  - The 24 V 600 W supply can give the heater only about 450 W, which caps the pass speed at about 0.4–0.6 in/s. A10 asks for up to 2.4 in/s.
- **Fix (recommended):**
  - a separate **48 V 1,500 W supply** feeding a short copper bus-bar pair along the apply run only
  - a spring shoe on the drone picks it up there
  - this also directly tests the v14 "brush current at the heater peak" item, at about 31 A
- **Cooling:** a small chill roller (1" aluminium tube, water-cooled) rides the print after the nip, with a printed air knife behind it, as in v16. Both can be switched on or off as test variables.

### 1f. Speed
- The drone's own drive sets the pass speed: **0.4–2.4 in/s**.
- An encoder on the drum (AS5600) checks the drum against the belt position, so slip is caught.

### 1g. The test matrix ("the perfect balance")
- **Variables:** force × speed × heat energy × chill on/off, per material pair.
- **Round 1, screening:** about 16 runs (a fractional design across 4 forces, 3 speeds and 3 heat levels), single layers. Score each run on:
  - release %
  - squeeze-out at the edges
  - layer thickness
- **Round 2, zoom in:** around the best 2–3 settings, 10-layer stacks: registration and height accuracy.
- **Round 3, strength:** coupon plates at the best setting, cut into Type V tensile bars (Z direction and in-plane). Compare them with bars from a normal printer and the same spool.
- **Output:** a recipe per material (force, speed, heat energy, chill), saved in the drone firmware.

---

## 2. Every other "if", and what tests it

| # | The "if" | Test feature on the demo loop | Pass mark |
|---|---|---|---|
| 1 | The layer stays on the drum for the queue time | Hold timer: park 0, 2, 5, 12, 20 min before applying. Camera on the drum. | Holds ≥12 min |
| 2 | The layer releases cleanly | ESP32-CAM looks at the drum after each pass; image diff counts what stayed behind | ≥95% |
| 3 | The bond is strong | Coupons + pull tester (section 1g) | ≥90% of normal between-layer strength (target ≥100%) |
| 4 | Registration | Drum encoder + belt position + printed fiducials, measured with a camera and calipers | ±0.1 mm over 10 layers |
| 5 | Small isolated features release | A test pattern with dots, thin lines and text | All release |
| 6 | Edge squeeze-out, with and without the support ring | Same pattern, ring on/off, measured | Ring keeps edges within 0.1 mm |
| 7 | Drum skin: Kapton or PEI, and wear | Swappable sleeves; pass counter; camera on the skin | Pick one; wear life logged |
| 8 | Drum runout | Dial indicator on a fixed arm, drum turned by hand | <0.05 mm |
| 9 | Printing while moving | Accelerometer on the rig; same layer printed parked and moving | No visible difference |
| 10 | Printing through the columns and bends | Accelerometer + layer check after a full lap | No visible difference |
| 11 | Head angles from the v16 rig | Adjustable head mount with detents at 25° and 55° (the v16 rail angles), so both are tried | Both print cleanly |
| 12 | Nozzle-to-drum gap | Inductive probe per head maps the drum before each job | Gap held to ±0.02 mm |
| 13 | Belt drive through the 3" printed bends | Encoder vs commanded position over 100 laps | No skipped teeth |
| 14 | Power through the 2-pole rail (changed 2026-12-08; was the tubes) | INA226 logs voltage and current; dropouts counted, especially at the bends | No resets; buffer covers gaps |
| 15 | Heater peak current | Bus-bar shoe current logged at full heat (section 1e) | Shoe stays under its temperature limit |
| 16 | Backing sag | Dial indicator at mid-span under full force (section 1d) | <0.05 mm |
| 17 | Support material | ABS + HIPS, then PLA + BVOH: do both transfer at the same settings? Zoned heater for break-away support | An overlapping window exists |
| 18 | Wi-Fi control and logging | Every run streams to the laptop | No lost runs |
| 19 | Two drones passing (optional, 2nd drone) | Drone B prints on the top run while A applies | 3.8" clearance kept; no lost layers |
| 20 | **High-flow melt rate** (heavy heads, added 2026-12-08) | Extrude into air at rising feed rates; weigh each 30 s sample on the jeweler's scale; watch for grinding | Holds ≥ 30 mm³/s (Volcano) or ≥ 45 mm³/s (ultra-high-flow) with < 5% shortfall |
| 21 | **Thick layers bond** (1.2 nozzle) | 0.4, 0.6, 0.8 mm layers through the nip at the best Gate 1 recipe, retuned for heat and force; coupons on the pull tester | Same bond as 0.2 mm layers (≥ 90%); thickness even to ±0.05 mm |
| 22 | **Thick layers don't sag** | 10-layer stacks at 0.8 mm with the next layer 5.3 s and 2.6 s later (timed back-and-forth on the apply run); IR on each layer | Height within ±0.1 mm; no slumped edges |
| 23 | **Fine layers on the standard pair** | 0.1 mm layers with the 0.4 nozzle | Releases and bonds like 0.2 mm |
| 24 | **Drone-to-drone hand-off** (option, 2 drones) | Drone B comes off the bend and follows A down the apply run, laying the next layer on A's; encoder and camera check alignment | Layers from A and B line up to ±0.1 mm; no contact |
| 25 | **Steady train** (option, 3 drones) | 3 drones lap continuously, each joining before the one ahead finishes; sprint off the run and climb back measured | 50 layers with no stop; off-run speed logged against the 4.4"/s v18 needs |

---

## 3. Data and control
- **Base controller:** an ESP32 on the bench runs the Z screws, the 4 load cells, the chill pump and the bus-bar supply.
- **Drone:** its ESP32 adds the drum encoder, accelerometer, INA226, IR sensors and thermocouples.
- **Laptop:** a Python "recipe runner" sends each run's settings, then logs everything to one CSV per run, with camera stills. It plots force, speed and heat against release % and strength.

---

## 4. Test order (stop rule after phase 1)
1. **Bench checks, no printing:** load-cell calibration with weights, backing sag, drum runout, nozzle-gap map.
2. **Gate 1, the transfer itself:** matrix rounds 1–3 with the drone driving only on the apply run, printing parked. **If it fails here, stop and rethink before spending more.**
3. **Holding time** (#1).
4. **Printing while moving**, then a full lap through the columns and bends (#9, #10, #13).
5. **Support pair** and squeeze-out (#6, #17).
6. **Heavy heads** (#20–#23): melt rate on the bench first, then thick layers through the nip. Swap the standard pair back in for #23.
7. **Second drone** (optional; #19, #24).
8. **Third drone** (optional; #25, the true v18 rhythm).

**Note (2026-12-08): no entry ramp on the demo.** With no queue, drones come off the 3" bends with a wider gap than v18's 10.4". The run fits 2 drones with clearance, and the next drone joins before the one ahead finishes. The exact 10.4" spacing and the 45° ramp are proven on the full machine, not here.

---

## 5. Added cost (rough)

| Item | Cost |
|---|---|
| 4 load cells + 2 HX711 | $25 |
| Spring stack: 4 die springs, guide pins, hard stop | $30 |
| Steel backing angles + clips (apply run) | $45 |
| 2 IR sensors, 6 thermocouples + amps | $60 |
| Drum encoder, accelerometer, INA226 | $30 |
| 2 ESP32-CAM | $25 |
| Chill roller, pump, small radiator, air knife + blower | $90 |
| Drum skin sleeves (Kapton, PEI 0.2 mm) | $50 |
| Head angle mount + 2 inductive probes | $25 |
| Dial indicator + magnetic base | $30 |
| Base ESP32 + driver board | $25 |
| 48 V 1,500 W heater supply, copper bus bars, shoe, SSRs | $175 |
| Test filament: ABS, HIPS, PLA, BVOH | $120 |
| **Subtotal** | **about $730** (see note) |
| DIY pull tester (S-type load cell, screw, frame), optional | $140 |

**New totals:**
**Updated with the full parts list (`Demo Loop Parts List.md`):** the rig adds about **$770**, not $730 (a second Z motor, the floating plate and calibration weights were missing; the dial indicator was counted twice).
- 1 drone: **about $1,790**, or about $1,930 with the pull tester.
- 2 drones: **about $2,280**, or about $2,420 with the pull tester (the second drone's sensors add about $60).

**Options added 2026-12-08** (full list in `Demo Loop Parts List.md`, sections 2i and 5):
- Heavy head pair (2 ultra-high-flow hot ends, geared extruders, 1.2 / 0.8 / 0.6 nozzles): +$435 → **about $2,225** with 1 drone.
- 2 drones + heavy heads: **about $2,715**. 3 drones + heavy heads: **about $3,205**.
- Everything (3 drones, heavy heads, pull tester) plus 15% first-build margin: **about $3,850**. No ramp needed.

---

## 6. Odds (unchanged, because this rig is what measures them)
- **Gate 1, the transfer works:** about 30–40%. The demo loop is the test of this gate.
- **Gate 2, given Gate 1 passes:** the machine about 70%, power through the EMT about 75% (now a dedicated 2-pole rail, 2026-12-08: a catalogue-style part, so this should rise).
- **Fixable items found while planning** (not counted in the odds):
  - apply-run tube sag: backing angle
  - heater power beyond the 24 V supply: 48 V bus bars
  - rigid shelf vs runout: spring stack
