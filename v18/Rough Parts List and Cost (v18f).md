# Rough parts list and cost, v18f (2026-12-08)

Rough planning numbers, not quotes. US prices, late 2026. Filament for printing parts *is* included; filament for customer prints isn't. It replaces the v14 estimate ($18.9k), which had 20 drones with only 2 hotends each.

## Per-unit build-up

### Drone bodies (13)

| Item | Cost |
|---|---|
| Turned aluminium drum, 7.6" × 32.7", axle and bearings | $200 |
| Drum skins, Kapton + PEI | $30 |
| 24-zone nip heater, MOSFETs, thermistors | $95 |
| 3-wheel trucks, 2 per drone | $35 |
| Drive motor, gearbox and belt pinion | $35 |
| Power-rail collector shoe | $15 |
| ESP32 board and drivers | $20 |
| 48 V battery buffer with BMS | $60 |
| 48→24 V buck converter | $25 |
| Encoder, wiring, springs, printed parts | $40 |
| **Per unit** | **$555** |
| **× 13** | **$7,215** |

### 8-head rigs (13 + 3 spare = 16)

| Item | Cost |
|---|---|
| 4 used Ender 3 donors: 4 hotends, 16 steppers, 4 boards | $320 |
| 4 extra hotend + extruder kits | $100 |
| 4 MGN9 rails, 8 carriages | $80 |
| Belts, pulleys, idlers for 8 heads | $50 |
| 8 × ¼ kg spool hubs, filament guides | $10 |
| Rig frame, connector, dock pins, wiring | $35 |
| **Per unit** | **$595** |
| **× 16** | **$9,520** |

### Track and frame

| Item | Cost |
|---|---|
| ¾" EMT, 12 sticks | $130 |
| Printed 3" corners and entry ramp parts | $60 |
| Full-length GT2 drive belt, both sides | $75 |
| Frame steel and fittings, 7'11" × 6'3.5" × 8' | $600 |
| Insulating saddles and hangers | $90 |
| Print-run backing beams, tilt screws, sensor | $100 |
| **Group total** | **$1,055** |

### Power and control

| Item | Cost |
|---|---|
| 2-pole power rail (aluminium bus + printed profile) and feeders | $400 |
| 48 V supplies, 1.5 kW × 3 | $990 |
| E-stop, contactor, breakers, fuses | $160 |
| Wiring and connectors | $150 |
| Wi-Fi access point | $50 |
| Scheduler PC | $150 |
| **Group total** | **$1,900** |

### Print run

| Item | Cost |
|---|---|
| Chill roller, air knife, pump | $120 |
| Shelf load cells for press force | $100 |
| **Group total** | **$220** |

### Shelves and lift (12 shelves)

| Item | Cost |
|---|---|
| Shelves, screws, half-nuts, slides, drive (v14 figure) | $810 |
| **Group total** | **$810** |

### Service bay and fix-it drone

| Item | Cost |
|---|---|
| Rig service station | $250 |
| 4 rig carriers | $240 |
| Swing gate, drum scraper | $90 |
| Fix-it drone (donor gantry) | $150 |
| **Group total** | **$730** |

### Spool bay

| Item | Cost |
|---|---|
| 8 × 5 kg spool holders, 8 refill feeders, enclosed runs, door | $250 |
| **Group total** | **$250** |

### Printed parts filament

| Item | Cost |
|---|---|
| PETG / PA-CF for printed parts | $200 |
| **Group total** | **$200** |

## Totals

| Group | Total |
|---|---|
| Drone bodies (13) | $7,215 |
| 8-head rigs (13 + 3 spare = 16) | $9,520 |
| Track and frame | $1,055 |
| Power and control | $1,900 |
| Print run | $220 |
| Shelves and lift (12 shelves) | $810 |
| Service bay and fix-it drone | $730 |
| Spool bay | $250 |
| Printed parts filament | $200 |
| **Subtotal** | **$21,900** |
| Contingency, 15% (first build) | $3,300 |
| **Total, standard nozzles** | **$25,200** |

Range: about $21,000–$32,000. The rigs are the biggest line: 128 heads is 64 donor printers' worth of hotends, motors and boards.

## Options

- **Heavy-head rig set** (1.2 mm ultra-high-flow, for the ~2–4 h prints). Melt rate is what limits these, so the head count matters less than it looks. Modeled on the 6' solid figure at 0.8 mm layers, 13 drones:

  | Heavy rig | Per rig | 16 rigs | 13 rigs | 50 mm/s | 100 mm/s |
  |---|---|---|---|---|---|
  | 8 heads | ~$1,750 | ~$28,000 | ~$22,750 | 3.4 h | 1.9 h |
  | **4 heads (one per rail)** | **~$900** | **~$14,400** | **~$11,700** | **3.7 h** | **2.7 h** |

  At 50 mm/s a 4-head rig loses under 10%. At 100 mm/s, 20 drones with 4-head rigs get back to 2.1 h. The press speed the bond allows (Step 1–4 tests) decides whether 8 heads ever pay off.
- **Lean standard rigs: 6 heads, 6 master spools.** Same 4-rail rig frame with 6 of its 8 head slots filled, so it upgrades to 8 later without a redesign. About $466 per rig (3 donors + 3 extra hotend kits) instead of $595, and 6 × 5 kg master spools instead of 8. Saves about $2,100 (about $2,400 with contingency): **total ≈ $22,800**. Print time on the 6' figure at 0.2 mm is unchanged at 50 mm/s (13.4 h) and goes from 6.7 h to 7.2 h for the solid at 100 mm/s (the hollow suit is unchanged). You give up 2 of the 8 colours or materials per drone.
- **Layered printed drums** instead of turned aluminium: about $70 each instead of $200, saving about $1,690 over 13 drones, if the Step 1 runout check passes.
- **Fewer drones:** 5–6 drones give the same print time as 10–13 at a 2"/s press speed with wider spacing (v16 print-time model). Each drone left out saves a body and a rig, about $1,150.

## Notes
- Donor printers: used Ender 3-class at about $80. Their 24 V supplies and beds are left over and can be resold.
- The power-rail, frame-steel and spool-bay lines are the least certain. Check them against real quotes before buying.
- Prices are typical hobby-part prices, not checked against current listings.
