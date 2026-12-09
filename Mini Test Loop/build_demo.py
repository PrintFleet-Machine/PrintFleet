"""Demo loop (2026-12-07): the mini test loop turned into a test rig for every open "if".
Builds on build_mini.py (loop, frame, drone), which stays the source of the shared sizes. The frame does not grow.

Added (see "Demo Loop Test Plan (draft).md"):
- Shelf: spring stack (4 die springs on guide pins) under a floating plate, 4 bar load cells under the bed corners,
  4 hard stops (gap mode), 2 Z motors (left/right screws driven apart). Carriage sits 30 mm lower (Z travel 6.2" -> 5.0").
- Apply run: steel backing angles bolted to the bottom rails + printed clips every 4" between the saddles.
- 48 V heater power: copper bus-bar pair under the left end of the apply run, shoe on the drone, 48 V 1,500 W supply.
- Drone: chill roller + pump/radiator, air knife + blower, 2 IR sensors, drum encoder, accelerometer, INA226,
  drum camera, heads at -25 deg (build) and +55 deg (support) on detent plates, an inductive gap probe per head.
- Bench: base controller, part camera, calibration weights. Pull tester is a separate design.
Run: python build_demo.py <SolidCraft temp dir>  -> demo_frame.json, demo_body/trucks/head.json, demo_tester.json
"""
import json, math, os, sys
HERE = (sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))).replace("\\", "/").rstrip("/")
sys.argv = [sys.argv[0], HERE]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_mini as bm   # noqa: E402

MX, DRUM_R, DRUM_X, ZB, YSH, BED_TOP, NIP = bm.MX, bm.DRUM_R, bm.DRUM_X, bm.ZB, bm.YSH, bm.BED_TOP, bm.NIP
bm.COL.update({"spring": "#f1c40f", "cell": "#1abc9c", "copper": "#d4752e", "chill": "#5dade2", "cam": "#2c3e50",
               "weight": "#566573", "sensor": "#8e44ad", "tester": "#7f8c8d"})

# ================================================================ drone
HEADS = (("Build", -25.0), ("Support", 55.0))     # v16 rail angles; detent plates take 25 or 55 either side
H_RN = (DRUM_R + 0.25, 99.5, 112.0, 140.0, 154.0)  # 4010 fan (shorter) so the 25 deg head is no taller than before


def demo_parts():
    P = [p for p in bm.PARTS if p[0] != "head"]
    P = [(g, k, ("Drum (turned Al tube, 7.6 x 8.7 in, swappable Kapton / PEI skin sleeve)" if n.startswith("Drum (") else n), geo, c)
         for g, k, n, geo, c in P]
    def B(g, n, x0, x1, y0, y1, z0, z1, c): P.append((g, "box", n, (x0, x1, y0, y1, z0, z1), c))
    def C(g, n, base, axis, d, h, c): P.append((g, "cyl", n, (base, axis, d, h), c))
    def Rd(g, n, a, b, d, c): P.append((g, "rod", n, (a, b, d), c))
    # ---- heads: build at -25, support at +55, each on a detent plate, with an inductive gap probe beside it
    B("head", "Rig Carriage", 130, 170, -14, 14, 134, 146, "rig")
    for nm, ang in HEADS:
        a = math.radians(ang); u = (math.sin(a), math.cos(a))
        p = lambda r, x=150.0: [x, r * u[0], r * u[1]]
        Rd("head", f"Hotend {nm} Nozzle", p(H_RN[0]), p(H_RN[1]), 4, "brass")
        Rd("head", f"Hotend {nm} Heater Block", p(H_RN[1]), p(H_RN[2]), 18, "brass")
        Rd("head", f"Hotend {nm} Heatsink", p(H_RN[2]), p(H_RN[3]), 22, "hotend")
        Rd("head", f"Hotend {nm} Fan (4010)", p(H_RN[3]), p(H_RN[4]), 28, "motor")
        sg = 1 if ang > 0 else -1
        Rd("head", f"Hotend {nm} Arm", [150.0, sg * 16.0, 140.0], p(126.0), 8, "rig")
        Rd("head", f"Gap Probe {nm} (inductive, maps the drum)", p(102.0, 150 - 24 * sg), p(138.0, 150 - 24 * sg), 12, "sensor")
        Rd("head", f"Gap Probe {nm} Arm", p(126.0, 150 - 4 * sg), p(126.0, 150 - 24 * sg), 6, "rig")
        Rd("head", f"Detent Plate {nm} (25 / 55 deg)", [150.0, sg * 14.0, 140.0], [150.0, sg * 18.0, 140.0], 12, "rig")  # on the carriage side face, clear of the rail
    # ---- heater power shoe: bracket off the left side bar, 2 shoes on the 48 V bus bars (bars top at local -101.3)
    SHOE = ZBAR_TOP - ZB
    B("body", "Shoe Arm (off side bar L)", 0, 28, -5, 5, -66, -60, "frame")
    B("body", "Shoe Holder (insulated)", -9, 19, -15, 15, SHOE + 7, -66, "saddle")
    B("body", "Heater Shoe + (48 V, spring copper)", -7, 1, -12, 12, SHOE, SHOE + 7, "copper")
    B("body", "Heater Shoe - (48 V, spring copper)", 9, 17, -12, 12, SHOE, SHOE + 7, "copper")
    # ---- chill roller behind the nip (+Y), riding the print top; pump + 40 mm radiator above the left axle end
    cy, cz = 75.0, -DRUM_R + 12.7
    for s, (a, b) in (("L", (28, 36)), ("R", (264, 272))):
        B("body", f"Chill Arm {s}", a, b, -5, cy + 8, -66, -58, "frame")
        B("body", f"Chill Hanger {s}", a, b, cy - 5, cy + 5, cz, -58, "frame")
    C("body", "Chill Roller (1 in Al, water-cooled)", [36, cy, cz], "X", 25.4, 228, "chill")
    B("body", "Chill Pump + Radiator (40 mm)", -12, 26, -25, 25, 22, 70, "chill")
    # ---- air knife behind the roller, blower on top of it
    B("body", "Air Knife (printed slot)", DRUM_X[0], DRUM_X[1], 92, 106, -92, -80, "chill")
    B("body", "Air Knife Blower (5015, 24 V)", 205, 256, 106, 121, -92, -41, "motor")
    B("body", "Air Knife Bracket", 205, 256, 92, 121, -41, -37, "frame")
    for s, (a, b) in (("L", (28, 36)), ("R", (264, 272))):
        B("body", f"Air Knife Hanger {s}", a, b, cy + 8, 106, -80, -58, "frame")
    # ---- sensors
    B("body", "IR Sensor Joint (MLX90614, looks at the nip entry)", 140, 160, -110, -100, -60, -48, "sensor")
    B("body", "IR Sensor Joint Bracket", 145, 155, -122, -110, -55, -50, "frame")
    B("body", "IR Sensor Drum Skin (after the nip)", 60, 72, 95, 105, -52, -40, "sensor")
    B("body", "IR Sensor Drum Skin Bracket", 36, 72, 95, 105, -40, -36, "frame")
    B("body", "Drum Camera (ESP32-CAM, release check)", 140, 167, 110, 120, -40, -13, "cam")
    B("body", "Drum Camera Bracket", 140, 167, 93, 121, -37, -33, "frame")
    B("body", "Drum Encoder (AS5600, reads a magnet ring on the drum end)", 37, 40, -8, 8, 80, 90, "sensor")
    B("body", "Accelerometer (ADXL345, on the rig rail)", 40, 60, 6, 20, 120, 128, "sensor")
    B("body", "Power Monitor (INA226, inside the drum)", 100, 130, -40, -20, -40, -36, "board")
    return P


# ================================================================ frame
ZC = BED_TOP - 3 - 45.05            # carriage plate top (was BED_TOP - 18): 30 mm lower for the force stack
ZBAR_TOP = 302.0                    # 48 V bus bars top (world)
BAR_Y = (380.0, 810.0)
PARTS = demo_parts()

F = bm.Design()
drop = ("Bed Spacer", "Z Carriage Plate", "Z Nut", "Z Motor", "Z Belt", "Saddle Bottom Run")
for st in bm.F.steps:
    n = st["params"]["body_name"]
    if n.startswith("Drone A") or n.startswith(drop): continue
    F._add(st, next(c for c, b in bm.F.cols.items() if n in b))
SX = (-40.0, MX + 40.0)
# ---- Z stage: carriage 30 mm lower, 2 motors (left / right driven apart)
F.box("Z Carriage Plate", SX[0] - 20, SX[1] + 20, YSH - 90, YSH + 90, ZC - 12, ZC, "zstage")
for s, x, xm in (("L", SX[0], MX / 2 - 60), ("R", SX[1], MX / 2 + 60)):
    F.box(f"Z Nut {s}", x - 11, x + 11, YSH - 11, YSH + 11, ZC - 27, ZC - 12, "brass")
    F.box(f"Z Motor {s} (NEMA17, own driver)", xm - 21, xm + 21, YSH + 140, YSH + 182, 19, 61, "motor")
    F.cyl(f"Z Motor Pulley {s}", [xm, YSH + 161, 61], "Z", 13, 8, "pulley")
    sg = -1 if s == "L" else 1
    F.rod(f"Z Belt {s} Near", [x - sg * 6, YSH - 12, 34], [xm - sg * 6.5, YSH + 161, 34], 2, "belt")
    F.rod(f"Z Belt {s} Far", [x + sg * 6, YSH + 12, 34], [xm + sg * 6.5, YSH + 161, 34], 2, "belt")
# ---- force stack: springs on guide pins -> floating plate -> 4 bar load cells -> bed
FP = (ZC + 20, ZC + 26.35)
F.box("Floating Plate (1/4 in Al)", 30, 270, YSH - 100, YSH + 100, FP[0], FP[1], "steel")
for k, (x, y) in enumerate(((40, YSH - 85), (260, YSH - 85), (40, YSH + 85), (260, YSH + 85))):
    F.cyl(f"Die Spring {k + 1} (about 85 lb/in)", [x, y, ZC], "Z", 20, 20, "spring")
    F.cyl(f"Spring Guide Pin {k + 1}", [x, y, ZC + 20], "Z", 8, 12, "steel")
for k, (x, y) in enumerate(((90, YSH - 57), (210, YSH - 57), (90, YSH + 57), (210, YSH + 57))):
    F.cyl(f"Hard Stop {k + 1} (gap mode, M10, 1 mm off)", [x, y, ZC], "Z", 16, 19, "steel")
for k, (s, y) in enumerate((("Front", YSH - 72), ("Back", YSH + 72))):  # inboard of the spring pins
    for side, (x0, x1, fx, bx) in (("L", (40, 120, (40, 55), (105, 120))), ("R", (180, 260, (245, 260), (180, 195)))):
        F.box(f"Load Cell {s} {side} Mount", fx[0], fx[1], y - 6.35, y + 6.35, FP[1], FP[1] + 3, "steel")
        F.box(f"Load Cell {s} {side} (20 kg bar)", x0, x1, y - 6.35, y + 6.35, FP[1] + 3, FP[1] + 15.7, "cell")
        F.box(f"Load Cell {s} {side} Bed Pad", bx[0], bx[1], y - 6.35, y + 6.35, FP[1] + 15.7, BED_TOP - 3, "steel")
# ---- apply-run backing: steel angle on each bottom rail + printed clips every 4" between the saddles
for s, x in zip("LR", bm.TX):
    sg = -1 if s == "L" else 1
    xr = MX / 2 + sg * (MX / 2 + 192)               # rail inner face (-192 / 492)
    v = sorted((xr, xr - sg * 3.2)); h = sorted((xr, xr - sg * 38.1))
    F.box(f"Backing Angle {s} Upright (1.5 x 1.5 x 1/8 steel)", v[0], v[1], 150, 1040, ZB - 19, ZB + 19.1, "steel")
    F.box(f"Backing Angle {s} Leg", h[0], h[1], 150, 1040, ZB + 12, ZB + 15.2, "steel")
    c = sorted((xr - sg * 3.2, x + sg * 8))
    for y in [180 + 101.6 * k for k in range(9)]:     # replaces the 4 bottom-run saddles
        F.box(f"Backing Clip {s} y{int(y)} (printed, insulating)", c[0], c[1], y - 8, y + 8, ZB - 10, ZB + 10, "saddle")
# ---- 48 V heater bus bars under the left end of the apply run
F.box("Bus Bar Carrier (printed, insulating)", -12, 22, BAR_Y[0], BAR_Y[1], ZBAR_TOP - 16, ZBAR_TOP - 6, "saddle")
F.box("Bus Bar + (48 V copper)", -8, 2, BAR_Y[0] + 15, BAR_Y[1] - 15, ZBAR_TOP - 6, ZBAR_TOP, "copper")
F.box("Bus Bar - (48 V copper)", 8, 18, BAR_Y[0] + 15, BAR_Y[1] - 15, ZBAR_TOP - 6, ZBAR_TOP, "copper")
for y in (BAR_Y[0] + 10, BAR_Y[1] - 10):
    F.box(f"Bus Bar Stand y{int(y)}", -5, 15, y - 10, y + 10, 19, ZBAR_TOP - 16, "steel")
F.box("48 V Heater Supply (1,500 W)", MX + 15, MX + 215, 880, 1020, 19, 79, "psu")
# ---- bench: base controller, part camera, calibration weights
F.box("Base Controller (ESP32, 2 Z drivers, 2 HX711)", 200, 280, 800, 860, 19, 44, "board")
F.box("Part Camera (ESP32-CAM, on the mid post)", -192, -172, YSH - 12, YSH + 12, 330, 357, "cam")
for nm, (x, y), d, h in (("50 lb", (90, 160), 160, 144), ("25 lb", (235, 125), 127, 102),
                         ("10 lb", (235, 250), 89, 74), ("5 lb", (130, 290), 76, 50)):
    F.cyl(f"Calibration Weight {nm}", [x, y, 19], "Z", d, h, "weight")
# ---- drone A on the apply run
bm.place(F, PARTS, "Drone A", bm.DRONE_A_Y, ZB, math.pi)

# ================================================================ pull tester (separate bench tool)
T = bm.Design()
T.box("Tester Base (2020 frame)", 0, 200, 0, 120, 0, 20, "tester")
for s, x in (("L", 0), ("R", 180)):
    T.box(f"Tester Post {s} (2020)", x, x + 20, 50, 70, 20, 480, "tester")
T.box("Tester Top Bar (2020)", 0, 200, 50, 70, 480, 500, "tester")
T.box("Tester Motor (NEMA17 + 5:1 gearbox)", 79, 121, 39, 81, 500, 570, "motor")
T.cyl("Tester Screw (T8)", [100, 60, 300], "Z", 8, 180, "steel")
T.box("Tester Crosshead", 20, 180, 50, 70, 290, 310, "zstage")
T.box("Load Cell (200 kg S-type)", 85, 115, 50, 70, 230, 290, "cell")
T.box("Upper Grip", 88, 112, 52, 68, 190, 230, "steel")
T.box("Test Bar (Type V dog-bone)", 97, 103, 59, 61, 120, 200, "print")
T.box("Lower Grip", 88, 112, 52, 68, 80, 120, "steel")
T.box("Lower Grip Mount", 85, 115, 50, 70, 20, 80, "tester")
T.box("Tester Controller (ESP32 + HX711)", 140, 190, 80, 110, 20, 40, "board")

if __name__ == "__main__":
    json.dump({"commands": F.batch(f"{HERE}/Demo Loop.sc")}, open(f"{HERE}/demo_frame.json", "w"))
    json.dump({"commands": T.batch(f"{HERE}/Demo Pull Tester.sc")}, open(f"{HERE}/demo_tester.json", "w"))
    for nm, grp in (("Body", "body"), ("Trucks", "truck"), ("Head", "head")):
        G = bm.Design(); bm.place(G, PARTS, "D", 0.0, 0.0, 0.0, groups=(grp,))
        json.dump({"commands": G.batch(f"{HERE}/Demo Drone {nm}.sc")}, open(f"{HERE}/demo_{nm.lower()}.json", "w"))
    # anim frame: no shear panels, no static drone
    A = bm.Design()
    for st in F.steps:
        n = st["params"]["body_name"]
        if "Shear Panel" in n or n.startswith("Drone A"): continue
        A._add(st, next(c for c, b in F.cols.items() if n in b))
    json.dump({"commands": A.batch(f"{HERE}/Demo Anim Frame.sc")}, open(f"{HERE}/demo_anim_frame.json", "w"))
    # checks
    old_top = bm.DRONE_TOP
    new_top = max(H_RN[4] * math.cos(math.radians(abs(a))) + 14 * math.sin(math.radians(abs(a))) for _, a in HEADS)
    low = min(ZBAR_TOP - ZB, -DRUM_R)
    print("bodies frame", len(F.names), "tester", len(T.names))
    print("drone top above tube: old", round(old_top, 1), "new", round(new_top, 1))
    print("drone lowest below tube (shoe)", round(low, 1), "| bus top", ZBAR_TOP, "drum bottom", round(ZB - DRUM_R, 1))
    print("carriage plate top", round(ZC, 2), "(was", round(BED_TOP - 18, 2), ") Z travel", round((NIP - 150 - 30.05) / 25.4, 2), "in")
