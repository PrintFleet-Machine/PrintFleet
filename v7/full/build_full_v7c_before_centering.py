"""Full v7 machine, 2026-12-05: under 8 ft, top two-arm switch, ONE front refill/service bay,
Q2+Q3 raised over the shelf storage stack (back ~2 in deeper), print rack (U cross beams) shown mid height.
Side view coordinates (Y, Z) in mm, front = -Y.  Drone origin = drum axis; tube = shaft path (origin + 125 up)
moved 41.7 to the RIGHT of travel, n = (dz, -dy).
Run: python build_full_v7.py <out_dir>   -> writes full_v7.json (machine) and drones_v7.json (drone inserts + grips)
"""
import json, math, sys, os

OUT = sys.argv[1].rstrip("/")
DRONE = OUT + "/EMT Drone v7 C50.sc"
SHAFT, OFF = 125.0, 41.7
MX = 1231.0
TX = (-50.0, MX + 50.0)            # tube X, left / right
TD = 23.4                          # 3/4" EMT outside diameter
R = 76.2                           # 3" printed corner centreline radius (PETG/nylon, OD = EMT OD, copper strip on top)
IN = 25.4
DH = 125.0                         # drone half depth (Y +-125), body Z -105..+165 about the origin

# 2D layout (front_layout_side_2d.py), inches from the print-rack front edge -> model Y of drone origin
def Y2(x): return IN * x + 115.8   # up column origin (2D -6.2") lands on Y -41.7 (tube 0)
O_UP = Y2(-6.2)                    # -41.7
RACK_L = 28.0                      # 2026-12-05: rack 28" (up column -> Q1 origins) so at most 2 drones print at once
DS = (37.7 - (-6.2) - RACK_L) * IN # everything behind the rack moves forward this much (2D had 43.9")
O_Q1 = Y2(37.7) - DS               # 2D Q1, moved in
O_Q2 = Y2(48.7) - DS               # 2D Q2 (11" after Q1)
O_Q3 = O_Q2 + max(2 * R + 2 * OFF, 2 * DH + 30)   # 11" after Q2: now set by drone width (10.4" + 1.2" gap)
Y_UP = O_UP + OFF                  # 0
Y_Q1, Y_Q2, Y_Q3 = O_Q1 - OFF, O_Q2 + OFF, O_Q3 - OFF

H = 2413.0                         # overall height (7' 11")
ZT = H - 140.0                     # top tube level (switch centre, overhead return)
Z_BOT = 300.0                      # lowest end of the up column and Q1 tubes (rack reaches below)
PITCH_Q = 14 * IN                  # queue drone pitch, as drawn in 2D

# shelf storage stack (2D: 8 shelves at ~1.3", 16" with dolly + screw hardware)
SPITCH = 33.0
STACK_TOP = 425.0                  # top of the screw top-arms (~16.7")
# bottom U Q3 -> Q2: the drone hangs 271.7 below the tube at the U bottom; keep it 15 clear of the stack
ZUB = STACK_TOP + 15 + SHAFT + OFF + 105     # bottom U tube level
UB_C = ((Y_Q3 + Y_Q2) / 2, ZUB + R)          # [1] = where the Q2/Q3 straights start
# top U Q2 -> Q1: drone top = tube apex - 1.7; keep the tube apex 27 under the return drones' bottom
RET_BOT = ZT - (SHAFT - OFF) - 105
ZAP = RET_BOT - 27                           # top U tube level
UT_C = ((Y_Q2 + Y_Q1) / 2, ZAP - R)          # [1] = where the Q1/Q2 straights end

# front: one bay, drop tube as close to the up column as the drones allow (20 clear)
Y_BAY = (O_UP - DH) - 20 - DH - OFF
O_BAY = Y_BAY + OFF
Z_BAYEND = 1690.0
SY = O_BAY                         # refill station hangs under the bay drone

Y_FR = SY - 290 - 30               # front posts just ahead of the station uprights
Y_RK = -110.0                      # rack-front posts (lift screw side)
Y_BK = max(O_Q3 + DH + 40, O_Q1 + DH + IN + 24 * IN + 40)   # back posts behind Q3 drones and the moved-back stack
X_PL, X_PR = -200.0, MX + 200.0               # frame post X
ZD = 1000.0                        # print rack shown with drones at this origin height
RY0, RY1 = O_UP - 30, O_Q1 + 30    # rack rails: ends sit under the up column and Q1 (hand-off)
SH_YM0 = (O_UP + O_Q1) / 2
SH_Y0, SH_Y1 = SH_YM0 - 12 * IN, SH_YM0 + 12 * IN   # 24" print shelf centred under the rack
ST_Y0 = O_Q1 + DH + IN             # 2026-12-05: stack front 1" behind the Q1 drone back edge (clear at the lowest print)
ST_Y1 = ST_Y0 + 24 * IN            # 24" stack
ST_YM = (ST_Y0 + ST_Y1) / 2

# one colour per job
COL = {"frame": "#3d4a57",                     # frame: dark slate
       "emt": "#d3d9df",                       # EMT track: light silver
       "corner": "#17a2b8", "copper": "#b87333",  # printed corners: teal, copper power strip
       "arm": "#21a35a", "armoff": "#8fd9ad",  # top switch: green (engaged / parked arm)
       "rack": "#7d4fb0", "rackscrew": "#b497de",  # print rack + lift: purple
       "shelf": "#8b5a2b", "shelfhw": "#5e3d1e",   # shelves + storage hardware: brown
       "print": "#f08a24",                     # part: orange
       "station": "#c0392b", "spool": "#e8877c",   # refill/service station: red
       "motor": "#151515"}                     # every motor / actuator: black
C, GROUP = [], {}


def _add(cmd, col):
    C.append(cmd); GROUP.setdefault(col, []).append(cmd["params"]["body_name"])


def box(name, c, size, col="frame"):
    _add({"command": "solid.box", "params": {"name": name, "length": round(size[0], 3), "width": round(size[1], 3),
          "height": round(size[2], 3), "center": [round(v, 3) for v in c], "operation": "new", "body_name": name}}, col)


def boxr(name, x0, x1, y0, y1, z0, z1, col="frame"):
    box(name, [(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2], [x1 - x0, y1 - y0, z1 - z0], col)


def cyl(name, base, axis, dia, h, col="frame"):
    _add({"command": "solid.cylinder", "params": {"name": name, "diameter": dia, "height": round(h, 3),
          "base": [round(v, 3) for v in base], "axis": axis, "operation": "new", "body_name": name}}, col)


def rod(name, a, b, dia, col="frame"):
    L = math.dist(a, b)
    u = [(b[i] - a[i]) / L for i in range(3)]
    cyl(name, a, [round(v, 6) for v in u], dia, L, col)


# ------------------------------------------------------------------ EMT track (both sides)
def tube_line(label, a, b, col="emt", ext=1.0):
    """a, b = (y, z); one cylinder per side"""
    L = math.dist(a, b)
    u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
    for s, x in zip("LR", TX):
        cyl(f"EMT {label} {s}", [x, a[0] - ext * u[0], a[1] - ext * u[1]], [0.0, round(u[0], 6), round(u[1], 6)],
            TD, L + 2 * ext, col)


def strip(label, a, b):
    """copper power strip set in the printed piece, outboard face, where the brush rides"""
    for s, x in zip("LR", TX):
        xo = x - TD / 2 if s == "L" else x + TD / 2
        rod(f"Copper Strip {label} {s}", [xo, a[0], a[1]], [xo, b[0], b[1]], 4, "copper")


def tube_arc(label, c, r, a1, a2, col="corner"):
    n = max(1, math.ceil(abs(a2 - a1) / math.radians(15)))
    pts = [(c[0] + r * math.cos(a1 + (a2 - a1) * k / n), c[1] + r * math.sin(a1 + (a2 - a1) * k / n)) for k in range(n + 1)]
    for k, (a, b) in enumerate(zip(pts[:-1], pts[1:])):
        tube_line(f"{label} {k}", a, b, col, ext=1.5)
        if col == "corner":
            strip(f"{label} {k}", a, b)


D90 = math.pi / 2
tube_line("Up Column", (Y_UP, Z_BOT), (Y_UP, ZT - R))
tube_line("Return", (R, ZT), (Y_Q3 - R, ZT))
tube_arc("Return Bend", (Y_Q3 - R, ZT - R), R, D90, 0.0)
tube_line("Q3 Down", (Y_Q3, ZT - R), (Y_Q3, UB_C[1]))
tube_arc("Bottom U Corner Q3", (Y_Q3 - R, ZUB + R), R, 0.0, -D90)
tube_line("Bottom U Printed Straight", (Y_Q3 - R, ZUB), (Y_Q2 + R, ZUB), "corner")
strip("Bottom U Straight", (Y_Q3 - R, ZUB), (Y_Q2 + R, ZUB))
tube_arc("Bottom U Corner Q2", (Y_Q2 + R, ZUB + R), R, -D90, -math.pi)
tube_line("Q2 Up", (Y_Q2, UB_C[1]), (Y_Q2, UT_C[1]))
tube_arc("Top U Corner Q2", (Y_Q2 - R, ZAP - R), R, 0.0, D90)
tube_line("Top U Straight", (Y_Q2 - R, ZAP), (Y_Q1 + R, ZAP))
tube_arc("Top U Corner Q1", (Y_Q1 + R, ZAP - R), R, D90, math.pi)
tube_line("Q1 Down", (Y_Q1, UT_C[1]), (Y_Q1, Z_BOT))
tube_line("Front Stub", (-R, ZT), (Y_BAY + R, ZT))
tube_arc("Front Bend", (Y_BAY + R, ZT - R), R, D90, math.pi)
tube_line("Bay Drop", (Y_BAY, ZT - R), (Y_BAY, Z_BAYEND))
for s, x in zip("LR", TX):
    cyl(f"Bay End Stop {s}", [x, Y_BAY, Z_BAYEND - 30], "Z", 34, 30, "station")

# ------------------------------------------------------------------ top switch (normal state) - all green
tube_arc("Switch Back Arm (down)", (R, ZT - R), R, math.pi, D90, "arm")
tube_line("Switch Front Arm (flat)", (-R, ZT), (-6.0, ZT), "armoff")
for s, x in zip("LR", TX):
    xo = x - 40 if s == "L" else x + 40
    boxr(f"Switch Hub Plate {s}", xo - 4, xo + 4, -200, 200, ZT - 210, ZT + 60, "arm")
    cyl(f"Switch Back Arm Pivot {s}", [xo - 10 if s == "R" else xo + 10, R, ZT], "X", 16, 10, "arm")
    cyl(f"Switch Front Arm Pivot {s}", [xo - 10 if s == "R" else xo + 10, -R, ZT], "X", 16, 10, "arm")
    rod(f"Back Arm Actuator {s}", [xo, 190, ZT + 50], [xo, 70, ZT - 60], 22, "motor")
    rod(f"Front Arm Actuator {s}", [xo, -190, ZT + 50], [xo, -70, ZT + 25], 22, "motor")
    boxr(f"Switch Lockout Rocker {s}", xo - 3, xo + 3, -110, 110, ZT + 40, ZT + 52, "arm")
    cyl(f"Switch Lockout Pivot {s}", [xo - 4, 0, ZT + 46], "X", 14, 8, "arm")
boxr("Switch Hub Tie", X_PL, X_PR, -15, 15, H - 80, H - 40, "frame")

# ------------------------------------------------------------------ frame (V-slot 2020/2040) - dark slate
for yy, tag in ((Y_FR, "Front"), (Y_RK, "Rack Front"), (Y_BK, "Back")):
    for x, s in ((X_PL, "L"), (X_PR, "R")):
        boxr(f"Post {tag} {s}", x - 20, x + 20, yy - 20, yy + 20, 0, H, "frame")
for x, s in ((X_PL, "L"), (X_PR, "R")):
    boxr(f"Top Side Beam {s}", x - 20, x + 20, Y_FR - 20, Y_BK + 20, H - 40, H, "frame")
    boxr(f"Base Side Beam {s}", x - 20, x + 20, Y_FR - 20, Y_BK + 20, 0, 40, "frame")
    boxr(f"Mid Side Rail {s}", x - 10, x + 10, Y_FR - 20, Y_BK + 20, 1180, 1220, "frame")
for yy, tag in ((Y_FR, "Front"), (Y_BK, "Back")):
    boxr(f"Top Cross Beam {tag}", X_PL - 20, X_PR + 20, yy - 20, yy + 20, H - 40, H, "frame")
    boxr(f"Base Cross Beam {tag}", X_PL - 20, X_PR + 20, yy - 20, yy + 20, 0, 40, "frame")
YMID = round((Y_FR + Y_BK) / 2)
boxr("Top Cross Beam Mid", X_PL - 20, X_PR + 20, YMID - 20, YMID + 20, H - 40, H, "frame")


def standoff(tag, y, z):
    for s, x0, x1 in (("L", X_PL, TX[0] - 12), ("R", TX[1] + 12, X_PR)):
        boxr(f"Standoff {tag} {s}", x0, x1, y - 10, y + 10, z - 10, z + 10, "frame")


for y, nm in ((Y_UP, "Up"), (Y_Q1, "Q1"), (Y_Q2, "Q2"), (Y_Q3, "Q3"), (Y_BAY, "Bay")):
    standoff(f"{nm} Mid", y, 1200 if nm != "Bay" else 1760)   # bay: below the grip plates
for y in (330, 700, round(Y_Q3 - R - 40)):
    for s, x in zip("LR", TX):
        xo = x - 48 if s == "L" else x + 48
        boxr(f"Return Hanger {y} {s}", xo - 5, xo + 5, y - 10, y + 10, ZT - 12, H - 40, "frame")
        boxr(f"Return Hanger Foot {y} {s}", min(xo, x) - 5, max(xo, x) + 5, y - 10, y + 10, ZT - 22, ZT - 12, "frame")

# ------------------------------------------------------------------ refill / service station under the bay drone - red
SZ = 1800.0 + 10.0
for i, (lane, xs) in enumerate((("Build", 1050.5), ("Support", 1115.5))):
    out = -1 if i == 0 else 1
    xo = xs + out * 27.5
    cyl(f"Wind Pinion {lane}", [xo if out > 0 else xo - 6, SY, SZ - 130], "X", 24, 6, "station")
    box(f"Wind Motor {lane}", [xo + out * 26, SY, SZ - 134], [40, 42, 34], "motor")   # clears the drone pod floor
    cyl(f"Level-wind Screw {lane}", [xs - 35, SY - 110, SZ - 190], "X", 12, 70, "station")
    box(f"Level-wind Eye {lane}", [xs, SY - 110, SZ - 176], [12, 12, 16], "station")
    box(f"Dancer Arm {lane}", [xs, SY - 120, SZ - 260], [6, 70, 8], "station")
    cyl(f"Dancer Roller {lane}", [xs - 6, SY - 85, SZ - 260], "X", 20, 12, "station")
    cyl(f"Feed Drive Roller {lane}", [xs - 6, SY - 120, SZ - 340], "X", 25, 12, "station")
    cyl(f"Feed Pinch Roller {lane}", [xs - 6, SY - 94, SZ - 340], "X", 25, 12, "station")
    box(f"Feed Motor {lane}", [xs - out * 30, SY - 120, SZ - 340], [36, 42, 42], "motor")
    box(f"Bulk Cutter {lane}", [xs, SY - 120, SZ - 400], [20, 30, 20], "motor")
    bx = xs + out * 40
    cyl(f"Bulk Spool {lane} (1 kg)", [bx - 35, SY - 60, SZ - 560], "X", 200, 70, "spool")
    for k, yy in ((1, -120), (2, 0)):
        cyl(f"Cradle Roller {lane} {k}", [bx - 40, SY - 60 + yy, SZ - 672], "X", 22, 80, "station")
    box(f"Butt Splicer {lane}", [xs, SY - 150, SZ - 60], [26, 30, 26], "station")
box("Waste Bin (old filament)", [1083.0, SY - 230, SZ - 420], [200, 90, 140], "station")
cyl("Purge Cup", [1083.0, SY - 200, SZ - 240], "Z", 60, 50, "station")
for tag, xx in (("L", 940.0), ("R", 1225.0)):
    boxr(f"Station Upright {tag}", xx - 10, xx + 10, SY - 290, SY - 270, SZ - 720, SZ - 100, "station")
    boxr(f"Station Arm {tag}", xx - 10, xx + 10, SY - 290, SY + 40, SZ - 720, SZ - 700, "station")
    boxr(f"Station Top Arm {tag}", xx - 10, xx + 10, Y_FR - 20, SY - 270, SZ - 120, SZ - 100, "station")
boxr("Station Cross Bar Top", 930, 1235, SY - 290, SY - 270, SZ - 120, SZ - 100, "station")
boxr("Station Cross Bar Low", 930, 1235, SY + 20, SY + 40, SZ - 720, SZ - 700, "station")

# ------------------------------------------------------------------ print rack + lift - purple
Z_SCREW = ZD - 105.0 - 10.0
RX = (-98.0, MX + 98.0)
Z_UB = ZD - 100.0 - 330.0
for s, x in zip("LR", RX):
    cyl(f"Rack Worm {s} (nonstop)", [x, RY0, Z_SCREW], "Y", 20, RY1 - RY0, "rackscrew")
    boxr(f"Rack Rail {s}", x - 15, x + 15, RY0, RY1, Z_SCREW - 50, Z_SCREW - 10, "rack")
    box(f"Worm Motor {s}", [x, RY1 + 30, Z_SCREW], [42, 42, 42], "motor")
    for yy, tag in ((RY0, "Front"), (RY1, "Back")):
        boxr(f"Rack U Drop {tag} {s}", x - 15, x + 15, yy - 15, yy + 15, Z_UB, Z_SCREW - 50, "rack")
for yy, tag in ((RY0, "Front"), (RY1, "Back")):
    boxr(f"Rack U Cross Beam {tag}", RX[0] - 15, RX[1] + 15, yy - 15, yy + 15, Z_UB - 40, Z_UB, "rack")
box("Rack Tilt Motor (queue end)", [RX[1] + 45, RY1, Z_SCREW - 30], [50, 50, 50], "motor")
cyl("Rack Tilt Pivot (front end)", [RX[0] - 60, RY0, Z_SCREW - 30], "X", 20, 40, "rack")
YM = (RY0 + RY1) / 2
LIFT = {"Screw L": (X_PL + 40, RY0), "Screw R": (X_PR - 40, RY1), "Rod L": (X_PL + 40, RY1), "Rod R": (X_PR - 40, RY0)}
for nm, (x, y) in LIFT.items():
    scr = nm.startswith("Screw")
    cyl(f"Lift {nm}", [x, y, 60], "Z", 16 if scr else 20, H - 160, "rackscrew")
    boxr(f"Lift {nm} Carriage", min(x, RX[0] if x < 600 else RX[1]) - 20, max(x, RX[0] if x < 600 else RX[1]) + 20,
         y - 20, y + 20, Z_SCREW - 60, Z_SCREW - 10, "rack")
box("Lift Motor (top, middle)", [615.5, YM, H + 25], [60, 60, 50], "motor")
for nm in ("Screw L", "Screw R"):
    x, y = LIFT[nm]
    rod(f"Lift Belt {nm}", [615.5, YM, H + 10], [x, y, H + 10], 6, "motor")
    cyl(f"Lift Pulley {nm}", [x, y, H + 2], "Z", 40, 16, "rack")

# ------------------------------------------------------------------ print shelf + part (24" deep, 2D 4..28")
SHX0, SHX1, SHZ = 60.0, 1040.0, 110.0
SH_YM = (SH_Y0 + SH_Y1) / 2
boxr("Print Shelf (floor)", SHX0, SHX1, SH_Y0, SH_Y1, SHZ - 12, SHZ, "shelf")
for s, x in (("L", SHX0 - 20), ("R", SHX1 + 20)):
    boxr(f"Print Shelf Half-nut Ear {s}", x - 20, x + 20, SH_YM - 25, SH_YM + 25, SHZ - 12, SHZ, "shelfhw")
boxr("Part Being Printed", 140, 900, SH_Y0 + 80, SH_Y1 - 80, SHZ, ZD - 100 - 4, "print")
for k, x in enumerate((560.0, 670.0)):
    cyl(f"Dolly Rail EMT {k}", [x, SH_Y0 - 20, 30], "Y", TD, ST_Y1 - SH_Y0 + 20, "shelfhw")
boxr("Dolly (V-groove wheels between the rails)", 575, 655, SH_YM - 150, SH_YM + 150, 30, SHZ - 12, "shelfhw")
box("Dolly Dyneema Spool Drive", [615, ST_Y1 + 10, 60], [80, 40, 60], "motor")

# ------------------------------------------------------------------ shelf storage stack under Q2 + Q3 (8 x 1.3")
for k in range(8):
    z = 130 + k * SPITCH + 12
    boxr(f"Stored Shelf {k + 1}", SHX0, SHX1, ST_Y0, ST_Y1, z - 12, z, "shelf")
    for s, x in (("L", SHX0 - 20), ("R", SHX1 + 20)):
        boxr(f"Stored Shelf {k + 1} Ear {s}", x - 20, x + 20, ST_YM - 25, ST_YM + 25, z - 12, z, "shelfhw")
for s, x in (("L", SHX0 - 20), ("R", SHX1 + 20)):
    cyl(f"Storage Lead Screw {s} (Tr12x3)", [x, ST_YM, 40], "Z", 12, STACK_TOP - 35 - 40, "shelfhw")
    box(f"Storage Screw Motor {s}", [x, ST_YM, 20], [42, 42, 40], "motor")
    boxr(f"Storage Screw Top Bearing {s}", x - 20, x + 20, ST_YM - 20, ST_YM + 20, STACK_TOP - 35, STACK_TOP - 15, "shelfhw")
    boxr(f"Storage Screw Top Arm {s}", min(x, X_PL if s == "L" else X_PR) - 10, max(x, X_PL if s == "L" else X_PR) + 10,
         ST_YM - 10, ST_YM + 10, STACK_TOP - 15, STACK_TOP, "shelfhw")

# ------------------------------------------------------------------ appearance + save
for col, bodies in GROUP.items():
    C.append({"command": "appearance.assign", "params": {"bodies": bodies, "color": COL[col]}})
C.append({"command": "file.save_as", "params": {"path": f"{OUT}/V7 Full Machine 3in Corners.sc", "overwrite": True}})
json.dump({"commands": C}, open(f"{OUT}/full_v7c.json", "w"), indent=1)


# ------------------------------------------------------------------ drones: (name, y, z, grip angle or None)
def column(name, y, ztop, zbot, ang):
    out, z, k = [], ztop, 1
    while z >= zbot - 0.1:
        out.append((f"{name} {k}", y, round(z, 1), ang)); z -= PITCH_Q; k += 1
    return out


DR = [("Up 1", O_UP, 1330, 90), ("Up 2", O_UP, 1720, 90),
      ("Return 1", 380, ZT - (SHAFT - OFF), None), ("Return 2", 800, ZT - (SHAFT - OFF), None)]
DR += column("Q3", O_Q3, ZT - R - SHAFT, UB_C[1] - SHAFT, 270)
DR += [("U Bottom", UB_C[0], ZUB - SHAFT - OFF, 180)]
# keep one 14" pitch along the path after the U-bottom drone (half the bottom straight + a 3" quarter corner)
Q2_LOW = UB_C[1] - SHAFT + PITCH_Q - (R * math.pi / 2 + (Y_Q3 - Y_Q2 - 2 * R) / 2)
DR += column("Q2", O_Q2, UT_C[1] - SHAFT, Q2_LOW, 90)
DR += column("Q1", O_Q1, UT_C[1] - SHAFT, ZD + 40, 270)
DR += [("Rack 1", SH_YM0 - 8 * IN, ZD, None), ("Rack 2", SH_YM0 + 8 * IN, ZD, None), ("Bay", O_BAY, 1800, 270)]
json.dump(DR, open(f"{OUT}/drones_v7c.json", "w"))

S = [{"command": "component.insert_design", "params": {"path": DRONE, "name": "Drone " + nm,
      "translate": [0, round(y, 2), z], "structure": True, "flexible": True, "reuse": True}} for nm, y, z, ang in DR]
json.dump({"commands": S}, open(f"{OUT}/drones_insert_c.json", "w"))
G = []
for i, (nm, y, z, ang) in enumerate(DR):
    if ang is None:
        continue
    pre = "" if i == 0 else f"Drone Up 1:{i + 1}: "
    for s in "LR":
        G.append({"command": "joint.drive", "params": {"joint": f"{pre}Grip Turn {s}", "value": float(ang), "quiet": True}})
G.append({"command": "file.save", "params": {}})
json.dump({"commands": G}, open(f"{OUT}/drones_grips_c.json", "w"))


def f(mm):
    i = mm / 25.4
    return f"{int(i // 12)}'{round(i % 12, 1)}\""


print("steps", len(C), "drones", len(DR), [d[0] for d in DR])
print("origins up/q1/q2/q3/bay", round(O_UP, 1), round(O_Q1, 1), round(O_Q2, 1), round(O_Q3, 1), round(O_BAY, 1))
print("ZUB", round(ZUB, 1), "ZAP", round(ZAP, 1), "Q2-Q3", f(O_Q3 - O_Q2), "straights", f(UB_C[1]), "to", f(UT_C[1]))
print("shift", round(DS,1), "shelf", round(SH_Y0,1), round(SH_Y1,1), "shelf swap", round(ST_YM - SH_YM, 1))
print("depth", f(Y_BK + 20 - (Y_FR - 20)), "| front (rack front edge -> front post)", f(SH_Y0 - (Y_FR - 20)),
      "| back (rack back edge -> back post)", f(Y_BK + 20 - SH_Y1), "| rails", f(RY1 - RY0),
      "| U bottom tube", f(ZUB), "| Q2/Q3 straight from", f(UB_C[1]), "| stack", f(STACK_TOP),
      "| stack Y", round(ST_Y0), round(ST_Y1), "| Q1 back edge", round(O_Q1 + DH))
