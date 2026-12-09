"""v17 machine (2026-12-08): v16b raised to a 7'11" frame. Tracks pushed to the top (overhead drone tops flush with the
frame top, 1/4" between the overhead and print-run drones). No top cross beam over the drone path (the v16 "Mid" beam is
gone; the frame is tied across at the front posts, the back posts, the attic front and the shelf store). Shelf lift
reworked so the shelf goes down to the floor (shelf top 1.7" off the floor): all 4 screws full height, each stopping
under the print-run backing beam; short nuts ride ABOVE the nut arms; each screw turns in a bottom bearing on a floor
plate with a GT2 pulley under it, belted to a motor hung beside it (motor can't sit under the screw any more).
Earlier header (v16):
v16 machine (2026-12-07): 8-head drone (EMT Drone v16: 4 rails x 2 heads, 8 x 1/4 kg spools, wedge heater, chill
roller, air knife), 8 drones, 2 queue columns (C4 up, C1 down; C2/C3 and the top U are gone, frame ~15" shallower),
load cells under the print-run backing beam (tilt pivot + tilt screw), and the rig swap back in with the bigger rig:
new V16 Rig Carrier (beam over the rig, hooks on the lift lugs, end pods), black box front/floor moved clear of the
rig's lift column, service roller + 8-spool refill comb at the fixture, 8 master spools on the right wall.
Run: python build_drone_v16.py <out>; python gen_flow_v16.py <out> N=8; python build_full_v16.py <out>;
     then v16_Base, v17_parts_all, v17_all.
v15 was: v15 machine (2026-12-07): v14 rebuilt round the belt-drive drone (EMT Drone v15): hang axle through the drum on the
tube centre line, 3-wheel trucks turning in place, a pinion on each axle tip meshing with a toothed steel-cord PU belt
fixed along the WHOLE track (outside of the loop, on a strip clipped to the tube's inboard side; printed bends carry
the belt channel). The print-run-only belt rail is gone. Rig swap carriers are not animated in this version.
v14 was: v14 machine (2026-12-07): v13 + the real 3-wheel truck drone (EMT Drone v14), outboard saddle brackets instead of
under-tube hanger feet, 48 V DC on the EMT itself (no copper strips; L tube +, R tube -, feeders + insulated saddles),
print-run tilt (pivot at the entry, T8 screw + motor at the exit, steel backing beam, 1/2" EMT sleeve), the GT2 belt rail
on the print run, 4 staggered store screws, shorter back lift screws, and the rig service station inside the black box.
Clearance rule: truck parts stay at x >= TX[0] - 6 (L); frame parts at the tubes stay at x <= TX[0] - 8 (mirror for R).
v13 was: v13 machine (2026-12-06): v12 set up for the shelf-transfer study: the bottom stored shelf, the rest of the
stack and telescoping rail stages 2 and 3 are movable; the lift carriage waits empty at the top. v12 was: v11 with the front floor posts removed; the small utility attic is cantilevered off
the front-bend posts with knee braces. v11 was: v10 + shelf store moved to the back, over a shorter black box; shelves cross to the
lift on telescoping rails through a gap the drones open; thin (6") utility drone in a small front attic.
  v15_Base.json, v15_<part>.json, v15_parts_all.json, v15_all.json (assemble + flow study)
Run: python build_drone_v15.py <out>; python gen_flow_v15.py <out>; python build_full_v15.py <out>; then run v15_Base, v15_parts_all, v15_all.
"""
import json, math, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from v17_geo import *

OUT = (sys.argv[1] if len(sys.argv) > 1 else HERE).rstrip("/\\")
COL = {"frame": "#3d4a57", "emt": "#d3d9df", "corner": "#17a2b8", "copper": "#b87333",
       "arm": "#21a35a", "rackscrew": "#b497de", "rack": "#7d4fb0",
       "shelf": "#8b5a2b", "shelfhw": "#5e3d1e", "print": "#f08a24", "newlayer": "#ffc078",
       "station": "#c0392b", "saddle": "#ecf0f1", "steel": "#6c7a89", "belt": "#222222", "strip": "#8e44ad", "feeder": "#d35400", "spool": "#2e86de", "brass": "#c9a227", "silicone": "#e84393", "motor": "#151515", "stationbox": "#2b2b2b", "blackbox": "#1c1c1c", "gate": "#e74c3c", "loadcell": "#16a085"}
OPA = {"blackbox": 0.22}
GROUPS = {}          # design name -> (commands, {colour: [bodies]})
CUR = ["Base"]


def _add(cmd, col):
    cmds, cols = GROUPS.setdefault(CUR[0], ([], {}))
    cmds.append(cmd); cols.setdefault(col, []).append(cmd["params"]["body_name"])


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


BELT_N, STRIP_N = (6.2, 7.5), (7.5, 10.5)      # radial bands from the tube centre line, on the outside of the loop
BELT_DX, STRIP_DX = (31.0, 41.0), (7.0, 43.0)  # inboard x bands from the tube centre (pinion at 30..42 inboard)


def belt(label, a, b, nrm, cen=None, cw=None):
    """track belt + strip along a -> b (travel order). Straights: nrm = outside-of-loop normal (left of travel).
    Bend facets: offset radially from the bend centre (outward for clockwise bends, inward for counter-clockwise)."""
    for s, x in zip("LR", TX):
        sg = 1 if s == "L" else -1
        for nm, band, dx, col in (("Track Belt (steel-cord PU, teeth in)", BELT_N, BELT_DX, "belt"),
                                  ("Belt Strip (clipped to the tube)", STRIP_N, STRIP_DX, "strip")):
            xx = sorted((x + sg * dx[0], x + sg * dx[1]))
            if cen is None:
                ny, nz = nrm
                y0, y1 = (a[0], b[0]) if abs(ny) < 1e-9 else (a[0] + ny * band[0], a[0] + ny * band[1])
                z0, z1 = (a[1], b[1]) if abs(nz) < 1e-9 else (a[1] + nz * band[0], a[1] + nz * band[1])
                boxr(f"{nm} {label} {s}", xx[0], xx[1], min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1), col)
            else:
                dr = (band[0] + band[1]) / 2 * (1 if cw else -1)
                def off(p):
                    vy, vz = p[0] - cen[0], p[1] - cen[1]; m = math.hypot(vy, vz)
                    return (p[0] + vy / m * dr, p[1] + vz / m * dr)
                pa, pb = off(a), off(b)
                nm2 = "Track Belt" if col == "belt" else "Belt Channel (printed bend)"
                rod(f"{nm2} {label} {s}", [(xx[0] + xx[1]) / 2, pa[0], pa[1]], [(xx[0] + xx[1]) / 2, pb[0], pb[1]],
                    2.0 if col == "belt" else 4.0, col)


def tube_line(label, a, b, col="emt", ext=1.0, cen=None, cw=None, belted=True):
    L = math.dist(a, b)
    if L < 0.5: return
    u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
    for s, x in zip("LR", TX):
        cyl(f"EMT {label} {s}", [x, a[0] - ext * u[0], a[1] - ext * u[1]], [0.0, round(u[0], 6), round(u[1], 6)],
            TD, L + 2 * ext, col)
    if belted:
        belt(label, a, b, (-u[1], u[0]), cen, cw)


def strip(label, a, b):          # v14: no copper strips - the EMT tubes carry 48 V DC
    return
    for s, x in zip("LR", TX):
        xo = x - TD / 2 if s == "L" else x + TD / 2
        rod(f"Copper Strip {label} {s}", [xo, a[0], a[1]], [xo, b[0], b[1]], 4, "copper")


def tube_arc(label, c, a1, a2, col="corner"):
    n = max(1, math.ceil(abs(a2 - a1) / math.radians(15)))
    pts = [(c[0] + R * math.cos(a1 + (a2 - a1) * k / n), c[1] + R * math.sin(a1 + (a2 - a1) * k / n)) for k in range(n + 1)]
    for k, (a, b) in enumerate(zip(pts[:-1], pts[1:])):
        tube_line(f"{label} {k}", a, b, col, ext=1.5, cen=c, cw=a2 < a1)
        if col == "corner": strip(f"{label} {k}", a, b)


# ================================================================== BASE
# ---- EMT loop (the switch straight is a movable part)
for pc in PIECES:
    lab = pc[-1]
    if lab == "Service Switch Straight" or lab in CORNER: continue
    if pc[0] == "L": tube_line(lab, pc[1], pc[2])
    else: tube_arc(lab, pc[1], pc[2], pc[3])
# service stub (arm pivot -> station) + end stops
Y_GATE = Y_END - 200.0                      # right stub section Y_GATE..Y_END+60 swings out sideways (hinge at its front end)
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

# ---- frame (V-slot 2020/2040 style)
POSTS = {"Front Bend": Y_FB, "C4": Y_C4, "C1 (Down Column)": Y_D, "Back": Y_BK}
for tag, yy in POSTS.items():
    for x, s in ((X_PL, "L"), (X_PR, "R")):
        boxr(f"Post {tag} {s}", x - 20, x + 20, yy - 20, yy + 20, 0, H, "frame")
for x, s in ((X_PL, "L"), (X_PR, "R")):
    boxr(f"Top Side Beam {s}", x - 20, x + 20, Y_AF - 20, Y_BK + 20, H - 40, H, "frame")
    boxr(f"Base Side Beam {s}", x - 20, x + 20, Y_FB - 20, Y_BK + 20, 0, 40, "frame")
    rod(f"Attic Knee Brace {s}", [x, Y_FB - 20, H - 450], [x, Y_AF + 40, H - 40], 20, "frame")
for tag, yy in (("Front", Y_FR), ("Back", Y_BK), ("Utility Attic Front", Y_AF)):   # v17: no "Mid" beam (drones pass under the top)
    boxr(f"Top Cross Beam {tag}", X_PL - 20, X_PR + 20, yy - 20, yy + 20, H - 40, H, "frame")
for tag, yy in (("Front", Y_FB), ("Back", Y_BK)):
    boxr(f"Base Cross Beam {tag}", X_PL - 20, X_PR + 20, yy - 20, yy + 20, 0, 40, "frame")


def standoff(tag, y, z):
    for s, x0, x1 in (("L", X_PL, TX[0] - 12), ("R", TX[1] + 12, X_PR)):
        boxr(f"Standoff {tag} {s}", x0, x1, y - 10, y + 10, z - 10, z + 10, "frame")


def saddle(tag, y, z, xo, axis="Y"):
    """printed insulating saddle: grips only the outboard sector of the tube (x <= TX-8), from a hanger at xo"""
    for s, x in zip("LR", TX):
        xh = xo if s == "L" else MX - xo
        a, b = (xh - 5, x - 8) if s == "L" else (x + 8, xh + 5)
        if axis == "Y": boxr(f"Saddle {tag} {s}", a, b, y - 10, y + 10, z - 8, z + 8, "saddle")
        else: boxr(f"Saddle {tag} {s}", a, b, y - 8, y + 8, z - 10, z + 10, "saddle")


def hanger(tag, y, z0, xo):
    """hanger post from the saddle up to a top arm under the top side beam"""
    for s in "LR":
        xh = xo if s == "L" else MX - xo
        boxr(f"Hanger {tag} {s}", xh - 5, xh + 5, y - 10, y + 10, z0, H - 60, "frame")
        xp = X_PL if s == "L" else X_PR
        boxr(f"Hanger Top Arm {tag} {s}", min(xh, xp) - 5, max(xh, xp) + 5, y - 10, y + 10, H - 60, H - 40, "frame")


for tag, yy, z0, z1 in (("C4", Y_C4, Z_B, Z_P),):
    standoff(f"{tag} Low", yy, z0 + (z1 - z0) * 0.3)
    standoff(f"{tag} High", yy, z0 + (z1 - z0) * 0.75)
standoff("C1 Upper", Y_D, (ZT + Z_STUB) / 2 + 60)
standoff("C1 Lower", Y_D, Z_STUB + 400)
# overhead return and print run hang from the top beams (outboard of the drones)
XO_H = TX[0] - 48                            # hanger posts 48 outboard of the tube centre
for y in (300, 850):
    saddle(f"Overhead {y}", y, ZT, XO_H)
    hanger(f"Overhead {y}", y, ZT + 8, XO_H)
# ---- print run tilt (v14): steel backing beam outboard of each tube, saddles every ~5.3", pivot at the entry
#      (back end, y 750), T8 screw + stepper at the exit (front end, y 110). Front-down only, 0..~1 deg.
#      A 1/2" EMT sleeve inside both tubes bridges the exit joint to the front bend (kinks <= 1 deg).
#      GT2 belt (teeth facing in) on an aluminium carrier along the inboard-lower quadrant: the truck pulley locks to it.
BB0, BB1 = TX[0] - 51.4, TX[0] - 26.0        # 2 x 1 x 1/8" rectangular steel tube, on edge (L side)
Y_TP, Y_TS = 750.0, 110.0
for s in "LR":
    a, b = (BB0, BB1) if s == "L" else (MX - BB1, MX - BB0)
    boxr(f"Print Run Backing Beam {s} (2x1x1/8 steel)", a, b, 60.0, 770.0, Z_P - 25.4, Z_P + 25.4, "steel")
for y in (95.0, 230.0, 365.0, 500.0, 635.0):
    saddle(f"Print Run {round(y)}", y, Z_P, BB1 + 5)
for s in "LR":
    m = (lambda v: v) if s == "L" else (lambda v: MX - v)
    xc = m((BB0 + BB1) / 2)
    xp = X_PL if s == "L" else X_PR
    for tag, u0, u1 in (("Out", BB0 - 9, BB0), ("In", BB1, BB1 + 9)):
        a, b = sorted((m(u0), m(u1)))
        boxr(f"Tilt Pivot Clevis {tag} {s}", a, b, Y_TP - 15, Y_TP + 15, Z_P - 15, Z_P + 45, "frame")
    a, b = sorted((m(BB0 - 12), m(BB1 + 12)))
    cyl(f"Tilt Pivot Pin {s}", [a, Y_TP, Z_P], "X", 10, b - a, "arm")
    a, b = sorted((m(BB0 - 9), m(BB1 + 9)))
    boxr(f"Tilt Pivot Yoke {s}", a, b, Y_TP - 15, Y_TP + 15, Z_P + 45, Z_P + 55, "frame")
    boxr(f"Load Cell Pivot {s} (S-beam, 50 kg: weighs the print run)", xc - 10, xc + 10, Y_TP - 12, Y_TP + 12, Z_P + 55, Z_P + 80, "loadcell")
    boxr(f"Hanger Tilt Pivot {s}", xc - 10, xc + 10, Y_TP - 10, Y_TP + 10, Z_P + 80, H - 60, "frame")
    boxr(f"Hanger Top Arm Tilt Pivot {s}", min(xc, xp) - 10, max(xc, xp) + 10, Y_TP - 10, Y_TP + 10, H - 60, H - 40, "frame")
    a, b = sorted((m(BB0), m(BB1)))
    boxr(f"Load Cell Screw End {s} (bar cell, 50 kg)", a, b, Y_TS - 15, Y_TS + 15, Z_P + 25.4, Z_P + 45, "loadcell")
    boxr(f"Tilt Nut Block {s} (T8 brass nut)", a, b, Y_TS - 15, Y_TS + 15, Z_P + 45, Z_P + 65, "brass")
    cyl(f"Tilt Screw {s} (T8x8, from a donor)", [xc, Y_TS, Z_P + 50], "Z", 8, H - 110 - (Z_P + 50), "rackscrew")
    box(f"Tilt Motor {s} (NEMA17 + coupler)", [xc, Y_TS, H - 85], [42, 42, 50], "motor")
    boxr(f"Tilt Motor Arm {s}", min(xc, xp) - 25, max(xc, xp) + 25, Y_TS - 25, Y_TS + 25, H - 60, H - 40, "frame")
    x = TX[0] if s == "L" else TX[1]
    # v15: the print-run-only belt carrier is gone (the track belt runs the whole loop)
    cyl(f"Tilt Sleeve {s} (1/2in EMT inside both tubes)", [x, Y_FB + R - 50, Z_P], "Y", 17.9, 100, "arm")
# 48 V feeders: lugs clamped to the outboard sector, fed from the supply under the black box
for tag, y, z in (("Overhead", 600.0, ZT), ("C1", Y_D, 1200.0),
                  ("Step Up", Y_C4, 1200.0), ("Print Run", 300.0, Z_P + 30), ("Bay Stub", Y_END - 100, Z_STUB)):
    for s, x in zip("LR", TX):
        w = 22 if tag != "Print Run" else 16
        a, b = (x - 8 - w, x - 8) if s == "L" else (x + 8, x + 8 + w)
        boxr(f"Feeder Lug {tag} {s} (48 V {'+' if s == 'L' else '-'})", a, b, y - 6, y + 6, z - 6, z + 6, "feeder")

# ---- service switch hardware (fixed part): pivot plates + actuators
for s, x in zip("LR", TX):
    xo = x - 40 if s == "L" else x + 40
    boxr(f"Switch Hub Plate {s}", xo - 4, xo + 4, Y_D + R - 35, Y_D + R + 120, Z_STUB - 35, Z_STUB + 35, "frame")
    cyl(f"Switch Arm Pivot {s}", [xo - 10 if s == "R" else xo + 6, Y_D + R, Z_STUB], "X", 16, 4 + 10, "arm")
    rod(f"Switch Actuator In {s}", [xo, Y_D + 200, Z_STUB + 220], [xo, Y_D + R + 20, Z_STUB + 60], 22, "motor")
    rod(f"Switch Actuator Out {s}", [xo, Y_D + 200, Z_STUB - 220], [xo, Y_D + R + 20, Z_STUB - 60], 22, "motor")
    rod(f"Switch Actuator Straight {s}", [xo, Y_D - 160, Z_STUB + 260], [xo, Y_D - 30, Z_STUB + R + 20], 22, "motor")

# ---- service bay (low): support tabs under the parked drone, black-box automation above it
o_st = origin(Y_END, Z_STUB, 0.0)
Z_DB = o_st[1] + DZ0                        # parked drone underside (v15: drum bottom)
for s_, x in (("L", 10.0), ("R", MX - 10.0)):
    for f_, y in (("Front", o_st[0] - 90), ("Back", o_st[0] + 90)):
        boxr(f"Bay Support Post {s_} {f_}", x - 15, x + 15, y - 15, y + 15, 40, Z_DB - 30, "frame")
        boxr(f"Bay Support Tab {s_} {f_} (retracted; kicks in under the drone)", x - 15, x + 15,
             y - 12, y + 12, Z_DB - 30, Z_DB - 18, "station")
    boxr(f"Bay Support Floor Beam {s_}", x - 20, x + 20, o_st[0] - 110, o_st[0] + 110, 0, 40, "frame")
Y_BB0 = Y_D + 230.0
# v14b: enclosure as thin panels; the floor is open at the front where the carriers lift the rig up from the bay
EX0, EX1, EY0, EY1 = X_PL + 20, X_PR - 20, Y_END - 128.0, Y_BK - 1   # v16: rig is +-112.5 about Y_END, carrier +-40
boxr("Rig Station Panel Top", EX0, EX1, EY0, EY1, Z_BOX1 - 3, Z_BOX1, "blackbox")
boxr("Rig Station Panel Floor (open at the front: rig entry slot)", EX0, EX1, Y_END + 128.0, EY1, Z_BOX0, Z_BOX0 + 3, "blackbox")
boxr("Rig Station Panel Back", EX0, EX1, EY1 - 3, EY1, Z_BOX0 + 3, Z_BOX1 - 3, "blackbox")
boxr("Rig Station Panel Front", EX0, EX1, EY0, EY0 + 3, Z_BOX0 + 3, Z_BOX1 - 3, "blackbox")
boxr("Rig Station Panel L", EX0, EX0 + 3, EY0 + 3, EY1 - 3, Z_BOX0 + 3, Z_BOX1 - 3, "blackbox")
boxr("Rig Station Panel R", EX1 - 3, EX1, EY0 + 3, EY1 - 3, Z_BOX0 + 3, Z_BOX1 - 3, "blackbox")
# v16 rig service station (all inside the enclosure). Carrier A brings the used rig straight back at the fixture height
# (rig origin Z_RIG); its two outer rails (+-55 deg, y +-106.5) land on the fixture rails, which run in Y at x 190..204
# and 1028..1042 where the rig has nothing below z 68.5 (so it slides over them). The service roller then rises into
# the rig (brush band, silicone wiper band, PEI test band: purge, wipe, test line, camera check); the refill comb under
# the rig spools rewinds all 8 rig spools from the 8 master spools to equal lengths for the next job. Carrier A then
# lifts the rig onto ready rack 1; carrier B takes a serviced rig from ready rack 2. Racks use the same Y rails,
# cantilevered from the back wall, so nothing stands in a carrier lane. ~4 min per rig, one rig every ~10 min (8 drones).
Z_RIG = Z_BOX0 + 120.0                     # rig origin height on the fixture (= carrier A's lane)
Y_FX = Y_BK - 130.0                        # fixture / rack column (y)
RZ55 = 130.0 * math.cos(math.radians(55)) - 6.0   # outer rail underside, rig coordinates (68.6)
for tag, zr in (("Station Fixture", Z_RIG), ("Ready Rack 1", Z_BOX0 + 460.0), ("Ready Rack 2", Z_BOX0 + 780.0)):
    for s_, x0, x1 in (("L", 190.0, 204.0), ("R", 1028.0, 1042.0)):
        boxr(f"{tag} Rail {s_} (Y, under the outer rig rails)", x0, x1, Y_FX - 118, EY1 - 3, zr + RZ55 - 12, zr + RZ55, "station")
        if tag == "Station Fixture":
            for y in (Y_FX - 60, Y_FX + 60):
                boxr(f"Station Fixture Post {s_} {round(y - Y_FX):+d}", x0 + 2, x1 - 2, y - 6, y + 6, Z_BOX0 + 3, zr + RZ55 - 12, "frame")
        else:
            boxr(f"{tag} Wall Bracket {s_}", x0 - 6, x1 + 6, EY1 - 23, EY1 - 3, zr + RZ55 - 40, zr + RZ55, "frame")
# service roller (lowered: rises 1.8" into the docked rig) over the purge chute and remnant bin
cyl("Service Roller (brush / wiper / PEI test bands; lowered)", [210.0, Y_FX, Z_RIG - 10], "X", 120, 810.0, "silicone")
for s_, x in (("L", 205.0), ("R", 1022.0)):
    boxr(f"Service Roller Lift {s_}", x - 3 if s_ == "L" else x - 2, x + 2 if s_ == "L" else x + 3, Y_FX - 8, Y_FX + 8, Z_BOX0 + 3, Z_RIG - 10, "motor")
boxr("Purge Chute (to the remnant bin)", 215.0, 820.0, Y_FX - 50, Y_FX + 50, Z_BOX0 + 5, Z_BOX0 + 45, "stationbox")
boxr("Remnant Bin (purge + cut-offs)", 830.0, 1015.0, Y_FX - 50, Y_FX + 50, Z_BOX0 + 5, Z_BOX0 + 45, "stationbox")
# refill comb under the 8 rig spools (x 1057..1240): 8 guides + 8 drive rollers that spin the rig spools
boxr("Refill Comb (8 level-wind guides + spool drive rollers)", 1057.0, 1240.0, Y_FX - 40, Y_FX - 25, Z_RIG - 10, Z_RIG + 5, "arm")
boxr("Refill Comb Post", 1140.0, 1152.0, Y_FX - 38, Y_FX - 27, Z_BOX0 + 3, Z_RIG - 10, "frame")
# filament: everything right of the rig and the carrier pods (x > MX + 50) except the encoders/cutters under the pod lane
for k in range(8):
    yk = Y_FX - 140 + 26 * k
    box(f"Filament Encoder {k + 1}", [MX + 32, yk, Z_RIG - 48], [24, 22, 24], "motor")
    box(f"Filament Cutter {k + 1} (servo blade)", [MX + 32, yk, Z_RIG - 78], [24, 22, 20], "station")
box("Check Camera (looks across the test band)", [MX + 42, Y_FX + 100, Z_BOX0 + 40], [24, 40, 40], "motor")
for k in range(8):
    yc = Y_FX - 215.0 if k < 4 else Y_FX + 0.0
    zc = Z_BOX0 + 130.0 + 240.0 * (k % 4)
    cyl(f"Master Spool {k + 1} (1 kg, on driven rollers)", [MX + 60, yc, zc], "X", 200, 70, "spool")
    boxr(f"Master Spool Roller Cradle {k + 1}", MX + 60, MX + 150, yc - 70, yc + 70, zc - 112, zc - 101, "frame")
for yc in (Y_FX - 215.0, Y_FX + 0.0):
    boxr(f"Master Spool Rack Post {round(yc - Y_FX):+d}", MX + 150, MX + 172, yc - 10, yc + 10, Z_BOX0 + 3, Z_BOX0 + 960, "frame")
boxr("Rig Station Panel Floor Right Strip (under the master spools)", MX + 50, EX1, EY0, Y_END + 128.0, Z_BOX0, Z_BOX0 + 3, "blackbox")

# ---- utility drone storage above the front attic: dead-end track at the overhead height
for s, x in zip("LR", TX):
    cyl(f"EMT Utility Storage Track {s}", [x, Y_UST1 + 1, ZT], [0, -1, 0], TD, Y_UST1 - Y_UEND + 1, "emt")
    cyl(f"Utility Track End Stop {s}", [x, Y_UEND, ZT], [0, -1, 0], 34, 30, "station")
for y in (Y_FR, Y_AF):
    saddle(f"Fix-it Track {round(y)}", y, ZT, XO_H)
    hanger(f"Fix-it Track {round(y)}", y, ZT + 8, XO_H)

# ---- rotating top corner: pivot shaft stubs (outboard of the tubes) + rotary actuator
for s, x in zip("LR", TX):
    x0, x1 = (X_PL, x - 34) if s == "L" else (x + 34, X_PR)
    cyl(f"Corner Pivot Shaft {s}", [x0, PIVOT[0], PIVOT[1]], "X", 20, x1 - x0, "arm")
    xp = X_PL if s == "L" else X_PR
    boxr(f"Corner Pivot Bearing {s}", xp - 20, xp + 20, PIVOT[0] - 25, PIVOT[0] + 25, PIVOT[1] - 25, PIVOT[1] + 25, "frame")
box("Corner Rotary Actuator (90 deg CW / CCW)", [X_PR + 45, PIVOT[0], PIVOT[1]], [50, 70, 70], "motor")

# ---- back shelf store (v11): empty shelves stacked behind the C1 down column, above the black box. The bottom
#      shelf sits at the transfer height (its top at the print plane). To load the lift, the drones in C1..C4 open a
#      one-shelf gap at that height, two telescoping rails shoot forward to the print area, the shelf rolls across,
#      the rails retract and the stack steps down one shelf.
SHX0, SHX1 = 615.5 - 490.0, 615.5 + 490.0
ST_YM = (ST_Y0 + ST_Y1) / 2
ST_YF, ST_YB = ST_Y0 + 30.0, ST_Y1 - 30.0     # v14: 4 staggered store screws (front pair shorter, starts higher)
for k in range(N_STORE):
    CUR[0] = "Transfer Shelf" if k == 0 else "Shelf Stack"
    z = Z_ST0 + k * SPITCH + 12
    boxr(f"Stored Shelf {k + 1}", SHX0, SHX1, ST_Y0, ST_Y1, z - 12, z, "shelf")
    for s_, x in (("L", SHX0 - 20), ("R", SHX1 + 20)):
        # v14b: nuts hang BELOW the deck top (the old tall nut stuck 18 mm up into the drone pods once on the lift)
        # v14c: true half nuts, open to the OUTBOARD side (6 mm past the screw axis), so the drone pod floors that
        #       straddle the shelf edge on the lift and the stowed transfer rails both stay clear
        a_, b_ = (x - 6, x + 20) if s_ == "L" else (x - 20, x + 6)
        boxr(f"Stored Shelf {k + 1} Half Nut Front {s_} (tall)", a_, b_, ST_YF - 20, ST_YF + 20, z - 30, z, "brass")
        boxr(f"Stored Shelf {k + 1} Half Nut Back {s_} (short)", a_, b_, ST_YB - 20, ST_YB + 20, z - 30, z - 16, "brass")
CUR[0] = "Base"
Z_STTOP = Z_ST0 + N_STORE * SPITCH + 20
Z_SF = Z_BOX1                               # store floor beams (on top of the black box)
for s_, x in (("L", SHX0 - 20), ("R", SHX1 + 20)):
    for f_, y, z0 in (("Front", ST_YF, Z_ST0 - 1), ("Back", ST_YB, Z_SF + 40)):
        cyl(f"Store Lead Screw {f_} {s_} (T8x2, single start)", [x, y, z0], "Z", 8, Z_STTOP - z0, "shelfhw")
        box(f"Store Screw Motor {f_} {s_}", [x, y, Z_STTOP + 20], [42, 42, 40], "motor")
        xp = X_PL if s_ == "L" else X_PR
        boxr(f"Store Top Bracket {f_} {s_}", min(x, xp) - 8, max(x, xp) + 8, y - 8, y + 8, Z_STTOP + 40, Z_STTOP + 56, "shelfhw")
for x, s_ in ((X_PL, "L"), (X_PR, "R")):
    boxr(f"Store Floor Side Beam {s_}", x - 20, x + 20, Y_D - 20, Y_BK + 20, Z_SF, Z_SF + 40, "frame")
    boxr(f"Store Top Side Beam {s_}", x - 20, x + 20, Y_D - 20, Y_BK + 20, Z_STTOP + 56, Z_STTOP + 96, "frame")
boxr("Store Floor Cross Beam", X_PL - 20, X_PR + 20, ST_YM - 20, ST_YM + 20, Z_SF, Z_SF + 40, "frame")
# telescoping transfer rails, stowed inside the store under the bottom shelf (3 stages), + rail drive
for s_, x in (("L", SHX0 - 45), ("R", SHX1 + 45)):
    for k, (dx, dz) in enumerate(((0, 0), (3, -6), (6, -12))):
        CUR[0] = ("Base", "Rail Stage 2", "Rail Stage 3")[k]
        boxr(f"Telescoping Rail {s_} Stage {k + 1} (stowed)", x - 10 + dx, x + 10 - dx, ST_Y0 + 5 * k, ST_Y1 - 5 * k,
             Z_ST0 - 12 + dz, (Z_ST0 - 6 + dz) if k else Z_ST0, "shelfhw" if k == 0 else "arm")
    CUR[0] = "Base"
    box(f"Telescoping Rail Drive {s_}", [x, ST_Y1 - 30, Z_ST0 - 46], [40, 40, 30], "motor")
    xp = X_PL if s_ == "L" else X_PR
    for y in (ST_Y0 + 40, ST_Y1 - 80):
        boxr(f"Telescoping Rail Hanger {round(y)} {s_}", min(x, xp) - 5, max(x, xp) + 5, y - 5, y + 5, Z_SF + 40, Z_ST0 - 24, "shelfhw")
# print area rails (flip down once the shelf is on the lift) - as v10
for s_, x in (("L", SHX0 - 45), ("R", SHX1 + 45)):
    boxr(f"Transfer Rail Print Area (flip-down) {s_}", x - 10, x + 10, SH_Y0, SH_Y1, Z_ST0 - 12, Z_ST0, "shelfhw")
    xp = X_PL if s_ == "L" else X_PR
    for y in (SH_Y0 + 20, SH_Y1 - 20):
        boxr(f"Transfer Rail Bracket {round(y)} {s_}", min(x, xp) - 5, max(x, xp) + 5, y - 5, y + 5, Z_ST0 - 24, Z_ST0 - 12, "shelfhw")
    boxr(f"Transfer Rail Side Beam {s_}", xp - 10, xp + 10, Y_FB - 20, SH_Y1, Z_ST0 - 44, Z_ST0 - 24, "frame")

# ---- shelf lift (v17): 4 full-height lead screws at the corners of the print shelf, the shelf goes down to the floor.
#      Each screw: floor plate, GT2 pulley (z 2..14), bottom bearing (z 16..30), screw from 30 up to just under the
#      print-run backing beam, top bearing + arm to the post. Motor hangs beside the screw (inboard in Y), shaft down,
#      belt at pulley height. Nuts sit ABOVE the nut arms so the arms can come down to the bearing tops.
LIFT_Y = (SH_Y0 + 80, SH_Y1 - 80)
LIFT_X = (-130.0, MX + 130.0)
LIFT_BOT = 30.0
LIFT_ZT = Z_P - 25.4 - 22.0                 # top bearing just under the backing beam
for x, s in zip(LIFT_X, "LR"):
    xp = X_PL if s == "L" else X_PR
    for y, f in zip(LIFT_Y, ("Front", "Back")):
        dy = 72.0 if f == "Front" else -72.0
        boxr(f"Lift Floor Plate {f} {s}", x - 25, x + 25, min(y, y + dy) - 25, max(y, y + dy) + 25, 0, 2, "rack")
        cyl(f"Lift Pulley {f} {s} (GT2 20T)", [x, y, 2], "Z", 16, 12, "motor")
        boxr(f"Lift Bottom Bearing {f} {s}", x - 15, x + 15, y - 15, y + 15, 16, LIFT_BOT, "rack")
        cyl(f"Lift Screw {f} {s}", [x, y, LIFT_BOT], "Z", 16, LIFT_ZT - LIFT_BOT, "rackscrew")
        boxr(f"Lift Top Bearing {f} {s}", x - 15, x + 15, y - 15, y + 15, LIFT_ZT, LIFT_ZT + 20, "rack")
        boxr(f"Lift Top Arm {f} {s}", min(x, xp) - 10, max(x, xp) + 10, y - 10, y + 10, LIFT_ZT, LIFT_ZT + 20, "rack")
        cyl(f"Lift Motor Pulley {f} {s} (GT2 20T)", [x, y + dy, 2], "Z", 16, 12, "motor")
        box(f"Lift Motor {f} {s} (NEMA17, shaft down)", [x, y + dy, 16 + 24], [42, 42, 48], "motor")
        boxr(f"Lift Belt {f} {s} (GT2 6 mm)", x - 8, x + 8, min(y, y + dy), max(y, y + dy), 5, 11, "belt")

# ---- newest layers: fixed at the print plane, revealed as the shelf lowers
DROP = json.load(open(f"{OUT}/flow_meta.json"))["DROP"]
PX0, PX1, PY0, PY1 = 615.5 - 380, 615.5 + 380, SH_Y0 + 80, SH_Y1 - 80
for s_, x0_, x1_ in (("L", PX0 - 60, PX0 - 20), ("R", PX1 + 20, PX1 + 60)):
    pass   # v14c: cosmetic print-plane marks removed (they overlapped the shelf on the lift)
# (v13: no part on the lift - the transfer happens between prints)

# ================================================================== MOVABLE PARTS
CUR[0] = "Switch Straight"
tube_line("Switch Straight", (Y_D, Z_STUB + R), (Y_D, Z_STUB - R), "arm", ext=0.0)
CUR[0] = "Switch Arm In"
tube_arc("Switch Arm In", *ARM_IN, col="arm")
CUR[0] = "Switch Arm Out"
tube_arc("Switch Arm Out", *ARM_OUT, col="arm")
CUR[0] = "Rotating Corner"
for pc in PIECES:
    if pc[-1] in CORNER:
        if pc[0] == "L": tube_line(pc[-1], pc[1], pc[2], "corner")
        else: tube_arc(pc[-1], pc[1], pc[2], pc[3])
for s, x in zip("LR", TX):
    xo = x - 30 if s == "L" else x + 30
    for tag, p in (("Low", (Y_FB, Z_P + R)), ("High", (Y_FB + R + RISE_L, ZT))):
        rod(f"Corner Swing Arm {tag} {s}", [xo, PIVOT[0], PIVOT[1]], [xo, p[0], p[1]], 14, "arm")
        boxr(f"Corner Swing Arm Clamp {tag} {s}", (xo - 5) if s == "L" else (x + 8), (x - 8) if s == "L" else (xo + 5), p[0] - 6, p[0] + 6, p[1] - 6, p[1] + 6, "arm")
    cyl(f"Corner Hub {s}", [xo - 8, PIVOT[0], PIVOT[1]], "X", 36, 16, "arm")
CUR[0] = "Base"                              # v13: lift carriage parked at the top, empty, arms just under the rails
SHZ = Z_ST0 - 13
for x, s in zip(LIFT_X, "LR"):
    for y, f in zip(LIFT_Y, ("Front", "Back")):
        boxr(f"Shelf Lift Nut Arm {f} {s}", min(x, SHX0 if s == "L" else SHX1) - 15, max(x, SHX0 if s == "L" else SHX1) + 15,
             y - 20, y + 20, SHZ - 12, SHZ, "rack")
        box(f"Shelf Lift Nut {f} {s} (on top of the arm)", [x, y, SHZ + 13], [36, 36, 26], "rack")
print("lift: shelf top lowest", ft(LIFT_BOT + 1 + 12), "(arm bottom on the bearing tops); screw top", ft(LIFT_ZT),
      "| shelf top highest", ft(SHZ), "nut top", round(SHZ + 26), "vs screw top", round(LIFT_ZT))


# ================================================================== write batches
SAVE = {}
for g, (cmds, cols) in GROUPS.items():
    path = f"{OUT}/V17 {g}.sc"
    SAVE[g] = path
    steps = ([{"command": "new_design", "params": {}}] + cmds +
             [{"command": "appearance.assign", "params": {"bodies": b, "color": COL[c], **({"opacity": OPA[c]} if c in OPA else {})}} for c, b in cols.items()] +
             [{"command": "file.save_as", "params": {"path": path, "overwrite": True}}])
    json.dump({"commands": steps}, open(f"{OUT}/v17_{g.replace(' ', '_')}.json", "w"))
    print(g, len(cmds), "bodies")
asm = [{"command": "open", "params": {"path": SAVE["Base"]}}]
asm += json.load(open(f"{OUT}/drones_insert.json"))["commands"]
for g in GROUPS:
    if g == "Base": continue
    asm.append({"command": "component.insert_design", "params": {"path": SAVE[g], "name": g, "translate": [0, 0, 0],
                "structure": True, "flexible": True}})
asm.append({"command": "component.insert_design", "params": {"path": f"{OUT}/V13 Utility Drone.sc", "name": "Utility Drone",
            "translate": [0, Y_UPARK, round(ZT - 83.3, 2)], "structure": True, "flexible": True}})
asm += json.load(open(f"{OUT}/drones_grips.json"))["commands"]
asm += json.load(open(f"{OUT}/swap_insert.json"))["commands"]
asm.append({"command": "file.save_as", "params": {"path": f"{OUT}/V17 Full Machine.sc", "overwrite": True}})
json.dump({"commands": asm}, open(f"{OUT}/v17_assemble.json", "w"))
parts = []
for g in GROUPS:
    if g == "Base": continue
    parts += json.load(open(f"{OUT}/v17_{g.replace(' ', '_')}.json"))["commands"] + [{"command": "document.close", "params": {}}]
for f in ("v16_spare_rig", "v16_carrier"):
    parts += json.load(open(f"{OUT}/{f}.json"))["commands"] + [{"command": "document.close", "params": {}}]
json.dump({"commands": parts}, open(f"{OUT}/v17_parts_all.json", "w"))
allc = asm + json.load(open(f"{OUT}/flow_setup.json"))["commands"] + json.load(open(f"{OUT}/flow_study.json"))["commands"] + [asm[-1]]
json.dump({"commands": allc}, open(f"{OUT}/v17_all.json", "w"))
print("shelf top", ft(SHZ), "part top", ft(PRINT_TOP), "back store Y", round(ST_Y0), round(ST_Y1), "Z", ft(Z_ST0), "to", ft(Z_STTOP + 40),
      "| bay park", [round(v) for v in o_st], "underside", round(Z_DB))
