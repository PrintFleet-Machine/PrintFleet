"""v10 drone edits on top of EMT Drone v9.sc (2026-12-06):
- left spool, both rim gears, fill arms/rollers, both extruders, spool axles removed; controller moves to the left pod
- new component "Print Rig" (lifts straight up as one unit): 2 rig bars on the end bars, 4 dock pins, latch + connector,
  both gantry beams (moved in), both heads (their sliders now ride the rig), both spools on the RIGHT (axis along Y,
  110 dia x 48, stub axles so nothing crosses the drive shaft), both extruders, spool hangers, 2 lift lugs
- planar joint "Rig Move" (Drum Module -> Print Rig): index 0 = Y, index 1 = Z (used to lift the rig off in the bay)
Run: python build_drone_v10.py <out dir> -> drone_v10.json (open EMT Drone v9.sc first), saves EMT Drone v10.sc
"""
import json, sys
OUT = sys.argv[1].rstrip("/\\")
C = []
def box(n, x0, x1, y0, y1, z0, z1):
    C.append({"command": "solid.box", "params": {"name": n, "length": x1 - x0, "width": y1 - y0, "height": z1 - z0,
              "center": [(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2], "operation": "new", "body_name": n}})
def cyl(n, base, axis, d, h):
    C.append({"command": "solid.cylinder", "params": {"name": n, "diameter": d, "height": h, "base": base, "axis": axis,
              "operation": "new", "body_name": n}})
GONE = ["Spool Build (230 x 55 on an 80 hub, rewound at the refill station)", "Rim Gear Build (refill pinion drives it from below)",
        "Spool Support (230 x 55 on an 80 hub, rewound at the refill station)", "Rim Gear Support (refill pinion drives it from below)",
        "Spool Axle", "Spool Axle L", "Fill Arm Build (rests on the filament; pivot angle = spool fill)", "Fill Roller Build",
        "Fill Arm Support (rests on the filament; pivot angle = spool fill)", "Fill Roller Support",
        "Extruder Build (feeds the build head)", "Extruder Support"]
C.append({"command": "solid.remove", "params": {"bodies": GONE, "name": "Remove v9 spools and refill parts"}})
C.append({"command": "solid.move", "params": {"bodies": ["Drone Controller + motor drives"], "translate": [-1141, 0, 0],
          "name": "Controller to left pod"}})
C.append({"command": "component.create", "params": {"name": "Print Rig", "activate": True, "grounded": False}})
RIG = []
def rb(n, *a): box(n, *a); RIG.append(n)
def rc(n, *a): cyl(n, *a); RIG.append(n)
for s, y0, y1 in (("Front", -100, -90), ("Back", 90, 100)):
    rb(f"Rig Bar {s}", -30, 1261, y0, y1, 150, 160)
for s, sg in (("Front", -1), ("Back", 1)):
    for x, e in ((-22, "L"), (1253, "R")):
        rc(f"Rig Dock Pin {e} {s}", [x, sg * 95, 135], "Z", 8, 15)
    for x0, e in ((95, "L"), (1113, "R")):
        rb(f"Gantry Clamp {e} {s}", x0, x0 + 18, min(sg * 100, sg * 66), max(sg * 100, sg * 66), 146, 150)
    for x in (300, 930):
        rb(f"Rig Lift Lug {x} {s}", x - 15, x + 15, min(sg * 100, sg * 86), max(sg * 100, sg * 86), 160, 178)
rb("Rig Latch (on End Bar R)", 1245, 1261, -20, 20, 150, 166)
rb("Rig Connector (power + data)", 1240, 1250, -10, 10, 140, 150)
for nm, sg in (("Build", -1), ("Support", 1)):
    y0, y1 = sorted((sg * 34, sg * 82))
    rc(f"Spool {nm} (110 x 48, swapped with the rig)", [1189, y0, -30], "Y", 110, 48)
    ya, yb = sorted((sg * 30, sg * 92))
    rc(f"Spool Stub Axle {nm}", [1189, ya, -30], "Y", 10, yb - ya)
    h0, h1 = sorted((sg * 84, sg * 92))
    rb(f"Spool Hanger {nm}", 1184, 1194, h0, h1, -40, 150)
    e0, e1 = sorted((sg * 36, sg * 80))
    rb(f"Extruder {nm} (on the rig)", 1137, 1180, e0, e1, 45, 95)
    rb(f"Extruder Hanger {nm}", 1150, 1166, e0, e1, 95, 150)
C.append({"command": "component.move_bodies", "params": {"bodies": ["X Beam (build head gantry)", "Support X Beam (support head gantry)"],
          "component": "Print Rig"}})
fr = lambda o: {"origin": o, "z": [1, 0, 0], "x": [0, 0, 1]}
for j, y in (("Build Head X", -42.92), ("Support Head X", 42.92)):
    C.append({"command": "joint.edit", "params": {"joint": j, "a": {"occurrence": "Print Rig:1", "frame": fr([500, y, 117.92])}}})
pf = {"origin": [615, 0, 155], "z": [1, 0, 0], "x": [0, 1, 0]}
C.append({"command": "joint.create", "params": {"type": "planar", "name": "Rig Move", "flip": True,
          "limits": [[-2000, 2000], [-500, 3000], [0, 0]], "a": {"occurrence": "Drum Module:1", "frame": pf},
          "b": {"occurrence": "Print Rig:1", "frame": pf}}})
COLS = {"#e8a33d": [n for n in RIG if n.startswith("Rig ") or "Clamp" in n or "Hanger" in n],
        "#2e86de": [n for n in RIG if n.startswith("Spool Build")], "#27ae60": [n for n in RIG if n.startswith("Spool Support")],
        "#555555": [n for n in RIG if "Extruder" in n or "Axle" in n]}
for c, b in COLS.items():
    if b: C.append({"command": "appearance.assign", "params": {"bodies": b, "color": c}})
json.dump({"commands": C}, open(f"{OUT}/drone_v10.json", "w"), indent=0)
print(len(C), "steps", len(RIG), "rig bodies")
