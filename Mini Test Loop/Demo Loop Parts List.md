# Demo loop: parts list (2026-12-07)

The demo loop is the mini test loop with the test-rig parts added. The frame, loop and drone are the same as the mini's. Part names match the bodies in `Demo Loop.sc` / `build_demo.py`.

Rough planning prices, US, late 2026, not quotes. Only the EMT price was checked. **Everything else is a typical hobby-part price from memory.**

## Bottom line (updated 2026-12-08: heavy heads + train options)

| Build | Total | With DIY pull tester (+$140) |
|---|---|---|
| 1 drone | **≈ $1,790** | ≈ $1,930 |
| 1 drone + heavy head pair (section 2i) | **≈ $2,225** | ≈ $2,365 |
| 2 drones + heavy head pair (train option, section 5) | **≈ $2,715** | ≈ $2,855 |
| 3 drones + heavy head pair (full train option, section 5) | **≈ $3,205** | ≈ $3,345 |

Plan on about 15% extra for a first build: about $2,060 for 1 drone, about $3,850 for everything (3 drones, heavy heads, pull tester).

**Power change (2026-12-08):** the 4 graphite brushes and the copper jumpers at the bends are replaced by a 2-pole power rail (2 copper strips, +48 V and return, in a printed carrier beside the right tube, about $35) and one collector shoe per drone (about $15). Net about +$20. Nothing electrical touches the EMT; it is earth-bonded only. See `Stepped Test Plan.md`.

**Buy in steps:** 1 drone first. Heavy heads once a single layer transfers well. Drones 2 and 3 only after Gate 1 passes.

---

## 1. The base mini (≈ $1,060, or ≈ $1,020 if you own the test tools)

The full list with quantities is in `Parts List and Cost.md`, sections A–D. In short:

| Group | What | Cost |
|---|---|---|
| Drone (×1) | 7.6" × 8.7" turned aluminium drum on 12 mm axle, PEI/Kapton skin, 6-zone nip heater, 3-wheel trucks, 4 graphite brushes, ESP32 board, 5 NEMA17s, 2 hotends + Bowden extruders, MGN9 rail, GT2 pulleys/belt, LiPo/supercap buffer, wiring | $430 |
| Loop | 2 × 10 ft sticks of ¾" EMT, 8 printed 3" corners with copper jumpers, 24 printed saddles | $50 |
| Frame | 10 × 2x4 × 8 ft, ¾" ply deck, ½" ply shear panels, screws/glue/brackets, 4 leveling feet | $160 |
| Shared | Z stage (2 T8×2 screws, NEMA17, belt, 4 × 10 mm rods), 235 mm heated bed + PEI, bed MOSFET, belt-lock bars, 24 V 600 W supply, E-stop/fuses/lugs, wiring, test tools (dial indicator, feeler gauges, IR thermometer) | $310 |
| Filament | PETG for printed parts, PLA, PVA/BVOH + HIPS trial | $110 |

---

## 2. Test-rig additions (≈ $770)

### 2a. Nip force: spring stack + load cells (≈ $125)

| Part (model name) | Qty | Spec | Cost |
|---|---|---|---|
| Z Motor (second one, so left and right screws drive apart) | 1 | NEMA17, own driver on the base controller | $10 |
| Die Spring | 4 | about 85 lb/in each (≈ 340 lb/in total), about ¾" OD | $20 |
| Spring Guide Pin | 4 | 8 mm ground rod + printed bushing in the floating plate | $10 |
| Hard Stop (gap mode) | 4 | M10 bolt + jam nut, set 1 mm off | $5 |
| Floating Plate | 1 | ¼" aluminium plate, about 9" × 10" | $20 |
| Load Cell (bar) | 4 | 20 kg bar cell, with printed mount and bed pad | $15 |
| HX711 load-cell amplifier | 2 | | $10 |
| Calibration Weights | 1 set | 5, 10, 25, 50 lb (used gym plates are fine) | $35 |

### 2b. Apply-run backing (≈ $45)

| Part | Qty | Spec | Cost |
|---|---|---|---|
| Backing Angle | 2 | 1½" × 1½" × ⅛" steel angle, apply-run length (about 3') | $30 |
| Backing Clip | ~20 | Printed, insulating, every 4" between the saddles | $15 (filament + screws) |

### 2c. Heat: 48 V bus bars (≈ $175)

| Part | Qty | Spec | Cost |
|---|---|---|---|
| 48 V supply | 1 | 1,500 W (about 31 A) | $100 |
| Bus Bar + / − | 2 | Copper flat bar, about ⅛" × ¾", along the left end of the apply run | $35 |
| Bus Bar Carrier + Stands | 1 set | Printed, insulating | (filament) |
| Heater Shoe + / − | 2 | Spring copper, on an insulated holder off the drone's left side bar | $10 |
| SSRs / MOSFETs for the heater at 48 V, fuse, heavy wire | 1 lot | | $30 |

### 2d. Cooling after the nip (≈ $90)

| Part | Qty | Spec | Cost |
|---|---|---|---|
| Chill Roller | 1 | 1" aluminium tube, water-cooled, on 2 arms | $25 |
| Chill Pump + Radiator | 1 | Small 12/24 V pump, 40 mm radiator, tubing | $35 |
| Air Knife | 1 | Printed slot nozzle | (filament) |
| Air Knife Blower | 1 | 5015 blower, 24 V | $10 |
| Brackets, hangers, hose, coolant | 1 lot | | $20 |

### 2e. Sensors and cameras (≈ $115)

| Part | Qty | Spec | Cost |
|---|---|---|---|
| IR Sensor (joint, at the nip entry) | 1 | MLX90614 | $15 |
| IR Sensor (drum skin, after the nip) | 1 | MLX90614 | $15 |
| Thermocouples + amps (one per heater zone) | 6 | K-type + MAX31855 | $30 |
| Drum Encoder | 1 | AS5600 + magnet ring on the drum end | $10 |
| Accelerometer (on the rig rail) | 1 | ADXL345 | $5 |
| Power Monitor (inside the drum) | 1 | INA226 | $15 |
| Drum Camera (release check) + Part Camera | 2 | ESP32-CAM | $25 |

### 2f. Heads and drum skins (≈ $75)

| Part | Qty | Spec | Cost |
|---|---|---|---|
| Detent Plates (25° / 55° head mount) | 2 | Printed or cut aluminium disc + spring plunger | $10 |
| Gap Probe (maps the drum) | 2 | Inductive probe, 8 mm | $15 |
| Hotend fan | 2 | 4010, 24 V (swap for the stock fan) | (in the drone's hotend cost) |
| Drum skin sleeves to compare | 3–4 | Kapton, PEI 0.2 mm, others | $50 |

### 2g. Control (≈ $25)

| Part | Qty | Spec | Cost |
|---|---|---|---|
| Base Controller | 1 | ESP32 + 2 stepper drivers (Z left/right) + the 2 HX711s above | $25 |

### 2h. Test filament (≈ $120)

| Item | Cost |
|---|---|
| ABS, HIPS, PLA, BVOH (one spool or half spool each, for the material-pair matrix) | $120 |

### 2i. Heavy head pair: high-flow hot ends + 1.2 mm nozzles (≈ $435, added 2026-12-08)

Proves the thick-layer option (0.4–0.8 mm layers, about 4× faster prints). It is a second head pair on its own carriage plate, so it swaps with the standard pair: a few screws and one plug per head. This is the rig-set-per-size idea in miniature.

| Part | Qty | Spec | Cost |
|---|---|---|---|
| Ultra-high-flow hot end | 2 | about 50 mm³/s class (long melt zone, 60–100 W heater) | $250 |
| Geared dual-drive extruder | 2 | High-torque, for about 20 mm/s of filament feed (the stock Bowden extruders can't push that much) | $60 |
| Nozzles | 1 lot | 1.2 mm (main), 0.8 and 0.6 mm (in-between checks), brass | $20 |
| Part-cooling blowers | 2 | 5015, 24 V (thick layers hold more heat) | $20 |
| Heavy Head Carriage Plate | 1 | Printed or cut aluminium, same mount and 25°/55° detents as the standard pair | $10 |
| Heater MOSFETs, wiring, plugs | 1 lot | Each head's heater draws about 2–4 A at 24 V | $15 |
| Jeweler's scale (0.01 g) | 1 | Weighs extruded plastic for the melt-rate test | $20 |
| Extra filament for thick layers | 2 kg | PLA + PETG | $40 |

Cheaper tier: Volcano-class hot ends (about 30 mm³/s) at about $40 each instead of $125. That saves about $170 and still proves 0.4–0.6 mm layers, but not 0.8 mm at full speed.

**Drone power check:** the 2 heavy heads add about 120 W over the stock heads, through the power rail. That's within the rail current the 48 V heater test already covers, but it gets logged (INA226).

**Rig additions total: ≈ $770** (plus $435 for the heavy head pair). The dial indicator from the earlier estimate is already in the base mini's test tools, so it is not counted twice.

---

## 3. DIY pull tester, optional (≈ $140)

A separate bench tool that pulls printed test bars apart to measure how well the layers bonded.

| Part (model name) | Qty | Spec | Cost |
|---|---|---|---|
| Tester Base, Posts, Top Bar | 1 set | 2020 aluminium extrusion + corner brackets | $30 |
| Load Cell | 1 | 200 kg S-type | $30 |
| Tester Motor | 1 | NEMA17 with 5:1 planetary gearbox | $35 |
| Tester Screw | 1 | T8 lead screw + nut, about 12" | $10 |
| Tester Crosshead | 1 | Aluminium plate or printed, with 2 linear bearings | $10 |
| Upper and Lower Grips | 2 | Printed or steel wedge grips | $10 |
| Tester Controller | 1 | ESP32 + HX711 + stepper driver | $10 |
| Test Bars | — | Type V dog-bones, printed on the demo loop | (filament) |
| Fasteners, wiring | 1 lot | | $5 |

---

## 4. Totals

| | 1 drone | 2 drones |
|---|---|---|
| Base mini (section 1) | $1,060 | $1,490 |
| Less test tools you likely own | −$40 | −$40 |
| Test-rig additions (section 2) | $770 | $770 |
| Second drone's sensors (probes, IR, thermocouples, shoe) | — | $60 |
| **Total** | **≈ $1,790** | **≈ $2,280** |
| With the pull tester | ≈ $1,930 | ≈ $2,420 |

**Start with one drone.** Add the second only after a single layer has transferred well.

---

## 5. Options added 2026-12-08

| Option | What it proves | Adds | Running total (no tester) |
|---|---|---|---|
| Heavy head pair (2i) | High-flow melt rate; 0.4–0.8 mm layers through the nip | $435 | $2,225 (1 drone) |
| 2nd drone (drone ≈ $430 + sensors $60) | Nose-to-tail hand-off: one drone finishes, the next starts right behind it | $490 | $2,715 |
| 3rd drone | Steady train: a middle drone that is followed and following, true layer rhythm (a layer every 5.3 s at 2"/s) | $490 | $3,205 |

- Only drone 1 carries the heavy heads. Drones 2 and 3 keep standard heads, unless a thick-layer train test is wanted later (+$435 per drone).
- **No entry ramp (user, 2026-12-08).** There is no queue on the demo, so drones enter off the normal 3" bends with a wider gap than v18's 10.4". The run just has to fit 2 drones with clearance, and the next drone joins before the one ahead finishes. The exact 10.4" spacing and the 45° ramp are left for the full machine.
