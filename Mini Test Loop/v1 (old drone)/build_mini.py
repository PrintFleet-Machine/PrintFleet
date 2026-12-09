"""Mini test loop (2026-12-07): one EMT loop about 4 ft long with 2 columns, an 8"-wide drum drone (room for a second),
a motorized Z shelf, a 2x4 + plywood frame. Proves: print on the drum while moving / parked, carry the layer round the
loop (columns + 3" bends), apply it with heat + pressure at the bottom run, power over the EMT, Wi-Fi, belt lock.

Coordinates (mm): X across (drum axis), Y along the loop (front = -Y), Z up, floor z = 0.
Drone frame: origin = drum axis, cross shaft at (y 0, z +215) right above the drum (the heads print on the drum top
under it). Drones hang level; the truck turns round the shaft. Shaft = tube + 41.7 * (-sin t, cos t) for heading t
(the shaft runs outside the loop): bottom run (heading -Y) shaft 41.7 BELOW the tube, top run 41.7 ABOVE.
Run: python build_mini.py <SolidCraft temp dir>  -> mini_frame.json, mini_droneB.json, mini_assemble.json (+ prints the key sizes)
"""
import json, math, os
import sys
HERE = (sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))).replace("\\", "/").rstrip("/")
IN = 25.4

# ---------------- drone (local) ----------------
MX = 300.0                       # drone inner width: side pin bars at x 0..10 and 290..300
DX = -50.0                       # trucks 50 mm further out than v14 (room for the drum motor at the left end)
TX = (-140.0, MX + 140.0)        # tube centres
ZS = 215.0                       # shaft height over the drum axis
ZC = ZS - 41.7                   # tube centre at grip angle 0 (tube under the shaft)
DRUM_R = 96.5                    # 7.6" drum (same as v14)
DRUM_X = (40.0, 260.0)           # 8.7" long drum: 8" print width
TD = 23.4                        # 3/4" EMT OD

# ---------------- loop + frame ----------------
R = 76.2                         # 3" bend centre-line radius
Y0, Y1 = 0.0, 1194.0             # front / back column tube centres (tube outside 4 ft)
ZB, ZT = 660.0, 1060.0           # bottom (apply) run / top (print) run tube centres
NIP = ZB - 41.7 - ZS - DRUM_R    # drum bottom on the bottom run = highest shelf/part top
H = 1240.0                       # frame top
PX = (-230.0, -192.0)            # left 2x4 posts (x); right = mirror about MX/2
W2, D2 = 38.0, 89.0              # 2x4 actual
YPOST = (Y0, (Y0 + Y1) / 2, Y1)
YSH = (Y0 + Y1) / 2              # shelf centre (y)
PART_H = 30.0                    # part already printed in the picture
BED_TOP = NIP - PART_H
DRONE_A_Y = YSH                  # drone A applying over the shelf
DRONE_B_Y = 820.0                # drone B parked on the top run, printing

COL = {"wood": "#c8a165", "ply": "#d9b98a", "emt": "#d3d9df", "saddle": "#ecf0f1", "belt": "#222222", "steel": "#9aa5b1",
       "motor": "#151515", "drum": "#b0b7bf", "skin": "#c0392b", "heat": "#e74c3c", "refl": "#c0c6cc", "yoke": "#21a35a",
       "tire": "#151515", "idler": "#e6e6e6", "brush": "#2e2e2e", "brass": "#c9a227", "pulley": "#7f8c8d",
       "rig": "#e8a33d", "hotend": "#555555", "spool": "#2e86de", "spool2": "#27ae60", "board": "#1e8449",
       "bed": "#34495e", "print": "#f08a24", "zstage": "#7d4fb0", "psu": "#95a5a6", "estop": "#e74c3c", "feeder": "#d35400",
       "frame": "#3d4a57"}


class Design:
    def __init__(s): s.steps, s.cols, s.names = [], {}, set()

    def _add(s, cmd, col):
        n = cmd["params"]["body_name"]
        assert n not in s.names, n
        s.names.add(n); s.steps.append(cmd); s.cols.setdefault(col, []).append(n)

    def box(s, name, x0, x1, y0, y1, z0, z1, col):
        x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1))
        s._add({"command": "solid.box", "params": {"name": name, "body_name": name, "operation": "new",
                "length": round(x1 - x0, 3), "width": round(y1 - y0, 3), "height": round(z1 - z0, 3),
                "center": [round((x0 + x1) / 2, 3), round((y0 + y1) / 2, 3), round((z0 + z1) / 2, 3)]}}, col)

    def cyl(s, name, base, axis, dia, h, col):
        s._add({"command": "solid.cylinder", "params": {"name": name, "body_name": name, "operation": "new",
                "diameter": dia, "height": round(h, 3), "base": [round(v, 3) for v in base],
                "axis": axis if isinstance(axis, str) else [round(v, 6) for v in axis]}}, col)

    def rod(s, name, a, b, dia, col):
        L = math.dist(a, b); u = [(b[i] - a[i]) / L for i in range(3)]
        s.cyl(name, a, u, dia, L, col)

    def batch(s, path):
        st = [{"command": "new_design", "params": {}}] + s.steps
        st += [{"command": "appearance.assign", "params": {"bodies": b, "color": COL[c]}} for c, b in s.cols.items()]
        st += [{"command": "file.save_as", "params": {"path": path, "overwrite": True}}]
        return st


def drone(D, tag, ys, zs, flip):
    """one drone; shaft at world (ys, zs). flip: trucks turned 180 deg round the shaft (bottom run)."""
    oz = zs - ZS                                   # world z of the drum axis

    def B(n, x0, x1, y0, y1, z0, z1, col): D.box(f"{tag} {n}", x0, x1, ys + y0, ys + y1, oz + z0, oz + z1, col)

    def C(n, base, axis, dia, h, col): D.cyl(f"{tag} {n}", [base[0], ys + base[1], oz + base[2]], axis, dia, h, col)

    # --- drum, axle, 5:1 drum drive (GT2 20T -> 100T) on the left
    C("Drum (turned Al tube, 7.6 x 8.7 in, PEI/Kapton skin)", [DRUM_X[0], 0, 0], "X", 2 * DRUM_R, DRUM_X[1] - DRUM_X[0], "drum")
    C("Drum Axle (12 mm)", [-16, 0, 0], "X", 12, MX + 16, "steel")
    C("Drum Pulley (GT2 100T)", [-14, 0, 0], "X", 64, 8, "pulley")
    B("Drum Motor (NEMA17)", -58, -18, -21, 21, 49, 91, "motor")
    C("Drum Motor Pulley (GT2 20T)", [-16, 0, 70], "X", 13, 8, "pulley")
    D.rod(f"{tag} Drum Belt Front", [-11, ys - 32, oz], [-11, ys - 6.5, oz + 70], 2, "belt")
    D.rod(f"{tag} Drum Belt Back", [-11, ys + 32, oz], [-11, ys + 6.5, oz + 70], 2, "belt")
    B("Drum Motor Bracket Front", -18, 0, -21, -15, 60, 80, "frame")    # two bars, belts and pulley run between them
    B("Drum Motor Bracket Back", -18, 0, 15, 21, 60, 80, "frame")
    # --- side pin bars (no plates): vertical bar drum axle -> shaft, horizontal bar heater -> spool axle
    for s, (a, b) in (("L", (0, 10)), ("R", (MX - 10, MX))):
        B(f"Side Bar Vertical {s}", a, b, -10, 10, -12, ZS - 17, "frame")
        C(f"Shaft Bearing {s}", [a, 0, ZS], "X", 34, 10, "frame")
        B(f"Side Bar Horizontal {s}", a, b, -132, 200, 12, 24, "frame")
        B(f"Heater Hanger {s}", a, b, -132, -122, -92, 12, "frame")
        B(f"Rig Post Front {s}", a, b, -105, -95, 24, 150, "frame")
        B(f"Rig Post Back {s}", a, b, 95, 105, 24, 150, "frame")
    # --- cross shaft (drives both trucks), drive motor on the right
    C("Cross Shaft (12 mm, bevels at both ends)", [DX - 56, 0, ZS], "X", 12, MX + 2 * (56 - DX), "steel")
    for s in "LR":
        x = DX - 56 if s == "L" else MX - (DX - 48)
        C(f"Shaft Bevel {s}", [x, 0, ZS], "X", 24, 8, "brass")
    B("Drive Motor (NEMA17, truck drive)", 304, 344, -21, 21, 128, 170, "motor")
    C("Drive Motor Pulley", [344, 0, 149], "X", 13, 8, "pulley")
    C("Shaft Drive Pulley", [344, 0, ZS], "X", 26, 8, "pulley")
    D.rod(f"{tag} Drive Belt", [348, ys, oz + 149 + 6.5], [348, ys, oz + ZS - 13], 2, "belt")
    B("Drive Motor Bracket", 300, 304, -21, 21, 128, 170, "frame")
    # --- 6-zone nip IR heater, ahead of the nip (travel on the bottom run is -Y)
    B("Nip Heater Reflector (6 zones)", DRUM_X[0], DRUM_X[1], -132, -126, -90, -62, "refl")
    zw = (DRUM_X[1] - DRUM_X[0]) / 6
    for k in range(6):
        B(f"Nip Heater Zone {k + 1}", DRUM_X[0] + k * zw + 0.5, DRUM_X[0] + (k + 1) * zw - 0.5, -126, -112, -86, -68, "heat")
    B("Heater Cross Bar", 0, MX, -132, -122, -62, -52, "frame")
    # --- spools (behind), 2 materials: build + support
    C("Spool Axle", [10, 175, 0], "X", 8, MX - 20, "steel")
    C("Spool Build (250 g, 130 x 40)", [60, 175, 0], "X", 130, 40, "spool")
    C("Spool Support (250 g, 130 x 40)", [200, 175, 0], "X", 130, 40, "spool2")
    # --- controller: ESP32 printer board (Wi-Fi, 5 drivers) + 6-channel heater MOSFET board
    B("ESP32 Printer Board (Wi-Fi, 5 drivers)", 110, 190, 100, 160, 70, 88, "board")
    B("Board Cross Bar (front)", 10, MX - 10, -122, -112, 12, 24, "frame")   # outside the drum (r >= 112)
    B("Heater MOSFET Board (6 ch)", 110, 190, -128, -100, 24, 34, "board")
    # --- print rig: 2 rig bars, X rail, carriage, 2 hotends (build + support), 2 bowden extruders, X motor
    for s, y0, y1 in (("Front", -110, -90), ("Back", 90, 110)):
        B(f"Rig Bar {s}", 0, MX, y0, y1, 150, 160, "rig")
    B("Rig X Beam", 0, MX, 30, 50, 160, 190, "rig")
    B("Rig X Rail (MGN9)", 10, MX - 10, 25, 30, 165, 175, "steel")
    B("Rig Carriage", 100, 200, 12, 25, 150, 190, "rig")
    for nm, x in (("Build", 125.0), ("Support", 175.0)):
        B(f"Hotend {nm} Mount", x - 14, x + 14, -14, 12, 150, 160, "rig")
        C(f"Hotend {nm} Heatsink", [x, 0, 112], "Z", 22, 38, "hotend")
        B(f"Hotend {nm} Heater Block", x - 10, x + 10, -8, 8, 99, 111, "brass")
        C(f"Hotend {nm} Nozzle", [x, 0, DRUM_R + 0.25], "Z", 5, 2.75, "brass")
    for k, x in enumerate((205.0, 250.0)):
        B(f"Extruder {'Build' if k == 0 else 'Support'} (bowden)", x, x + 40, -112, -88, 160, 196, "motor")
    B("Rig X Motor (NEMA17)", 10, 50, 50, 92, 160, 200, "motor")
    # --- trucks (v14 truck, 3/4" EMT; drive tire inboard, idlers top + bottom; mirrored on the right)
    def tx(s, n, x0, x1, nn, dia, col):
        a, b = x0 + DX, x1 + DX
        if s == "R": a, b = MX - b, MX - a
        z = (ZS - 41.7 + nn) if not flip else (ZS + 41.7 - nn)
        C(f"Truck {s} {n}", [a, 0, z], "X", dia, b - a, col)
    if flip:   # turned 180 deg round the shaft: tube centre at ZS + 41.7, n points down
        def tb(s, n, x0, x1, y0, y1, n0, n1, col):          # noqa: F811
            a, b = x0 + DX, x1 + DX
            if s == "R": a, b = MX - b, MX - a
            B(f"Truck {s} {n}", a, b, -y1, -y0, ZS + 41.7 - n1, ZS + 41.7 - n0, col)

        def tz(s, n, x, n0, n1, dia, col):                   # noqa: F811
            xx = x + DX if s == "L" else MX - (x + DX)
            C(f"Truck {s} {n}", [xx, 0, ZS + 41.7 - n1], "Z", dia, n1 - n0, col)
    else:
        def tb(s, n, x0, x1, y0, y1, n0, n1, col):          # noqa: F811
            a, b = x0 + DX, x1 + DX
            if s == "R": a, b = MX - b, MX - a
            B(f"Truck {s} {n}", a, b, y0, y1, ZC + n0, ZC + n1, col)

        def tz(s, n, x, n0, n1, dia, col):                   # noqa: F811
            xx = x + DX if s == "L" else MX - (x + DX)
            C(f"Truck {s} {n}", [xx, 0, ZC + n0], "Z", dia, n1 - n0, col)
    XW = -58.3
    for s in "LR":
        tz(s, "Drive Tire (urethane 40 dia)", XW, -4.0, 4.0, 40.0, "tire")
        tz(s, "Belt Pulley (GT2, belt lock)", XW, 7.0, 13.0, 32.6, "pulley")
        tz(s, "Wheel Axle (floats 0.5 mm)", XW, -12.0, 29.0, 8.0, "steel")
        tz(s, "Axle Bevel", XW, 23.0, 29.0, 18.0, "brass")
        tb(s, "Axle Lower Bearing", -66.0, -50.0, -24.0, 24.0, -14.0, -8.0, "yoke")
        for t_, n in (("Upper", 22.7), ("Lower", -22.7)):
            tx(s, f"Idler {t_} (22 dia)", -95.0, -85.0, n, 22.0, "idler")
            tx(s, f"Idler Axle {t_}", -85.0, -70.0, n, 6.0, "steel")
            sg = 1 if n > 0 else -1
            tb(s, f"Yoke Block {t_}", -78.0, -68.0, -31.0, 31.0, min(16 * sg, 30 * sg), max(16 * sg, 30 * sg), "yoke")
        for t_, y0, y1 in (("Front", -30.0, -24.0), ("Back", 24.0, 30.0)):
            tb(s, f"Yoke Cheek {t_}", -74.0, -34.0, y0, y1, -30.0, 61.0, "yoke")
        tb(s, "Yoke Top Plate", -74.0, -34.0, -30.0, 30.0, 61.0, 67.0, "yoke")
        tb(s, "Yoke Hub Web", -44.0, -34.0, -24.0, 24.0, 56.0, 61.0, "yoke")
        tx(s, "Yoke Hub (bearing on the shaft)", -44.0, -32.0, 41.7, 36.0, "yoke")
        pole = "+" if s == "L" else "-"
        for t_, y0, y1 in (("Front", -47.0, -32.0), ("Back", 32.0, 47.0)):
            tb(s, f"Brush {t_} (graphite, 24 V {pole})", -80.0, -74.0, y0, y1, -10.0, -3.0, "brush")
            tb(s, f"Brush Holder {t_}", -74.0, -64.0, -47.0 if y0 < 0 else 30.0, -30.0 if y0 < 0 else 47.0, -12.0, -1.0, "yoke")


# ================================================================ FRAME + TRACK + Z STAGE + DRONE A
F = Design()
# ---- EMT loop (rounded rectangle, 3" bends faceted every 15 deg)
SEG = []
def line(a, b, lab): SEG.append((a, b, lab))
def arc(c, a1, a2, lab):
    n = 6
    pts = [(c[0] + R * math.cos(a1 + (a2 - a1) * k / n), c[1] + R * math.sin(a1 + (a2 - a1) * k / n)) for k in range(n + 1)]
    for k in range(n): SEG.append((pts[k], pts[k + 1], f"{lab} {k}"))
D90 = math.pi / 2
line((Y1 - R, ZB), (Y0 + R, ZB), "Bottom Run (apply)")
arc((Y0 + R, ZB + R), -D90, -math.pi, "Front Bottom Bend")
line((Y0, ZB + R), (Y0, ZT - R), "Front Column (up)")
arc((Y0 + R, ZT - R), math.pi, D90, "Front Top Bend")
line((Y0 + R, ZT), (Y1 - R, ZT), "Top Run (print)")
arc((Y1 - R, ZT - R), D90, 0, "Back Top Bend")
line((Y1, ZT - R), (Y1, ZB + R), "Back Column (down)")
arc((Y1 - R, ZB + R), 0, -D90, "Back Bottom Bend")
for a, b, lab in SEG:
    L = math.dist(a, b); u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); e = 1.5 if "Bend" in lab else 0.0
    for s, x in zip("LR", TX):
        F.rod(f"EMT {lab} {s}", [x, a[0] - e * u[0], a[1] - e * u[1]], [x, b[0] + e * u[0], b[1] + e * u[1]], TD, "emt")
LOOP_LEN = 2 * (Y1 - Y0 - 2 * R) + 2 * (ZT - ZB - 2 * R) + 2 * math.pi * R
# ---- GT2 belt lock on the inboard face of the bottom run (pulley meshes on the drone's drive axle)
for s, (a, b) in (("L", (TX[0] + 11.7, TX[0] + 13.7)), ("R", (TX[1] - 13.7, TX[1] - 11.7))):
    F.box(f"Belt Lock GT2 {s} (bottom run)", a, b, 150, 1050, ZB - 13, ZB - 7, "belt")
# ---- frame: 3/4" plywood deck, 2x4 posts / rails / cross members, 1/2" ply shear panels
XL0, XL1 = PX
XR0, XR1 = MX - XL1, MX - XL0
F.box("Deck (3/4 in plywood)", XL0 - 12, XR1 + 12, Y0 - 60, Y1 + 60, 0, 19, "ply")
for s, (a, b) in (("L", (XL0, XL1)), ("R", (XR0, XR1))):
    for nm, y in zip(("Front", "Mid", "Back"), YPOST):
        F.box(f"Post {nm} {s} (2x4)", a, b, y - D2 / 2, y + D2 / 2, 19, H - D2, "wood")
    for nm, zc in (("Bottom", ZB), ("Top", ZT)):
        for k, (y0, y1) in enumerate(((YPOST[0] + D2 / 2, YPOST[1] - D2 / 2), (YPOST[1] + D2 / 2, YPOST[2] - D2 / 2))):
            F.box(f"Rail {nm} {s} {k + 1} (2x4 on edge)", a, b, y0, y1, zc - D2 / 2, zc + D2 / 2, "wood")
    F.box(f"Cap Rail {s} (2x4)", a, b, Y0 - D2 / 2, Y1 + D2 / 2, H - D2, H, "wood")
    po = a - 12 if s == "L" else b
    F.box(f"Side Shear Panel {s} (1/2 in ply)", po, po + 12, Y0 - D2 / 2, Y1 + D2 / 2, 19, ZB - D2 / 2, "ply")
for nm, y in zip(("Front", "Mid", "Back"), YPOST):
    F.box(f"Top Cross Member {nm} (2x4)", XL1, XR0, y - D2 / 2, y + D2 / 2, H - D2, H, "wood")
for nm, y0 in (("Front", Y0 - D2 / 2 - 12), ("Back", Y1 + D2 / 2)):
    F.box(f"Low Shear Panel {nm} (1/2 in ply, below the drones)", XL0, XR1, y0, y0 + 12, 19, 280, "ply")
# ---- saddles (printed, insulating: grip only the outboard side of the tube) and spacer blocks
def saddle(nm, y, z, along):
    for s, x in zip("LR", TX):
        a, b = (XL1, x - 8) if s == "L" else (x + 8, XR0)
        if along == "Y": F.box(f"Saddle {nm} {s}", a, b, y - 10, y + 10, z - 8, z + 8, "saddle")
        else: F.box(f"Saddle {nm} {s}", a, b, y - 8, y + 8, z - 10, z + 10, "saddle")
for k, y in enumerate((180, 400, 790, 1010)):
    saddle(f"Bottom Run {k + 1}", y, ZB, "Y"); saddle(f"Top Run {k + 1}", y, ZT, "Y")
for k, z in enumerate((ZB + 140, ZT - 140)):
    saddle(f"Front Column {k + 1}", Y0, z, "Z"); saddle(f"Back Column {k + 1}", Y1, z, "Z")
# ---- power: 24 V supply on the deck, feeders to both tubes (L +, R -), E-stop on the front right post
F.box("24 V Supply (600 W)", XR1 - 215, XR1 - 15, Y1 - 160, Y1 - 50, 19, 69, "psu")
for s, x in zip("LR", TX):
    xo = x - 12 if s == "L" else x + 12
    F.box(f"Feeder Lug {s} (24 V {'+' if s == 'L' else '-'})", min(xo, xo + (-6 if s == 'L' else 6)), max(xo, xo + (-6 if s == 'L' else 6)), 1080, 1100, ZB - 10, ZB + 10, "feeder")
F.box("E-stop", XR1 - 32, XR1 - 6, Y0 - 84, Y0 - D2 / 2, 900, 950, "estop")
# ---- Z stage: heated bed on a carriage, 2 T8x2 screws + 4 guide rods outboard of the drum, 1 motor + belt on the deck
SX = (-40.0, MX + 40.0)
F.box("Heated Bed (235 x 235, Ender type)", MX / 2 - 117.5, MX / 2 + 117.5, YSH - 117.5, YSH + 117.5, BED_TOP - 3, BED_TOP, "bed")
F.box("Shelf Print Surface (8 x 8 in PEI)", MX / 2 - 101.6, MX / 2 + 101.6, YSH - 101.6, YSH + 101.6, BED_TOP, BED_TOP + 0.5, "steel")
F.box("Test Part (printed so far)", MX / 2 - 50, MX / 2 + 50, YSH - 50, YSH + 50, BED_TOP + 0.5, NIP, "print")
F.box("Z Carriage Plate", SX[0] - 20, SX[1] + 20, YSH - 90, YSH + 90, BED_TOP - 30, BED_TOP - 18, "zstage")
for k in range(4):
    x = MX / 2 + (-1 if k % 2 == 0 else 1) * 80; y = YSH + (-1 if k < 2 else 1) * 80
    F.box(f"Bed Spacer {k + 1}", x - 6, x + 6, y - 6, y + 6, BED_TOP - 18, BED_TOP - 3, "steel")
for s, x in zip("LR", SX):
    F.cyl(f"Z Screw {s} (T8x2 single start, self-locking)", [x, YSH, 30], "Z", 8, 300 - 30, "steel")
    F.box(f"Z Nut {s}", x - 11, x + 11, YSH - 11, YSH + 11, BED_TOP - 45, BED_TOP - 30, "brass")
    for f, dy in (("Front", -70), ("Back", 70)):
        F.cyl(f"Z Guide Rod {s} {f} (10 mm)", [x, YSH + dy, 19], "Z", 10, 300 - 19, "steel")
    F.box(f"Z Top Tie {s}", x - 18, x + 18, YSH - 85, YSH + 85, 300, 314, "zstage")
    F.box(f"Z Bottom Block {s}", x - 18, x + 18, YSH - 85, YSH + 85, 19, 30, "zstage")
    F.cyl(f"Z Screw Pulley {s} (GT2 40T)", [x, YSH, 30], "Z", 25, 8, "pulley")
F.box("Z Motor (NEMA17)", MX / 2 - 21, MX / 2 + 21, YSH + 140, YSH + 182, 19, 61, "motor")
F.cyl("Z Motor Pulley", [MX / 2, YSH + 161, 61], "Z", 13, 8, "pulley")
F.rod("Z Belt Left", [SX[0] + 6, YSH - 12, 34], [MX / 2 - 6.5, YSH + 161, 34], 2, "belt")
F.rod("Z Belt Right", [SX[1] - 6, YSH - 12, 34], [MX / 2 + 6.5, YSH + 161, 34], 2, "belt")
F.rod("Z Belt Tie", [SX[0], YSH + 12.5, 34], [SX[1], YSH + 12.5, 34], 2, "belt")
# ---- drone A on the bottom run, applying over the shelf (trucks turned: shaft under the tube)
drone(F, "Drone A", DRONE_A_Y, ZB - 41.7, True)
FRAME_SC = f"{HERE}/Mini Test Loop.sc"
json.dump({"commands": F.batch(FRAME_SC)}, open(f"{HERE}/mini_frame.json", "w"))

# ================================================================ DRONE B (own design, inserted with a slider)
G = Design()
drone(G, "Drone B", 0.0, 0.0, False)
DRONE_B_SC = f"{HERE}/Mini Drone B.sc"
json.dump({"commands": G.batch(DRONE_B_SC)}, open(f"{HERE}/mini_droneB.json", "w"))

ft = lambda mm: f"{int(mm // 304.8)}'{(mm % 304.8) / IN:.1f}\""
print("bodies frame", len(F.names), "drone", len(G.names))
print("loop length", ft(LOOP_LEN), "| tubes", round(TX[1] - TX[0]), "apart =", ft(TX[1] - TX[0]))
print("frame outside", ft(XR1 + 12 - XL0 + 12), "wide x", ft(Y1 - Y0 + 120), "deep x", ft(H), "tall")
print("bottom run", ft(ZB), "top run", ft(ZT), "nip / max shelf top", ft(NIP), "| Z travel", ft(NIP - 150))
print("drone B shaft z", ZT + 41.7, "drone B bottom", round(ZT + 41.7 - ZS - DRUM_R), "drone A top (trucks)", round(ZB + 34))
