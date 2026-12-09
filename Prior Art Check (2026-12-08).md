# Prior art check (2026-12-08, quick web search, not a legal search)

**Purpose:** to know which "first" we can honestly claim in public, since the project is open source and the goal is credit, not patents.

## Closest known work

| What | How it differs from ours |
|---|---|
| **Stratasys "layer transfusion" patent family**, now owned by Evolve Additive Solutions (e.g. US 9,720,363, 8,718,522, 9,904,223). This is the commercial **STEP** process. | It images each layer from thermoplastic **powder** (like a laser printer), carries it on a **belt**, heats it and presses it onto the part. It is the same *layer-transfer* idea, but not extruded, not on a drum, and it uses one big fixed machine. |
| **US 2005/0208168**: a drum rolls over the part and deposits sintered powder layers | Drum transfer, but from powder sintering, not FDM. |
| **US 10,272,664**: parts on platforms carried around a rotating drum | The parts move on the drum; layers are not printed on it and transferred. |
| **US 9,290,038**: extruded thermoplastic adhesive printed on a carrier, then heat-pressed onto a substrate | Labels and graphics, not structural parts, and not built up layer after layer. |
| **Multi-head FFF**: Autodesk Project Escher, WPI multi-head printer, RIT concurrent multi-nozzle work; patents on conveyors and looped tracks carrying parts past heads | Many heads on **one** part is known. The heads sit on gantries, or the **part** moves past fixed heads. |

## Not found
- FDM/extruded layers printed onto a **rotating drum** and rolled onto the part.
- Printing **while the carrier travels** (heads riding on the drone).
- A **fleet of self-driving drones** on a closed track, each carrying its own layer to one shared part.

## Claims to use
- Safe: "the first open-source drone-fleet 3D printer", and "as far as I can find, the first to print FDM layers on a moving drum and roll them onto the part".
- Credit the idea's relatives on camera: "Stratasys/Evolve transfer powder layers on a belt; this does it with ordinary filament, on a fleet."
- Avoid: "first ever layer-transfer 3D printing."

A quick search can miss things. Ask viewers for prior art early: it builds credibility either way.

## Sources
- [AM 101: STEP (Additive Manufacturing Media)](https://additivemanufacturing.media/articles/am-101-selective-thermoplastic-electrophotographic-process-step)
- [US 9,720,363 (Justia)](https://patents.justia.com/patent/9720363) and [US 9,904,223 (Google Patents)](https://patents.google.com/patent/US9904223)
- [US 2005/0208168 (Google Patents)](https://patents.google.com/patent/US20050208168)
- [US 10,272,664 (USPTO)](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10272664)
- [US 9,290,038 (USPTO)](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/9290038)
- [WPI multihead 3D printer](https://digital.wpi.edu/downloads/6h440v02x)
- [Multi-head FFF bonding (Fabbaloo)](https://www.fabbaloo.com/news/researchers-target-multi-head-fff-bonding-for-throughput-gains)
- [Multi-nozzle printing (Hackster)](https://www.hackster.io/news/new-multi-nozzle-3d-printing-technique-dramatically-improves-print-speed-17bda28d5efe)
