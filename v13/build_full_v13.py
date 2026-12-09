"""v13 machine (2026-12-06): v12 set up for the shelf-transfer study: the bottom stored shelf, the rest of the
stack and telescoping rail stages 2 and 3 are movable; the lift carriage waits empty at the top. v12 was: v11 with the front floor posts removed; the small utility attic is cantilevered off
the front-bend posts with knee braces. v11 was: v10 + shelf store moved to the back, over a shorter black box; shelves cross to the
lift on telescoping rails through a gap the drones open; thin (6") utility drone in a small front attic.
  v13_Base.json, v13_<part>.json, v13_parts_all.json, v13_all.json (assemble + flow study)
Run: python gen_flow_v11.py <out dir>; python build_full_v11.py <out dir>; then run v13_Base, v13_parts_all, v13_all.
"""
import json, math, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from v13_geo import *

OUT = (sys.argv[1] if len(sys.argv) > 1 else HERE).rstrip("/\\")
COL = {"frame": "#3d4a57", "emt": "#d3d9df", "corner": "#17a2b8", "copper": "#b87333",
       "arm": "#21a35a", "rackscrew": "#b497de", "rack": "#7d4fb0",
       "shelf": "#8b5a2b", "shelfhw": "#5e3d1e", "print": "#f08a24", "newlayer": "#ffc078",
       "station": "#c0392b", "motor": "#151515", "stationbox": "#2b2b2b", "blackbox": "#1c1c1c", "gate": "#e74c3c"}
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


def tube_line(label, a, b, col="emt", ext=1.0):
    L = math.dist(a, b)
    if L < 0.5: return
    u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
    for s, x in zip("LR", TX):
        cyl(f"EMT {label} {s}", [x, a[0] - ext * u[0], a[1] - ext * u[1]], [0.0, round(u[0], 6), round(u[1], 6)],
            TD, L + 2 * ext, col)


def strip(label, a, b):
    for s, x in zip("LR", TX):
        xo = x - TD / 2 if s == "L" else x + TD / 2
        rod(f"Copper Strip {label} {s}", [xo, a[0], a[1]], [xo, b[0], b[1]], 4, "copper")


def tube_arc(label, c, a1, a2, col="corner"):
    n = max(1, math.ceil(abs(a2 - a1) / math.radians(15)))
    pts = [(c[0] + R * math.cos(a1 + (a2 - a1) * k / n), c[1] + R * math.sin(a1 + (a2 - a1) * k / n)) for k in range(n + 1)]
    for k, (a, b) in enumerate(zip(pts[:-1], pts[1:])):
        tube_line(f"{label} {k}", a, b, col, ext=1.5)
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
cyl("EMT Bay Gate R (swing-out stub section, closed)", [TX[1], Y_GATE + 2, Z_STUB], "Y", TD, Y_END + 60 - Y_GATE - 2, "gate")
cyl("Bay Gate Hinge Pin (vertical)", [TX[1] + 30, Y_GATE, Z_STUB - 45], "Z", 12, 90, "motor")
boxr("Bay Gate Hinge Arm", TX[1], TX[1] + 30, Y_GATE - 6, Y_GATE + 30, Z_STUB - 6, Z_STUB + 6, "gate")
boxr("Bay Gate Hinge Bracket", TX[1] + 24, X_PR, Y_GATE - 10, Y_GATE + 10, Z_STUB - 50, Z_STUB - 40, "frame")
boxr("Bay Gate Latch", TX[1] + 12, TX[1] + 40, Y_END + 40, Y_END + 70, Z_STUB - 8, Z_STUB + 8, "motor")
for s, x in zip("LR", TX):
    cyl(f"Stub End Stop {s}", [x, Y_END + 60, Z_STUB], "Y", 34, 30, "station")

# ---- frame (V-slot 2020/2040 style)
POSTS = {"Front Bend": Y_FB, "C4": Y_C4, "C3": Y_C3, "C2": Y_C2, "C1 (Down Column)": Y_D, "Back": Y_BK}
for tag, yy in POSTS.items():
    for x, s in ((X_PL, "L"), (X_PR, "R")):
        boxr(f"Post {tag} {s}", x - 20, x + 20, yy - 20, yy + 20, 0, H, "frame")
for x, s in ((X_PL, "L"), (X_PR, "R")):
    boxr(f"Top Side Beam {s}", x - 20, x + 20, Y_AF - 20, Y_BK + 20, H - 40, H, "frame")
    boxr(f"Base Side Beam {s}", x - 20, x + 20, Y_FB - 20, Y_BK + 20, 0, 40, "frame")
    rod(f"Attic Knee Brace {s}", [x, Y_FB - 20, H - 450], [x, Y_AF + 40, H - 40], 20, "frame")
for tag, yy in (("Front", Y_FR), ("Back", Y_BK), ("Mid", (Y_C3 + Y_C2) / 2), ("Utility Attic Front", Y_AF)):
    boxr(f"Top Cross Beam {tag}", X_PL - 20, X_PR + 20, yy - 20, yy + 20, H - 40, H, "frame")
for tag, yy in (("Front", Y_FB), ("Back", Y_BK)):
    boxr(f"Base Cross Beam {tag}", X_PL - 20, X_PR + 20, yy - 20, yy + 20, 0, 40, "frame")


def standoff(tag, y, z):
    for s, x0, x1 in (("L", X_PL, TX[0] - 12), ("R", TX[1] + 12, X_PR)):
        boxr(f"Standoff {tag} {s}", x0, x1, y - 10, y + 10, z - 10, z + 10, "frame")


for tag, yy, z0, z1 in (("C4", Y_C4, Z_B, Z_P), ("C3", Y_C3, Z_B, Z_TB), ("C2", Y_C2, Z_B, Z_TB)):
    standoff(f"{tag} Low", yy, z0 + (z1 - z0) * 0.3)
    standoff(f"{tag} High", yy, z0 + (z1 - z0) * 0.75)
standoff("C1 Upper", Y_D, (ZT + Z_STUB) / 2 + 60)
standoff("C1 Lower", Y_D, Z_STUB + 400)
# overhead return and print run hang from the top beams (outboard of the drones)
for y in (300, 800, 1300):
    for s, x in zip("LR", TX):
        xo = x - 48 if s == "L" else x + 48
        boxr(f"Overhead Hanger {y} {s}", xo - 5, xo + 5, y - 10, y + 10, ZT - 12, H - 40, "frame")
        boxr(f"Overhead Hanger Foot {y} {s}", min(xo, x) - 5, max(xo, x) + 5, y - 10, y + 10, ZT - 22, ZT - 12, "frame")
for y in (230, 620):
    for s, x in zip("LR", TX):
        xo = x - 70 if s == "L" else x + 70
        boxr(f"Print Run Hanger {y} {s}", xo - 5, xo + 5, y - 10, y + 10, Z_P - 12, H - 40, "frame")
        boxr(f"Print Run Hanger Foot {y} {s}", min(xo, x) - 5, max(xo, x) + 5, y - 10, y + 10, Z_P - 22, Z_P - 12, "frame")
# print run slope adjust: pivot at the back hanger, fine screw (micro up/down) at the front hanger
for s, x in zip("LR", TX):
    xo = x - 70 if s == "L" else x + 70
    cyl(f"Print Run Pivot Pin {s}", [min(xo, x) - 8, 620, Z_P - 17], "X", 10, abs(xo - x) + 16, "arm")
    cyl(f"Print Run Fine Adjust Screw {s} (M8x0.5)", [xo, 230, Z_P - 60], "Z", 8, 90, "rackscrew")
    boxr(f"Print Run Fine Adjust Knob {s}", xo - 14, xo + 14, 216, 244, Z_P - 75, Z_P - 60, "motor")
# C2-C3 top U-turn hangs from the mid top beam
for y in ((Y_C3 + Y_C2) / 2,):
    for s, x in zip("LR", TX):
        xo = x - 48 if s == "L" else x + 48
        boxr(f"Top U Hanger {s}", xo - 5, xo + 5, y - 10, y + 10, Z_TB - 12, H - 40, "frame")
        boxr(f"Top U Hanger Foot {s}", min(xo, x) - 5, max(xo, x) + 5, y - 10, y + 10, Z_TB - 22, Z_TB - 12, "frame")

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
Z_DB = o_st[1] - 105                         # parked drone underside
for s_, x in (("L", 10.0), ("R", MX - 10.0)):
    for f_, y in (("Front", o_st[0] - 90), ("Back", o_st[0] + 90)):
        boxr(f"Bay Support Post {s_} {f_}", x - 15, x + 15, y - 15, y + 15, 40, Z_DB - 30, "frame")
        boxr(f"Bay Support Tab {s_} {f_} (retracted; kicks in under the drone)", x - 15, x + 15,
             y - 12, y + 12, Z_DB - 30, Z_DB - 18, "station")
    boxr(f"Bay Support Floor Beam {s_}", x - 20, x + 20, o_st[0] - 110, o_st[0] + 110, 0, 40, "frame")
Y_BB0 = Y_D + 230.0
boxr("Black Box: automated rig service (contents not designed)", X_PL + 20, X_PR - 20, Y_BB0, Y_BK - 20, Z_BOX0, Z_BOX1, "blackbox")

# ---- utility drone storage above the front attic: dead-end track at the overhead height
for s, x in zip("LR", TX):
    cyl(f"EMT Utility Storage Track {s}", [x, Y_UST1 + 1, ZT], [0, -1, 0], TD, Y_UST1 - Y_UEND + 1, "emt")
    cyl(f"Utility Track End Stop {s}", [x, Y_UEND, ZT], [0, -1, 0], 34, 30, "station")
    xo = x - 48 if s == "L" else x + 48
    for y in (Y_FR, Y_AF):
        boxr(f"Utility Track Hanger {round(y)} {s}", xo - 5, xo + 5, y - 10, y + 10, ZT - 12, H - 40, "frame")
        boxr(f"Utility Track Hanger Foot {round(y)} {s}", min(xo, x) - 5, max(xo, x) + 5, y - 10, y + 10, ZT - 22, ZT - 12, "frame")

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
for k in range(N_STORE):
    CUR[0] = "Transfer Shelf" if k == 0 else "Shelf Stack"
    z = Z_ST0 + k * SPITCH + 12
    boxr(f"Stored Shelf {k + 1}", SHX0, SHX1, ST_Y0, ST_Y1, z - 12, z, "shelf")
    for s_, x in (("L", SHX0 - 20), ("R", SHX1 + 20)):
        boxr(f"Stored Shelf {k + 1} Ear {s_}", x - 20, x + 20, ST_YM - 25, ST_YM + 25, z - 12, z, "shelfhw")
CUR[0] = "Base"
Z_STTOP = Z_ST0 + N_STORE * SPITCH + 20
Z_SF = Z_BOX1                               # store floor beams (on top of the black box)
for s_, x in (("L", SHX0 - 20), ("R", SHX1 + 20)):
    cyl(f"Store Lead Screw {s_} (Tr12x3)", [x, ST_YM, Z_SF + 40], "Z", 12, Z_STTOP - Z_SF - 40, "shelfhw")
    box(f"Store Screw Motor {s_}", [x, ST_YM, Z_STTOP + 20], [42, 42, 40], "motor")
    xp = X_PL if s_ == "L" else X_PR
    boxr(f"Store Top Bracket {s_}", min(x, xp) - 8, max(x, xp) + 8, ST_YM - 8, ST_YM + 8, Z_STTOP + 40, Z_STTOP + 56, "shelfhw")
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

# ---- shelf lift: 4 lead screws at the corners of the print shelf, motors on the floor
LIFT_Y = (SH_Y0 + 80, SH_Y1 - 80)
LIFT_X = (-130.0, MX + 130.0)
for x, s in zip(LIFT_X, "LR"):
    for y, f in zip(LIFT_Y, ("Front", "Back")):
        cyl(f"Lift Screw {f} {s}", [x, y, 60], "Z", 16, 1880 - 60, "rackscrew")
        box(f"Lift Motor {f} {s}", [x, y, 40], [42, 42, 40], "motor")
        boxr(f"Lift Top Bearing {f} {s}", x - 15, x + 15, y - 15, y + 15, 1880, 1900, "rack")
        boxr(f"Lift Top Arm {f} {s}", min(x, X_PL if s == "L" else X_PR) - 10, max(x, X_PL if s == "L" else X_PR) + 10,
             y - 10, y + 10, 1880, 1900, "rack")

# ---- newest layers: fixed at the print plane, revealed as the shelf lowers
DROP = json.load(open(f"{OUT}/flow_meta.json"))["DROP"]
PX0, PX1, PY0, PY1 = 615.5 - 380, 615.5 + 380, SH_Y0 + 80, SH_Y1 - 80
for s_, x0_, x1_ in (("L", PX0 - 60, PX0 - 20), ("R", PX1 + 20, PX1 + 60)):
    boxr(f"Print Plane Mark {s_}", x0_, x1_, PY0, PY1, PRINT_TOP - 4, PRINT_TOP, "station")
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
        boxr(f"Corner Swing Arm Clamp {tag} {s}", min(xo, x) - 5, max(xo, x) + 5, p[0] - 6, p[0] + 6, p[1] - 6, p[1] + 6, "arm")
    cyl(f"Corner Hub {s}", [xo - 8, PIVOT[0], PIVOT[1]], "X", 36, 16, "arm")
CUR[0] = "Base"                              # v13: lift carriage parked at the top, empty, arms just under the rails
SHZ = Z_ST0 - 13
for x, s in zip(LIFT_X, "LR"):
    for y, f in zip(LIFT_Y, ("Front", "Back")):
        boxr(f"Shelf Lift Nut Arm {f} {s}", min(x, SHX0 if s == "L" else SHX1) - 15, max(x, SHX0 if s == "L" else SHX1) + 15,
             y - 20, y + 20, SHZ - 12, SHZ, "rack")
        box(f"Shelf Lift Nut {f} {s}", [x, y, SHZ - 25], [36, 36, 38], "rack")


# ================================================================== write batches
SAVE = {}
for g, (cmds, cols) in GROUPS.items():
    path = f"{OUT}/V13 {g}.sc"
    SAVE[g] = path
    steps = ([{"command": "new_design", "params": {}}] + cmds +
             [{"command": "appearance.assign", "params": {"bodies": b, "color": COL[c], **({"opacity": OPA[c]} if c in OPA else {})}} for c, b in cols.items()] +
             [{"command": "file.save_as", "params": {"path": path, "overwrite": True}}])
    json.dump({"commands": steps}, open(f"{OUT}/v13_{g.replace(' ', '_')}.json", "w"))
    print(g, len(cmds), "bodies")
asm = [{"command": "open", "params": {"path": SAVE["Base"]}}]
asm += json.load(open(f"{OUT}/drones_insert.json"))["commands"]
for g in GROUPS:
    if g == "Base": continue
    asm.append({"command": "component.insert_design", "params": {"path": SAVE[g], "name": g, "translate": [0, 0, 0],
                "structure": True, "flexible": True}})
asm += json.load(open(f"{OUT}/swap_insert.json"))["commands"]
asm.append({"command": "component.insert_design", "params": {"path": f"{OUT}/V13 Utility Drone.sc", "name": "Utility Drone",
            "translate": [0, Y_UPARK, round(ZT - 83.3, 2)], "structure": True, "flexible": True}})
asm += json.load(open(f"{OUT}/drones_grips.json"))["commands"]
asm.append({"command": "file.save_as", "params": {"path": f"{OUT}/V13 Full Machine.sc", "overwrite": True}})
json.dump({"commands": asm}, open(f"{OUT}/v13_assemble.json", "w"))
parts = []
for g in GROUPS:
    if g == "Base": continue
    parts += json.load(open(f"{OUT}/v13_{g.replace(' ', '_')}.json"))["commands"] + [{"command": "document.close", "params": {}}]
json.dump({"commands": parts}, open(f"{OUT}/v13_parts_all.json", "w"))
allc = asm + json.load(open(f"{OUT}/flow_setup.json"))["commands"] + json.load(open(f"{OUT}/flow_study.json"))["commands"] + [asm[-1]]
json.dump({"commands": allc}, open(f"{OUT}/v13_all.json", "w"))
print("shelf top", ft(SHZ), "part top", ft(PRINT_TOP), "back store Y", round(ST_Y0), round(ST_Y1), "Z", ft(Z_ST0), "to", ft(Z_STTOP + 40),
      "| bay park", [round(v) for v in o_st], "underside", round(Z_DB))
