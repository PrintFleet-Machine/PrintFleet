# Rough parts list and cost (2026-12-06, v13 layout)

Rough planning numbers, not quotes. Prices are US, late 2026. Filament is not included.

## Assumptions
- **Machine:**
  - 19 print drones plus 1 drone in the service bay, so 20 drone bodies.
  - 1 fix-it drone.
  - 23 print rigs: 20 in use and 3 spares in the black box.
  - 2 rig carriers.
  - 12 shelves: 10 stored, 1 on the lift and 1 spare.
- **Track:** the v13 loop is about 33 ft per side, so about 66 ft of 3/4" EMT track.
- **Motors:**
  - 2 per drone body (drum and drive).
  - 4 per rig (2 head X and 2 extruders).
  - About 5 on the fix-it drone.
  - About 9 in the machine (tilt, shelf storage, lift, rails, gate, rig carriers).
  - That's about 146 steppers in total.
- **Donor printers:** used Ender 3 / Ender 3 Pro / V2, at about $80 each. Asking prices are about $65–$80 used, and refurbished V3 SEs were about $86 earlier this year.
  - Each one gives 4 steppers, 1 mainboard (4 drivers and 2 heater outputs), 1 hotend and extruder, and a 24 V 350 W PSU.
  - It also gives 2 GT2 belts with pulleys and idlers, a T8 lead screw, about 13 V-wheels, aluminum extrusions, a spool holder, a bed and a display.
  - **40 donors** cover the motors (160) and boards (2 per drone body, which gives each drone 8 drivers for its 6 motors). Hotends fall 7 short, so buy them separately.

## Cost

| Group | What | Qty | Each | Total |
|---|---|---|---|---|
| **Donors** | Used Ender 3-class printers | 40 | $80 | **$3,200** |
| | Extra hotend kits (Ender style) | 10 | $12 | $120 |
| **Drone body** (×20) | Drum, 24" long, rolled sheet over formers | 1 | $30 | |
| | Nip IR heater and holder (see heater note) | 1 | $25 | |
| | Right-angle drives at both ends, cross shaft, bearings | 1 set | $25 | |
| | Truck bars and hardware (V-wheels and GT2 pulley from donors) | 1 set | $10 | |
| | Raspberry Pi Zero 2 W (Wi-Fi, runs Klipper for its 2 boards) | 1 | $18 | |
| | Battery buffer (small 24 V Li-ion pack with BMS) | 1 | $35 | |
| | Rail brushes, diodes, fuse | 1 set | $15 | |
| | Rig connector, wiring | 1 set | $20 | |
| | Fasteners, printed parts | 1 set | $10 | |
| | *Per drone body* | | *$188* | **$3,760** |
| **Rigs** (×23) | Rig frame bits, rig connector half, fasteners. Motors, hotends and extruders come from the donors. | 23 | $15 | $345 |
| **Fix-it drone** | Extra hardware (gantry from 1–2 donors) | 1 | $60 | $60 |
| **Track and frame** | 3/4" EMT for the track, 10 ft sticks | 9 | $11 | $100 |
| | EMT bender | 1 | $45 | $45 |
| | Frame (EMT, wood or donor extrusion) and fittings | lot | | $500 |
| | Track brackets (printed) and bolts | ~100 | | $70 |
| | Print-run timing belt, 10 mm fiberglass or steel core, both sides | ~10 ft | | $30 |
| | Tilt: pivot bearings, sleeve (1/2" EMT inside 3/4"), angle sensor. Screws and motor from donors. | 1 | | $35 |
| **Shelves** | Shelves, 24" × 24" with a print surface | 12 | $35 | $420 |
| | T8 × 2 mm single-start lead screws, storage (~20") | 4 | $12 | $48 |
| | T8 × 2 mm single-start lead screws, lift (~31") | 4 | $20 | $80 |
| | Half nuts (brass nuts cut, or printed with spring float) | 96 halves | | $72 |
| | 3-stage over-travel telescoping slides (43" reach from 24") | 1 pair | | $120 |
| | Rail drive bits, cross shaft, out/home switches | 1 | | $40 |
| **Service bay** | 2 rig carriers, swing gate, support tabs, basic clean station (brush, purge bin, camera) | lot | | $225 |
| **Electrical** | Power rail: aluminum or copper strip on printed standoffs, about 66 ft per conductor. Fed in segments from donor PSUs. | lot | | $150 |
| | Wi-Fi access point | 1 | $50 | $50 |
| | Scheduler PC (or use one you have) | 1 | $150 | $150 |
| | E-stop, contactor, breakers, fuses | 1 | $80 | $80 |
| | Wiring, connectors | lot | | $150 |
| | Heater supply on the print run (placeholder, see note) | 1 | $150 | $150 |
| **Subtotal** | | | | **≈ $10,040** |
| Contingency 15% | | | | ≈ $1,500 |
| **Total** | | | | **≈ $11,500** (range about $9k–$14k) |
| *Optional walls* | *Coroplast (about $225) or polycarbonate (about $720), about 280 sq ft* | | | *$225–$720* |

## Where the money goes
- **Drone bodies (about 37%) and donors (about 32%)** are most of the cost.
- **Fewer drones is the biggest lever.** Dropping columns C2/C3 (9 print drones instead of 19) cuts about $3.5k.
- **Donor leftovers lower the cost further:**
  - The 40 Ender frames give roughly 390 ft of aluminum extrusion, enough to build most of the frame. That would cut the $500 frame line to about $150 of brackets and T-nuts.
  - The displays, beds and glass that aren't needed can be resold, roughly $10 each, so about $400 back.
  - The donors also give 40 PSUs, so there are plenty of spares.

## Notes and open questions
- **Heater power is the biggest electrical unknown.** An earlier estimate put the nip IR heater at about 1.6 kW per drone at 50 mm/s full coverage. At 24 V that's about 67 A, which is too much for sliding brushes.
  - Options are a separate higher-voltage contact on the print run only, or a much smaller heater at slower speed.
  - The bench test should settle this.
- **The rest of each drone runs on the 24 V rail.** That's 2 hotends, 6 steppers and the electronics, about 120 W, or about 5 A per drone.
  - Feed the rail in segments from several donor PSUs.
  - The battery carries the drone across segment gaps, the pivot and the telescoping sleeve.
- **Lead screws should be single-start (2 mm lead).** These hold the shelf stack with the power off. The donor screws are 8 mm lead and can back-drive under load, so use those for the tilt.
- **Klipper firmware runs the Ender boards.** One Pi Zero 2 W per drone runs both boards over USB and receives jobs over Wi-Fi.
  - Jobs are sent ahead of time.
  - Print timing comes from belt tooth counts and the home flag, not from network timing, so Wi-Fi delays don't matter.

## Sources for prices
- Used Ender 3 class: [eBay Ender 3 listings](https://www.ebay.com/b/Ender-3-3D-Printers/183063/bn_7115149350), [refurbished Ender 3 V3 SE deal](https://slickdeals.net/f/19466043-refurbished-creality-ender-3-v3-se-3d-printer-250mm-s-print-speed-auto-leveling-86-40-ac-ebay)
- 3/4" EMT, 10 ft: [Friedman's, $10.59](https://www.friedmanshome.com/3-3-4-in-x-10-ft-emt-metallic-tube-conduit-1021576)
- All other prices are typical hobby-part prices from memory, not checked.
