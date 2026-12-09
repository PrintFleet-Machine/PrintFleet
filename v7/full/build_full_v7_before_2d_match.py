"""Full v7 machine, 2026-12-05: under 8 ft, top two-arm switch, ONE front refill/service bay,
Q2+Q3 raised over the shelf storage stack (back ~2 in deeper), print rack (U cross beams) shown mid height.
Side view coordinates (Y, Z) in mm, front = -Y.  Drone origin = drum axis; tube = shaft path (origin + 125 up)
moved 41.7 to the RIGHT of travel, n = (dz, -dy).
Run: python build_full_v7.py <out_dir>   -> writes full_v7.json (machine) and drones_v7.json (drone inserts + grips)
"""
import json, math, sys, os

OUT = sys.argv[1].rstrip("/")
SHAFT, OFF = 125.0, 41.7
MX = 1231.0
TX = (-50.0, MX + 50.0)            # tube X, left / right
TD = 23.4                          # 3/4" EMT outside diameter
R = 140.0                          # EMT bender centreline radius

H = 2413.0                         # overall height (7' 11")
ZT = H - 140.0                     # top tube level (switch centre, overhead return)
Y_UP = 0.0                         # up column tube Y (drone origin -41.7)
Y_Q1, Y_Q2, Y_Q3 = 818.3, 1176.7, 1457.3      # queue tube Y (origins 860 / 1135 / 1499)
Y_BAY = -541.7                     # bay drop tube (drone origin -500)
Z_BOT = 300.0                      # lowest end of the up column and Q1 tubes (rack reaches below)
UB_C, UB_R = (1317.0, 1172.0), 140.3          # Q3 -> Q2 bottom U (tube centre, tube radius)
UT_C, UT_R = (997.5, 1877.5), 179.2           # Q2 -> Q1 top U
Z_BAYEND = 1690.0                  # bay drop tube ends here
Y_FR, Y_RK, Y_BK = -720.0, -260.0, 1800.0     # frame posts: front, rack front, back
X_PL, X_PR = -200.0, MX + 200.0               # frame post X
ZD = 1000.0                        # print rack shown with drones at this origin height

COL = {"steel": "#9aa3ad", "screw": "#c9a227", "motor": "#2b2f36", "belt": "#1a1a1a", "alu": "#d7dbe0",
       "print": "#e0742c", "bear": "#4a6fa5", "fil": "#3cb371", "fil2": "#8a5cc7", "waste": "#b03a2e",
       "ref": "#cfd8e3", "emt": "#b8c2cc", "arm": "#2e8b57", "armoff": "#7fbf9a", "lock": "#c0392b",
       "shelf": "#8b6b4a", "frame": "#5d6d7e"}
C, GROUP = [], {}


def _add(cmd, col):
    C.append(cmd); GROUP.setdefault(col, []).append(cmd["params"]["body_name"])


def box(name, c, size, col="frame"):
    _add({"command": "solid.box", "params": {"name": name, "length": round(size[0], 3), "width": round(size[1], 3),
          "height": round(size[2], 3), "center": [round(v, 3) for v in c], "operation": "new", "body_name": name}}, col)


def boxr(name, x0, x1, y0, y1, z0, z1, col="frame"):
    box(name, [(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2], [x1 - x0, y1 - y0, z1 - z0], col)


def cyl(name, base, axis, dia, h, col="steel"):
    _add({"command": "solid.cylinder", "params": {"name": name, "diameter": dia, "height": round(h, 3),
          "base": [round(v, 3) for v in base], "axis": axis, "operation": "new", "body_name": name}}, col)


def rod(name, a, b, dia, col="steel"):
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


def tube_arc(label, c, r, a1, a2, col="emt"):
    n = max(1, math.ceil(abs(a2 - a1) / math.radians(15)))
    pts = [(c[0] + r * math.cos(a1 + (a2 - a1) * k / n), c[1] + r * math.sin(a1 + (a2 - a1) * k / n)) for k in range(n + 1)]
    for k, (a, b) in enumerate(zip(pts[:-1], pts[1:])):
        tube_line(f"{label} {k}", a, b, col, ext=1.5)


D90 = math.pi / 2
# up column (stops under the switch hub)
tube_line("Up Column", (Y_UP, Z_BOT), (Y_UP, ZT - R))
# overhead return: switch back stub -> Q3 bend
tube_line("Return", (R, ZT), (Y_Q3 - R, ZT))
tube_arc("Return Bend", (Y_Q3 - R, ZT - R), R, D90, 0.0)
tube_line("Q3 Down", (Y_Q3, ZT - R), (Y_Q3, UB_C[1]))
tube_arc("Q3-Q2 Bottom U", UB_C, UB_R, 0.0, -math.pi)
tube_line("Q2 Up", (Y_Q2, UB_C[1]), (Y_Q2, UT_C[1]))
tube_arc("Q2-Q1 Top U", UT_C, UT_R, 0.0, math.pi)
tube_line("Q1 Down", (Y_Q1, UT_C[1]), (Y_Q1, Z_BOT))
# front: switch front stub -> bend -> bay drop
tube_line("Front Stub", (-R, ZT), (Y_BAY + R, ZT))
tube_arc("Front Bend", (Y_BAY + R, ZT - R), R, D90, math.pi)
tube_line("Bay Drop", (Y_BAY, ZT - R), (Y_BAY, Z_BAYEND))
for s, x in zip("LR", TX):
    cyl(f"Bay End Stop {s}", [x, Y_BAY, Z_BAYEND - 30], "Z", 34, 30, "lock")

# ------------------------------------------------------------------ top switch (normal state)
# back arm DOWN = curve up column -> overhead return (engaged); front arm FLAT = straight, out of the drone path
tube_arc("Switch Back Arm (down)", (R, ZT - R), R, math.pi, D90, "arm")
tube_line("Switch Front Arm (flat)", (-R, ZT), (-6.0, ZT), "armoff")
for s, x in zip("LR", TX):
    xo = x - 40 if s == "L" else x + 40              # hub plate outside the drone's grip plate
    boxr(f"Switch Hub Plate {s}", xo - 4, xo + 4, -200, 200, ZT - 210, ZT + 60, "steel")
    cyl(f"Switch Back Arm Pivot {s}", [xo - 10 if s == "R" else xo + 10, R, ZT], "X", 16, 10, "bear")
    cyl(f"Switch Front Arm Pivot {s}", [xo - 10 if s == "R" else xo + 10, -R, ZT], "X", 16, 10, "bear")
    # linear actuators (one per arm) on the hub plate
    rod(f"Back Arm Actuator {s}", [xo, 190, ZT + 50], [xo, 70, ZT - 60], 22, "motor")
    rod(f"Front Arm Actuator {s}", [xo, -190, ZT + 50], [xo, -70, ZT + 25], 22, "motor")
    # lockout: rocker between the two arms, one end always blocks one arm from going down
    boxr(f"Switch Lockout Rocker {s}", xo - 3, xo + 3, -110, 110, ZT + 40, ZT + 52, "lock")
    cyl(f"Switch Lockout Pivot {s}", [xo - 4, 0, ZT + 46], "X", 14, 8, "lock")
# hub cross tie (outside the drone path, above the tube level)
boxr("Switch Hub Tie", X_PL, X_PR, -15, 15, H - 80, H - 40, "frame")

# ------------------------------------------------------------------ frame (V-slot 2020/2040)
for yy, tag in ((Y_FR, "Front"), (Y_RK, "Rack Front"), (Y_BK, "Back")):
    for x, s in ((X_PL, "L"), (X_PR, "R")):
        boxr(f"Post {tag} {s}", x - 20, x + 20, yy - 20, yy + 20, 0, H, "frame")
for x, s in ((X_PL, "L"), (X_PR, "R")):
    boxr(f"Top Side Beam {s}", x - 20, x + 20, Y_FR - 20, Y_BK + 20, H - 40, H, "frame")
    boxr(f"Base Side Beam {s}", x - 20, x + 20, Y_RK - 20, Y_BK + 20, 0, 40, "frame")
    boxr(f"Mid Side Rail {s}", x - 10, x + 10, Y_FR - 20, Y_BK + 20, 1180, 1220, "frame")
for yy, tag in ((Y_FR, "Front"), (Y_BK, "Back")):
    boxr(f"Top Cross Beam {tag}", X_PL - 20, X_PR + 20, yy - 20, yy + 20, H - 40, H, "frame")
boxr("Base Cross Beam Back", X_PL - 20, X_PR + 20, Y_BK - 20, Y_BK + 20, 0, 40, "frame")
boxr("Top Cross Beam Mid", X_PL - 20, X_PR + 20, 390, 430, H - 40, H, "frame")
# tube standoffs from the side rails (outside the grips)
def standoff(tag, y, z):
    for s, x0, x1 in (("L", X_PL, TX[0] - 12), ("R", TX[1] + 12, X_PR)):
        boxr(f"Standoff {tag} {s}", x0, x1, y - 10, y + 10, z - 10, z + 10, "steel")
for y, nm in ((Y_UP, "Up"), (Y_Q1, "Q1"), (Y_Q2, "Q2"), (Y_Q3, "Q3"), (Y_BAY, "Bay")):
    standoff(f"{nm} Mid", y, 1200 if nm != "Bay" else 1900)
for y in (330, 760, 1190):
    for s, x in zip("LR", TX):     # return hangers come down from the top side beam outside the grip
        xo = x - 48 if s == "L" else x + 48
        boxr(f"Return Hanger {y} {s}", xo - 5, xo + 5, y - 10, y + 10, ZT - 12, H - 40, "steel")
        boxr(f"Return Hanger Foot {y} {s}", min(xo, x) - 5, max(xo, x) + 5, y - 10, y + 10, ZT - 22, ZT - 12, "steel")
boxr("Bay Top Beam L", X_PL - 10, X_PL + 10, Y_FR, Y_RK, 1880, 1920, "frame")

# ------------------------------------------------------------------ refill / service bay station (below the bay drone)
SY, SZ = -500.0, 1800.0 + 10.0          # drone spool centre (drone origin + 10 up)
for i, (lane, xs, fc) in enumerate((("Build", 1050.5, "fil"), ("Support", 1115.5, "fil2"))):
    out = -1 if i == 0 else 1
    xo = xs + out * 27.5
    cyl(f"Wind Pinion {lane}", [xo if out > 0 else xo - 6, SY, SZ - 130], "X", 24, 6, "steel")
    box(f"Wind Motor {lane}", [xo + out * 26, SY, SZ - 130], [40, 42, 42], "motor")
    cyl(f"Level-wind Screw {lane}", [xs - 35, SY - 110, SZ - 190], "X", 12, 70, "screw")
    box(f"Level-wind Eye {lane}", [xs, SY - 110, SZ - 176], [12, 12, 16], "bear")
    box(f"Dancer Arm {lane}", [xs, SY - 120, SZ - 260], [6, 70, 8], "bear")
    cyl(f"Dancer Roller {lane}", [xs - 6, SY - 85, SZ - 260], "X", 20, 12, "steel")
    cyl(f"Feed Drive Roller {lane}", [xs - 6, SY - 120, SZ - 340], "X", 25, 12, "steel")
    cyl(f"Feed Pinch Roller {lane}", [xs - 6, SY - 94, SZ - 340], "X", 25, 12, "steel")
    box(f"Feed Motor {lane}", [xs - out * 30, SY - 120, SZ - 340], [36, 42, 42], "motor")
    box(f"Bulk Cutter {lane}", [xs, SY - 120, SZ - 400], [20, 30, 20], "motor")
    bx = xs + out * 40
    cyl(f"Bulk Spool {lane} (1 kg)", [bx - 35, SY - 60, SZ - 560], "X", 200, 70, fc)
    for k, yy in ((1, -120), (2, 0)):
        cyl(f"Cradle Roller {lane} {k}", [bx - 40, SY - 60 + yy, SZ - 672], "X", 22, 80, "steel")
    box(f"Butt Splicer {lane}", [xs, SY - 150, SZ - 60], [26, 30, 26], "waste")
box("Waste Bin (old filament)", [1083.0, SY - 230, SZ - 420], [200, 90, 140], "waste")
cyl("Purge Cup", [1083.0, SY - 200, SZ - 240], "Z", 60, 50, "waste")
for tag, xx in (("L", 940.0), ("R", 1225.0)):
    boxr(f"Station Upright {tag}", xx - 10, xx + 10, SY - 290, SY - 270, SZ - 720, SZ - 100, "alu")
    boxr(f"Station Arm {tag}", xx - 10, xx + 10, SY - 290, SY + 40, SZ - 720, SZ - 700, "alu")
    boxr(f"Station Top Arm {tag}", xx - 10, xx + 10, Y_FR - 20, SY - 270, SZ - 120, SZ - 100, "alu")
boxr("Station Cross Bar Top", 930, 1235, SY - 290, SY - 270, SZ - 120, SZ - 100, "alu")
boxr("Station Cross Bar Low", 930, 1235, SY + 20, SY + 40, SZ - 720, SZ - 700, "alu")

# ------------------------------------------------------------------ print rack (drones ride on top of the worm rails)
Z_SCREW = ZD - 105.0 - 10.0              # worm centre (Ø20, top touches the follower rollers)
RX = (-98.0, MX + 98.0)
RY0, RY1 = -240.0, 1060.0
Z_UB = ZD - 100.0 - 330.0                # U cross beams pass under the drum path
for s, x in zip("LR", RX):
    cyl(f"Rack Worm {s} (nonstop)", [x, RY0, Z_SCREW], "Y", 20, RY1 - RY0, "screw")
    boxr(f"Rack Rail {s}", x - 15, x + 15, RY0, RY1, Z_SCREW - 50, Z_SCREW - 10, "alu")
    box(f"Worm Motor {s}", [x, RY1 + 30, Z_SCREW], [42, 42, 42], "motor")
    for yy, tag in ((RY0, "Front"), (RY1, "Back")):
        boxr(f"Rack U Drop {tag} {s}", x - 15, x + 15, yy - 15 if tag == "Front" else yy - 15, yy + 15,
             Z_UB, Z_SCREW - 50, "alu")
for yy, tag in ((RY0, "Front"), (RY1, "Back")):
    boxr(f"Rack U Cross Beam {tag}", RX[0] - 15, RX[1] + 15, yy - 15, yy + 15, Z_UB - 40, Z_UB, "alu")
box("Rack Tilt Motor (queue end)", [RX[1] + 45, RY1, Z_SCREW - 30], [50, 50, 50], "motor")
cyl("Rack Tilt Pivot (front end)", [RX[0] - 60, RY0, Z_SCREW - 30], "X", 20, 40, "bear")
# lift: 2 diagonal lead screws, 2 guide rods, one motor on top with two belts
LIFT = {"Screw L": (X_PL + 40, RY0), "Screw R": (X_PR - 40, RY1), "Rod L": (X_PL + 40, RY1), "Rod R": (X_PR - 40, RY0)}
for nm, (x, y) in LIFT.items():
    scr = nm.startswith("Screw")
    cyl(f"Lift {nm}", [x, y, 60], "Z", 16 if scr else 20, H - 160, "screw" if scr else "steel")
    boxr(f"Lift {nm} Carriage", min(x, RX[0] if x < 600 else RX[1]) - 20, max(x, RX[0] if x < 600 else RX[1]) + 20,
         y - 20, y + 20, Z_SCREW - 60, Z_SCREW - 10, "bear")
box("Lift Motor (top, middle)", [615.5, 410, H + 25], [60, 60, 50], "motor")
for nm in ("Screw L", "Screw R"):
    x, y = LIFT[nm]
    rod(f"Lift Belt {nm}", [615.5, 410, H + 10], [x, y, H + 10], 6, "belt")
    cyl(f"Lift Pulley {nm}", [x, y, H + 2], "Z", 40, 16, "steel")

# ------------------------------------------------------------------ floor shelf in the print column + part
SHX0, SHX1, SHY0, SHY1, SHZ = 60.0, 1040.0, 25.0, 785.0, 110.0
boxr("Print Shelf (floor)", SHX0, SHX1, SHY0, SHY1, SHZ - 12, SHZ, "shelf")
for s, x in (("L", SHX0 - 20), ("R", SHX1 + 20)):
    boxr(f"Print Shelf Half-nut Ear {s}", x - 20, x + 20, 380, 430, SHZ - 12, SHZ, "bear")
boxr("Part Being Printed", 140, 900, 120, 690, SHZ, ZD - 100 - 4, "print")
# dolly on EMT floor rails (Dyneema loop drive)
for k, x in enumerate((560.0, 670.0)):
    cyl(f"Dolly Rail EMT {k}", [x, Y_RK, 30], "Y", TD, Y_BK - Y_RK, "emt")
boxr("Dolly (V-groove wheels between the rails)", 575, 655, 250, 560, 30, SHZ - 12, "bear")
box("Dolly Dyneema Spool Drive", [615, Y_BK - 50, 60], [80, 60, 60], "motor")

# ------------------------------------------------------------------ shelf storage stack under Q2 + Q3
STY0, STY1 = 1000.0, 1760.0
PITCH = 78.0
for k in range(8):
    z = SHZ + 30 + k * PITCH
    boxr(f"Stored Shelf {k + 1}", SHX0, SHX1, STY0, STY1, z - 12, z, "shelf")
    for s, x in (("L", SHX0 - 20), ("R", SHX1 + 20)):
        boxr(f"Stored Shelf {k + 1} Ear {s}", x - 20, x + 20, 1355, 1405, z - 12, z, "bear")
for s, x in (("L", SHX0 - 20), ("R", SHX1 + 20)):
    cyl(f"Storage Lead Screw {s} (Tr12x3)", [x, 1380, 40], "Z", 12, 760, "screw")
    box(f"Storage Screw Motor {s}", [x, 1380, 20], [42, 42, 40], "motor")
    boxr(f"Storage Screw Top Bearing {s}", x - 20, x + 20, 1360, 1400, 800, 820, "bear")
    boxr(f"Storage Screw Top Arm {s}", min(x, X_PL if s == "L" else X_PR) - 10, max(x, X_PL if s == "L" else X_PR) + 10,
         1370, 1390, 820, 840, "frame")

# ------------------------------------------------------------------ appearance + save
for col, bodies in GROUP.items():
    C.append({"command": "appearance.assign", "params": {"bodies": bodies, "color": COL[col]}})
C.append({"command": "file.save_as", "params": {"path": f"{OUT}/V7 Full Machine.sc", "overwrite": True}})
json.dump({"commands": C}, open(f"{OUT}/full_v7.json", "w"), indent=1)

# ------------------------------------------------------------------ drones: (name, y, z, heading dy, dz)
DR = [("Up 1", -41.7, 1330, 0, 1), ("Up 2", -41.7, 1720, 0, 1),
      ("Return 1", 420, ZT - 83.3, 1, 0), ("Return 2", 900, ZT - 83.3, 1, 0),
      ("Q3 1", 1499, 1900, 0, -1), ("Q3 2", 1499, 1560, 0, -1),
      ("U Bottom", 1317, UB_C[1] - SHAFT - UB_R - OFF, -1, 0),
      ("Q2 1", 1135, 1420, 0, 1),
      ("Q1 1", 860, 1680, 0, -1), ("Q1 2", 860, 1360, 0, -1),
      ("Rack 1", 150, ZD, 0, 0), ("Rack 2", 410, ZD, 0, 0), ("Rack 3", 670, ZD, 0, 0),
      ("Bay", -500, 1800, 0, -1)]
json.dump(DR, open(f"{OUT}/drones_v7.json", "w"))
print("machine steps", len(C), "drones", len(DR))
print("U bottom drone origin z", round(UB_C[1] - SHAFT - UB_R - OFF, 1))
