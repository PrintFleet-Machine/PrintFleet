# Rough parts list and cost (2026-12-07, v14)

These are rough planning numbers, not quotes. US prices, late 2026. Filament isn't included.

**What changed since v13:**
- 48 V instead of 24 V.
- An ESP32 on each drone instead of a Pi.
- Graphite brushes running on the EMT itself (no copper strips).
- Turned drums.
- A 24-zone heater.
- The rig service station.
- A 5-drone prototype costed on its own.
- No savings from donor extrusion: the pieces are short and would need too many connectors.

## A. 5-drone prototype (full v14 frame and loop, 5 drones, 6 rigs, 6 shelves)

### Donors

| Item | Qty | Each | Total |
|---|---|---|---|
| Used Ender 3-class printers ¹ | 12 | $80 | **$960** |
| Extra hotend kits | 2 | $12 | $24 |

¹ Each donor gives 4 steppers, 1 board, 1 hotend, a T8×8 screw, belts and pulleys. The prototype needs about 48 steppers, 10 boards and 12 hotends.

### Drone body (×5)

| Item | Qty | Each |
|---|---|---|
| Drum: turned aluminum tube, ~7.6" OD × 24", with a Kapton/PEI skin | 1 | $150 |
| 24-zone nip IR heater: emitters, MOSFETs, reflector | 1 | $95 |
| Trucks: 2 urethane tires, 4 idlers and bearings, 2 bevel pairs, springs, GT2 pulleys | 1 set | $35 |
| Graphite brushes, 3 per pole, with holders | 6 | $25 (set) |
| ESP32 controller (Wi-Fi) | 1 | $8 |
| 48 V battery buffer (13S, ~2 Ah, with BMS) | 1 | $60 |
| 48→24 V buck converter, 10 A (for the donor boards) | 1 | $25 |
| Rig connector, wiring | 1 set | $20 |
| Nip springs, fasteners, printed parts | 1 set | $15 |
| **Per drone body** | | **$433** |

**5 drone bodies: $2,165**

### Rigs

| Item | Qty | Each | Total |
|---|---|---|---|
| Rig frame, connector half, dock pins ² | 6 | $15 | $90 |

² Motors and hotends come from the donors.

### Track and frame

| Item | Qty | Each | Total |
|---|---|---|---|
| 3/4" EMT, 10 ft sticks (track) | 9 | $11 | $100 |
| 1/2" EMT for the tilt sleeves | 1 | $8 | $8 |
| 3/4" EMT bender | 1 | $45 | $45 |
| **3" roller bending jig and bending spring** (a store bender makes 5–5½" bends) | 1 | $80 | $80 |
| Frame material and fittings | lot | | $500 |
| Insulating saddles (PC or nylon) and hanger bolts | ~60 | | $90 |
| Bonding jumpers on every EMT coupling | ~20 | | $40 |
| Backing beams, 2×1×1/8" steel, 2 ft, with middle hangers | 2 | $20 | $40 |
| GT2 belt for the print-run belt lock, with an aluminum carrier bar | 2 | $15 | $30 |
| Tilt: 2 T8×2 screws, pivots, angle sensor | 1 | | $60 |

### Shelves

| Item | Qty | Each | Total |
|---|---|---|---|
| Shelves, 24"×24", with a print surface | 6 | $35 | $210 |
| T8×2 single-start screws for the store (4 staggered) | 4 | $12 | $48 |
| T8×2 single-start screws for the lift | 4 | $20 | $80 |
| Half nuts | lot | | $40 |
| Telescoping slides (3-stage) | 1 pair | | $120 |
| Rail drive and switches | 1 | | $40 |

### Service bay

| Item | Qty | Each | Total |
|---|---|---|---|
| Rig service station ³ | 1 | | $250 |
| 2 rig carriers | 1 | | $120 |
| Swing gate, support tabs | 1 | | $50 |

³ Fixture latches, spool dogs, brass brush, wiper, PEI plate, camera, 2 encoders, 2 cutters, level-wind.

### Electrical

| Item | Qty | Each | Total |
|---|---|---|---|
| 48 V supply, 1.5 kW (Mean Well RSP-1500-48 class) | 1 | $330 | $330 |
| Feeder lugs, fuse per segment, distribution | 1 | | $80 |
| E-stop, contactor, breakers | 1 | | $80 |
| Wiring, connectors | lot | | $120 |
| Wi-Fi access point | 1 | $50 | $50 |
| Scheduler PC (or use one you already have) | 1 | $150 | $150 |

### Totals

| | Total |
|---|---|
| Subtotal | **≈ $6,000** |
| Contingency, 20% (first build) | ≈ $1,200 |
| **Prototype total** | **≈ $7,200** (range about $6k–$9k) |

## B. Full machine (19 print drones and 1 in the bay, 23 rigs, 12 shelves, fix-it drone)

| Group | Total |
|---|---|
| Donors: 40 × $80, plus 10 extra hotends | $3,320 |
| Drone bodies: 20 × $433 | $8,660 |
| Rigs: 23 × $15 | $345 |
| Fix-it drone (gantry from donors) | $60 |
| Track and frame (same as the prototype) | $993 |
| Shelves (12) and screws, nuts, slides, drive | $810 |
| Service bay | $420 |
| Electrical: four 1.5 kW 48 V supplies ($1,320), plus the rest ($480) | $1,800 |
| **Subtotal** | **≈ $16,400** |
| Contingency, 15% | ≈ $2,500 |
| **Total** | **≈ $18,900** (range about $16k–$23k) |

The full machine went up from about $11.5k in v13. The extra is mostly:
- turned drums (+$120 per drone)
- the 48 V battery and buck converter on each drone (+$50)
- the zoned heater (+$70)
- 48 V supplies in place of donor PSUs

## Cheapest next step: drum proof of concept ≈ $300–500
- 1 turned drum with a skin.
- 1 rig from a donor.
- A 24-zone heater strip, or a 4-zone strip at a narrower width.
- A flat heated bed on a slide.
- 2 springs.
- A stepper on the drum synced to a belt.

It tests the four gates in the feasibility report before any of the machine is built.

## Notes
- **48 V on the tubes:** left tube +, right tube −. Each drone draws about 4 A on average and 20 A at the heater peak. The battery covers the peaks and the short loss of contact in the bends.
- **Self-locking screws:** use T8×2 single-start screws everywhere a load must hold with the power off, tilt included. The donor T8×8 screws back-drive.
- **Klipper:** it runs on the donor boards, and the ESP32 bridges jobs over Wi-Fi. Timing comes from belt teeth and the home flag, not from Wi-Fi.
- **Prices:** EMT price from Friedman's ($10.59 per 10 ft stick). The rest are typical hobby-part prices from memory and haven't been checked.
