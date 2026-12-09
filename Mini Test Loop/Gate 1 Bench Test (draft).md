# Gate 1 bench test: the cheaper way to test the transfer (draft, 2026-12-07)

**Not modeled yet.** This is the plan only.

## The idea
Gate 1 asks one question: **does a layer printed on the drum transfer cleanly and bond well under heat and force?** The full demo loop (≈ $1,790) answers it, but most of its cost is the loop, the trucks, the 48 V bus bars and the drone electronics. Those are Gate 2 items.

The bench test keeps only what Gate 1 needs:
- the same drum size: 7.6" across, 8.7" long, so the curvature and the force per inch match the real machine
- a bed under force control, with load cells
- the nip heater
- one print head

Everything is built on a **used Ender 3**, so the bed, the Y drive, the hotend, the extruder and the 24 V supply come almost free.

## How it works
1. **Print on the drum.** The drum sits under the Ender's X gantry, on an axle along X. The gantry is raised so the nozzle is over the top of the drum. The drum turns under the nozzle (its own stepper) while the head moves in X, so the layer goes onto the drum skin.
2. **Apply.** The heater warms the nip. The Ender's bed (with the part on it) drives forward in Y under the drum. The drum's stepper turns it in step with the bed, so it rolls without slipping.
3. **Force.** The drum axle runs in 2 vertical slide blocks. Each block is pushed down by a die spring with an adjusting screw, and a load cell sits in series with each spring. That gives the total force and the left/right split.
   - A **backing roller** (2 skate bearings on a shaft, fixed to the Ender frame) sits under the bed at the nip line. The thin Ender bed and its wheels can't take 72 lbf on their own.
   - Gap mode: a hard-stop screw locks the blocks at a set height instead.
4. **Repeat** for 10-layer stacks. The drum encoder and the bed's Y position keep the layers in register.

## What it tests (from the demo loop plan, section 2)
| # | The "if" | On the bench? |
|---|---|---|
| 1 | Layer holds on the drum for the queue time | Yes, just wait before applying |
| 2 | Clean release | Yes (camera on the drum) |
| 3 | Bond strength | Yes (coupons → tensile bars) |
| 4 | Registration over 10 layers | Yes |
| 5 | Small features release | Yes |
| 6 | Edge squeeze-out | Yes |
| 7 | Drum skin: Kapton or PEI | Yes (swappable sleeves) |
| 8 | Drum runout | Yes |
| 11 | Head angles 25° / 55° | Partly: a printed angled hotend mount. The default is straight down. |
| 12 | Nozzle-to-drum gap | Yes (manual feeler / probe) |
| 17 | Support pair (ABS + HIPS, PLA + BVOH) | Yes |
| The matrix | Force × speed × heat × chill | Yes. Force goes up to 320 N (72 lbf); speed is capped at about 0.4–0.6 in/s by the 24 V heater power. |

**Not tested** (all Gate 2, on the demo loop later): printing while moving, the loop and bends, trucks and belt drive, power through the EMT, brush and bus-bar current, Wi-Fi, two drones.

## Parts and cost (rough planning prices, from memory, not quotes)

| Group | What | Cost |
|---|---|---|
| Donor printer | Used Ender 3 / 3 V2: bed + Y drive, hotend, extruder, board, 24 V supply | $100 |
| Drum | 8" OD aluminium tube about 9" long + 2 end discs, skimmed true by a local machinist | $120 |
| Drum axle + bearings | 12 mm shaft, 2 flanged bearings | $20 |
| Drum drive | NEMA17, GT2 pulleys + belt (about 3:1 down) | $20 |
| Drum encoder | AS5600 + magnet | $10 |
| Drum bridge | 2020 extrusion + 2 plates on the Ender uprights, 2 vertical slide blocks | $40 |
| Force | 2 die springs + adjusting screws, 2 × 20 kg load cells + HX711, hard-stop screw | $45 |
| Backing roller | 2 skate bearings on a shaft, under the bed at the nip | $15 |
| Heat | 3-zone nip heater (strip heaters) + 3 thermocouples + MOSFETs | $40 |
| IR sensors | 2 × MLX90614 (joint before the nip, drum skin after it) | $30 |
| Cooling | 5015 blower + printed air knife (no chill roller yet) | $10 |
| Drum skins | Kapton + PEI 0.2 mm sleeves | $50 |
| Camera | ESP32-CAM on the drum (release check) | $12 |
| Control | Raspberry Pi running Klipper + a small second board (drum motor, heater zones, load cells) | $80 |
| Test tools | Dial indicator + magnetic base, feeler gauges | $30 |
| Filament | PLA + ABS first; HIPS and BVOH only after the first pass | $50 |
| Wiring, fuses, fasteners | | $30 |
| **Total** | | **≈ $700** |
| Calibration weights (or water jugs, free) | 5–50 lb | +$35 optional |
| DIY pull tester (from the demo loop list) | | +$140 optional |

Plan on about 15% extra for a first build: about **$800**.

**Carry-over:** if Gate 1 passes, about $400 of this moves straight to the demo loop (drum, skins, heater, load cells, sensors, camera, test tools, filament). The real extra cost of testing on the bench first is about $300.

## Even cheaper first step (Gate 0, about $50, one weekend)
Before any drum, check the material chemistry on your normal printer:
- Print a single layer onto a loose Kapton or PEI sheet.
- Flip it face-down onto a printed part on the heated bed and roll it with a heated roller (a cheap laminator roller or a hand roller and a heat gun).
- Peel the sheet. Does the layer stay on the part and come off the sheet cleanly?

This proves nothing about force, speed or registration. It does catch a bad skin/material pair for almost nothing.

## Test order
1. Gate 0 sheet test (optional).
2. Bench checks: load cells against weights, drum runout under 0.05 mm, nozzle gap.
3. Matrix round 1: about 16 single-layer runs, PLA, then ABS.
4. Round 2: 10-layer stacks at the best 2–3 settings.
5. Round 3: coupons → tensile bars vs bars from a normal printer.
6. **Stop rule:** if it fails here, rethink before spending more. If it passes, move to the demo loop for Gate 2.

## Odds (gated)
- **Gate 1, the transfer works:** about 30–40%, unchanged. The bench is what measures it.
- **What a bench pass does not prove:** the higher speeds (up to 2.4 in/s need more heater power) and printing while moving. Those carry over to the demo loop.

## Open questions before modeling
- Is a used Ender 3 OK as the donor, or would you rather build the bench from scratch (about +$150)?
- Keep the drum at 8.7" long so it moves to the demo loop later? (Recommended.)
- Gate 0 sheet test first, or go straight to the bench?
