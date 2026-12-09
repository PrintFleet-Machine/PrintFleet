"""v9 "front attic + columns" machine (2026-12-06). Writes SolidCraft batch files:
  v9_Base.json        fixed frame + EMT loop + front attic shelf stack + lift + station placeholders + new-layer slab
  v9_<name>.json movable parts (switch straight / arm in / arm out, print shelf with the part)
  v9_assemble.json    open base + insert 19 drones + insert parts + set grips + save "V9 Full Machine.sc"
Run: python build_full_v9.py <out dir>   (after gen_flow_v9.py <out dir>, which writes the drone inserts)
"""
import json, math, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from v9_geo import *

OUT = (sys.argv[1] if len(sys.argv) > 1 else HERE).rstrip("/\\")
COL = {"frame": "#3d4a57", "emt": "#d3d9df", "corner": "#17a2b8", "copper": "#b87333",
       "arm": "#21a35a", "rackscrew": "#b497de", "rack": "#7d4fb0",
       "shelf": "#8b5a2b", "shelfhw": "#5e3d1e", "print": "#f08a24", "newlayer": "#ffc078",
       "station": "#c0392b", "motor": "#151515", "stationbox": "#2b2b2b"}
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
    if lab == "Service Switch Straight": continue
    if pc[0] == "L": tube_line(lab, pc[1], pc[2])
    else: tube_arc(lab, pc[1], pc[2], pc[3])
# service stub (arm pivot -> station) + end stops
tube_line("Service Stub", (Y_D + R, Z_STUB), (Y_END + 60, Z_STUB))
for s, x in zip("LR", TX):
    cyl(f"Stub End Stop {s}", [x, Y_END + 60, Z_STUB], "Y", 34, 30, "station")

# ---- frame (V-slot 2020/2040 style)
POSTS = {"Front": Y_FR, "Front Bend": Y_FB, "C4": Y_C4, "C3": Y_C3, "C2": Y_C2, "C1 (Down Column)": Y_D, "Back": Y_BK}
for tag, yy in POSTS.items():
    for x, s in ((X_PL, "L"), (X_PR, "R")):
        boxr(f"Post {tag} {s}", x - 20, x + 20, yy - 20, yy + 20, 0, H, "frame")
for x, s in ((X_PL, "L"), (X_PR, "R")):
    boxr(f"Top Side Beam {s}", x - 20, x + 20, Y_AF - 20, Y_BK + 20, H - 40, H, "frame")
    boxr(f"Base Side Beam {s}", x - 20, x + 20, Y_FR - 20, Y_BK + 20, 0, 40, "frame")
for tag, yy in (("Front", Y_FR), ("Back", Y_BK), ("Mid", (Y_C3 + Y_C2) / 2), ("Attic Front", Y_AF)):
    boxr(f"Top Cross Beam {tag}", X_PL - 20, X_PR + 20, yy - 20, yy + 20, H - 40, H, "frame")
for tag, yy in (("Front", Y_FR), ("Back", Y_BK)):
    boxr(f"Base Cross Beam {tag}", X_PL - 20, X_PR + 20, yy - 20, yy + 20, 0, 40, "frame")


def standoff(tag, y, z):
    for s, x0, x1 in (("L", X_PL, TX[0] - 12), ("R", TX[1] + 12, X_PR)):
        boxr(f"Standoff {tag} {s}", x0, x1, y - 10, y + 10, z - 10, z + 10, "frame")


standoff("Front Bend Rise", Y_FB, (Z_P + ZT) / 2)
for tag, yy, z0, z1 in (("C4", Y_C4, Z_B, Z_P), ("C3", Y_C3, Z_B, Z_TB), ("C2", Y_C2, Z_B, Z_TB)):
    standoff(f"{tag} Low", yy, z0 + (z1 - z0) * 0.3)
    standoff(f"{tag} High", yy, z0 + (z1 - z0) * 0.75)
standoff("C1 Upper", Y_D, (ZT + Z_STUB) / 2 + 60)
standoff("C1 Lower", Y_D, (Z_STUB + Z_B) / 2)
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

# ---- service / refill station placeholder under the parked service drone
o_st = origin(Y_END, Z_STUB, 0.0)
for tag, x0, x1 in (("Build (left)", -20.0, 80.0), ("Support (right)", MX - 80.0, MX + 20.0)):
    boxr(f"Service Station {tag} (placeholder box)", x0, x1, o_st[0] - 125, o_st[0] + 125,
         o_st[1] - 720, o_st[1] - 135, "stationbox")

# ---- front attic ("Mom's attic" overhang): stored empty shelves in front of the front bend, bottom shelf at
#      the transfer height; the stack steps down one shelf each time the bottom one slides back to the lift
SHX0, SHX1 = 615.5 - 490.0, 615.5 + 490.0
ST_YM = (ST_Y0 + ST_Y1) / 2
Z_ST0 = PRINT_TOP - 12.0                    # bottom stored shelf: its top at the print plane (passes under the front bend)
for k in range(N_STORE):
    z = Z_ST0 + k * SPITCH + 12
    boxr(f"Stored Shelf {k + 1}", SHX0, SHX1, ST_Y0, ST_Y1, z - 12, z, "shelf")
    for s, x in (("L", SHX0 - 20), ("R", SHX1 + 20)):
        boxr(f"Stored Shelf {k + 1} Ear {s}", x - 20, x + 20, ST_YM - 25, ST_YM + 25, z - 12, z, "shelfhw")
Z_STTOP = Z_ST0 + N_STORE * SPITCH + 20
for s, x in (("L", SHX0 - 20), ("R", SHX1 + 20)):
    cyl(f"Attic Lead Screw {s} (Tr12x3)", [x, ST_YM, Z_ST0 - 40], "Z", 12, Z_STTOP - Z_ST0 + 40, "shelfhw")
    box(f"Attic Screw Motor {s}", [x, ST_YM, Z_STTOP + 20], [42, 42, 40], "motor")
    xp = X_PL if s == "L" else X_PR
    boxr(f"Attic Top Bracket {s}", min(x, xp) - 8, max(x, xp) + 8, ST_YM - 8, ST_YM + 8, Z_STTOP + 40, Z_STTOP + 56, "shelfhw")
# overhang frame: short attic posts at the front, floor beams, diagonal braces down to the front posts
Z_AF = Z_ST0 - 70                           # attic floor beams
for x, s in ((X_PL, "L"), (X_PR, "R")):
    boxr(f"Attic Front Post {s}", x - 20, x + 20, Y_AF - 20, Y_AF + 20, Z_AF, H - 40, "frame")
    boxr(f"Attic Floor Side Beam {s}", x - 20, x + 20, Y_AF - 20, Y_FR + 20, Z_AF, Z_AF + 40, "frame")
    rod(f"Attic Brace {s}", [x, Y_FR, Z_AF - 520], [x, Y_AF + 20, Z_AF], 30, "frame")
boxr("Attic Floor Cross Beam", X_PL - 20, X_PR + 20, Y_AF - 20, Y_AF + 20, Z_AF, Z_AF + 40, "frame")
# transfer rails: attic -> under the front bend -> over the lift (the print-area ends flip down once the shelf is on the lift)
for s, x in (("L", SHX0 - 45), ("R", SHX1 + 45)):
    boxr(f"Transfer Rail Attic {s}", x - 10, x + 10, ST_Y0, Y_FR + 25, Z_ST0 - 12, Z_ST0, "shelfhw")
    boxr(f"Transfer Rail Front Bend {s}", x - 10, x + 10, Y_FR + 25, SH_Y0, Z_ST0 - 12, Z_ST0, "shelfhw")
    boxr(f"Transfer Rail Print Area (flip-down) {s}", x - 10, x + 10, SH_Y0, SH_Y1, Z_ST0 - 12, Z_ST0, "shelfhw")
    xp = X_PL if s == "L" else X_PR
    for y in (ST_Y0 + 30, (ST_Y0 + ST_Y1) / 2, Y_FR, SH_Y0 + 20, SH_Y1 - 20):
        boxr(f"Transfer Rail Bracket {round(y)} {s}", min(x, xp) - 5, max(x, xp) + 5, y - 5, y + 5, Z_ST0 - 24, Z_ST0 - 12, "shelfhw")
    boxr(f"Transfer Rail Side Beam {s}", xp - 10, xp + 10, Y_FR, SH_Y1, Z_ST0 - 44, Z_ST0 - 24, "frame")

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
boxr("New Layers (being printed)", PX0 + 0.5, PX1 - 0.5, PY0 + 0.5, PY1 - 0.5, PRINT_TOP - DROP, PRINT_TOP - 0.5, "newlayer")

# ================================================================== MOVABLE PARTS
CUR[0] = "Switch Straight"
tube_line("Switch Straight", (Y_D, Z_STUB + R), (Y_D, Z_STUB - R), "arm", ext=0.0)
CUR[0] = "Switch Arm In"
tube_arc("Switch Arm In", *ARM_IN, col="arm")
CUR[0] = "Switch Arm Out"
tube_arc("Switch Arm Out", *ARM_OUT, col="arm")
CUR[0] = "Print Shelf"
PART_H = 36 * IN
SHZ = PRINT_TOP - PART_H
boxr("Print Shelf (floor)", SHX0, SHX1, SH_Y0, SH_Y1, SHZ - 12, SHZ, "shelf")
for x, s in zip(LIFT_X, "LR"):
    for y, f in zip(LIFT_Y, ("Front", "Back")):
        boxr(f"Shelf Lift Nut Arm {f} {s}", min(x, SHX0 if s == "L" else SHX1) - 15, max(x, SHX0 if s == "L" else SHX1) + 15,
             y - 20, y + 20, SHZ - 12, SHZ, "rack")
        box(f"Shelf Lift Nut {f} {s}", [x, y, SHZ - 25], [36, 36, 38], "rack")
boxr("Part Being Printed", PX0, PX1, PY0, PY1, SHZ, PRINT_TOP, "print")

# ================================================================== write batches
SAVE = {}
for g, (cmds, cols) in GROUPS.items():
    path = f"{OUT}/V9 {g}.sc"
    SAVE[g] = path
    steps = ([{"command": "new_design", "params": {}}] + cmds +
             [{"command": "appearance.assign", "params": {"bodies": b, "color": COL[c]}} for c, b in cols.items()] +
             [{"command": "file.save_as", "params": {"path": path, "overwrite": True}}])
    json.dump({"commands": steps}, open(f"{OUT}/v9_{g.replace(' ', '_')}.json", "w"))
    print(g, len(cmds), "bodies")
asm = [{"command": "open", "params": {"path": SAVE["Base"]}}]
asm += json.load(open(f"{OUT}/drones_insert.json"))["commands"]
for g in GROUPS:
    if g == "Base": continue
    asm.append({"command": "component.insert_design", "params": {"path": SAVE[g], "name": g, "translate": [0, 0, 0],
                "structure": True, "flexible": True}})
asm += json.load(open(f"{OUT}/drones_grips.json"))["commands"]
asm.append({"command": "file.save_as", "params": {"path": f"{OUT}/V9 Full Machine.sc", "overwrite": True}})
json.dump({"commands": asm}, open(f"{OUT}/v9_assemble.json", "w"))
print("shelf top", ft(SHZ), "part top", ft(PRINT_TOP), "attic stack Y", round(ST_Y0), round(ST_Y1), "Z", ft(Z_ST0), "to", ft(Z_STTOP + 40),
      "| station", [round(v) for v in o_st])
