"""Mini test loop v2 (2026-12-07): belt-driven drone, hang axle THROUGH the drum on the tube centre line.

Changes from v1 (kept in "v1 (old drone)/"):
- Drone: a stationary hollow hang axle (30 mm) runs through the drum centre and sits on the tube centre line.
  The drum spins on it. Ballast hangs inside the drum, below the axle: battery, ESP32 board, drum motor.
  The spools sit on the axle at the drum ends. The heads sit 30 deg either side of top centre.
- Truck (3 wheels, turns in place on the axle end): a GT2 20T pinion on the axle tip, coaxial with the axle,
  driven by an 8 mm shaft inside the axle from one motor on the body. Grooved idlers ride on the top and bottom
  of the tube; they clamp it and hold the pinion in mesh. Brushes ride the inboard face. The outboard face is clear.
- Track: a GT2 belt is fixed along the WHOLE loop, on a strip clipped to the tube's inboard side, at pinion
  radius out from the tube centre line (outside of the loop, teeth in). It replaces the apply-run belt lock.
- Loop and frame are lower: same nip height, bottom run 10.1" lower, runs closer, frame shorter.

Coordinates (mm): X across (drum axis), Y along the loop (front = -Y), Z up, floor z = 0.
Drone frame: origin = drum axis = hang axle = tube centre line. The body hangs level. Truck parts are given at
heading 0 (top run, travelling +Y, outside of the loop = +Z) and turned by the heading about X.
Run: python build_mini.py <SolidCraft temp dir>  -> mini_frame.json, mini_droneB.json (+ prints the key sizes)
"""
import json, math, os, sys
HERE = (sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))).replace("\\", "/").rstrip("/")
IN = 25.4

# ---------------- drone (local) ----------------
MX = 300.0                       # drum centred at x 150
TX = (-140.0, MX + 140.0)        # tube centres, 1'10.8" apart (unchanged)
DRUM_R = 96.5                    # 7.6" drum (same as v14)
DRUM_X = (40.0, 260.0)           # 8.7" long drum: 8" print width
TD = 23.4                        # 3/4" EMT OD
TR = TD / 2
AX_D = 30.0                      # hollow hang axle
AX_END = 384.0                   # right end of the axle (left = MX - 384)
PIN_D, PIN_X = 12.2, (398.0, 410.0)      # GT2 20T pinion (pitch dia 12.73), on the drive shaft
BELT_N = (6.2, 7.5)              # belt (teeth in) radial band from the tube line, outside of the loop
STRIP_N = (7.5, 10.5)            # belt strip behind it
BELT_X, STRIP_X = (399.0, 409.0), (397.0, 433.0)
ID_D, ID_N = 22.0, TR + 11.0     # grooved idlers on top / bottom of the tube
HEAD_A = 30.0                    # heads 30 deg off top centre
H_RN = (DRUM_R + 0.25, 99.5, 112.0, 140.0, 160.0)   # nozzle tip, block, heatsink, fan, top (radius)

# ---------------- loop + frame ----------------
R = 76.2                         # 3" bend centre-line radius
Y0, Y1 = 0.0, 1194.0             # front / back column tube centres (unchanged)
NIP = 306.8                      # drum bottom on the apply run = highest shelf/part top (unchanged)
ZB = NIP + DRUM_R                # bottom (apply) run tube centre
DRONE_TOP = H_RN[4] * math.cos(math.radians(HEAD_A)) + 14 * math.sin(math.radians(HEAD_A))
GAP = 25.4                       # drone B (top run) passes 1" over drone A (bottom run)
ZT = math.ceil(ZB + DRONE_TOP + GAP + DRUM_R)      # top (print) run tube centre
W2, D2 = 38.0, 89.0              # 2x4 actual
H = math.ceil(ZT + DRONE_TOP + 25 + D2)            # frame top (cross members clear drone B by 1")
PX = (-230.0, -192.0)            # left 2x4 posts (x); right = mirror about MX/2
YPOST = (Y0, (Y0 + Y1) / 2, Y1)
YSH = (Y0 + Y1) / 2              # shelf centre (y)
PART_H = 30.0
BED_TOP = NIP - PART_H
ZTOWER = 290.0                   # Z stage top (spools pass 1.5" over it)
DRONE_A_Y = YSH
DRONE_B_Y = 820.0

COL = {"wood": "#c8a165", "ply": "#d9b98a", "emt": "#d3d9df", "saddle": "#ecf0f1", "belt": "#222222", "steel": "#9aa5b1",
       "motor": "#151515", "drum": "#b0b7bf", "heat": "#e74c3c", "refl": "#c0c6cc", "yoke": "#21a35a",
       "idler": "#e6e6e6", "brush": "#2e2e2e", "brass": "#c9a227", "pulley": "#7f8c8d", "strip": "#8e44ad",
       "rig": "#e8a33d", "hotend": "#555555", "spool": "#2e86de", "spool2": "#27ae60", "board": "#1e8449",
       "batt": "#117a65", "bed": "#34495e", "print": "#f08a24", "zstage": "#7d4fb0", "psu": "#95a5a6",
       "estop": "#e74c3c", "feeder": "#d35400", "frame": "#3d4a57", "ring": "#b9770e"}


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


def drone_parts():
    """[(group, kind, name, geometry, colour)] in drone-local coordinates, truck parts at heading 0.
    group: body (level, never turns), truck (turns with the track about X through the origin), head (slides in X).
    kind 'box': (x0, x1, y0, y1, z0, z1); 'cyl': (base, axis 'X'/'Z' or vector, dia, h); 'rod': (a, b, dia)."""
    P = []
    def B(g, n, x0, x1, y0, y1, z0, z1, c): P.append((g, "box", n, (x0, x1, y0, y1, z0, z1), c))
    def C(g, n, base, axis, d, h, c): P.append((g, "cyl", n, (base, axis, d, h), c))
    def Rd(g, n, a, b, d, c): P.append((g, "rod", n, (a, b, d), c))
    mir = lambda x: MX - x
    # ---- body: hang axle, drive shaft, drum, ballast inside the drum
    C("body", "Hang Axle (30 mm hollow, stationary)", [mir(AX_END), 0, 0], "X", AX_D, 2 * AX_END - MX, "steel")
    C("body", "Drive Shaft (8 mm, inside the axle)", [mir(PIN_X[1] + 3), 0, 0], "X", 8, 2 * (PIN_X[1] + 3) - MX, "steel")
    C("body", "Drum (turned Al tube, 7.6 x 8.7 in, PEI/Kapton skin, spins on the axle)", [DRUM_X[0], 0, 0], "X", 2 * DRUM_R, DRUM_X[1] - DRUM_X[0], "drum")
    C("body", "Drum Ring Gear (inside the drum)", [42, 0, 0], "X", 152, 4, "ring")
    B("body", "Drum Motor (NEMA17, inside the drum)", 48, 88, -21, 21, -83, -41, "motor")
    C("body", "Drum Motor Pinion", [42, 0, -62], "X", 28, 6, "brass")
    B("body", "Battery Buffer (inside the drum, ballast)", 100, 200, -40, 40, -80, -40, "batt")
    B("body", "ESP32 Printer Board (Wi-Fi, inside the drum)", 205, 255, -30, 30, -70, -54, "board")
    B("body", "Heater MOSFET Board (6 ch, inside the drum)", 205, 255, -30, 30, -50, -40, "board")
    # ---- side pin bars (no plates), on bearing rings on the axle just outside the drum ends
    for s, (a, b) in (("L", (28, 36)), ("R", (264, 272))):
        C("body", f"Side Bar Ring {s}", [a, 0, 0], "X", 44, b - a, "frame")
        B("body", f"Side Bar Up {s}", a, b, -5, 5, 22, 136, "frame")
        B("body", f"Side Bar Down {s}", a, b, -5, 5, -60, -22, "frame")
        B("body", f"Heater Arm {s}", a, b, -132, 5, -60, -50, "frame")
        B("body", f"Heater Hanger {s}", a, b, -132, -122, -92, -60, "frame")
    B("body", "Heater Cross Bar", 36, 264, -132, -122, -60, -50, "frame")
    # ---- 6-zone nip IR heater, ahead of the nip (travel on the apply run is -Y)
    B("body", "Nip Heater Reflector (6 zones)", DRUM_X[0], DRUM_X[1], -138, -132, -90, -62, "refl")
    zw = (DRUM_X[1] - DRUM_X[0]) / 6
    for k in range(6):
        B("body", f"Nip Heater Zone {k + 1}", DRUM_X[0] + k * zw + 0.5, DRUM_X[0] + (k + 1) * zw - 0.5, -132, -118, -86, -68, "heat")
    # ---- spools on the axle at the drum ends, extruders right above them
    # both spools on the RIGHT (service side, decided 2026-12-06), side by side on the axle
    C("body", "Spool Build (500 g, 150 x 36, on the axle, right side)", [274, 0, 0], "X", 150, 36, "spool")
    C("body", "Spool Support (500 g, 150 x 36, on the axle, right side)", [314, 0, 0], "X", 150, 36, "spool2")
    for nm, x0 in (("Build", 278.0), ("Support", 318.0)):
        B("body", f"Extruder {nm} (over its spool)", x0, x0 + 28, 0, 42, 82, 124, "motor")
    B("body", "Extruder Mount R", 272, 278, 10, 20, 95, 105, "frame")
    B("body", "Extruder Mount R2", 306, 318, 10, 20, 95, 105, "frame")
    # ---- print rig rail on top centre (heads hang off the carriage at +-30 deg)
    B("body", "Rig Rail Beam", 28, 272, -6, 6, 120, 128, "rig")
    B("body", "Rig X Rail (MGN9)", 36, 264, -5, 5, 128, 134, "steel")
    B("body", "Rig X Motor (NEMA14)", 272, 300, -45, -9, 112, 140, "motor")
    # ---- truck drive: one motor on the axle, belt into the shaft through a slot in the axle
    # truck drive motor on the LEFT axle end (the spools have the right); the shaft runs the full axle to both pinions
    B("body", "Truck Drive Motor (NEMA17, on the axle, left)", mir(350), mir(314), -21, 21, -66, -24, "motor")
    B("body", "Truck Drive Motor Bracket", mir(346), mir(318), -4, 4, -24, -14, "frame")
    C("body", "Truck Drive Motor Pulley (GT2 20T)", [mir(357), 0, -45], "X", 13, 6, "pulley")
    C("body", "Shaft Pulley (GT2 20T, through a slot in the axle)", [mir(357), 0, 0], "X", 16, 6, "pulley")
    Rd("body", "Shaft Belt Front", [mir(354), -6.5, -45], [mir(354), -8, 0], 2, "belt")
    Rd("body", "Shaft Belt Back", [mir(354), 6.5, -45], [mir(354), 8, 0], 2, "belt")
    for s in "LR":
        x0 = PIN_X[0] if s == "R" else mir(PIN_X[1])
        C("body", f"Pinion {s} (GT2 20T, on the shaft, coaxial with the axle)", [x0, 0, 0], "X", PIN_D, PIN_X[1] - PIN_X[0], "brass")
        x0 = 360 if s == "R" else mir(366)
        C("body", f"Slip Ring {s} (truck brushes -> body)", [x0, 0, 0], "X", 40, 6, "ring")
    # ---- trucks (heading 0: n = +Z = outside of the loop); right truck, mirrored for the left
    def TB(s, n, x0, x1, y0, y1, n0, n1, c):
        if s == "L": x0, x1 = mir(x1), mir(x0)
        B("truck", f"Truck {s} {n}", x0, x1, y0, y1, n0, n1, c)
    def TC(s, n, x0, x1, nn, d, c):
        if s == "L": x0, x1 = mir(x1), mir(x0)
        C("truck", f"Truck {s} {n}", [x0, 0, nn], "X", d, x1 - x0, c)
    for s in "LR":
        pole = "+" if s == "L" else "-"
        TC(s, "Hub (bearing on the axle end)", 366, 384, 0, 48, "yoke")
        TB(s, "Yoke Plate Upper", 384, 392, -20, 20, 6, 32, "yoke")
        TB(s, "Yoke Plate Lower", 384, 392, -20, 20, -32, -6, "yoke")
        for t_, nn in (("Upper", ID_N), ("Lower", -ID_N)):
            TC(s, f"Idler Axle {t_}", 392, 446, nn, 6, "steel")
            TC(s, f"Idler {t_} (grooved, 22 dia)", 434, 446, nn, ID_D, "idler")
        for t_, y0, y1 in (("Front", -46, -32), ("Back", 32, 46)):
            TB(s, f"Brush Holder {t_}", 392, 424, y0, y1, -14, -8, "yoke")
            TB(s, f"Brush {t_} (graphite, 24 V {pole})", 424, 431, y0 + 1, y1 - 1, -10, -3, "brush")
    # ---- head: carriage on the rail, two hotends at +-30 deg (build in front, support behind)
    B("head", "Rig Carriage", 130, 170, -14, 14, 134, 146, "rig")
    for nm, sg in (("Build", -1), ("Support", 1)):
        a = math.radians(HEAD_A) * sg
        u = (math.sin(a), math.cos(a))
        p = lambda r: [150.0, r * u[0], r * u[1]]
        Rd("head", f"Hotend {nm} Nozzle", p(H_RN[0]), p(H_RN[1]), 4, "brass")
        Rd("head", f"Hotend {nm} Heater Block", p(H_RN[1]), p(H_RN[2]), 18, "brass")
        Rd("head", f"Hotend {nm} Heatsink", p(H_RN[2]), p(H_RN[3]), 22, "hotend")
        Rd("head", f"Hotend {nm} Fan", p(H_RN[3]), p(H_RN[4]), 28, "motor")
        Rd("head", f"Hotend {nm} Arm", [150.0, sg * 12.0, 140.0], p(126.0), 8, "rig")
    return P


def rot(t, y, z): return y * math.cos(t) - z * math.sin(t), y * math.sin(t) + z * math.cos(t)


def place(D, parts, tag, ys, zs, heading=0.0, groups=("body", "truck", "head"), dx_head=0.0):
    """add the parts to D with the drone origin at world (0, ys, zs); trucks turned by heading (multiple of 90 deg for boxes)."""
    for g, kind, n, geo, c in parts:
        if g not in groups: continue
        t = heading if g == "truck" else 0.0
        dx = dx_head if g == "head" else 0.0
        nm = f"{tag} {n}" if tag else n
        if kind == "box":
            x0, x1, y0, y1, z0, z1 = geo
            a, b = rot(t, y0, z0), rot(t, y1, z1)
            D.box(nm, x0 + dx, x1 + dx, ys + a[0], ys + b[0], zs + a[1], zs + b[1], c)
        elif kind == "cyl":
            base, axis, d, h = geo
            yy, zz = rot(t, base[1], base[2])
            if axis == "Z":
                ay, az = rot(t, 0, 1); axis = [0, round(ay, 9), round(az, 9)]
                axis = "Z" if abs(t) < 1e-9 else axis
            D.cyl(nm, [base[0] + dx, ys + yy, zs + zz], axis, d, h, c)
        else:
            a, b, d = geo
            ra, rb = rot(t, a[1], a[2]), rot(t, b[1], b[2])
            D.rod(nm, [a[0] + dx, ys + ra[0], zs + ra[1]], [b[0] + dx, ys + rb[0], zs + rb[1]], d, c)


PARTS = drone_parts()

# ================================================================ FRAME + TRACK + Z STAGE + DRONE A
F = Design()
SEG = []        # (a, b, label, outward normal (ny, nz) or None for bend facets, bend centre)
def line(a, b, lab, nrm): SEG.append((a, b, lab, nrm, None))
def arc(c, a1, a2, lab):
    n = 6
    pts = [(c[0] + R * math.cos(a1 + (a2 - a1) * k / n), c[1] + R * math.sin(a1 + (a2 - a1) * k / n)) for k in range(n + 1)]
    for k in range(n): SEG.append((pts[k], pts[k + 1], f"{lab} {k}", None, c))
D90 = math.pi / 2
line((Y1 - R, ZB), (Y0 + R, ZB), "Bottom Run (apply)", (0, -1))
arc((Y0 + R, ZB + R), -D90, -math.pi, "Front Bottom Bend")
line((Y0, ZB + R), (Y0, ZT - R), "Front Column (up)", (-1, 0))
arc((Y0 + R, ZT - R), math.pi, D90, "Front Top Bend")
line((Y0 + R, ZT), (Y1 - R, ZT), "Top Run (print)", (0, 1))
arc((Y1 - R, ZT - R), D90, 0, "Back Top Bend")
line((Y1, ZT - R), (Y1, ZB + R), "Back Column (down)", (1, 0))
arc((Y1 - R, ZB + R), 0, -D90, "Back Bottom Bend")
for a, b, lab, nrm, cen in SEG:
    L = math.dist(a, b); u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); e = 1.5 if cen else 0.0
    for s, x in zip("LR", TX):
        F.rod(f"EMT {lab} {s}", [x, a[0] - e * u[0], a[1] - e * u[1]], [x, b[0] + e * u[0], b[1] + e * u[1]], TD, "emt")
        sgn = 1 if s == "R" else -1
        bx = sorted((x + sgn * (BELT_X[0] - TX[1]), x + sgn * (BELT_X[1] - TX[1])))
        sx = sorted((x + sgn * (STRIP_X[0] - TX[1]), x + sgn * (STRIP_X[1] - TX[1])))
        if nrm:      # straight: belt + strip as boxes on the outside of the loop
            ny, nz = nrm
            for nm, band, xx, col in (("Track Belt (GT2, teeth in)", BELT_N, bx, "belt"), ("Belt Strip (clipped to the tube)", STRIP_N, sx, "strip")):
                y0, y1 = (a[0], b[0]) if ny == 0 else (a[0] + ny * band[0], a[0] + ny * band[1])
                z0, z1 = (a[1], b[1]) if nz == 0 else (a[1] + nz * band[0], a[1] + nz * band[1])
                F.box(f"{nm} {lab} {s}", xx[0], xx[1], y0, y1, z0, z1, col)
        else:        # bend facet: belt and printed belt channel as rods on the outside radius
            def off(p, dr):
                vy, vz = p[0] - cen[0], p[1] - cen[1]; m = math.hypot(vy, vz)
                return (p[0] + vy / m * dr, p[1] + vz / m * dr)
            for nm, dr, xc, d, col in (("Track Belt", sum(BELT_N) / 2, sum(bx) / 2, 2.0, "belt"),
                                       ("Belt Channel (printed bend)", sum(STRIP_N) / 2, sum(sx) / 2, 4.0, "strip")):
                pa, pb = off(a, dr), off(b, dr)
                F.rod(f"{nm} {lab} {s}", [xc, pa[0], pa[1]], [xc, pb[0], pb[1]], d, col)
LOOP_LEN = 2 * (Y1 - Y0 - 2 * R) + 2 * (ZT - ZB - 2 * R) + 2 * math.pi * R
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
    F.box(f"Low Shear Panel {nm} (1/2 in ply, below the drones)", XL0, XR1, y0, y0 + 12, 19, 200, "ply")
# ---- saddles (printed, insulating: grip only the outboard side of the tube)
def saddle(nm, y, z, along):
    for s, x in zip("LR", TX):
        a, b = (XL1, x - 8) if s == "L" else (x + 8, XR0)
        if along == "Y": F.box(f"Saddle {nm} {s}", a, b, y - 10, y + 10, z - 8, z + 8, "saddle")
        else: F.box(f"Saddle {nm} {s}", a, b, y - 8, y + 8, z - 10, z + 10, "saddle")
for k, y in enumerate((180, 400, 790, 1010)):
    saddle(f"Bottom Run {k + 1}", y, ZB, "Y"); saddle(f"Top Run {k + 1}", y, ZT, "Y")
for nm, y in (("Front Column", Y0), ("Back Column", Y1)):
    saddle(nm, y, (ZB + ZT) / 2, "Z")
# ---- power: 24 V supply on the deck, feeders to both tubes (L +, R -), E-stop on the front right post
F.box("24 V Supply (600 W)", XR1 - 215, XR1 - 15, Y1 - 160, Y1 - 50, 19, 69, "psu")
for s, x in zip("LR", TX):
    xo = x - 12 if s == "L" else x + 12
    F.box(f"Feeder Lug {s} (24 V {'+' if s == 'L' else '-'})", min(xo, xo + (-6 if s == 'L' else 6)), max(xo, xo + (-6 if s == 'L' else 6)), 1080, 1100, ZB - 10, ZB + 10, "feeder")
F.box("E-stop", XR1 - 32, XR1 - 6, Y0 - 84, Y0 - D2 / 2, H - 260, H - 210, "estop")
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
    F.cyl(f"Z Screw {s} (T8x2 single start, self-locking)", [x, YSH, 30], "Z", 8, ZTOWER - 14 - 30, "steel")
    F.box(f"Z Nut {s}", x - 11, x + 11, YSH - 11, YSH + 11, BED_TOP - 45, BED_TOP - 30, "brass")
    for f, dy in (("Front", -70), ("Back", 70)):
        F.cyl(f"Z Guide Rod {s} {f} (10 mm)", [x, YSH + dy, 19], "Z", 10, ZTOWER - 14 - 19, "steel")
    F.box(f"Z Top Tie {s}", x - 18, x + 18, YSH - 85, YSH + 85, ZTOWER - 14, ZTOWER, "zstage")
    F.box(f"Z Bottom Block {s}", x - 18, x + 18, YSH - 85, YSH + 85, 19, 30, "zstage")
    F.cyl(f"Z Screw Pulley {s} (GT2 40T)", [x, YSH, 30], "Z", 25, 8, "pulley")
F.box("Z Motor (NEMA17)", MX / 2 - 21, MX / 2 + 21, YSH + 140, YSH + 182, 19, 61, "motor")
F.cyl("Z Motor Pulley", [MX / 2, YSH + 161, 61], "Z", 13, 8, "pulley")
F.rod("Z Belt Left", [SX[0] + 6, YSH - 12, 34], [MX / 2 - 6.5, YSH + 161, 34], 2, "belt")
F.rod("Z Belt Right", [SX[1] - 6, YSH - 12, 34], [MX / 2 + 6.5, YSH + 161, 34], 2, "belt")
F.rod("Z Belt Tie", [SX[0], YSH + 12.5, 34], [SX[1], YSH + 12.5, 34], 2, "belt")
# ---- drone A on the bottom run, applying over the shelf (heading -Y: trucks turned 180 deg)
place(F, PARTS, "Drone A", DRONE_A_Y, ZB, math.pi)
if __name__ == "__main__":
    json.dump({"commands": F.batch(f"{HERE}/Mini Test Loop.sc")}, open(f"{HERE}/mini_frame.json", "w"))
    G = Design(); place(G, PARTS, "Drone B", 0.0, 0.0, 0.0)
    json.dump({"commands": G.batch(f"{HERE}/Mini Drone B.sc")}, open(f"{HERE}/mini_droneB.json", "w"))

    ft = lambda mm: f"{int(mm // 304.8)}'{(mm % 304.8) / IN:.1f}\""
    print("bodies frame", len(F.names), "drone", len(G.names))
    print("loop length", ft(LOOP_LEN), round(LOOP_LEN, 1), "| tubes", ft(TX[1] - TX[0]))
    print("frame outside", ft(XR1 + 12 - XL0 + 12), "wide x", ft(Y1 - Y0 + 120), "deep x", ft(H), "tall", H)
    print("bottom run", ft(ZB), round(ZB, 1), "top run", ft(ZT), ZT, "nip", ft(NIP), "| Z travel", ft(NIP - 150))
    print("drone top above tube", round(DRONE_TOP, 1), "drone A top", round(ZB + DRONE_TOP, 1), "drone B bottom", round(ZT - DRUM_R, 1))
