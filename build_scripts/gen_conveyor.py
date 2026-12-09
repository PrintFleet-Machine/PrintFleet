"""Passive drones on a wall-driven conveyor tower.

Run: python gen_conveyor.py <out_dir>
  -> passive_drone.json, fixit_drone.json, tower.json, tower_drones.json

Axes as in the loop scripts: X across between the walls (drum axis along X, print 0..1000),
Y front (0) -> back, Z up. A drone's origin is its drum axis; it is placed with translate [0, y, z].

Every drone (print or fix-it) shares one frame interface: on each side's slim pin bar (v2, no plates)
- 2 lane pins (drone y -150, +250): sit in V-blocks on the horizontal shuttles (pass, top lane)
- 2 lift pins (drone y -90, +310): hooked by the vertical belt hooks (up, down, service columns)
Lifts and lanes cross at the column corners. The lane rails have gaps and the shuttles have
notches at the lift-pin positions, so a hook passes straight through when a shuttle is docked.
Each seat also carries power through spring contacts, so a drone is powered wherever it sits.
"""
import json, math, sys

out = sys.argv[1]
L = 1000.0
R = 500.0 / math.pi
S40 = math.sin(math.radians(40)); C40 = math.cos(math.radians(40))
LANE_PINS = (-150.0, 250.0)
LIFT_PINS = (-90.0, 310.0)
PIN_Z = 200.0                 # pin axis height above the drum axis; pin bottom = +190
PIN_TIP = 130.0               # pins reach 130 mm past the frame on each side (x -130 .. 1130)


class Script:
    def __init__(self): self.c = []
    def cmd(self, _id, **p): self.c.append({"command": _id, "params": p})
    def box(self, name, x, y, z, body=None, op="new", targets=None):
        p = dict(name=name, length=x[1] - x[0], width=y[1] - y[0], height=z[1] - z[0],
                 center=[(x[0] + x[1]) / 2, (y[0] + y[1]) / 2, (z[0] + z[1]) / 2], operation=op)
        p["body_name"] = body or name
        if op != "new": p.pop("body_name")
        if targets: p["targets"] = targets
        self.cmd("solid.box", **p)
    def cyl(self, name, d, h, base, axis, body=None, op="new", targets=None):
        p = dict(name=name, diameter=d, height=h, base=base, axis=axis, operation=op)
        if op == "new": p["body_name"] = body or name
        if targets: p["targets"] = targets
        self.cmd("solid.cylinder", **p)
    def dump(self, fn): json.dump({"commands": self.c}, open(f"{out}/{fn}", "w"), indent=1)


def side_x(side, x):
    """Left-wall x -> mirrored x on the right wall (mirror plane X = 500)."""
    return x if side == "L" else L - x
def side_rng(side, x0, x1):
    a, b = side_x(side, x0), side_x(side, x1)
    return (min(a, b), max(a, b))


BAR_Z = (160.0, 240.0)        # slim pin bar on each side, pins through its middle (PIN_Z)


def frame(s, hangers=()):
    """Pin bars, pins, hangers, ID tag and fiducials shared by every drone. Returns body names.

    v2: no end plates. Each side is one 16 x 80 mm pin bar carrying the 4 pins; whatever the drone
    carries (drum axle, heater, rails, spools) hangs off it on slim hangers (name, (y0, y1), (z0, z1)),
    and the through-axles / cross members tie the two sides together.
    """
    names = []
    for side in "LR":
        s.box(f"Pin Bar {side}", side_rng(side, -63, -47), (-215, 335), BAR_Z); names.append(f"Pin Bar {side}")
        for kind, ys in (("Lane", LANE_PINS), ("Lift", LIFT_PINS)):
            for tag, y in zip(("Front", "Back"), ys):
                nm = f"{kind} Pin {side} {tag}"
                base = [-PIN_TIP, y, PIN_Z] if side == "L" else [L + 63, y, PIN_Z]
                s.cyl(nm, 20, PIN_TIP - 63, base, "X", body=f"{nm} (seat + power contact)")
                names.append(f"{nm} (seat + power contact)")
        for hn, ys, zs in hangers:
            nm = f"{hn} Hanger {side}"
            s.box(nm, side_rng(side, -63, -47), ys, zs); names.append(nm)
        for tag, (y, z) in (("Upper", (40, 222)), ("Lower", (150, 178))):
            nm = f"Fiducial Dot {side} {tag}"
            base = [-65, y, z] if side == "L" else [L + 63, y, z]
            s.cyl(nm, 12, 2, base, "X"); names.append(nm)
    s.box("Drone ID Tag", (-63, -47), (-217, -215), (165, 235), body="Drone ID Tag (ArUco)"); names.append("Drone ID Tag (ArUco)")
    return names


# ======================= passive print drone =======================
d = Script()
d.cmd("parameters.add", name="DrumL", expression=f"{L} mm", comment="Drum length = print width (1 m)")
d.cmd("parameters.add", name="DrumCirc", expression="1000 mm", comment="Drum circumference (1 m)")
d.cyl("Drum", 2 * R, L, [0, 0, 0], "X", body="Drum")
d.cyl("Drum Bore", 2 * R - 6, L - 10, [5, 0, 0], "X", op="cut", targets=["Drum"])
d.box("Fiducial Stripe", (0, L), (-6, 6), (R - 0.3, R + 1.2), op="join", targets=["Drum"])
d.cmd("solid.pattern.circular", name="Fiducial Stripes", features=["Fiducial Stripe"],
      axis={"origin": [0, 0, 0], "dir": [1, 0, 0]}, count=3)
d.cyl("Angle Mark Ring", 250, 8, [-8, 0, 0], "X", op="join", targets=["Drum"])
d.box("Angle Tick", (-10, -8), (-3, 3), (102, 122), op="join", targets=["Drum"])
d.cmd("solid.pattern.circular", name="Angle Ticks", features=["Angle Tick"],
      axis={"origin": [0, 0, 0], "dir": [1, 0, 0]}, count=24)

IR_Y, IR_Z = (-105.0, -75.0), (-154.0, -144.0)   # nip heater housing, in the wedge ahead of the nip
fr = frame(d, hangers=[("Axle", (-15, 15), (-20, 160)), ("Heater", (-100, -80), (-150, 160)),
                       ("Spool", (235, 255), (50, 160))])
d.cyl("Drum Axle", 25, L + 126, [-63, 0, 0], "X")
d.box("Controller", (300, 700), (-60, 60), (-40, 40), body="Controller + heater driver (inside drum)")
post_h = R + 65
d.box("Gantry Post L", (-40, -10), (-15, 15), (20, 20 + post_h))
d.box("Gantry Post R", (L + 10, L + 40), (-15, 15), (20, 20 + post_h))
d.box("X Crossbeam", (-40, L + 40), (-15, 15), (R + 55, R + 85))
d.cyl("Filament Guide Pulley", 30, 12, [-25, -6, R + 100], "Y")
d.box("Printhead Carriage", (L / 2 - 25, L / 2 + 25), (-30, 30), (R + 35, R + 105))
d.cyl("Part Fan", 36, 8, [L / 2, -30, R + 60], [0, -1, 0])
d.box("Heater Block", (L / 2 - 12, L / 2 + 12), (-12, 12), (R + 23, R + 35))
d.cyl("Nozzle", 6, 19, [L / 2, 0, R + 4], "Z")
d.cyl("Filament Inlet", 10, 15, [L / 2, 0, R + 105], "Z")
head = ["Printhead Carriage", "Part Fan", "Heater Block", "Nozzle", "Filament Inlet"]
gantry = ["Gantry Post L", "Gantry Post R", "X Crossbeam", "Filament Guide Pulley"]
d.cmd("solid.move", name="Support Head Gantry", bodies=gantry + head, axis=[1, 0, 0],
      origin=[0, 0, 0], angle="40 deg", copy=True)
for b in gantry + head:
    d.cmd("body.rename", body=f"{b} (2)", name=f"Support {b}")
# spools ride at the back; the refill station turns them through the axle end
d.cyl("Spool Axle", 10, L + 94, [-47, 245, 60], "X")
for tag, x0 in (("Build", 180), ("Support", 760)):
    d.cyl(f"{tag} Spool Flange A", 170, 4, [x0, 245, 60], "X")
    d.cyl(f"{tag} Filament", 150, 50, [x0 + 4, 245, 60], "X", body=f"{tag} Filament (mini spool)")
    d.cyl(f"{tag} Spool Flange B", 170, 4, [x0 + 54, 245, 60], "X")
# nip heater (v2): a 1 m line IR emitter + reflector, 5 mm above the part, aimed into the wedge so it
# heats the layer's outer face and the part top in the last ~20 mm before the nip (sim_heater.py)
d.box("Nip IR Heater", (-47, L + 47), IR_Y, IR_Z, body="Nip IR Heater (line emitter + reflector)")
d.box("IR Window", (0, L), (IR_Y[1] - 2, IR_Y[1]), (IR_Z[0], IR_Z[1]), op="join",
      targets=["Nip IR Heater (line emitter + reflector)"])
for side in "LR":   # ties from the pin bar to the gantry posts (main and support)
    d.box(f"Gantry Tie {side}", side_rng(side, -47, -40), (-15, 15), (170, 230))
    d.box(f"Support Gantry Tie {side}", side_rng(side, -47, -40), (-140, -110), (135, 165))
ties = [f"{t} {s_}" for t in ("Gantry Tie", "Support Gantry Tie") for s_ in "LR"]

frame_bodies = fr + ["Drum Axle", "Controller + heater driver (inside drum)", *gantry,
                     *[f"Support {b}" for b in gantry], "Spool Axle",
                     *[f"{t} {p}" for t in ("Build", "Support") for p in ("Spool Flange A", "Spool Flange B")],
                     "Build Filament (mini spool)", "Support Filament (mini spool)",
                     "Nip IR Heater (line emitter + reflector)", *ties]
d.cmd("component.create", name="Frame", parent="root", activate=False)
d.cmd("component.move_bodies", bodies=frame_bodies, component="Frame")
for comp, bodies in {"Drum": ["Drum"], "Build Head": head, "Support Head": [f"Support {b}" for b in head]}.items():
    d.cmd("component.create", name=comp, parent="root", activate=False)
    d.cmd("component.move_bodies", bodies=bodies, component=comp)
d.cmd("occurrence.ground", occurrence="Frame:1", grounded=True)
def joint(s, type_, name, comp, pt, z, limits=None):
    p = dict(type=type_, name=name, flip=True, quiet=True,
             a={"occurrence": "Frame", "point": pt, "z": z}, b={"occurrence": comp, "point": pt, "z": z})
    if limits: p["limits"] = limits
    s.cmd("joint.create", **p)
joint(d, "revolute", "Drum Spin", "Drum", [0, 0, 0], [1, 0, 0])
joint(d, "slider", "Build Head X", "Build Head", [L / 2, 0, R + 70], [1, 0, 0], [[-470, 470]])
joint(d, "slider", "Support Head X", "Support Head", [L / 2, -(R + 70) * S40, (R + 70) * C40], [1, 0, 0], [[-470, 470]])
d.dump("passive_drone.json")
print("drone", len(d.c), "bbox", [-PIN_TIP, -217, -R], [L + PIN_TIP, 335, R + 120])

# ======================= fix-it drone =======================
f = Script()
fr = frame(f, hangers=[("Rail", (-72, 72), (-30, 160)), ("Spool", (140, 160), (130, 160))])
f.box("Cross Tube Back", (-47, L + 47), (255, 285), (170, 230))
for tag, y in (("Front", -60), ("Back", 60)):
    f.box(f"X Rail {tag}", (-47, L + 47), (y - 12, y + 12), (-30, -6))
f.box("Fixit Carriage", (430, 570), (-80, 80), (-80, -30))
hot = ["Fixit Carriage"]
for i, y in enumerate((-54, -18, 18, 54)):
    f.cyl(f"Hotend {i + 1}", 22, 50, [500, y, -130], "Z"); hot.append(f"Hotend {i + 1}")
    f.cyl(f"Fixit Nozzle {i + 1}", 6, 27, [500, y, -157], "Z"); hot.append(f"Fixit Nozzle {i + 1}")
f.box("Fixit Part Fan", (575, 595), (-50, 50), (-120, -70)); hot.append("Fixit Part Fan")
f.box("Nozzle Camera", (405, 425), (60, 80), (-110, -80)); hot.append("Nozzle Camera")
f.cyl("Spool Rack Axle", 10, L + 94, [-47, 150, 140], "X")
spools = []
for i, x0 in enumerate((60, 225, 390, 560, 725, 890)):
    f.cyl(f"Fixit Spool {i + 1}", 150, 50, [x0, 150, 140], "X", body=f"Fixit Spool {i + 1} (material {i + 1})")
    spools.append(f"Fixit Spool {i + 1} (material {i + 1})")
f.box("Fixit Controller", (300, 700), (230, 310), (100, 170), body="Fixit Controller + 4 extruders")
f.cmd("component.create", name="Frame", parent="root", activate=False)
f.cmd("component.move_bodies", component="Frame",
      bodies=fr + ["Cross Tube Back", "X Rail Front", "X Rail Back", "Spool Rack Axle", "Fixit Controller + 4 extruders", *spools])
f.cmd("component.create", name="Fixit Head", parent="root", activate=False)
f.cmd("component.move_bodies", bodies=hot, component="Fixit Head")
f.cmd("occurrence.ground", occurrence="Frame:1", grounded=True)
joint(f, "slider", "Fixit Head X", "Fixit Head", [500, 0, -55], [1, 0, 0], [[-430, 430]])
f.dump("fixit_drone.json")
print("fixit", len(f.c), "bbox", [-PIN_TIP, -217, -157], [L + PIN_TIP, 335, 245])

# ======================= tower =======================
PASS = (500.0, 659.0)          # drone mid-pass over a 400 mm part
UP = (0.0, 1350.0)
TOP = (500.0, 2040.0)
DOWN = [(1000.0, 1580.0), (1000.0, 1120.0)]
FIXIT = (1800.0, 1250.0)
SPARE = (1800.0, 700.0)        # parked at the refill / scrape station
COLS = {"Up": 0.0, "Down": 1000.0, "Service": 1800.0}
BELT_LO, BELT_HI = 300.0, 2340.0
TOP_Z = TOP[1]

t = Script()
# shelf, printed part and its support block (as in the loop scenes)
t.box("Build Shelf", (-40, 1040), (-50, 1050), (80, 100), body="Build Shelf (1 m x 1 m build square)")
for i, (x, y) in enumerate(((-30, -40), (1030, -40), (-30, 1040), (1030, 1040))):
    t.box(f"Shelf Leg {i + 1}", (x - 10, x + 10), (y - 10, y + 10), (0, 80))
t.box("Support Material Block", (150, 850), (150, 850), (100, 500), body="Support Material (printed around part)")
t.cyl("Part Pocket", 500, 402, [500, 500, 99], "Z", op="cut", targets=["Support Material (printed around part)"])
t.cyl("Printed Part", 500, 400, [500, 500, 100], "Z")

def gaps_split(y0, y1, gaps, w=30):
    """Split [y0, y1] into segments that leave a 2w gap around each gap centre."""
    segs, cur = [], y0
    for g in sorted(gaps):
        if g - w > cur: segs.append((cur, g - w))
        cur = max(cur, g + w)
    if cur < y1: segs.append((cur, y1))
    return segs

def shuttle(name, side, y_d, z_d):
    """Lane shuttle: notched body on the outboard rail (one segment per notch), V-block arms under the lane pins."""
    segs = gaps_split(y_d - 300, y_d + 400, [y_d + p for p in LIFT_PINS])
    for i, (a, b) in enumerate(segs):
        t.box(f"{name} {side} seg{i + 1}", side_rng(side, -175, -135), (a, b), (z_d + 150, z_d + 190))
    for tag, p in zip(("Front", "Back"), LANE_PINS):
        k = next(i for i, (a, b) in enumerate(segs) if a <= y_d + p <= b)
        t.box(f"{name} {side} V-Block {tag}", side_rng(side, -135, -100), (y_d + p - 15, y_d + p + 15),
              (z_d + 170, z_d + 190), op="join", targets=[f"{name} {side} seg{k + 1}"])

lift_ys = {c: [y + p for p in LIFT_PINS] for c, y in COLS.items()}
for side in "LR":
    # wall frame: aluminium extrusion uprights and top/bottom longitudinal members
    for i, y in enumerate((-420, 600, 1550, 2350)):
        t.box(f"Upright {side}{i + 1}", side_rng(side, -255, -215), (y - 20, y + 20), (0, 2500))
    for tag, z in (("Top", (2460, 2500)), ("Base", (0, 40))):
        t.box(f"Wall {tag} Member {side}", side_rng(side, -255, -215), (-440, 2370), z)
    # vertical belts: two per column per wall (one under each lift pin)
    for col, ys in lift_ys.items():
        for tag, y in zip(("Front", "Back"), ys):
            nm = f"{col} Belt {side} {tag}"
            t.box(nm, side_rng(side, -191, -185), (y - 12.5, y + 12.5), (BELT_LO, BELT_HI), body=nm)
            t.box(f"{nm} return", side_rng(side, -215, -209), (y - 12.5, y + 12.5), (BELT_LO, BELT_HI),
                  op="join", targets=[nm])
            for zz in (BELT_LO, BELT_HI):
                t.cyl(f"{nm} pulley {int(zz)}", 30, 25, [side_x(side, -200), y - 12.5, zz], "Y",
                      op="join", targets=[nm])
    # pass: rail with gaps at the up/down columns, raised by two lead screws per wall
    pz = PASS[1]
    rail_gaps = lift_ys["Up"] + lift_ys["Down"]
    for i, (a, b) in enumerate(gaps_split(-340, 1440, rail_gaps)):
        t.box(f"Pass Rail {side} seg{i + 1}", side_rng(side, -165, -145), (a, b), (pz + 130, pz + 150))
    for tag, y in (("Front", -360), ("Back", 1460)):
        t.cyl(f"Pass Lead Screw {side} {tag}", 16, 1760, [side_x(side, -155), y, 40], "Z")
        t.box(f"Pass Nut Block {side} {tag}", side_rng(side, -175, -135), (y - 20, y + 20), (pz + 115, pz + 165))
    t.box(f"Pass Lift Motor {side}", side_rng(side, -176, -134), (-381, -339), (40, 82))
    t.box(f"Screw Sync Belt {side}", side_rng(side, -158, -152), (-360, 1460), (90, 100))
    shuttle("Pass Shuttle", side, PASS[0], pz)
    # top lane: rail with gaps at all three columns
    tz = TOP_Z
    for i, (a, b) in enumerate(gaps_split(-340, 2290, sum(lift_ys.values(), []))):
        t.box(f"Top Rail {side} seg{i + 1}", side_rng(side, -165, -145), (a, b), (tz + 130, tz + 150))
    shuttle("Top Shuttle", side, TOP[0], tz)
    # column hooks under the lift pins of every drone a column is holding
    for col, (y_d, z_d) in (("Up", UP), ("Down", DOWN[0]), ("Down", DOWN[1]), ("Service", FIXIT), ("Service", SPARE)):
        for tag, p in zip(("Front", "Back"), LIFT_PINS):
            t.box(f"{col} Hook {side} {tag} z{int(z_d)}", side_rng(side, -185, -100), (y_d + p - 15, y_d + p + 15),
                  (z_d + 170, z_d + 190))

# cross shafts tie the left and right belts / shuttles to one motor each
for col, ys in lift_ys.items():
    for y in ys:
        t.cyl(f"{col} Sync Shaft y{int(y)}", 12, 1400, [-200, y, BELT_HI], "X")
    t.box(f"{col} Column Motor", (1255, 1297), (ys[0] - 21, ys[0] + 21), (BELT_HI - 21, BELT_HI + 21))
t.cyl("Pass Travel Shaft", 12, 1310, [-155, 1420, PASS[1] + 140], "X")
t.box("Pass Travel Motor", (1170, 1212), (1399, 1441), (PASS[1] + 119, PASS[1] + 161))
t.cyl("Top Travel Shaft", 12, 1310, [-155, 2300, TOP_Z + 140], "X")
t.box("Top Travel Motor", (1170, 1212), (2279, 2321), (TOP_Z + 119, TOP_Z + 161))
for y in (-420, 2350):
    t.box(f"Top Cross Member y{y}", (-255, 1255), (y - 20, y + 20), (2460, 2500))

# pass shuttle camera bars: the cameras ride with the pass, so they see every drone
py, pz = PASS
t.box("Pass Front Camera Bar", (-155, 1155), (py - 300, py - 280), (pz + 150, pz + 170))
t.box("Pass Rear Camera Bar", (-155, 1155), (py + 380, py + 400), (pz + 150, pz + 170))
t.box("Layer Scan Bracket", (490, 510), (py - 300, py - 280), (pz + 20, pz + 150))
t.box("Layer Scan Camera", (420, 580), (py - 275, py - 235), (pz - 20, pz + 20),
      body="Layer Scan Camera (line-scan, reads drum before contact)")
t.box("Part Scan Bracket", (490, 510), (py + 380, py + 400), (pz - 100, pz + 150))
t.box("Part Scan Camera", (420, 580), (py + 350, py + 390), (pz - 140, pz - 100),
      body="Part Scan Camera (line-scan, reads part after contact)")
t.box("ID Camera Bracket", (-25, -15), (py - 300, py - 280), (pz + 45, pz + 150))
t.box("Drone ID Camera", (-35, -5), (py - 285, py - 255), (pz + 15, pz + 45))

# service station: refill coupling, drum scraper, scrap bin, bulk spools
sy, sz = SPARE
t.box("Scrap Catch Bin", (-20, 1020), (sy - 150, sy + 250), (60, 400))
t.box("Scraper Actuator", (480, 520), (sy + 10, sy + 50), (400, 470))
t.box("Scraper Holder", (0, 1000), (sy + 10, sy + 50), (470, sz - R - 8))
t.box("Drum Scraper Blade", (0, 1000), (sy - 10, sy + 50), (sz - R - 8, sz - R - 2))
t.box("Refill Coupling Motor", (1065, 1105), (sy + 225, sy + 265), (sz + 40, sz + 80))
t.box("Refill Coupling Bracket", (1105, 1215), (sy + 235, sy + 255), (sz + 50, sz + 70))
t.box("Bulk Spool Stand", (1255, 1375), (1650, 2400), (0, 150))
for tag, y in (("Build", 1850), ("Support", 2200)):
    t.cyl(f"Bulk Spool {tag}", 300, 90, [1270, y, 300], "X", body=f"Bulk Spool {tag} (refill)")
t.dump("tower.json")

dr = []
for i, (y, z) in enumerate([PASS, UP, TOP, *DOWN, SPARE]):
    p = {"path": "PASSIVE", "translate": [0, y, z], "structure": True}
    if i: p["reuse"] = True
    dr.append({"command": "component.insert_design", "params": p})
dr.append({"command": "component.insert_design", "params": {"path": "FIXIT", "translate": [0, FIXIT[0], FIXIT[1]], "structure": True}})
json.dump({"commands": dr}, open(f"{out}/tower_drones.json", "w"), indent=1)
print("tower", len(t.c), "bbox", [-255, -440, 0], [1375, 2400, 2500])
