# Mini test loop: parts list and cost (2026-12-07)

These are rough planning numbers, not quotes. US prices, late 2026. The EMT price is from Friedman's ($10.59 for a 10 ft stick). **Everything else is a typical hobby-part price from memory and hasn't been checked.**

**Bottom line**

| Build | Total |
|---|---|
| 1 drone, wood frame | **≈ $1,020** (about $950–1,200) |
| 2 drones, wood frame | **≈ $1,450** (about $1,300–1,700) |

**With the demo-loop test rig** (sensors, spring stack, 48 V heater bus, chill roller; full list in `Demo Loop Parts List.md`, about +$770):

| Build | Total | With DIY pull tester (+$140) |
|---|---|---|
| 1 drone, demo loop | **≈ $1,790** | ≈ $1,930 |
| 2 drones, demo loop | **≈ $2,280** | ≈ $2,420 |

To get one drone clearly under $1k: use motors and hotends from a printer you already own (−$60 to −$90).

## A. Per drone (≈ $430)

| Item | Qty | Each | Total |
|---|---|---|---|
| Drum: turned aluminum tube, 7.6" OD × 8.7" long, 12 mm axle and bearings ¹ | 1 | $90 | $90 |
| Drum skin: PEI sheet or Kapton | 1 | $15 | $15 |
| 6-zone nip heater: IR emitters, reflector, 6-channel MOSFET board | 1 | $45 | $45 |
| Trucks: 2 urethane drive tires, 4 idlers, bearings, a bevel pair, a 12 mm cross shaft, springs | 1 set | $35 | $35 |
| ~~Graphite brushes with holders (24 V on the tubes)~~ replaced 2026-12-08 by a collector shoe on the 2-pole power rail (see `Stepped Test Plan.md`) | 1 | — | $15 |
| ESP32 printer board with Wi-Fi and 5 drivers (MKS DLC32 / FYSETC E4 class) | 1 | $30 | $30 |
| NEMA17 steppers: drum, truck drive, rig X, 2 extruders | 5 | $10 | $50 |
| Hotends (build and support), Ender-class or better | 2 | $20 | $40 |
| Bowden extruders | 2 | $10 | $20 |
| MGN9 rail (8") and carriage for the rig X axis | 1 | $15 | $15 |
| GT2 pulleys (20T/100T on the drum, drive pulleys) and belts | 1 set | — | $20 |
| Small buffer for the bends: 6S LiPo ~1 Ah, or a supercap bank, with a diode | 1 | $25 | $25 |
| Wiring, connectors, fasteners | 1 lot | — | $25 |
| **Per drone** | | | **≈ $430** |

¹ The 24" drum for the full machine was about $150 turned. This one is about a third as long, but most of the cost is setup, so it is about $90. Ask the shop to turn it with runout under 0.05 mm.

The printed parts (yokes, saddles, rig posts, brackets) come from the keeper printer. Their filament is in section D.

## B. Loop and frame (≈ $210)

### EMT loop

| Item | Qty | Each | Total |
|---|---|---|---|
| 3/4" EMT, 10 ft sticks: the straights only (8 pieces, cut to length) | 2 | $10.59 | $21 |
| 3" corners, 3D printed ² | 8 | — | $8 |
| Copper strip and jumper wire across each printed corner (keeps 24 V on the loop) | 8 | — | $12 |
| Insulating saddles: printed PETG, with lag screws | 24 | — | $10 |

² The 3" bends are printed, not bent (the same as the v7 corner decision), so no bender or jig is needed. Each corner plugs into the EMT straights at both ends and has the same 3/4" EMT outside diameter (23.4 mm), so the trucks roll across.
- Print them in PETG or nylon, not PLA: the idlers press on them, and the heater is nearby.
- Check that the joint between plastic and steel is smooth within about 0.2 mm, so the idlers don't bump.
- The brushes ride on plastic through each corner. A copper strip on the outer face carries the power across. If the strip is left out, the buffer on the drone covers the short gap.
- 8 corners in all, 4 per tube.

### Frame: 2x4 and plywood (recommended)

Outside size: 2'6.9" wide × 4'3.7" deep × 3'0.7" tall.

| Item | Qty | Each | Total |
|---|---|---|---|
| 2x4 × 8 ft (6 posts, 8 rails on edge, 2 cap rails, 3 top cross members; ~74 ft) | 10 | $4.50 | $45 |
| 3/4" plywood deck, 2'7" × 4'4" (half sheet, or a full sheet for spare) | 1 | $35 | $35 |
| 1/2" plywood shear panels (2 sides and 2 low panels; 1 sheet) | 1 | $40 | $40 |
| Construction screws, wood glue, corner brackets | 1 lot | — | $30 |
| Leveling feet | 4 | $3 | $12 |
| **Frame** | | | **≈ $160** |

**Why wood and not EMT for the frame:**
- 2x4s glued and screwed, with plywood shear panels, make a box that hardly moves.
- An EMT frame needs printed or cast corner pieces, and each corner flexes a little.
- At this size, wood costs about the same as EMT plus corners ($120–150), and is much stiffer.

Wood moves with humidity. That matters only for the bed height, and the Z probe measures it before every test. Seal the wood with one coat of paint or poly.

**EMT frame, if you prefer it:**
- 4 sticks of EMT, about $42
- about 16 printed corners, about $15 of filament
- set-screw connectors, about $40
- plus diagonal braces on every face

It's about $120 and needs more tuning to stop it racking. Use it only if the frame must come apart for moving.

## C. Shared parts (≈ $300)

| Item | Qty | Each | Total |
|---|---|---|---|
| **Z stage:** 2 T8×2 single-start screws (self-locking), Z NEMA17, belt and 3 pulleys, 4 × 10 mm guide rods with bearings, nuts, blocks | 1 | — | $95 |
| Heated bed, 235 × 235 mm Ender type, with an 8" × 8" PEI print surface | 1 | $30 | $30 |
| Bed MOSFET and a small bed controller (or the second drone's board) | 1 | $10 | $10 |
| GT2 belt lock on the bottom (apply) run, with an aluminum carrier bar | 2 | $8 | $15 |
| 24 V supply, 600 W | 1 | $60 | $60 |
| E-stop, fuses, feeder lugs on the tubes, bonding jumpers | 1 | — | $35 |
| Wiring | 1 lot | — | $25 |
| Wi-Fi: your home router. Job PC: a PC you already have | — | — | $0 |
| Test tools: dial indicator with a magnetic base, feeler gauges, IR thermometer | 1 | — | $40 |
| **Shared** | | | **≈ $310** |

## D. Filament for building and testing (≈ $110)

| Item | Total |
|---|---|
| PETG for the printed parts (yokes, saddles, brackets, rig) | $25 |
| PLA for the drum-transfer tests | $20 |
| Support-material trial: 0.5 kg PVA (or BVOH) and 1 kg HIPS | $65 |

## E. The keeper printer

Use a printer you already have to make the printed parts. If you need to buy one, a used Ender 3-class is about $100–200. It isn't in the totals.

## Totals

| | 1 drone | 2 drones |
|---|---|---|
| Drones (A) | $430 | $860 |
| Loop and frame (B) | $210 | $210 |
| Shared (C) | $310 | $310 |
| Filament (D) | $110 | $110 |
| **Subtotal** | **$1,060** | **$1,490** |
| Less: tools you likely own (dial indicator, gauges) | about −$40 | about −$40 |
| **Likely spend** | **≈ $1,020** | **≈ $1,450** |

I didn't add contingency. Plan on 15% for a first build: about $1,170 for 1 drone and $1,670 for 2.

**Start with one drone.** It can do every step on its own: print on the top run, go down the back column, apply at the bottom run, then come back up the front column. Add the second drone only once a single layer has transferred well, to test passing, queueing and power with two loads.

---

# Support material: what to test

The final choice comes from testing. Below are the options and what each one buys.

## Option 1: Reusable (same material as the part, or a cheap breakaway)

Examples:
- the same PLA or PETG as the part, with a 0.2 mm gap
- PLA under PETG: they bond poorly, so it breaks away cleanly

Good:
- Cheapest.
- Prints and transfers just like the part, so it doesn't add a second unknown to the drum test.
- Fits your grinder/extruder plan: break it off, grind it, extrude it into filament again.
  - PLA and PETG take about 3–5 regrinds before they get brittle.
  - Mix the regrind with new pellets, about 30% regrind.

Bad:
- It has to be broken out, so no closed cavities.
- No print-in-place gears or hinges.
- It leaves marks where it touched.

## Option 2: Dissolvable

| Material | Dissolves in | Pairs with | Notes |
|---|---|---|---|
| PVA | water | PLA | ~$40–60/kg. Very moisture-sensitive (dry box needed). Weak at high temperatures. |
| BVOH | water | PLA, PETG, nylon | Dissolves faster and sticks better than PVA. ~$70–100/kg. |
| HIPS | limonene | ABS, ASA | Cheap (~$25/kg). Limonene is messy. Suits armor in ABS/ASA. |
| Butenediol vinyl blends (AquaSys class) | water | high-temp materials | Expensive. Only if you go to nylon/PC. |

Good:
- Rinse the part with a hose or soak it.
- Print-in-place gears, hinges, chain mail and armor joints: the support between moving parts just washes out.
- Smooth surfaces where the support touched.

Bad:
- Not reusable. You can recover PVA from the water, but it isn't worth it at this scale.
- It's a different material from the part, so the drum test has to show that both transfer at the same heat and pressure. This is the main risk.
- PVA and BVOH soak up moisture from the air. They will need a dry box on the drone, or short runs.

## Option 3 (worth testing): split support, using the heater zones

Use cheap reusable support for the bulk. Use a thin dissolvable layer only where the support touches the part or a moving joint.
- This uses about 5–10× less PVA/BVOH.
- Most of the support can still be reground.
- It needs a third material. With 2 hotends per drone, do it with 2 drones: one prints the part and the bulk support, the other prints the interface.

**Zoned heater idea:**
- The 6-zone nip heater can leave a zone cooler, or off, where the layer is mostly support.
- The support then sticks to the layer below less strongly, so it breaks away more easily.
- It also uses less heater power.
- This works for the bulk support along lines in the print direction, not for small islands. Test it.

## Support test plan (on the mini)

1. **Same-material support.** Print 20 × 20 mm overhang coupons with a 0.2 mm gap. Check:
   - Does the gap survive the drum transfer?
   - Does pressure close it?
2. **PLA + PVA.** Do both transfer at the same heat? Find the heat/pressure window for each, then look for the overlap.
3. **PLA + BVOH.** The same test.
4. **Zones.** Turn a support zone down to −10/−20/−30 °C. Measure:
   - the break-away force
   - whether the part layer still bonds
5. **How much support, and where.**
   - Overhang coupons at 30–70°, to find the angle at which a layer on the drum stops needing support.
   - On the drum, the layer is laid down whole, not drawn in mid-air, so the angle may be quite different from a normal printer. **This is the key question.**
   - Bridges at 10, 20 and 40 mm.
   - A small print-in-place gear pair.
6. **Score each option** on:
   - cost per part
   - cleanup time
   - surface finish
   - whether the gear pair turns

Expect: same-material support may need **less** support than a normal printer, because each layer is carried in already solid. Overhangs may only need support where they would sag under the nip pressure.
