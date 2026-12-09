"""v14 drone (2026-12-07): EMT Drone v10 with the real 3-wheel truck, the 24-zone nip heater, nip preload springs
and graphite power brushes. Writes drone_v14.json (a SolidCraft batch: open v10 drone -> edit -> save as EMT Drone v14.sc).

Truck (per side, in the grip frame: tube centre at x = TX, z = 83.3 + n, n points from the tube to the shaft):
  - drive tire (urethane, 40 dia, vertical axle) presses on the INBOARD face of the tube; a right-angle bevel pair
    takes the drive from the cross shaft down to it
  - GT2 pulley on the same axle, 6 mm above the tire: on the print run it meshes with a fixed GT2 belt riveted to
    the inboard face of the tube (belt lock); the axle floats 0.5 mm on springs so the tire unloads there
  - 2 idlers (22 dia, axis X) on the top and bottom of the tube, in the same cross-section as the drive tire
  - outboard side of the tube left clear: frame saddles grip only the outboard sector (|n| <= 8, x <= TX - 8)
  - 2 graphite brushes on the inboard face pick up 48 V DC (left tube +, right tube -)
Run: python build_drone_v14.py <SolidCraft temp dir>
"""
import json, sys, os
OUT = (sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))).rstrip("/\\")
MX = 1231.0
TXL = -90.0                       # left tube centre (drone frame)
ZC = 83.3                         # tube centre height (grip angle 0)
STEPS, COLS = [], {}
COL = {"yoke": "#21a35a", "tire": "#151515", "steel": "#9aa5b1", "idler": "#e6e6e6", "brush": "#2e2e2e",
       "brass": "#c9a227", "heat": "#e74c3c", "refl": "#c0c6cc", "spring": "#f1c40f", "pulley": "#7f8c8d"}


def add(cmd, col):
    STEPS.append(cmd); COLS.setdefault(col, []).append(cmd["params"]["body_name"])


def boxe(name, x0, x1, y0, y1, z0, z1, col):
    add({"command": "solid.box", "params": {"name": name, "body_name": name, "operation": "new",
         "length": round(x1 - x0, 3), "width": round(y1 - y0, 3), "height": round(z1 - z0, 3),
         "center": [round((x0 + x1) / 2, 3), round((y0 + y1) / 2, 3), round((z0 + z1) / 2, 3)]}}, col)


def cyle(name, base, axis, dia, h, col):
    add({"command": "solid.cylinder", "params": {"name": name, "body_name": name, "operation": "new", "diameter": dia,
         "height": round(h, 3), "base": [round(v, 3) for v in base], "axis": axis}}, col)


def mx(s, x0, x1):                # mirror an x-range for the right side
    return (x0, x1) if s == "L" else (MX - x1, MX - x0)


def mxp(s, x):
    return x if s == "L" else MX - x


TRUCK = []                        # (name, kind, data) in left-side local coords, kept for clash_check.py


def tbox(s, name, x0, x1, y0, y1, n0, n1, col):
    a, b = mx(s, x0, x1)
    boxe(f"Truck {s} {name}", a, b, y0, y1, ZC + n0, ZC + n1, col)
    if s == "L": TRUCK.append((name, "box", [x0, x1, y0, y1, n0, n1]))


def tcylz(s, name, x, n0, n1, dia, col):          # axis along n
    cyle(f"Truck {s} {name}", [mxp(s, x), 0, ZC + n0], "Z", dia, n1 - n0, col)
    if s == "L": TRUCK.append((name, "cylz", [x, 0.0, n0, n1, dia / 2]))


def tcylx(s, name, x0, x1, n, dia, col):          # axis along X
    a, b = mx(s, x0, x1)
    cyle(f"Truck {s} {name}", [a, 0, ZC + n], "X", dia, b - a, col)
    if s == "L": TRUCK.append((name, "cylx", [x0, x1, 0.0, n, dia / 2]))


XW = -58.3                        # drive axle x: tire (r 20) just touches the inboard tube face at TX + 11.7
OLD = ["Grip Plate L", "Drive Wheel L (on the shaft, rolls on the tube)", "Idler L Front", "Idler L Back",
       "Grip Plate R", "Drive Wheel R (on the shaft, rolls on the tube)", "Idler R Front", "Idler R Back",
       "Shaft Hanger L", "Shaft Hanger R", "Follower Roller L (rides the print screw)", "Follower Roller R (rides the print screw)",
       "Drive Shaft (22 mm, both grips' drive wheels)", "Nip IR Heater (line emitter + reflector)"]
OWNER = {"Grip": ["Grip Plate L", "Drive Wheel L (on the shaft, rolls on the tube)", "Idler L Front", "Idler L Back",
                  "Grip Plate R", "Drive Wheel R (on the shaft, rolls on the tube)", "Idler R Front", "Idler R Back"]}

STEPS.append({"command": "open", "params": {"path": f"{OUT}/EMT Drone v10.sc"}})
# remove old bodies component by component
for comp, bodies in (("Grip L", OLD[0:4]), ("Grip R", OLD[4:8]), ("Frame", OLD[8:13]), ("Drum Module", OLD[13:14])):
    STEPS.append({"command": "component.activate", "params": {"component": comp}})
    STEPS.append({"command": "solid.remove", "params": {"name": f"Remove v10 {comp} parts", "bodies": bodies}})

# ---- frame: shorter shaft (ends at the bevels), shaft bevels, nip preload springs + their cap bridges
STEPS.append({"command": "component.activate", "params": {"component": "Frame"}})
cyle("Drive Shaft (22 mm, bevels at both ends)", [-56.0, 0, 125.0], "X", 22, MX + 112.0, "steel")
for s in "LR":
    a, b = mx(s, -56.0, -48.0)
    cyle(f"Shaft Bevel {s} (drives the truck)", [a, 0, 125.0], "X", 24, 8, "brass")
for s, xc, d in (("L", 108.0, 10.0), ("R", 1124.0, 8.0)):
    cyle(f"Nip Preload Spring {s} (~300 N, k 30 N/mm)", [xc, 0, 25.0], "Z", d, 45.0, "spring")
    boxe(f"Nip Spring Cap {s}", xc - 5, xc + 5, -105.0, 105.0, 70.0, 76.0, "steel")
    for f, y0, y1 in (("Front", -105.0, -99.0), ("Back", 99.0, 105.0)):
        boxe(f"Nip Spring Cap Hanger {s} {f}", xc - 5, xc + 5, y0, y1, 76.0, 107.5, "steel")

# ---- drum module: 24-zone nip heater (zones switched by where the layer has material)
STEPS.append({"command": "component.activate", "params": {"component": "Drum Module"}})
boxe("Nip IR Reflector (24-zone heater)", 122.0, 1112.0, -110.0, -104.0, -93.0, -70.0, "refl")
ZW = (1112.0 - 122.0) / 24
for k in range(24):
    boxe(f"Nip Heater Zone {k + 1:02d}", 122.0 + k * ZW + 0.5, 122.0 + (k + 1) * ZW - 0.5, -104.0, -82.0, -90.0, -73.0, "heat")

# ---- trucks
for s, comp in (("L", "Grip L"), ("R", "Grip R")):
    STEPS.append({"command": "component.activate", "params": {"component": comp}})
    tcylz(s, "Drive Tire (urethane 40 dia)", XW, -4.0, 4.0, 40.0, "tire")
    tcylz(s, "Belt Pulley (GT2, meshes the print-run belt)", XW, 7.0, 13.0, 32.6, "pulley")
    tcylz(s, "Wheel Axle (floats 0.5 mm on springs)", XW, -12.0, 29.0, 8.0, "steel")
    tcylz(s, "Axle Bevel", XW, 23.0, 29.0, 18.0, "brass")
    tbox(s, "Axle Lower Bearing", -66.0, -50.0, -24.0, 24.0, -14.0, -8.0, "yoke")
    for tag, n in (("Upper", 22.7), ("Lower", -22.7)):
        tcylx(s, f"Idler {tag} (22 dia)", -95.0, -85.0, n, 22.0, "idler")
        tcylx(s, f"Idler Axle {tag}", -85.0, -70.0, n, 6.0, "steel")
        sg = 1 if n > 0 else -1
        tbox(s, f"Yoke Block {tag}", -78.0, -68.0, -31.0, 31.0, min(16 * sg, 30 * sg), max(16 * sg, 30 * sg), "yoke")
    for tag, y0, y1 in (("Front", -30.0, -24.0), ("Back", 24.0, 30.0)):
        tbox(s, f"Yoke Cheek {tag}", -74.0, -34.0, y0, y1, -30.0, 61.0, "yoke")
    tbox(s, "Yoke Top Plate", -74.0, -34.0, -30.0, 30.0, 61.0, 67.0, "yoke")
    tbox(s, "Yoke Hub Web", -44.0, -34.0, -24.0, 24.0, 56.0, 61.0, "yoke")
    tcylx(s, "Yoke Hub (bearing on the shaft)", -44.0, -32.0, 41.7, 36.0, "yoke")
    pole = "+" if s == "L" else "-"
    for tag, y0, y1 in (("Front", -47.0, -32.0), ("Back", 32.0, 47.0)):
        tbox(s, f"Brush {tag} (graphite, 48 V {pole})", -80.0, -74.0, y0, y1, -10.0, -3.0, "brush")
        tbox(s, f"Brush Holder {tag}", -74.0, -64.0, -47.0 if y0 < 0 else 30.0, -30.0 if y0 < 0 else 47.0, -12.0, -1.0, "yoke")

# ---- rig dock: the end bars get the holes the rig's dock pins and connector seat into (0.2 mm clearance)
STEPS.append({"command": "component.activate", "params": {"component": "Frame"}})
for s, tools in (("L", ["Rig Dock Pin L Front", "Rig Dock Pin L Back"]),
                 ("R", ["Rig Dock Pin R Front", "Rig Dock Pin R Back", "Rig Connector (power + data)"])):
    STEPS.append({"command": "solid.combine", "params": {"name": f"Rig Dock Holes {s}", "operation": "cut", "keep_tools": True,
                  "offset": 0.2, "target": f"End Bar {s} (16 x 80 bar, carries the shaft hanger)", "tools": tools}})
STEPS.append({"command": "component.activate", "params": {"component": 0}})
for c, b in COLS.items():
    STEPS.append({"command": "appearance.assign", "params": {"bodies": b, "color": COL[c]}})
STEPS.append({"command": "file.save_as", "params": {"path": f"{OUT}/EMT Drone v14.sc", "overwrite": True}})
json.dump({"commands": STEPS}, open(f"{OUT}/drone_v14.json", "w"), indent=0)
json.dump(TRUCK, open(f"{OUT}/truck_v14.json", "w"), indent=0)
print("steps", len(STEPS), "truck parts", len(TRUCK))
