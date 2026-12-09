"""The v18d outside spool wall (8 x 5 kg, faces parallel to the right
wall, 2 columns x 4) moves to the BACK, between post C1 and the back post, and down until it sits just above the drone
pull-out door (door top = bay drone top + 1"). Lines leave the spool BOTTOMS and run straight back to the one pulley
column at the back post (short, no long dangling runs); the front column sits 3/4" lower so its lines pass under and
between the back spools. Hangers hang from one top rail and stop above the door. v18e (spools inside, under the
black box) is kept as a branch.
(v18f, 2026-12-08)

v18d (2026-12-08): v18c with 8 x 5 kg master spools OUTSIDE the right wall, faces parallel to the wall
(axles side-to-side, cantilevered from 2 hangers, load by sliding the spool onto the axle from outside). 2 columns x 4
high; the front column sits 3/4" higher so its filament runs through the 1.5" gaps of the back column. All unwind
clockwise (seen from outside) toward the back, over a guide pulley each, into one pulley column that turns all 8
filaments 90 deg into the black box. Everything sits above 28" so the drone still pulls out of the bay through the
wall. Drum scraper under the parked drone in the bay (blade rises 3/4" against the spinning drum).

v18c (2026-12-08): v18b with the 8 master spools turned 90 deg (axles front-to-back, faces
perpendicular to the side wall): filament leaves each spool straight toward the encoders; the spools stand out
through the right wall of the black box into a spool bay with a swap door.

v18b (2026-12-08): the v18 nose-to-tail core + the optional items put back WHERE THEY WERE in v17, same places
relative to the columns: front attic with the rotating top corner and the fix-it drone; service switch on C1, low bay
stub + gate behind C1; black box with the rig service station over the bay; back shelf store above the black box with
telescoping transfer rails. The core loop, columns, ramp, run-out and print area are unchanged (only the first
overhead hanger moves back 5" so it is off the rotating corner). Static: the bay / corner / transfer are not animated.
Run: python gen_flow_v18.py <out> N=13 M=9; python build_full_v18f.py <out>; then batch v18f_Base.json, v18f_all.json.
"""
import json, math, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from v18_geo import *

# ---------------- optional geometry, as v17_geo (Y_D = C1)
Y_D = Y_C1
RISE_L = (ZT - R) - (Z_P + R)               # front bend rise: all of it turns with the corner
Y_END = Y_D + DY1 - DY0 + 13                # bay stub end (parked drone origin)
Z_STUB = Z_B + 2 * R + 4.0                  # bay stub height: as low as the C1 foot bend allows
ST_Y0 = Y_D + DY1 + 15; ST_Y1 = ST_Y0 + SHELF_D
N_STORE, SPITCH = 10, 33.0
Z_ST0 = PRINT_TOP - 12.0                    # bottom stored shelf: top at the print plane
ARM_IN = ((Y_D + R, Z_STUB + R), PI, 1.5 * PI)
ARM_OUT = ((Y_D + R, Z_STUB - R), D90, PI)
PIVOT = (Y_FB, ZT)
Y_UST1 = Y_FB - R - RISE_L
UT_HALF = 75.0
Y_UPARK = Y_UST1 - 36.0 - UT_HALF
Y_UEND = Y_UPARK - UT_HALF - 20.0
Y_AF = Y_UEND - 15.0
Z_BOX0 = Z_STUB + 250.0
Z_BOX1 = Z_ST0 - 80.0
Y_BK = max(ST_Y1 + 40.0, Y_END + 415.0)     # back posts move back (core: C1 + 163)
_PZ = Z_STUB
CAR_HIGH = (Z_BOX0 + 780.0) - _PZ

OUT = (sys.argv[1] if len(sys.argv) > 1 else HERE).rstrip("/\\")
COL = {"frame": "#3d4a57", "emt": "#d3d9df", "ramp": "#17a2b8", "runout": "#21a35a", "rack": "#7d4fb0",
       "rackscrew": "#b497de", "shelf": "#8b5a2b", "print": "#f08a24", "saddle": "#ecf0f1", "steel": "#6c7a89",
       "belt": "#222222", "strip": "#8e44ad", "feeder": "#d35400", "brass": "#c9a227", "motor": "#151515",
       "loadcell": "#16a085", "arm": "#21a35a", "corner": "#e67e22", "switch": "#2ecc71",
       "shelfhw": "#5e3d1e", "station": "#c0392b", "spool": "#2e86de", "silicone": "#e84393", "stationbox": "#2b2b2b",
       "blackbox": "#1c1c1c", "gate": "#e74c3c", "filament": "#f1c40f", "ptfe": "#dfe6e9", "blade": "#95a5a6"}
OPA = {"blackbox": 0.22}
CMDS, COLS = [], {}


def _add(cmd, col): CMDS.append(cmd); COLS.setdefault(col, []).append(cmd["params"]["body_name"])
def box(name, c, size, col="frame"):
    _add({"command": "solid.box", "params": {"name": name, "length": round(size[0], 3), "width": round(size[1], 3),
          "height": round(size[2], 3), "center": [round(v, 3) for v in c], "operation": "new", "body_name": name}}, col)
def boxr(name, x0, x1, y0, y1, z0, z1, col="frame"):
    box(name, [(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2], [x1 - x0, y1 - y0, z1 - z0], col)
def cyl(name, base, axis, dia, h, col="frame"):
    _add({"command": "solid.cylinder", "params": {"name": name, "diameter": dia, "height": round(h, 3),
          "base": [round(v, 3) for v in base], "axis": axis, "operation": "new", "body_name": name}}, col)
def rod(name, a, b, dia, col="frame"):
    L = math.dist(a, b); u = [(b[i] - a[i]) / L for i in range(3)]
    cyl(name, a, [round(v, 6) for v in u], dia, L, col)


BELT_N, STRIP_N = (6.2, 7.5), (7.5, 10.5)
BELT_DX, STRIP_DX = (31.0, 41.0), (7.0, 43.0)
def belt(label, a, b, nrm, cen=None, cw=None):
    """track belt + strip on the outside of the loop. Level/vertical straights: boxes; ramp and bend facets: rods."""
    for s, x in zip("LR", TX):
        sg = 1 if s == "L" else -1
        for nm, band, dx, col in (("Track Belt", BELT_N, BELT_DX, "belt"), ("Belt Strip", STRIP_N, STRIP_DX, "strip")):
            xx = sorted((x + sg * dx[0], x + sg * dx[1])); xm = (xx[0] + xx[1]) / 2
            if cen is None and (abs(nrm[0]) < 1e-9 or abs(nrm[1]) < 1e-9):
                ny, nz = nrm
                y0, y1 = (a[0], b[0]) if abs(ny) < 1e-9 else (a[0] + ny * band[0], a[0] + ny * band[1])
                z0, z1 = (a[1], b[1]) if abs(nz) < 1e-9 else (a[1] + nz * band[0], a[1] + nz * band[1])
                boxr(f"{nm} {label} {s}", xx[0], xx[1], min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1), col)
                continue
            dr = (band[0] + band[1]) / 2
            if cen is None:
                pa = (a[0] + nrm[0] * dr, a[1] + nrm[1] * dr); pb = (b[0] + nrm[0] * dr, b[1] + nrm[1] * dr)
            else:
                dr *= (1 if cw else -1)
                def off(p):
                    vy, vz = p[0] - cen[0], p[1] - cen[1]; mm = math.hypot(vy, vz)
                    return (p[0] + vy / mm * dr, p[1] + vz / mm * dr)
                pa, pb = off(a), off(b)
            rod(f"{nm} {label} {s}", [xm, pa[0], pa[1]], [xm, pb[0], pb[1]], 2.0 if col == "belt" else 4.0, col)
def tube_line(label, a, b, col="emt", ext=1.0, cen=None, cw=None):
    L = math.dist(a, b)
    if L < 0.5: return
    u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
    for s, x in zip("LR", TX):
        cyl(f"EMT {label} {s}", [x, a[0] - ext * u[0], a[1] - ext * u[1]], [0.0, round(u[0], 6), round(u[1], 6)], TD, L + 2 * ext, col)
    belt(label, a, b, (-u[1], u[0]), cen, cw)
def tube_arc(label, c, a1, a2, col="emt"):
    n = max(1, math.ceil(abs(a2 - a1) / math.radians(15)))
    pts = [(c[0] + R * math.cos(a1 + (a2 - a1) * k / n), c[1] + R * math.sin(a1 + (a2 - a1) * k / n)) for k in range(n + 1)]
    for k, (a, b) in enumerate(zip(pts[:-1], pts[1:])):
        tube_line(f"{label} {k}", a, b, col, ext=1.5, cen=c, cw=a2 < a1)


# ---- EMT loop (ramp in teal, run-out in green so the new parts read at a glance)
TINT = {"Ramp Bend Low": "ramp", "Entry Ramp": "ramp", "Ramp Bend High": "ramp", "Exit Run-out": "runout"}
CORNER = ("Front Bend Rise", "Front Bend High")
for pc in PIECES:
    lab = pc[-1]; col = TINT.get(lab, "emt")
    if lab in CORNER: col = "corner"
    if lab == "Overhead Return":                       # first RISE_L turns with the corner
        tube_line("Overhead Corner Leg", pc[1], (pc[1][0] + RISE_L, ZT), "corner")
        tube_line(lab, (pc[1][0] + RISE_L, ZT), pc[2], col); continue
    if lab == "Down Column":                           # the switch straight is cut out of C1
        tube_line("Down Column Upper", pc[1], (Y_D, Z_STUB + R), col)
        tube_line("Service Switch Straight", (Y_D, Z_STUB + R), (Y_D, Z_STUB - R), "switch", ext=0.0)
        tube_line("Down Column Lower", (Y_D, Z_STUB - R), pc[2], col); continue
    if pc[0] == "L": tube_line(lab, pc[1], pc[2], col)
    else: tube_arc(lab, pc[1], pc[2], pc[3], col)
tube_arc("Switch Arm In", *ARM_IN, col="switch")
tube_arc("Switch Arm Out", *ARM_OUT, col="switch")
# service stub (arm pivot -> bay) + swing-out gate + end stops
Y_GATE = Y_END - 200.0
for s, x in zip("LR", TX):
    y1 = Y_END + 60 if s == "L" else Y_GATE
    cyl(f"EMT Service Stub {s}", [x, Y_D + R - 1, Z_STUB], "Y", TD, y1 - (Y_D + R) + 1, "emt")
belt("Service Stub", (Y_D + R, Z_STUB), (Y_END + 55, Z_STUB), (0.0, 1.0))
cyl("EMT Bay Gate R (swing-out stub section, closed)", [TX[1], Y_GATE + 2, Z_STUB], "Y", TD, Y_END + 60 - Y_GATE - 2, "gate")
cyl("Bay Gate Hinge Pin (vertical)", [TX[1] + 30, Y_GATE, Z_STUB - 45], "Z", 12, 90, "motor")
boxr("Bay Gate Hinge Arm", TX[1] + 8, TX[1] + 30, Y_GATE - 6, Y_GATE + 30, Z_STUB - 6, Z_STUB + 6, "gate")
boxr("Bay Gate Hinge Bracket", TX[1] + 24, X_PR, Y_GATE - 10, Y_GATE + 10, Z_STUB - 50, Z_STUB - 40, "frame")
boxr("Bay Gate Latch", TX[1] + 12, TX[1] + 40, Y_END + 40, Y_END + 70, Z_STUB - 8, Z_STUB + 8, "motor")
for s, x in zip("LR", TX):
    cyl(f"Stub End Stop {s}", [x, Y_END + 60, Z_STUB], "Y", 34, 30, "station")

# ---- frame: 4 posts per side, top + base side beams, cross beams only at the ends (drones pass under the top)
POSTS = {"Front": Y_FR, "Print Start": Y_PS + 40, "C4": Y_C4, "C1": Y_D, "Back": Y_BK}
for tag, yy in POSTS.items():
    for x, s in ((X_PL, "L"), (X_PR, "R")):
        boxr(f"Post {tag} {s}", x - 20, x + 20, yy - 20, yy + 20, 0, H, "frame")
for x, s in ((X_PL, "L"), (X_PR, "R")):
    boxr(f"Top Side Beam {s}", x - 20, x + 20, Y_AF - 20, Y_BK + 20, H - 40, H, "frame")
    rod(f"Attic Knee Brace {s}", [x, Y_FR - 20, H - 450], [x, Y_AF + 40, H - 40], 20, "frame")
    boxr(f"Base Side Beam {s}", x - 20, x + 20, Y_FR - 20, Y_BK + 20, 0, 40, "frame")
boxr("Top Cross Beam Utility Attic Front", X_PL - 20, X_PR + 20, Y_AF - 20, Y_AF + 20, H - 40, H, "frame")
for tag, yy in (("Front", Y_FR), ("Back", Y_BK)):
    boxr(f"Top Cross Beam {tag}", X_PL - 20, X_PR + 20, yy - 20, yy + 20, H - 40, H, "frame")
    boxr(f"Base Cross Beam {tag}", X_PL - 20, X_PR + 20, yy - 20, yy + 20, 0, 40, "frame")


def standoff(tag, y, z):
    for s, x0, x1 in (("L", X_PL, TX[0] - 12), ("R", TX[1] + 12, X_PR)):
        boxr(f"Standoff {tag} {s}", x0, x1, y - 10, y + 10, z - 10, z + 10, "frame")
def saddle(tag, y, z, xo):
    for s, x in zip("LR", TX):
        xh = xo if s == "L" else MX - xo
        a, b = (xh - 5, x - 8) if s == "L" else (x + 8, xh + 5)
        boxr(f"Saddle {tag} {s}", a, b, y - 10, y + 10, z - 8, z + 8, "saddle")
def hanger(tag, y, z0, xo):
    for s in "LR":
        xh = xo if s == "L" else MX - xo; xp = X_PL if s == "L" else X_PR
        boxr(f"Hanger {tag} {s}", xh - 5, xh + 5, y - 10, y + 10, z0, H - 60, "frame")
        boxr(f"Hanger Top Arm {tag} {s}", min(xh, xp) - 5, max(xh, xp) + 5, y - 10, y + 10, H - 60, H - 40, "frame")


standoff("C4 Low", Y_C4, Z_B + 450); standoff("C4 High", Y_C4, Z_C4T - 150)
standoff("C1 Upper", Y_D, (ZT + Z_STUB) / 2 + 60); standoff("C1 Lower", Y_D, Z_STUB + 400)
XO_H = TX[0] - 48
for y in (Y_FB + R + RISE_L + 25, 420.0, Y_C1 - R - 40):   # first hanger just behind the corner leg
    saddle(f"Overhead {round(y)}", y, ZT, XO_H); hanger(f"Overhead {round(y)}", y, ZT + 8, XO_H)
for y in (Y_PE - 120, Y_FB + R + 70):                 # run-out hangers (in front of the print area)
    saddle(f"Run-out {round(y)}", y, Z_P, XO_H); hanger(f"Run-out {round(y)}", y, Z_P + 8, XO_H)
_rm = ((Y_PS + R * S2 + Y_C4 - R + R * S2) / 2, (Z_P - R + R * S2 + Z_C4T + R * S2) / 2)    # ramp middle
standoff("Ramp", _rm[0], _rm[1])

# ---- print run: steel backing beam + tilt (pivot at the entry, screw at the exit) + load cells, as v17
BB0, BB1 = TX[0] - 51.4, TX[0] - 26.0
Y_TP, Y_TS = Y_PS, Y_PE + 34
for s in "LR":
    a, b = (BB0, BB1) if s == "L" else (MX - BB1, MX - BB0)
    boxr(f"Print Run Backing Beam {s} (2x1x1/8 steel)", a, b, Y_PE - 16, Y_PS + 40, Z_P - 25.4, Z_P + 25.4, "steel")
for y in (95.0, 230.0, 365.0, 500.0, 635.0):
    saddle(f"Print Run {round(y)}", y, Z_P, BB1 + 5)
for s in "LR":
    mm = (lambda v: v) if s == "L" else (lambda v: MX - v)
    xc = mm((BB0 + BB1) / 2); xp = X_PL if s == "L" else X_PR
    a, b = sorted((mm(BB0 - 12), mm(BB1 + 12)))
    cyl(f"Tilt Pivot Pin {s}", [a, Y_TP, Z_P], "X", 10, b - a, "arm")
    boxr(f"Load Cell Pivot {s} (S-beam, 50 kg)", xc - 10, xc + 10, Y_TP - 12, Y_TP + 12, Z_P + 25.4, Z_P + 80, "loadcell")
    boxr(f"Hanger Tilt Pivot {s}", xc - 10, xc + 10, Y_TP - 10, Y_TP + 10, Z_P + 80, H - 60, "frame")
    boxr(f"Hanger Top Arm Tilt Pivot {s}", min(xc, xp) - 10, max(xc, xp) + 10, Y_TP - 10, Y_TP + 10, H - 60, H - 40, "frame")
    a, b = sorted((mm(BB0), mm(BB1)))
    boxr(f"Load Cell Screw End {s} (bar cell, 50 kg)", a, b, Y_TS - 15, Y_TS + 15, Z_P + 25.4, Z_P + 45, "loadcell")
    boxr(f"Tilt Nut Block {s} (T8 brass nut)", a, b, Y_TS - 15, Y_TS + 15, Z_P + 45, Z_P + 65, "brass")
    cyl(f"Tilt Screw {s} (T8x8)", [xc, Y_TS, Z_P + 50], "Z", 8, H - 110 - (Z_P + 50), "rackscrew")
    box(f"Tilt Motor {s} (NEMA17)", [xc, Y_TS, H - 85], [42, 42, 50], "motor")
    boxr(f"Tilt Motor Arm {s}", min(xc, xp) - 25, max(xc, xp) + 25, Y_TS - 25, Y_TS + 25, H - 60, H - 40, "frame")
    x = TX[0] if s == "L" else TX[1]
    cyl(f"Tilt Sleeve {s} (1/2in EMT, exit joint)", [x, Y_PE - 50, Z_P], "Y", 17.9, 100, "arm")
for tag, y, z in (("Overhead", 600.0, ZT), ("C1", Y_C1, 1200.0), ("C4", Y_C4, 1000.0), ("Print Run", 300.0, Z_P + 30),
                  ("Bay Stub", Y_END - 100, Z_STUB)):
    for s, x in zip("LR", TX):
        w = 22 if tag != "Print Run" else 16
        a, b = (x - 8 - w, x - 8) if s == "L" else (x + 8, x + 8 + w)
        boxr(f"Feeder Lug {tag} {s} (48 V)", a, b, y - 6, y + 6, z - 6, z + 6, "feeder")

# ---- shelf lift to the floor (as v17), print shelf part-way down with a part on it
LIFT_Y = (SH_Y0 + 80, SH_Y1 - 80); LIFT_X = (-130.0, MX + 130.0); LIFT_BOT = 30.0
LIFT_ZT = Z_P - 25.4 - 22.0
for x, s in zip(LIFT_X, "LR"):
    xp = X_PL if s == "L" else X_PR
    for y, f in zip(LIFT_Y, ("Front", "Back")):
        dy = 72.0 if f == "Front" else -72.0
        boxr(f"Lift Floor Plate {f} {s}", x - 25, x + 25, min(y, y + dy) - 25, max(y, y + dy) + 25, 0, 2, "rack")
        cyl(f"Lift Pulley {f} {s}", [x, y, 2], "Z", 16, 12, "motor")
        boxr(f"Lift Bottom Bearing {f} {s}", x - 15, x + 15, y - 15, y + 15, 16, LIFT_BOT, "rack")
        cyl(f"Lift Screw {f} {s}", [x, y, LIFT_BOT], "Z", 16, LIFT_ZT - LIFT_BOT, "rackscrew")
        boxr(f"Lift Top Bearing {f} {s}", x - 15, x + 15, y - 15, y + 15, LIFT_ZT, LIFT_ZT + 20, "rack")
        boxr(f"Lift Top Arm {f} {s}", min(x, xp) - 10, max(x, xp) + 10, y - 10, y + 10, LIFT_ZT, LIFT_ZT + 20, "rack")
        cyl(f"Lift Motor Pulley {f} {s}", [x, y + dy, 2], "Z", 16, 12, "motor")
        box(f"Lift Motor {f} {s} (NEMA17, shaft down)", [x, y + dy, 40], [42, 42, 48], "motor")
        boxr(f"Lift Belt {f} {s} (GT2)", x - 8, x + 8, min(y, y + dy), max(y, y + dy), 5, 11, "belt")
SHX0, SHX1 = 615.5 - 490.0, 615.5 + 490.0
PART_H = 32 * IN                                   # a part 32" tall so far: shelf top 32" under the print plane
SHZ = PRINT_TOP - PART_H
boxr("Print Shelf (24 in deep)", SHX0, SHX1, SH_Y0, SH_Y1, SHZ - 12, SHZ, "shelf")
boxr("Part Being Printed (32 in so far)", 615.5 - 380, 615.5 + 380, SH_Y0 + 80, SH_Y1 - 80, SHZ, PRINT_TOP, "print")
for x, s in zip(LIFT_X, "LR"):
    for y, f in zip(LIFT_Y, ("Front", "Back")):
        boxr(f"Shelf Lift Nut Arm {f} {s}", min(x, SHX0 if s == "L" else SHX1) - 15, max(x, SHX0 if s == "L" else SHX1) + 15,
             y - 20, y + 20, SHZ - 24, SHZ - 12, "rack")
        box(f"Shelf Lift Nut {f} {s}", [x, y, SHZ - 24 + 25], [36, 36, 26], "rack")

# ================================================================== OPTIONAL ITEMS (as v17, same places)
# ---- service switch hardware on C1: pivot plates + actuators
for s, x in zip("LR", TX):
    xo = x - 40 if s == "L" else x + 40
    boxr(f"Switch Hub Plate {s}", xo - 4, xo + 4, Y_D + R - 35, Y_D + R + 120, Z_STUB - 35, Z_STUB + 35, "frame")
    cyl(f"Switch Arm Pivot {s}", [xo - 10 if s == "R" else xo + 6, Y_D + R, Z_STUB], "X", 16, 4 + 10, "arm")
    rod(f"Switch Actuator In {s}", [xo, Y_D + 200, Z_STUB + 220], [xo, Y_D + R + 20, Z_STUB + 60], 22, "motor")
    rod(f"Switch Actuator Out {s}", [xo, Y_D + 200, Z_STUB - 220], [xo, Y_D + R + 20, Z_STUB - 60], 22, "motor")
    rod(f"Switch Actuator Straight {s}", [xo, Y_D - 160, Z_STUB + 260], [xo, Y_D - 30, Z_STUB + R + 20], 22, "motor")

# ---- low service bay: support tabs under the parked drone
Z_DB = Z_STUB + DZ0
for s_, x in (("L", 10.0), ("R", MX - 10.0)):
    for f_, y in (("Front", Y_END - 90), ("Back", Y_END + 90)):
        boxr(f"Bay Support Post {s_} {f_}", x - 15, x + 15, y - 15, y + 15, 40, Z_DB - 30, "frame")
        boxr(f"Bay Support Tab {s_} {f_} (retracted)", x - 15, x + 15, y - 12, y + 12, Z_DB - 30, Z_DB - 18, "station")
    boxr(f"Bay Support Floor Beam {s_}", x - 20, x + 20, Y_END - 110, Y_END + 110, 0, 40, "frame")

# ---- black box over the bay: thin panels, open at the front of the floor (rig entry slot)
EX0, EX1, EY0, EY1 = X_PL + 20, X_PR - 20, Y_END - 128.0, Y_BK - 1
boxr("Rig Station Panel Top", EX0, EX1, EY0, EY1, Z_BOX1 - 3, Z_BOX1, "blackbox")
boxr("Rig Station Panel Floor (open at the front: rig entry slot)", EX0, EX1, Y_END + 128.0, EY1, Z_BOX0, Z_BOX0 + 3, "blackbox")
boxr("Rig Station Panel Back", EX0, EX1, EY1 - 3, EY1, Z_BOX0 + 3, Z_BOX1 - 3, "blackbox")
boxr("Rig Station Panel Front", EX0, EX1, EY0, EY0 + 3, Z_BOX0 + 3, Z_BOX1 - 3, "blackbox")
boxr("Rig Station Panel L", EX0, EX0 + 3, EY0 + 3, EY1 - 3, Z_BOX0 + 3, Z_BOX1 - 3, "blackbox")
boxr("Rig Station Panel R", EX1 - 3, EX1, EY0 + 3, EY1 - 3, Z_BOX0 + 3, Z_BOX1 - 3, "blackbox")
# rig service station (v16, unchanged)
Z_RIG = Z_BOX0 + 120.0
Y_FX = Y_BK - 130.0
RZ55 = 130.0 * math.cos(math.radians(55)) - 6.0
for tag, zr in (("Station Fixture", Z_RIG), ("Ready Rack 1", Z_BOX0 + 460.0), ("Ready Rack 2", Z_BOX0 + 780.0)):
    for s_, x0, x1 in (("L", 190.0, 204.0), ("R", 1028.0, 1042.0)):
        boxr(f"{tag} Rail {s_}", x0, x1, Y_FX - 118, EY1 - 3, zr + RZ55 - 12, zr + RZ55, "station")
        if tag == "Station Fixture":
            for y in (Y_FX - 60, Y_FX + 60):
                boxr(f"Station Fixture Post {s_} {round(y - Y_FX):+d}", x0 + 2, x1 - 2, y - 6, y + 6, Z_BOX0 + 3, zr + RZ55 - 12, "frame")
        else:
            boxr(f"{tag} Wall Bracket {s_}", x0 - 6, x1 + 6, EY1 - 23, EY1 - 3, zr + RZ55 - 40, zr + RZ55, "frame")
cyl("Service Roller (brush / wiper / PEI test bands; lowered)", [210.0, Y_FX, Z_RIG - 10], "X", 120, 810.0, "silicone")
for s_, x in (("L", 205.0), ("R", 1022.0)):
    boxr(f"Service Roller Lift {s_}", x - 3 if s_ == "L" else x - 2, x + 2 if s_ == "L" else x + 3, Y_FX - 8, Y_FX + 8, Z_BOX0 + 3, Z_RIG - 10, "motor")
boxr("Purge Chute (to the remnant bin)", 215.0, 820.0, Y_FX - 50, Y_FX + 50, Z_BOX0 + 5, Z_BOX0 + 45, "stationbox")
boxr("Remnant Bin (purge + cut-offs)", 830.0, 1015.0, Y_FX - 50, Y_FX + 50, Z_BOX0 + 5, Z_BOX0 + 45, "stationbox")
boxr("Refill Comb (8 filament guides + pinch-roller feed drives)", 1057.0, 1240.0, Y_FX - 40, Y_FX - 25, Z_RIG - 10, Z_RIG + 5, "arm")
boxr("Refill Comb Post", 1140.0, 1152.0, Y_FX - 38, Y_FX - 27, Z_BOX0 + 3, Z_RIG - 10, "frame")
for k in range(8):
    yk = Y_FX - 140 + 26 * k
    box(f"Filament Encoder {k + 1}", [MX + 32, yk, Z_RIG - 48], [24, 22, 24], "motor")
    box(f"Filament Cutter {k + 1} (servo blade)", [MX + 32, yk, Z_RIG - 78], [24, 22, 20], "station")
box("Check Camera (looks across the test band)", [MX + 42, Y_FX + 100, Z_BOX0 + 40], [24, 40, 40], "motor")
# ---- 5 kg master spools OUTSIDE the right wall, at the back, just above the drone pull-out door
SP_D, SP_W, SP_P = 12.0 * IN, 6.5 * IN, 13.5 * IN     # 5 kg spool 12" x 6.5"; 13.5" pitch = 1.5" gap
HX0 = X_PR + 20.0; HX1 = HX0 + 40.0                   # hangers/rails on the outside face of the right posts
SX0 = HX1 + 12.0; SX1 = SX0 + SP_W                    # spool faces
XM = (SX0 + SX1) / 2                                  # filament plane (the guides keep it on this line)
Z_DOOR = 470.0 + 25.0                                 # drone pull-out door: bay drone top + 1"
DZF = -19.0                                           # front column 3/4" LOWER: its lines run under/between the back spools
ZB0 = Z_DOOR + 85.0 - DZF + SP_D / 2                  # back column bottom spool center (lowest spool 3.3" over the door)
PR_ = 20.0                                            # pulley radius (40 mm turning pulleys)
Y_PC = Y_BK - 60.0                                    # pulley column at the back post (as v18d)
YG_B = Y_PC - 50.0; Y_SB = YG_B - 20.0 - SP_D / 2     # back guides, back column (lines leave the spool BOTTOMS, heading back)
YG_F = Y_SB - SP_D / 2 - 20.0; Y_SF = YG_F - 20.0 - SP_D / 2   # front guides (between the columns), front column
Z_SR1 = ZB0 + 3 * SP_P + SP_D / 2 + 26.0              # top rail
X_AX1 = SX1 + 30.0                                    # axle tips (the outside width, as v18d)
Y_GSW = Y_GATE - 42.0
boxr("Spool Wall Rail (C1 post to the back post, over the door)", HX0, HX1, Y_D - 20, Y_BK + 20, Z_SR1, Z_SR1 + 40, "frame")
LV = []
for k in range(8):
    front = k < 4; j = k % 4
    yc = Y_SF if front else Y_SB
    zc = ZB0 + j * SP_P + (DZF if front else 0.0)
    tag = f"{k + 1} ({'front' if front else 'back'} column, {'bottom' if j == 0 else ('top' if j == 3 else 'row ' + str(j + 1))})"
    cyl(f"Axle {k + 1} (30 mm, cantilevered)", [HX1, yc, zc], "X", 30, X_AX1 - HX1, "steel")
    cyl(f"Master Spool {tag} 5 kg, slides on from outside", [SX0, yc, zc], "X", SP_D, SP_W, "spool")
    cyl(f"Spool Knob {k + 1} (spin-on retainer + drag brake)", [SX1 + 2, yc, zc], "X", 60, 22, "motor")
    L = zc - SP_D / 2                                 # filament level: off the BOTTOM, heading back (+Y)
    yg = YG_F if front else YG_B
    cyl(f"Guide Pulley {k + 1} (keeps the line even)", [XM - 5, yg, L + 15], "X", 30, 10, "arm")
    rod(f"Guide Pulley Pin {k + 1}", [HX1, yg, L + 15], [XM - 5, yg, L + 15], 6, "steel")
    rod(f"Filament {k + 1} spool to pulley column", [XM, yc, L], [XM, Y_PC, L], 3, "filament")
    LV.append(L)
    rod(f"Filament {k + 1} into the box", [XM - PR_, Y_PC + PR_, L], [EX1 - 3, Y_PC + PR_, L], 3, "filament")
    cyl(f"Turning Pulley {k + 1} (90 deg into the wall)", [XM - PR_, Y_PC, L - 4], "Z", 2 * PR_, 8, "arm")
# PTFE tubes: L-shaped runs, each on its own X lane and comb slot, so no two tubes cross
_rk = sorted(range(8), key=lambda q: LV[q])
for r_, k in enumerate(_rk):
    L = LV[k]; lane = 7 if r_ == 0 else r_ - 1
    xl = EX1 - 15.0 - 8.0 * lane; zc_ = Z_RIG + 10 - 6 * (7 - r_); yt = Y_PC + PR_
    rod(f"PTFE Tube {k + 1} to the refill comb (entry run)", [EX1 - 3, yt, L], [xl, yt, L], 5, "ptfe")
    rod(f"PTFE Tube {k + 1} to the refill comb (drop)", [xl, yt, L], [xl, yt, zc_], 5, "ptfe")
    rod(f"PTFE Tube {k + 1} to the refill comb (to the comb)", [xl, yt, zc_], [1240.0, Y_FX - 32, zc_], 5, "ptfe")
Z_HB = min(LV) - 20.0                                 # hangers stop above the door
for t_, y in (("Front", Y_SF), ("Back", Y_SB)):
    boxr(f"Spool Hanger {t_} (hangs from the rail, stops above the door)", HX0, HX1, y - 20, y + 20, Z_HB, Z_SR1, "frame")
for t_, y in (("Front", YG_F), ("Back", YG_B)):
    boxr(f"Filament Guide Bar {t_}", HX0, HX1, y - 10, y + 10, Z_HB, Z_SR1, "frame")
Z_PC0 = min(LV) - 30.0
cyl("Pulley Column Shaft", [XM - PR_, Y_PC, Z_PC0 - 40.0], "Z", 10, Z_SR1 - Z_PC0 + 40.0, "steel")
for t_, z in (("Low", Z_PC0 - 40.0), ("High", Z_SR1)):
    boxr(f"Pulley Column Bracket {t_} (from the back post)", HX1, XM - PR_ + 12, Y_PC - 10, Y_BK + 20, z, z + 40, "frame")
boxr("Filament Entry Grommet Strip (8 holes)", EX1 - 6, HX0, Y_PC + PR_ - 10, Y_PC + PR_ + 10, min(LV) - 15, max(LV) + 15, "motor")

# ---- drum scraper at the bay park: blade rises 3/4" against the spinning drum (shown down)
DR_R = 96.5
Y_SC = Y_END - 45.0
Z_SURF = Z_STUB - math.sqrt(DR_R ** 2 - 45.0 ** 2)
boxr("Drum Scraper Blade (spring steel, down 3/4 in)", 215.0, 1016.0, Y_SC - 1.5, Y_SC + 1.5, 160.0, Z_SURF - 19.0, "blade")
boxr("Drum Scraper Blade Holder", 215.0, 1016.0, Y_SC - 12, Y_SC + 12, 140.0, 160.0, "arm")
for s_, x in (("L", 250.0), ("R", 981.0)):
    boxr(f"Drum Scraper Lift {s_} (3/4 in stroke)", x - 15, x + 15, Y_SC - 15, Y_SC + 15, 40.0, 140.0, "motor")
boxr("Drum Scraper Base Beam", 10.0, MX - 10.0, Y_SC - 20, Y_SC + 20, 0, 40, "frame")
boxr("Scrap Tray (slides out the side)", 300.0, 930.0, Y_END - 105, Y_END + 105, 42.0, 56.0, "stationbox")
boxr("Rig Station Panel Floor Right Strip", MX + 50, EX1, EY0, Y_END + 128.0, Z_BOX0, Z_BOX0 + 3, "blackbox")

# ---- fix-it drone attic: dead-end storage track at the overhead height, in front of the rotating corner
for s, x in zip("LR", TX):
    cyl(f"EMT Fix-it Storage Track {s}", [x, Y_UST1 + 1, ZT], [0, -1, 0], TD, Y_UST1 - Y_UEND + 1, "emt")
    cyl(f"Fix-it Track End Stop {s}", [x, Y_UEND, ZT], [0, -1, 0], 34, 30, "station")
for y in (Y_FR, Y_AF):
    saddle(f"Fix-it Track {round(y)}", y, ZT, XO_H); hanger(f"Fix-it Track {round(y)}", y, ZT + 8, XO_H)

# ---- rotating top corner: swing arms + hubs (turn with the corner), pivot shafts, bearings hung from the top beam
for s, x in zip("LR", TX):
    xo = x - 30 if s == "L" else x + 30
    for tag, p in (("Low", (Y_FB, Z_P + R)), ("High", (Y_FB + R + RISE_L, ZT))):
        rod(f"Corner Swing Arm {tag} {s}", [xo, PIVOT[0], PIVOT[1]], [xo, p[0], p[1]], 14, "corner")
        boxr(f"Corner Swing Arm Clamp {tag} {s}", (xo - 5) if s == "L" else (x + 8), (x - 8) if s == "L" else (xo + 5), p[0] - 6, p[0] + 6, p[1] - 6, p[1] + 6, "corner")
    cyl(f"Corner Hub {s}", [xo - 8, PIVOT[0], PIVOT[1]], "X", 36, 16, "corner")
    x0, x1 = (X_PL, x - 34) if s == "L" else (x + 34, X_PR)
    cyl(f"Corner Pivot Shaft {s}", [x0, PIVOT[0], PIVOT[1]], "X", 20, x1 - x0, "arm")
    xp = X_PL if s == "L" else X_PR
    boxr(f"Corner Pivot Bearing {s}", xp - 20, xp + 20, PIVOT[0] - 25, PIVOT[0] + 25, PIVOT[1] - 25, PIVOT[1] + 25, "frame")
    boxr(f"Corner Bearing Hanger {s}", xp - 20, xp + 20, PIVOT[0] - 20, PIVOT[0] + 20, PIVOT[1] + 25, H - 40, "frame")
box("Corner Rotary Actuator (90 deg CW / CCW)", [X_PR + 45, PIVOT[0], PIVOT[1]], [50, 70, 70], "motor")

# ---- back shelf store above the black box + telescoping transfer rails (as v17)
ST_YM = (ST_Y0 + ST_Y1) / 2
ST_YF, ST_YB = ST_Y0 + 30.0, ST_Y1 - 30.0
for k in range(N_STORE):
    z = Z_ST0 + k * SPITCH + 12
    boxr(f"Stored Shelf {k + 1}", SHX0, SHX1, ST_Y0, ST_Y1, z - 12, z, "shelf")
    for s_, x in (("L", SHX0 - 20), ("R", SHX1 + 20)):
        a_, b_ = (x - 6, x + 20) if s_ == "L" else (x - 20, x + 6)
        boxr(f"Stored Shelf {k + 1} Half Nut Front {s_}", a_, b_, ST_YF - 20, ST_YF + 20, z - 30, z, "brass")
        boxr(f"Stored Shelf {k + 1} Half Nut Back {s_}", a_, b_, ST_YB - 20, ST_YB + 20, z - 30, z - 16, "brass")
Z_STTOP = Z_ST0 + N_STORE * SPITCH + 20
Z_SF = Z_BOX1
for s_, x in (("L", SHX0 - 20), ("R", SHX1 + 20)):
    for f_, y, z0 in (("Front", ST_YF, Z_ST0 - 1), ("Back", ST_YB, Z_SF + 40)):
        cyl(f"Store Lead Screw {f_} {s_} (T8x2)", [x, y, z0], "Z", 8, Z_STTOP - z0, "shelfhw")
        box(f"Store Screw Motor {f_} {s_}", [x, y, Z_STTOP + 20], [42, 42, 40], "motor")
        xp = X_PL if s_ == "L" else X_PR
        boxr(f"Store Top Bracket {f_} {s_}", min(x, xp) - 8, max(x, xp) + 8, y - 8, y + 8, Z_STTOP + 40, Z_STTOP + 56, "shelfhw")
for x, s_ in ((X_PL, "L"), (X_PR, "R")):
    boxr(f"Store Floor Side Beam {s_}", x - 20, x + 20, Y_D - 20, Y_BK + 20, Z_SF, Z_SF + 40, "frame")
    boxr(f"Store Top Side Beam {s_}", x - 20, x + 20, Y_D - 20, Y_BK + 20, Z_STTOP + 56, Z_STTOP + 96, "frame")
boxr("Store Floor Cross Beam", X_PL - 20, X_PR + 20, ST_YM - 20, ST_YM + 20, Z_SF, Z_SF + 40, "frame")
for s_, x in (("L", SHX0 - 45), ("R", SHX1 + 45)):
    for k, (dx, dz) in enumerate(((0, 0), (3, -6), (6, -12))):
        boxr(f"Telescoping Rail {s_} Stage {k + 1} (stowed)", x - 10 + dx, x + 10 - dx, ST_Y0 + 5 * k, ST_Y1 - 5 * k,
             Z_ST0 - 12 + dz, (Z_ST0 - 6 + dz) if k else Z_ST0, "shelfhw" if k == 0 else "arm")
    box(f"Telescoping Rail Drive {s_}", [x, ST_Y1 - 30, Z_ST0 - 46], [40, 40, 30], "motor")
    xp = X_PL if s_ == "L" else X_PR
    for y in (ST_Y0 + 40, ST_Y1 - 80):
        boxr(f"Telescoping Rail Hanger {round(y)} {s_}", min(x, xp) - 5, max(x, xp) + 5, y - 5, y + 5, Z_SF + 40, Z_ST0 - 24, "shelfhw")
for s_, x in (("L", SHX0 - 45), ("R", SHX1 + 45)):
    boxr(f"Transfer Rail Print Area (flip-down) {s_}", x - 10, x + 10, SH_Y0, SH_Y1, Z_ST0 - 12, Z_ST0, "shelfhw")
    xp = X_PL if s_ == "L" else X_PR
    for y in (SH_Y0 + 20, SH_Y1 - 20):
        boxr(f"Transfer Rail Bracket {round(y)} {s_}", min(x, xp) - 5, max(x, xp) + 5, y - 5, y + 5, Z_ST0 - 24, Z_ST0 - 12, "shelfhw")
    boxr(f"Transfer Rail Side Beam {s_}", xp - 10, xp + 10, Y_FR - 20, Y_PS + 60, Z_ST0 - 44, Z_ST0 - 24, "frame")

# ---- write
base = f"{OUT}/V18f Base.sc"
steps = ([{"command": "new_design", "params": {}}] + CMDS +
         [{"command": "appearance.assign", "params": {"bodies": b, "color": COL[c], **({"opacity": OPA[c]} if c in OPA else {})}} for c, b in COLS.items()] +
         [{"command": "file.save_as", "params": {"path": base, "overwrite": True}}])
json.dump({"commands": steps}, open(f"{OUT}/v18f_Base.json", "w"))
asm = [{"command": "open", "params": {"path": base}}]
asm += json.load(open(f"{OUT}/drones_insert.json"))["commands"]
asm.append({"command": "component.insert_design", "params": {"path": f"{OUT}/V13 Utility Drone.sc", "name": "Fix-it Drone",
            "translate": [0, round(Y_UPARK, 2), round(ZT - 83.3, 2)], "structure": True, "flexible": True}})
for nm, pth, t in (("Rig Carrier", "V16 Rig Carrier.sc", [0, round(Y_END, 2), round(Z_STUB + 40, 2)]),
                   ("Rig Carrier", "V16 Rig Carrier.sc", [0, round(Y_BK - 130, 2), round(_PZ + CAR_HIGH, 2)]),
                   ("Spare Rig", "V16 Print Rig.sc", [0, round(Y_BK - 130, 2), round(_PZ + CAR_HIGH, 2)])):
    asm.append({"command": "component.insert_design", "params": {"path": f"{OUT}/{pth}", "name": nm, "translate": t,
                "structure": True, "flexible": True, "reuse": True}})
asm += json.load(open(f"{OUT}/drones_grips.json"))["commands"]
full = {"command": "file.save_as", "params": {"path": f"{OUT}/V18f Full Machine.sc", "overwrite": True}}
allc = asm + [full] + json.load(open(f"{OUT}/flow_setup.json"))["commands"] + json.load(open(f"{OUT}/flow_study.json"))["commands"] + [full]
json.dump({"commands": allc}, open(f"{OUT}/v18f_all.json", "w"))
print("base bodies", len(CMDS), "| shelf top", ft(SHZ), "part top", ft(PRINT_TOP), "| depth", ft(Y_BK + 20 - (Y_FR - 20)))
print("v18f: attic front", round(Y_AF), "fix-it park", round(Y_UPARK), "stub end", round(Y_END), "store", round(ST_Y0), round(ST_Y1),
      "back posts", round(Y_BK), "| box Z", round(Z_BOX0), round(Z_BOX1), "stub Z", round(Z_STUB))
print("depth floor", ft(Y_BK + 20 - (Y_FR - 20)), "depth top", ft(Y_BK + 20 - (Y_AF - 20)))

print("width", ft(X_AX1 - (X_PL - 20)), "(core", ft(X_PR + 20 - (X_PL - 20)) + ")", "| spool X", round(SX0), round(SX1), "axle tip", round(X_AX1))
print("spool Y front", round(Y_SF - SP_D / 2), round(Y_SF + SP_D / 2), "back", round(Y_SB - SP_D / 2), round(Y_SB + SP_D / 2),
      "door top", ft(Z_DOOR), "gate", round(Y_GATE), "| pulley col", round(Y_PC),
      "| lowest spool bottom", ft(ZB0 + DZF - SP_D / 2), "top", ft(ZB0 + 3 * SP_P + SP_D / 2), "top axle", ft(ZB0 + 3 * SP_P), "top rail", ft(Z_SR1 + 40), "| entry levels", [round(v) for v in LV])
print("bay: drone Y", round(Y_END + DY0), round(Y_END + DY1), "Z", round(Z_STUB + DZ0), round(Z_STUB + DZ1), "| scraper top", round(Z_SURF - 19), "drum surf", round(Z_SURF))
