# Stepped test plan: 5 steps, one machine (2026-12-08)

**The rule:** every step bolts onto the one before. The frame, deck, Z shelf, drum and drone from step 1 are the same parts in step 5. Nothing gets torn down and rebuilt. A funder can pay for one step, a few, or all of them.

Drawings (side view, blue = new in that step, grey = kept, red dashed = taken off): `drawings/Stepped Test - Step 1.png` … `Step 5.png`, and all on one sheet in `drawings/Stepped Test - All Steps.png`. Script: `drawings/draw_stepped_test.py`. **2D only, not modeled in SolidCraft.**

Prices are rough planning prices from memory (US, late 2026), not quotes. Only the EMT price was checked.

## Cost ladder

| Step | Question it answers | Adds | Running total | With 15% first-build margin |
|---|---|---|---|---|
| 1 | Does a layer transfer from the drum to the part? | $940 | $940 | ≈ $1,080 |
| 2 | Is it strong, and does support material work? | $685 | $1,625 | ≈ $1,870 |
| 3 | Does the drone carry the layer around the loop? | $160 | $1,785 | ≈ $2,050 |
| 4 | Do thick layers with heavy heads work? | $435 | $2,220 | ≈ $2,550 |
| 5a | Can drone 2 lay the next layer right behind drone 1? | $490 | $2,710 | ≈ $3,120 |
| 5b | Does a 3-drone train run steadily? | $490 | $3,200 | ≈ $3,680 |

This comes out about $200 under the earlier all-in figure (about $3,850), mostly because a used Ender 3 supplies the bed, motors, hot end and 24 V supply, and water jugs stand in for calibration weights.

---

## Step 1: Does a layer transfer? (≈ $940)

**The bare minimum that proves the core idea.** It's one drone on a straight track, shuttling back and forth over the shelf.

**Build**
- **Full 2x4 + plywood frame** (2'6.9" wide × 4'3.7" deep × 3'0.7" tall). It's only $160, so it's built once, full size, from day one.
- **Bottom run only:** 2 straight ¾" EMT tubes, cut to their final length and set at their final height (1'3.9" above the deck), with the steel backing angle under them. Step 3 plugs the bends onto their ends.
- **A short straight track belt** and printed end stops.
- **One drone:**
  - 7.6" × 8.7" drum: turned aluminium, **or printed (option, 2026-12-08, see below)**
  - Kapton and PEI skins
  - 3-wheel trucks
  - the ESP32 drone board
  - **1 standard head** on the MGN9 rail
  - the 6-zone nip heater, running on 24 V
- **Z shelf:** the Ender bed on 2 lead screws, with the spring stack and 4 load cells to measure nip force.
- **Power and data by a cable (tether).** No power rail yet.
- **A used Ender 3 (about $100) as the parts donor:** heated bed, 4 motors, hot end, extruder, 24 V supply and its board (it runs the Z shelf).
- Drum camera (ESP32-CAM), drum encoder, accelerometer, dial indicator, feeler gauges.

| Group | Cost |
|---|---|
| Frame | $160 |
| Bottom run: 1 EMT stick, saddles, straight belt, backing angle | $65 |
| Used Ender 3 donor | $100 |
| Drum + 2 skins | $120 |
| Nip heater (24 V) | $45 |
| Drone body: trucks, rail, pulleys, ESP32 board, 1 extra motor, wiring | $135 |
| Z stage hardware, belt-lock bars, E-stop, fuses | $85 |
| Spring stack + load cells (water jugs for calibration) | $90 |
| Tether cable | $15 |
| Camera, encoder, accelerometer | $27 |
| Test tools | $40 |
| PETG for printed parts + PLA | $60 |
| **Total** | **≈ $940** |

**Printed drum option (user direction, 2026-12-08).** The layer never touches the drum body; it always sits on a replaceable skin. So the body only has to be round, stiff and able to take the heat.
- **Layered build, inside to out (user design, 2026-12-08):**
  1. A printed core in PA-CF or PC-CF, under size, with internal ribs and a metal hub.
  2. A heat-spreader wrap: copper, or aluminium sheet at about 0.5 mm, bonded with high-temperature epoxy, and riveted only with countersunk rivets. Over the 8.7" face, copper weighs about 1.3 lb and aluminium about 0.4 lb; the drone carries it.
  3. A fiberglass (or carbon) shell in **high-temperature, post-cured epoxy**. Standard laminating epoxy softens at about 120–175 °F. The shell insulates the core and is the precision surface: it's sanded true.
  4. The replaceable print skin (Kapton or PEI).
- **True it in place:** spin it on its own axle and bearings on the drone and sand or grind the fiberglass shell round. It ends up round about the exact bearings it runs on.
- **Check before any transfer test:** at most 0.05 mm runout on the dial indicator (already in the step 1 kit), measured cold and after 1 hour at nip heat. If it passes, the transfer results aren't muddied by the drum. If it fails, fall back to aluminium.
- Watch for: plastic grows 3–8× more than aluminium with heat, and it creeps under steady load. Layers 2 and 3 keep the core cool and evenly warm, so it grows evenly and stays round. A wrap seam or rivet heads can show through as a bump, so sand them out under the shell.
- Sand fiberglass and carbon in a P100 respirator, with long sleeves. Carbon dust conducts, so keep it away from the electronics.

**Tests (from the test plan):**

| # | Test |
|---|---|
| 1 | Layer holds on the drum while parked |
| 2 | Release |
| 4 | Registration over 10 layers |
| 5 | Small features |
| 6 | Edge squeeze-out |
| 7 | Kapton vs PEI |
| 8 | Runout |
| 9 | Print while moving (it prints on the drum as it shuttles) |
| 12 | Nozzle gap |
| 23 | 0.1 mm fine layers |

The nip-force window is also mapped, at slow apply speed.

**Pass to go on:** at least 95% of the layer releases, and 10 layers stack within ±0.1 mm. **If it fails, stop.** Almost every part still has a use in a rethought design, or it's ordinary printer hardware that resells.

## Step 2: Is it strong, and does support work? (+$685)

**Adds**
- A 2nd head (support material).
- **48 V supply + bus bars + heater shoe.** The heater moves from the 24 V supply to 48 V, so it can heat the nip faster at higher apply speeds.
- Chill roller + air knife after the nip.
- 2 IR sensors, 6 thermocouples, a 2nd camera, gap probes and head-angle detent plates.
- The **DIY pull tester** ($140) beside the frame.
- ABS / HIPS / BVOH test filament.

**Changes:** the heater's power source. **Removes:** nothing.

**Tests:**

| # | Test |
|---|---|
| 3 | Bond strength vs bars from a normal printer |
| 11 | Head angles 25° / 55° |
| 15 | Heater current |
| 16 | Backing sag |
| 17 | Support pairs |

Also the full force × speed × heat × chill matrix.

**Pass:** bond at least 90% of normal strength, and one support pair that transfers at the same settings.

## Step 3: Does it go around the loop? (+$160)

**The cheapest step, because the frame and bottom run are already there.**

**Adds**
- 8 printed 3" bends, 2 short columns and the top (print) run: 1 more EMT stick.
- A full-length track belt (replaces the straight one).
- **2-pole power rail (decided 2026-12-08):** two copper strips (+48 V and return) side by side in a printed insulating carrier, running the full loop beside the right tube with their faces pointing out like the track belt, so they bend flat around the 3" bends. One collector shoe on the drone (2 spring carbon/copper fingers) touches both. Nothing electrical touches the EMT; the tubes are bonded to earth for safety only. The small buffer stays for any dead spots.
- A power monitor.

**Removes:** the tether and the end stops.

Rail cost: copper strip about $35, collector shoe about $15, carrier printed. It replaces the 4 tube brushes ($20) and the bend jumpers ($12), so step 3 goes from $140 to about $160.

**Tests:**

| # | Test |
|---|---|
| 9 | Printing on the top run while moving |
| 10 | Through the bends |
| 13 | Belt drive over 100 laps |
| 14 | Power through the 2-pole rail |
| 18 | Wi-Fi logging |
| 1 | The hold test repeated over a full lap |

**Pass:** the layer survives the lap and lands as well as in step 1, with no resets or skipped teeth.

## Step 4: Thick layers, fast prints? (+$435)

**Adds:** the heavy head pair:
- 2 ultra-high-flow hot ends with 1.2 mm nozzles (plus 0.8 and 0.6 to compare)
- geared extruders
- bigger blowers
- their own carriage plate
- a jeweler's scale

**Changes:** the standard pair unbolts and is kept. That's the rig-set-per-nozzle-size idea in miniature. A cheaper Volcano tier saves about $170 but proves only 0.4–0.6 mm layers.

**Tests:**

| # | Test |
|---|---|
| 20 | Melt rate |
| 21 | Thick-layer bond on the pull tester |
| 22 | No sag at 5.3 s and 2.6 s between layers |

**Pass:** 0.8 mm layers bond within about 10% of 0.2 mm layers.

## Step 5: Do drones run nose to tail? (+$490 per drone)

**Adds:** drone 2 (5a), then drone 3 (5b). Each is the same build as drone 1 with standard heads. **No entry ramp:** drones join off the normal 3" bends (user decision, 2026-12-08). Nothing else changes.

**Tests:**

| # | Test | Needs |
|---|---|---|
| 19 | Passing | 2 drones |
| 24 | Hand-off aligned to ±0.1 mm | 2 drones |
| 25 | 50 layers without a stop | 3 drones |

---

## Test coverage: all 25 tests (checked 2026-12-08)

| Step | Tests it answers |
|---|---|
| 1 | 1, 2, 4, 5, 6, 7, 8, 9 (on the straight), 12, 23 (print and release) |
| 2 | 3, 11, 15, 16, 17, 23 (bond of 0.1 mm layers, on the pull tester) |
| 3 | 9 (on the top run), 10, 13, 14 (power rail), 18, 1 repeated over a full lap |
| 4 | 20, 21, 22 |
| 5 | 19, 24 (drone 2), 25 (drone 3) |

**Every test from 1 to 25 is covered after step 5.**

**Order matters for a few of them:**
- 3, 21 and the bond half of 23 need the pull tester from step 2.
- 19 needs the loop from step 3 and a 2nd drone.
- 24 and 25 run best after step 3, because the drones have to come back around the loop.
- Steps 4 and 5 can swap. Step 2 can't be skipped if step 4 is to measure thick-layer strength.

**What the demo doesn't prove** (left for the full machine, and none of it is a test here):
- 45° entry ramp and the exact 10.4" spacing
- 13-drone scheduling
- Rig swap station and rig storage
- Shelf transfer
- Master spool feed
- The tall frame with its 6' print height
- The 24" full-width drum
- The fix-it drone
- Days-long reliability (incl. power-rail shoe wear; conductor rails are a catalogue item on cranes and monorails)

## Why this order
- **Step 1 is the big unknown, so it goes first and costs the least.** It's the only step that can kill the idea outright: about 30–40% odds that the transfer works.
- **Step 2 batches everything that needs the pull tester and the 48 V heat,** so they're bought once.
- **Step 3 is cheap, so it comes right after strength is shown.** It proves the core architecture: printing on the move and carrying the layer around the loop.
- **Steps 4 and 5 are about speed and scale.** They're mostly engineering, with fixable problems rather than idea-killers. They can swap order if a funder cares more about the train than thick layers.

## Pitch line
"Fund step 1 for about $1,000 and see whether the layer transfers. Every dollar after that adds to the same machine. The full demo is about $3,700."
