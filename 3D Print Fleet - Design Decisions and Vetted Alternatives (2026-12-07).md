# 3D Print Fleet: design decisions and vetted alternatives (2026-12-07)

**For the AI working on the v14 design.** This report comes from a separate design review chat. It has two parts:

- **Part A** lists the design decisions and additions that came out of the review. Fold them into the current design: CAD, `README.md`, `Feasibility Report.md` and `Rough Parts List and Cost.md`.
- **Part B** lists the alternative concepts that were already looked at and turned down. **Don't propose them again** as replacements for the drum fleet. The one exception is the multi-head gantry, which is the fallback **only if Gate 1 fails**.

Read this alongside the existing project brief. The brief's owner rules still apply: heads print on the drone while it travels, the line never stops, drones hang like gondolas, it stays cheap and DIY (no laser cutting), and sizes are in imperial units (mm for small things).

**Note:** the owner has since made the drones much smaller than v14. That makes room for the bigger print rigs described below. Check every dimension here against the current drone, not against v14.

All numbers here are back-of-envelope estimates. None has been tested. Several come from an earlier 1-D heat model that used a 1 m wide drum at 175 mm/s; they have been scaled to 24" here.

---

## Part A: Design decisions and additions

### A1. The headline: hot-pressed layers, aiming for equal strength in every direction

**What we found.** Normal FDM printers barely press: the nozzle squishes the bead for a split second over a tiny patch. Two things make the bond between layers the weak point:
- the joint stays hot for only about a second
- gaps are left between the round beads

Between layers, a part is often only about 50–80% as strong as along a layer, depending on material and settings.

The drum's nip applies **real, controlled pressure** and lets us choose **how long the joint stays hot**. It squeezes the beads into each other, closes the gaps and flattens each layer to an exact height. Evolve's STEP process, a commercial toner-transfer printer, was marketed as giving close to injection-molded properties for the same reason. We can't vouch for their numbers.

**Design position.**
- Pressure is the main selling point, not just a step in the transfer. The goal is **parts that are as strong between layers as along them**, which no FDM printer can claim.
- The ceiling is the solid plastic itself. "150% of FDM's between-layer strength" is only possible where FDM reaches about 65% or less, which is common. Phrase claims relative to the plastic.
- The old Gate 1 pass mark of "≥50% of normal FDM layer strength" is withdrawn. The new marks are in section A10.

**What to add to the design.**
- Nip pressure has to be **controlled and measured**, not just set. Load cells on the backing beam or the drum mount, plus a feedback loop holding pressure per material.
- Nip pressure becomes a **per-material setting**. v14's ~300 N is a starting point; the right value comes from testing.
- The **backing beam's sag** is already a known item. It has to stay small at the higher pressures the tests may call for.
- Pressure pushes melt sideways. The **support ring (section A4) acts as a dam** that holds it in, which is what makes high pressure safe for edge accuracy.

### A2. A slow pass costs nothing: the fleet sets the time budget

**What we found.** The pass only has to keep up with the fleet. A new layer is due only when the next drone has finished printing, so the pass can take up to the whole gap between layers.

- One head prints a 24"×24" layer at 25% infill in about **23 min**, which is about 25 g of plastic at 12–15 mm³/s. That matches the brief's 12.5 min per 2-head drone.
- **Time between layers ≈ 23 min ÷ total heads in the fleet.**

| Heads in the fleet | A layer is due every | Pass speed over 24" | Maximum height per hour (0.2 mm layers) |
|---|---|---|---|
| ~23 | 60 s | 0.4"/s | 0.47" |
| **~38 (v14: 19 drones × 2)** | **~36 s** | **~0.67"/s** | **~0.8"** |
| ~46 | 30 s | 0.8"/s | 0.94" |
| ~140 | 10 s | 2.4"/s | 2.8" |
| ~275 | 5 s | 4.8"/s | 5.7" |

These are best-case numbers that ignore head travel and retractions.

**Consequences.**
- v14 can already pass about **10× slower** than the 175 mm/s (6.9"/s) the earlier heat model assumed. That gives the joint about 10× longer hot and under pressure.
- **The pass time sets the machine's speed limit.** If a strong bond needs a 30 s pass, the machine tops out near 1"/h however many drones it has. The order is:
  1. The strength test picks the pass speed for each material.
  2. The pass speed sets the speed limit.
  3. The fleet is sized to reach that limit and no further.
- Slower isn't automatically better. Too long hot can make the layer sag or smear, and heat can soak into the part. The bench test has to try several speeds to find the best one.
- **A slow pass cuts the heater's peak power.** The earlier model put about 70–115 kJ into each square metre of layer, which is about 26–43 kJ for a 24"×24" layer:

| Pass time | Heater power | Current at 48 V |
|---|---|---|
| 5 s | 5–9 kW | 110–190 A |
| 36 s | 0.7–1.2 kW | 15–25 A |

  This largely solves v14's known problem with brush current at the heater peak. It's an estimate only: the heat model wasn't re-run at slow speeds, and heat soaking deeper may change it.

**What to add.**
- The pass speed is variable and set per material (and per layer if needed).
- Heater power follows the pass speed, so energy per area stays constant.
- The scheduler works out the time between layers from heads, materials and how full each layer is, and stretches the pass to fill it, up to the best speed found in testing.
- Optional, from an earlier version: let 2 or more drones work the print run at once, back to back (v14's tilted run already allows a train). That raises the speed limit when the pass is the bottleneck.

### A3. Heat the joint, keep the drum cool, cool the top, not the joint

**What we found** (earlier heat model, consistent with label-printer ribbons and DTF film):
- **A short, hot heater aimed into the wedge** where the layer meets the part welds well. That's about 0.8" (20 mm) long at about 190–260 W/in² (30–40 W/cm²). A long heater wrapped around the drum only heats the layer's outer face; the joint stays cold and doesn't weld.
- **Keep the drum skin cool, at about 70–100 °F.** The face against the drum stays cool and lets go. The face against the part is hot and welds.
- **Air knives after the nip** bring the new layer back to temperature in about 1–3 s.
- **Don't cool the joint itself quickly.** It needs time hot to bond, and a sudden chill locks in stress and curl. Cool from the drum side and from the top only.

**What to add.**
- Cooling for the drum: a chilled drum (for example, air or liquid through the hollow shaft), or a **chill roller just after the nip** that touches the drum's back.
- Don't use a cold scraper blade on the drum. It wears the Kapton/PEI skin and catches thin features.
- Air knives after the nip, aimed at the top of the new layer.
- The heater, the chill hardware and the air knives move with the nip. Put them wherever v14 puts the 24-zone heater: on the drone, or on a print-run carriage.
- Keep the 24 zones: only zones over plastic switch on.

### A4. The support ring: a dissolvable fence around every outer edge

**Decision.** Every outer edge in every layer gets a dissolvable support ring at least about 2 mm (0.08") wide. Nothing goes inside the part. An isolated dot gets a full ring of support around it.

- **Its job is to be a fence and a dam during the transfer.** It keeps the layer from shifting and holds squeezed-out melt in.
- **It doesn't need to bond to the build material**, since it gets dissolved anyway. So a pair like PETG with a support it won't stick to is fine for the ring.
- **Each ring must bond to the ring below** (support to support) so the rings form a stable wall.
- **Normal support under overhangs is still needed.** It only has to touch the part, not stick to it.
- **Breakaway support is ruled out.** Support must dissolve.
- **Known limit:** a ring doesn't help a small isolated feature let go of the drum. That still depends on how hard the drum skin grips (Gate 1 sub-risk).
- **Cost:** on thin shell parts the ring can use about as much material as the part. Keep it as narrow as testing allows.

**Matched pairs.** The support goes through the same nip heater as the build material, so pairs must have overlapping temperature windows:

| Build material | Dissolvable support | Notes |
|---|---|---|
| ABS, ASA | HIPS (dissolves in limonene) | Best first pair: the heat model gave them the same drum temperature and heater setting |
| PLA, TPU | BVOH (or PVA) in water | BVOH handles reheating better than PVA |
| PC, nylon | High-temperature water-soluble or lye-soluble supports | They exist and cost more |
| PETG | Choose by temperature window | The support doesn't need to stick to PETG |

- PVA breaks down when reheated. The earlier model rated it "avoid" for transfer.
- Each print rig carries one build-and-support pair, or more (section A5). The support is chosen from the build material.

### A5. More rails, more heads, more spools per print rig

**Decision.** Two heads per drum is not a requirement. A rig can carry **several axial rails at different angles around the upper part of the drum**, with **several heads per rail** and **many spools**.

**Geometry.**
- The upper half of a 7.6" drum is about 12" of surface. At about 2.4" per rail, that's **about 5 rails**.
- Heads sit radially, square to the drum surface.
- **The sides of the drum are fine to print on.** At bead scale gravity hardly matters: a 0.4 mm bead's weight is about 5% of its surface tension and stickiness.
- **Avoid the underside**, because of nozzle ooze, debris falling into the heads, and access. That's a practical limit, not a physics one.
- **Heads park off the ends of the drum.** Each rail can carry several heads, and the ones not printing park beyond the drum. The drone gets wider by the parking space on one or both sides. This is the only real limit on heads per rail.
- The rig can carry **about 10 or more spools** (for example 5 per side), now that the drones are smaller.

**The catch for speed: every head shares one forward-and-back motion.** On the drum, forward-and-back is the drum turning, so every head on the drum shares it. Each head only has its own side-to-side motion along its rail. Two heads can't trace two different outlines at the same moment.

**How to use the heads:**
1. **Several materials, one after another: no limit.** Print the whole layer in material A, park that head, print material B, and so on. The queue has plenty of time, and no desktop printer can do 10 materials without waiting 10× per layer. This is a selling point.
2. **Infill together.** Infill and solid fills are mostly straight lines across the drum, along the rails. Several heads each print their own band of the drum width at once while the drum steps. Infill is most of the plastic.
3. **Outlines one head at a time,** with full control of the path.

**What to add.**
- Rig CAD: up to about 5 rails, parking at the drum ends, more spools.
- A gap check for each rail (each rail sits at a different angle, so the nozzle-to-drum gap needs probing per rail). v14 already lists probing the nozzle gap after a swap.
- A drum position sensor (encoder) good enough for registration across rails.
- Slicer and scheduler changes:
  - split each layer into outlines (one head at a time) and infill bands (in parallel)
  - assign materials to heads
  - order the heads so they never collide in the parking zones
- Re-cost the drone: fewer, bigger drones are cheaper (section A6).

### A6. Fleet sizing: speed comes from heads, not drones

- **Throughput ≈ total heads in the fleet × flow per head.** 20 drones with 8 heads each is about as fast as 80 drones with 2 heads each.
- **Fewer, bigger drones are much cheaper:** fewer drums, trucks, controllers, heaters, brushes and batteries. Moving to more heads per rig is the right direction.
- The pass-time limit in section A2 still applies. Adding heads beyond what the chosen pass time can absorb buys nothing.
- Uneven layers don't matter: every drone prints whole layers, so no head waits on another region. A multi-head gantry can't say that (section B).

### A7. Spools and refills: the machine never has to stop

- At 24"×24" and 25% infill, a layer is **about 25 g** before support, and about 95 g if solid.
- A ¼ kg spool lasts **about 10 layers**, not 20. A 1 kg spool lasts about 40 layers.
- What matters is the machine's total rate. At about 2.5 kg/h with ¼ kg spools, that's **about 10 rig swaps an hour** across the fleet. At ≤10 s per swap, that's **under 2 minutes of swapping per hour**.
- One refill station keeps up. Several stations give a lot of spare capacity.
- **Decision:** print straight through, and refill or swap rigs while the others keep going. Spool size per rig can follow the drone's space, since rigs swap easily.

### A8. Material compatibility: almost every filament can be transferred

- Every filament is a thermoplastic, so it can be remelted. It was melted once to make the filament and again in the hotend. The nip only reheats the bottom face, briefly. Materials that can't be remelted (thermosets) can't be made into filament at all.
- **Easiest to weld:** amorphous plastics such as ABS, ASA, PC, PETG and HIPS. They soften gradually, so the joint welds without a full melt.
- **Narrower window:** semi-crystalline plastics such as nylon, PP, PEEK and partly PLA. The joint has to get above the true melting point. They're still workable: the earlier heat model ranked PA12 the best.
- **Needs care:**
  - foaming filaments (lightweight PLA): reheating can collapse the foam
  - filaments meant to be crystallized by annealing: anneal the finished part, not each layer
  - wet nylon, PC or PETG: dry them as for normal FDM
  - fiber-filled blends: fine, but fibers don't cross layers, as in FDM
- **Drum skin:** Kapton about 50 µm thick over a metal drum was best in the earlier model, with 0.2 mm PEI second. PEI softens around 355 °F, which rules it out for PC. Bare metal never works: it pulls heat out too fast.

### A9. The drum's curve doesn't matter

A 0.2 mm layer on a 7.6" drum is bent by about **0.1% strain**. It won't notice being flattened onto the part. A flat-sheet carrier gains nothing here.

### A10. Revised Gate 1 bench test

**Pass marks (they replace the old ≥50% mark):**
- **Strength:** coupons made by drum transfer reach **≥90% of the between-layer strength of normally printed coupons** in the same material. The target is **≥100%**, and the stretch goal is to approach the normal coupons' along-layer strength.
- **Release:** at least 95% of each layer releases cleanly.
- **Registration:** within ±0.1 mm over 10 layers.
- **Holding:** a layer stays on the drum for as long as the queue takes.

**Method:**
- First pair **ABS with HIPS**, then **PLA with BVOH**.
- Try **several pass speeds**, from about 0.4"/s to 2.4"/s, and **several pressures**. Record:
  - between-layer and along-layer strength
  - how far edges squeeze out (with and without the support ring)
  - small isolated features: do they release?
  - layer height accuracy
- The heat setup is the A3 one: a short wedge heater, a cool drum and air knives.
- Print the comparison coupons on a normal FDM printer from the same filament spool, and test them the same way.

### A11. Pitch lines (only after Gate 1 passes)

- "Every layer is hot-pressed. FDM's weak direction goes away."
- "As many materials per layer as the rig has spools, with no wait per material."
- "It never stops: refills and repairs happen while the other drones keep printing."
- "Speed comes from heads, and you add heads by adding drones."

---

## Part B: Alternatives already vetted and rejected (don't propose these again)

### B1. Why the drum is still the best option

- It keeps everything that makes FDM good for DIY: cheap hotends, almost any filament, many materials.
- It also gets many heads working on one layer, more than could physically fit over a 24"×24" bed.
- It only touches the part along a **thin moving line**. Heat, pressure and peel all happen there, which needs little force and makes the pressure advantage in A1 possible.
- Every other way of printing a whole layer at once either:
  - needs industrial hardware, or
  - fails the material, strength or DIY rules, or
  - is a drum laid flat with extra handling.

### B2. Rejected concepts

| Concept | What it was | Why it was rejected |
|---|---|---|
| **Glue sheets** (adhesive film or PVA "detergent sheet") pressed between layers | Print onto a bonding sheet, then press the whole sheet onto the part | The sheet also covers empty areas and support, so it ties the support to the part. That means cutting each sheet to shape (LOM's waste problem, and it needs a cutter). A dissolvable sheet becomes a weak, water-sensitive layer inside the part. Strength would equal the glue's. |
| **Glue powder on the drum** (DTF style) | Dust hot-melt glue on the printed layer so the nip only melts the glue | Strength equals the glue's, not the filament's. It adds a material. A stiff glue in a flexible TPU part would crack. It breaks the "any filament, full strength" promise. |
| **Flat heated press** (whole layer at once) | A platen presses a whole printed sheet onto the part | 576 in² even at 15 psi is about 8,600 lbf (4+ tons) against the nip's ~67 lbf, which an EMT or 2x4 frame can't take. It heats through the layer, so the joint stays cold and doesn't weld. The whole area peels at once, with strings and suction. |
| **Flat carrier sheets with a roller** (print on flat sheets, flip, roll on) | A sheet-fed version of the drum | It's the same physics as the drum (it is a drum laid flat), plus sheet handling. The curve isn't a problem (A9), so the only gain is a flat print surface. Parked, and not worth a redesign. |
| **Framed-film drone** (drone carries a stretched flat film instead of a drum, with an off-contact roller like a squeegee) | Like the line above, but keeps the heads on the drone | Same as the line above. The drone gets about 26" long, against the 7.6" drum. Parked. |
| **Mesh "faux silkscreen" melt-through** | Print onto a fine mesh, then press with heat so the plastic melts through onto the part | It needs the whole layer fully melted, so edges spread sideways. The heater touches the plastic, so it needs a non-stick skin, which makes it a drum again. Lifting the mesh pulls strings, and the mesh needs cleaning every cycle. The pressure and time needed don't fit the nip. My odds: 10–20%. |
| **Heated stainless mesh** (the mesh itself as the heater at the joint) | Run current through the mesh | Idea only. The mesh would stay in the part, or else see the line above. Not pursued. |
| **Pixel gate plate** ("solid-state" plate of individually switched holes over a melt pool, pressed through by a roller) | The "print the whole layer like a screen" goal | Plastic melt is 10–50 million times thicker than air and 10,000–100,000 times thicker than inkjet ink, so moving micro-gates can't work. Heat-switched freeze gates (as in injection-molding thermal gates) are possible in principle, but: (1) a heater at every hole is impossible to DIY; (2) at 0.2 mm pitch, holding hot and frozen neighbors apart is close to impossible, and only 1–2 mm pixels are plausible; (3) peeling the plate off 576 in² is the resin printers' FEP peel problem; (4) speed is capped by how fast plastic can be melted (a DIY pellet extruder does about 1–3 kg/h, about what v14 already reaches), so it isn't faster, only different. Industrial at best. |
| **Single row of switched gates** (a "digital slot die" swept across the part) | One row of ~3,000 gates instead of a full plate | Fine features need each gate to switch in about 10 ms. Heat-switched gates take about 0.1–0.4 s. The die body has to hold thousands of lbf: machined steel, not DIY. |
| **Laser-cut stencils, recycled into new sheets** | Screen printing with a new stencil per layer | Islands fall out of stencils. A 24" part at 0.2 mm needs about 3,000 different stencils. The cutter traces every outline and infill path, so it's dot-by-dot again. A plastic stencil melts under 450 °F melt. Recycling sheets is a second factory. It needs laser cutting. It only pays off for **repeated identical layers** (Exentis does industrial 3D screen printing with pastes); armor layers all differ. |
| **Powder sintering** (SLS, HP Multi Jet Fusion, high-speed sintering, mask sintering) | Fuse a whole powder layer with IR or a laser | The whole bed is held just under melting for the whole print, so warm-up and cool-down take about a day and the machines cost $10k and up. Powder is limited to nylon 12/11, TPU, PP and PEEK; it costs several times as much as filament, needs regular fresh powder and can't be made by a home grinder. The dust is a breathing hazard. A one-off part wastes a huge heated bed (several hundred pounds of powder for 24"×24"×6'). Mostly one material and color. Its strengths (no support, print-in-place joints) are noted, but it's not a DIY fit. |
| **Resin printing** (LCD masking, MSLA) | An LCD masks light to cure a whole resin layer | The resin materials are brittle, costly and can't be recycled. It doesn't fit the grinder plan. |
| **Toner transfer** (Evolve STEP) | Laser-printer toner layers fused one at a time | Industrial, and toner materials are specialized. Its claimed properties support the pressure argument in A1. |

### B3. The one real competitor: the multi-head gantry (fallback only)

- One 24"×24" bed with about 8–12 heads printing straight onto the part.
- **No transfer risk:** it's normal FDM strength by default.
- **But about ¼ to ⅓ of the drum fleet's throughput.** Only about 8–12 heads fit before they collide, against about 38 heads in v14, and more with bigger rigs (A5). Heads also sit idle 30–40% of the time, because the slowest region of each layer holds everyone up.
- It can't match the drum's hot-pressed layer bonds (A1) or its unlimited materials per layer (A5).
- **Rule:** don't propose it as a replacement. It's the **fallback only if Gate 1 fails**. In that case the frame, shelves, fix-it drone and refill work carry over.

---

## Part C: Checklist for the design AI

1. Add load-cell-controlled nip pressure and a variable pass speed with heater power that follows it. Update the brush current and heater power estimates (A1, A2).
2. Add drum cooling (chilled drum or a chill roller), and air knives after the nip. Confirm the short wedge heater layout (A3).
3. Add the support-ring rule and the matched-pairs table to the slicing and material docs (A4).
4. Redesign the print rig with up to about 5 rails, heads parked at the drum ends, about 10 or more spools, gap probing per rail and a drum encoder (A5). Check it against the owner's new, smaller drone.
5. Update the scheduler: infill bands in parallel, outlines one at a time, materials in sequence, and a pass time stretched to the time between layers (A2, A5).
6. Re-cost the fleet as fewer drones with more heads (A6). Redo the refill math with about 25 g per layer at 25% infill (A7).
7. Replace the Gate 1 pass marks and test plan with A10, and update the feasibility odds to match.
8. Add the Part B table to the feasibility report as "alternatives considered", so they aren't reopened.
