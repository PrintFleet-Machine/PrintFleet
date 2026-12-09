"""v18 core machine (2026-12-08): only what nose-to-tail printing REQUIRES. 7'11" frame, overhead return flush with
the top, 1/4" over the print-run drones; 45 deg ramp into the print run (back end); flat run-out after it (front end)
so the finished drone sprints away before it climbs the front 180; 2 columns (C4 up feeds the ramp, C1 down from the
overhead); shelf lift to the floor under the print area, nothing else below it. 13 drones, 10.4" apart on the run.
Left out (optional, placed later in the leftover space): shelf store, fix-it drone, service switch/bay/black box.
Run: python gen_flow_v18.py <out> N=13 M=9; python build_full_v18.py <out>; then batch v18_Base.json, v18_all.json.
"""
import json, math, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from v18_geo import *

OUT = (sys.argv[1] if len(sys.argv) > 1 else HERE).rstrip("/\\")
COL = {"frame": "#3d4a57", "emt": "#d3d9df", "ramp": "#17a2b8", "runout": "#21a35a", "rack": "#7d4fb0",
       "rackscrew": "#b497de", "shelf": "#8b5a2b", "print": "#f08a24", "saddle": "#ecf0f1", "steel": "#6c7a89",
       "belt": "#222222", "strip": "#8e44ad", "feeder": "#d35400", "brass": "#c9a227", "motor": "#151515",
       "loadcell": "#16a085", "arm": "#21a35a"}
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
for pc in PIECES:
    lab = pc[-1]; col = TINT.get(lab, "emt")
    if pc[0] == "L": tube_line(lab, pc[1], pc[2], col)
    else: tube_arc(lab, pc[1], pc[2], pc[3], col)

# ---- frame: 4 posts per side, top + base side beams, cross beams only at the ends (drones pass under the top)
POSTS = {"Front": Y_FR, "Print Start": Y_PS + 40, "C4": Y_C4, "Back": Y_BK}
for tag, yy in POSTS.items():
    for x, s in ((X_PL, "L"), (X_PR, "R")):
        boxr(f"Post {tag} {s}", x - 20, x + 20, yy - 20, yy + 20, 0, H, "frame")
for x, s in ((X_PL, "L"), (X_PR, "R")):
    boxr(f"Top Side Beam {s}", x - 20, x + 20, Y_FR - 20, Y_BK + 20, H - 40, H, "frame")
    boxr(f"Base Side Beam {s}", x - 20, x + 20, Y_FR - 20, Y_BK + 20, 0, 40, "frame")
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
standoff("C1 Low", Y_C1, Z_B + 450); standoff("C1 High", Y_C1, ZT - 450)
XO_H = TX[0] - 48
for y in (Y_FB + R + 25, 420.0, Y_C1 - R - 40):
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
for tag, y, z in (("Overhead", 600.0, ZT), ("C1", Y_C1, 1200.0), ("C4", Y_C4, 1000.0), ("Print Run", 300.0, Z_P + 30)):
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

# ---- write
base = f"{OUT}/V18 Base.sc"
steps = ([{"command": "new_design", "params": {}}] + CMDS +
         [{"command": "appearance.assign", "params": {"bodies": b, "color": COL[c]}} for c, b in COLS.items()] +
         [{"command": "file.save_as", "params": {"path": base, "overwrite": True}}])
json.dump({"commands": steps}, open(f"{OUT}/v18_Base.json", "w"))
asm = [{"command": "open", "params": {"path": base}}]
asm += json.load(open(f"{OUT}/drones_insert.json"))["commands"]
asm += json.load(open(f"{OUT}/drones_grips.json"))["commands"]
full = {"command": "file.save_as", "params": {"path": f"{OUT}/V18 Full Machine.sc", "overwrite": True}}
allc = asm + [full] + json.load(open(f"{OUT}/flow_setup.json"))["commands"] + json.load(open(f"{OUT}/flow_study.json"))["commands"] + [full]
json.dump({"commands": allc}, open(f"{OUT}/v18_all.json", "w"))
print("base bodies", len(CMDS), "| shelf top", ft(SHZ), "part top", ft(PRINT_TOP), "| depth", ft(Y_BK + 20 - (Y_FR - 20)))
