# v12 "no front floor posts" (2026-12-06)

A new project. v11 and older versions are untouched.

## Latest version (2026-12-06)
- **Floor depth 7'11.3"** (v11 8'7.4", 8.1" shorter). Top depth 9'0.9" (unchanged). Height 7'11". Width 5'5.8".
- **GIF:** `V12 Smooth Flow.gif` (side view from the right / service side, 160 frames, about 2.3 MB).
- **Stills:** `renders/V12 Side.png`, `renders/V12 Three Quarter.png`.
- **Full model:** `V12 Full Machine.sc` (motion study "V12 Flow"), in the SolidCraft temp folder.

## What changed from v11
- The front floor posts are gone. The front of the frame is now the front-bend posts.
- The base side beams and the front base cross beam moved back to the front-bend posts.
- The small utility attic (top side beams, top cross beam, track hangers) is cantilevered 13.6" past the front-bend posts.
- Two diagonal knee braces (one per side, outboard of the drones) carry the cantilever.
- The transfer-rail side beams now start at the front-bend posts.
- Everything else is as in v11: utility drone at the front with the rotating corner, 10 shelves at the back over the black box, 19 print drones.

## Not checked or not done
- No stiffness check of the cantilevered attic or the knee braces.
- Clearances by math only (as v11); the knee braces sit on the frame post line, outboard of the drones.
- Not animated: shelf transfer, gap opening, rail extension, corner rotation.

## Build order
Use the SolidCraft temp folder as the output folder:
1. `v12_geo.py`
2. `gen_flow_v12.py`
3. `build_full_v12.py`
4. Run `v12_Base.json`, `v12_parts_all.json`, then `v12_all.json` (rollback off).
