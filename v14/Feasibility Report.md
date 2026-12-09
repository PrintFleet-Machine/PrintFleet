# v14 feasibility report (2026-12-07)

## Short answer
- **The moving machine:** likely buildable. That covers the trucks on EMT, the loop, the queue columns, the shelf store and lift, and the rig swap. Expect one or two rebuild rounds on the trucks and bends.
- **The layer-transfer idea** (print onto a drum, then roll the layer onto the part with heat and pressure) is the part nobody has proven. It decides whether the whole machine is worth building.

| Part | Chance it works after normal iteration |
|---|---|
| Trucks, bends, columns, shelf store and lift, rig swap | ~70% |
| 48 V through the EMT, with brushes and a battery buffer | ~75% |
| Layer transfer bonds and releases cleanly (PLA/PETG, bench test) | ~30–40% |
| Layer transfer holds about ±0.1 mm, layer after layer, over 24"×24" | ~15–20% |
| **The whole machine prints good parts as designed** | **~10%** |

**Recommendation:** spend the next money only on the drum proof of concept, about $300–500 (a single turned drum, one rig, a 24-zone heater strip and a flat bed). If it passes the gates below, the rest of the design is in good shape to pitch to a maker.

**Drum test gates:**
1. The layer stays on the drum through a 12-minute wait.
2. At least 95% of the layer releases onto the part.
3. The bond is at least 50% of normal FDM layer strength.
4. The layer stays within ±0.1 mm in X and Y across 10 layers.

## Layer application, re-run (`physics_check.py`)
- **Throughput:**
  - A 24"×24" layer, 25% filled, at 0.2 mm, with 2 hotends at 12 mm³/s, takes 12.5 min per drone.
  - With 19 drones the print run moves at about 10 mm/s (24 in/min). The fleet adds about 0.72 in of height per hour (~2 kg/h PLA at full flow).
  - The 5-drone prototype adds about 0.19 in/h.
- **Heater:**
  - The earlier heater simulation needed about 70 kJ/m². I doubled it for slow-nip losses.
  - All 24 zones on draw 865 W. A typical part (~40% of zones on) draws about 350 W.
  - The heater is on 66 s per 750 s lap, a 9% duty. This is far better than the 1.6 kW estimate in v13 because the run is slow.
- **Nip pressure:** 0.17 MPa across the full line, up to 0.67 MPa on the printed roads only. Fusion bonding needs about 0.1–1 MPa, so this is OK.
- **Curvature:** layer strain from the drum curve is 0.1%, which is negligible.
- **Registration:** every drone locks to the same fixed GT2 belt, so all drones share one position reference (32 µm per microstep). The drum must roll without slip: under 0.1 mm over the 2'2.8" run.

**What the numbers can't tell us:**
- Whether a cold layer that sat on the drum for 12 minutes re-melts evenly through its thickness in the nip.
- Whether thin, isolated features (small dots, thin walls) peel off cleanly.
- How a warm drum skin ages after thousands of cycles.

Only the drum test answers these.

## Engineering checks

**Power on the EMT**
- Each drone draws 20.5 A peak with the heater on, and 4.1 A on average. The fleet draws about 110 A (5.3 kW).
- The EMT steel carries it: 1.5 mΩ/m per tube, so the drop is 0.3 V over a 6.5 ft feeder span. That only holds if **every coupling has a bonding jumper**.
- The brushes are rated about 25 A per pole against the 20.5 A peak. That is **tight** (see bug 3).

**Backing beam**
- With 2 drones on the run, the beam sags 0.077 mm at mid-span (38% of a layer).
- The sag moves with the drones, so it shows up as a small bow in each layer (see bug 5).

**Lead screws**

| Screw | Lead angle | Friction angle | Holds with power off? | Torque to raise |
|---|---|---|---|---|
| Store and lift, T8×2 | 5.2° | 10.2° | Yes, self-locking | ~0.1 N·m (tiny) |
| Tilt, donor T8×8 | 20° | 10.2° | No, back-drives | 0.3 N·m |

The tilt screw drops if power is lost (see bug 4).

**Clash sweeps** (7 sweeps over the whole motion): no real clashes.
- The truck contacts are rolling contact.
- The screw/nut overlaps are threads modelled solid.
- One 1.19 mm³ nozzle/drum touch on Drone 1:20 after the swap (see bug 6).

## Bug and risk list (most important first)
1. **The drum must be truly round.** The layer only works if drum runout stays under about 0.05 mm. A rolled sheet riveted over rings will not get there. **Fix:** use a turned aluminum tube, or a ground steel tube with a Kapton/PEI skin. This adds about $100–150 per drone.
2. **The 3" bends can't be made with a store bender.** A 3/4" EMT hand bender makes about a 5–5½" centreline radius (Klein 5.5", Ideal ~5.2", Milwaukee 5¼"). Making the bends larger would grow the frame, so instead:
   - build a 3" roller jig (steel or printed form plus a roller), and fill the tube with sand or use a bending spring;
   - test-bend 2–3 pieces first and check for flattening. The idlers need the tube to stay round within about 0.3 mm.

   If the jig fails, the fallback is a ½" EMT track (with smaller trucks), which bends tighter.
3. **The brushes are tight at the heater peak.** **Fix:** use 3 brushes per pole or larger faces (20×10 mm), or have the battery cover the heater so the rail only supplies the 4 A average.
4. **The tilt screw back-drives.** **Fix:** use a T8×2 screw for the tilt instead of the donor T8×8. The tilt moves are tiny anyway.
5. **The print run sags 0.077 mm with 2 drones on it.** **Fix:** add a middle hanger on each backing beam (the sag drops to about 0.01 mm), or use 2×2" tube.
6. **Nozzle-to-drum gap after a rig swap.** The model shows a 1.19 mm³ touch, so the dock pin heights decide the gap. **Fix:** after every swap, probe the gap with the drum touch-off, and make the dock pins adjustable.
7. **The donor Ender boards run on 24 V, not 48 V.** **Fix:** add a 48→24 V buck converter of about 10 A to each drone. Heaters and the nip zones can run straight from 48 V through MOSFETs.
8. **EMT couplings are poor electrical joints**, and the zinc on galvanized tube wears under the brushes. **Fix:** put a bonding jumper on every coupling and accept some brush dust (graphite plus zinc). Optionally scuff and wax the contact tracks.
9. **The GT2 belt ends need a lead-in taper** so the pulley teeth find the belt without a bump.
10. **The brushes lose contact for a moment in the 3" bends.** The battery covers it. Make sure the battery is sized for at least 30 s on its own.
11. **The idlers need about 0.5 mm of spring float.** The model shows up to 11 mm³ of idler contact in the bends. Real bends aren't perfect arcs and EMT varies about ±0.13 mm in diameter.
12. **48 V exposed tubes:** this is under the 60 V DC "safe low voltage" limit when dry. Still fuse each feeder segment, and use an E-stop that cuts the supply.

## What else might have been missed
- **Wear over time:** urethane tire flats from sitting parked, and graphite and zinc dust in the drum area. Add a brush shield.
- **Heat:** a closed chamber at about 40–50 °C for PETG/ABS could soften printed saddles. Print the saddles in PC or nylon, or machine them.
- **Software:** the scheduler, layer slicing that unwraps each layer onto the drum, the per-zone heater maps, and the swap logic. This is about as much work as the hardware.
- **Failed layers:** the fix-it drone covers patching, but a failed transfer could leave a partial layer stuck to the drum. The drum needs a cleaning step at the service station, not just the rig.

Sources for the bend radii: [Klein 51604 datasheet](https://data.kleintools.com/sites/all/product_assets/documents/brochures/klein/kleintools_datasheet_51604.pdf), [Ideal 74-047](https://www.mc-mc.com/Product/ideal-74-047), [Milwaukee 48-22-4081](https://zoro.com/milwaukee-tool-34-in-emt-iron-conduit-bender-48-22-4081/i/G408578016), [Greenlee bending catalog](https://www.scribd.com/doc/233463701/Greenlee-Bending-Catalog).
