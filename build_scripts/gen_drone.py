"""Generate SolidCraft command scripts for the 1 m offset-print drone and fleet.

Run: python gen_drone.py <out_dir>
Writes drone.json (built in a fresh design, then saved by the caller) and fleet.json.
Drone frame: X along the drum (0..L), drum axis on Y=0, Z=0.
"""
import json, math, sys

out = sys.argv[1]
L = 1000.0                     # drum length (print width)
R = 500.0 / math.pi            # drum radius: 1 m circumference
GX_L, GX_R = -345.0, L + 65.0  # lift gear centres (left/right)
GZ = -100.0                    # lift gear centre height
MIRROR_X = (GX_L + GX_R) / 2   # 360: symmetry plane between the walls
S40 = math.sin(math.radians(40)); C40 = math.cos(math.radians(40))

c = []
def cmd(_id, **p): c.append({"command": _id, "params": p})
def box(name, size, center, body=None, op="new", targets=None):
    p = dict(name=name, length=size[0], width=size[1], height=size[2], center=center, operation=op)
    if body: p["body_name"] = body
    if targets: p["targets"] = targets
    cmd("solid.box", **p)
def cyl(name, d, h, base, axis, body=None, op="new", targets=None):
    p = dict(name=name, diameter=d, height=h, base=base, axis=axis, operation=op)
    if body: p["body_name"] = body
    if targets: p["targets"] = targets
    cmd("solid.cylinder", **p)

# ---- parameters (documented) ----
cmd("parameters.add", name="DrumL", expression=f"{L} mm", comment="Drum length = print width (1 m)")
cmd("parameters.add", name="DrumCirc", expression="1000 mm", comment="Drum circumference (1 m)")

# ---- drum (rotates) ----
cyl("Drum", 2 * R, L, [0, 0, 0], "X", body="Drum")
cyl("Drum Bore", 2 * R - 6, L - 10, [5, 0, 0], "X", op="cut", targets=["Drum"])
box("Fiducial Stripe", [L, 12, 1.5], [L / 2, 0, R + 0.45], op="join", targets=["Drum"])
cmd("solid.pattern.circular", name="Fiducial Stripes", features=["Fiducial Stripe"],
    axis={"origin": [0, 0, 0], "dir": [1, 0, 0]}, count=3)

# ---- frame ----
box("Electronics", [600, 160, 120], [L / 2, 0, -30], body="Electronics (batteries, controller, heater driver)")
cyl("Drum Axle", 25, L + 80, [-40, 0, 0], "X", body="Drum Axle")
for side, y in (("Back", 130), ("Front", -130)):
    box(f"L Rail {side}", [360, 20, 40], [-190, y, 0], body=f"L Rail {side}")
    box(f"R Rail {side}", [80, 20, 40], [L + 50, y, 0], body=f"R Rail {side}")
for nm, x in (("L End Cross", -360), ("L Drum Cross", -20), ("R Drum Cross", L + 20), ("R End Cross", L + 80)):
    box(nm, [20, 280, 40], [x, 0, 0], body=nm)
post_h = R + 65
box("Gantry Post L", [30, 30, post_h], [-25, 0, 20 + post_h / 2], body="Gantry Post L")
box("Gantry Post R", [30, 30, post_h], [L + 25, 0, 20 + post_h / 2], body="Gantry Post R")
box("X Crossbeam", [L + 80, 30, 30], [L / 2, 0, R + 70], body="X Crossbeam")
cyl("Filament Guide Pulley", 30, 12, [-25, -6, R + 100], "Y", body="Filament Guide Pulley")

# ---- build print head (slides in X) ----
box("Printhead Carriage", [50, 60, 70], [L / 2, 0, R + 70], body="Printhead Carriage")
cyl("Part Fan", 36, 8, [L / 2, -30, R + 60], [0, -1, 0], body="Part Fan")
box("Heater Block", [24, 24, 12], [L / 2, 0, R + 29], body="Heater Block")
cyl("Nozzle", 6, 19, [L / 2, 0, R + 4], "Z", body="Nozzle")
cyl("Filament Inlet", 10, 15, [L / 2, 0, R + 105], "Z", body="Filament Inlet")

# ---- support print head: same gantry turned 40 deg toward the front ----
head = ["Printhead Carriage", "Part Fan", "Heater Block", "Nozzle", "Filament Inlet"]
gantry = ["Gantry Post L", "Gantry Post R", "X Crossbeam", "Filament Guide Pulley"]
cmd("solid.move", name="Support Head Gantry", bodies=gantry + head, axis=[1, 0, 0],
    origin=[0, 0, 0], angle="40 deg", copy=True)
for b in gantry + head:
    cmd("body.rename", body=f"{b} (2)", name=f"Support {b}")

# ---- two mini spools: build (back) and support (front) ----
for tag, y0 in (("Build", 10), ("Support", -80)):
    cyl(f"{tag} Spool Flange A", 240, 5, [-190, y0, 0], "Y", body=f"{tag} Spool Flange A")
    cyl(f"{tag} Filament", 200, 60, [-190, y0 + 5, 0], "Y", body=f"{tag} Filament (mini spool)")
    cyl(f"{tag} Spool Flange B", 240, 5, [-190, y0 + 65, 0], "Y", body=f"{tag} Spool Flange B")
cyl("Spool Axle", 10, 240, [-190, -120, 0], "Y", body="Spool Axle")

# ---- heated lead roller on the leading (front, -Y) side: presses the previous
# drone's layer just before this drum lays the next one, so each drone makes one pass ----
rz = -R + 40
cyl("Heated Lead Roller", 80, L, [0, -166, rz], "X", body="Heated Lead Roller")
cyl("Lead Roller Axle", 14, L + 60, [-30, -166, rz], "X", body="Lead Roller Axle")
box("Front Hanger L", [20, 145, 105], [-20, -192.5, -72.5], body="Front Hanger L")
box("Front Hanger R", [20, 145, 105], [L + 20, -192.5, -72.5], body="Front Hanger R")

# ---- lift gear corner (left-back), then mirrors ----
cyl("Lift Gear", 66, 20, [GX_L, 146, GZ], "Y", body="Lift Gear")
box("Gear Tooth", [9, 20, 11], [GX_L, 156, GZ + 37.5], op="join", targets=["Lift Gear"])
cmd("solid.pattern.circular", name="Gear Teeth", features=["Gear Tooth"],
    axis={"origin": [GX_L, 0, GZ], "dir": [0, 1, 0]}, count=12)
box("Gear Bracket", [50, 6, 140], [GX_L, 143, -50], body="Gear Bracket")
box("Lift Stepper", [42, 42, 42], [GX_L, 119, GZ], body="Lift Stepper")
cyl("Travel Wheel", 50, 20, [-355, 0, -60], "Z", body="Travel Wheel")
cyl("Travel Wheel Shaft", 8, 122, [-355, 0, -60], "Z", body="Travel Wheel Shaft")
box("Travel Stepper", [42, 42, 42], [-355, 0, 41], body="Travel Stepper")
corner = ["Lift Gear", "Gear Bracket", "Lift Stepper"]
cmd("solid.mirror", name="Mirror Lift Corner Front", bodies=corner, plane="XZ")
cmd("solid.mirror", name="Mirror Drive To Right End",
    bodies=corner + [f"{b} (2)" for b in corner] + ["Travel Wheel", "Travel Wheel Shaft", "Travel Stepper"],
    plane={"origin": [MIRROR_X, 0, 0], "normal": [1, 0, 0]})
ren = {"Lift Gear": "Lift Gear LB", "Lift Gear (2)": "Lift Gear LF", "Lift Gear (3)": "Lift Gear RB",
       "Lift Gear (2) (2)": "Lift Gear RF", "Gear Bracket": "Gear Bracket LB", "Gear Bracket (2)": "Gear Bracket LF",
       "Gear Bracket (3)": "Gear Bracket RB", "Gear Bracket (2) (2)": "Gear Bracket RF",
       "Lift Stepper": "Lift Stepper LB", "Lift Stepper (2)": "Lift Stepper LF", "Lift Stepper (3)": "Lift Stepper RB",
       "Lift Stepper (2) (2)": "Lift Stepper RF", "Travel Wheel": "Travel Wheel L", "Travel Wheel (2)": "Travel Wheel R",
       "Travel Wheel Shaft": "Travel Wheel Shaft L", "Travel Wheel Shaft (2)": "Travel Wheel Shaft R",
       "Travel Stepper": "Travel Stepper L", "Travel Stepper (2)": "Travel Stepper R"}
for a, b in ren.items():
    cmd("body.rename", body=a, name=b)

# ---- registration and sensing ----
# two down-looking cameras just ahead of the transfer line read the last layer's marks
# cameras ride ahead of the lead roller, on the same front hangers
box("Camera Bar", [L + 60, 20, 20], [L / 2, -255, -110], body="Camera Bar")
for tag, x in (("L", 60), ("R", L - 60)):
    box(f"Layer Camera {tag}", [30, 30, 30], [x, -255, -135], body=f"Layer Registration Camera {tag}")
    cyl(f"Camera Lens {tag}", 12, 6, [x, -255, -150], [0, 0, -1], body=f"Camera Lens {tag}")
# load cells at the drum axle ends: transfer by pressure, not by absolute height
box("Load Cell L", [25, 40, 30], [-42.5, 0, 0], body="Drum Load Cell L")
box("Load Cell R", [25, 40, 30], [L + 42.5, 0, 0], body="Drum Load Cell R")
# short side-shift actuator: the drone cannot move sideways between the walls
box("Drum Shift Actuator", [40, 30, 30], [L + 50, 60, 0], body="Drum Side-Shift Actuator")
# readers for the absolute position code printed into the wall tiles
box("Wall Code Reader L", [8, 30, 20], [-374, 55, 0], body="Wall Code Reader L")
box("Wall Code Reader R", [8, 30, 20], [L + 94, 55, 0], body="Wall Code Reader R")
sensing = ["Camera Bar",
           "Layer Registration Camera L", "Layer Registration Camera R", "Camera Lens L", "Camera Lens R",
           "Drum Load Cell L", "Drum Load Cell R", "Drum Side-Shift Actuator",
           "Wall Code Reader L", "Wall Code Reader R"]

# ---- components (Frame first so it is the grounded one) ----
moving = {
    "Drum": ["Drum"],
    "Build Head": head,
    "Support Head": [f"Support {b}" for b in head],
    "Gear LB": ["Lift Gear LB"], "Gear LF": ["Lift Gear LF"],
    "Gear RB": ["Lift Gear RB"], "Gear RF": ["Lift Gear RF"],
}
frame_bodies = [
    "Electronics (batteries, controller, heater driver)", "Drum Axle",
    "L Rail Back", "L Rail Front", "R Rail Back", "R Rail Front",
    "L End Cross", "L Drum Cross", "R Drum Cross", "R End Cross",
    *gantry, *[f"Support {b}" for b in gantry],
    *[f"{t} {p}" for t in ("Build", "Support") for p in ("Spool Flange A", "Spool Flange B")],
    "Build Filament (mini spool)", "Support Filament (mini spool)", "Spool Axle",
    "Heated Lead Roller", "Lead Roller Axle", "Front Hanger L", "Front Hanger R",
    *[f"{k} {s}" for k in ("Gear Bracket", "Lift Stepper") for s in ("LB", "LF", "RB", "RF")],
    "Travel Wheel L", "Travel Wheel R", "Travel Wheel Shaft L", "Travel Wheel Shaft R",
    "Travel Stepper L", "Travel Stepper R", *sensing,
]
cmd("component.create", name="Frame", parent="root", activate=False)
cmd("component.move_bodies", bodies=frame_bodies, component="Frame")
for comp, bodies in moving.items():
    cmd("component.create", name=comp, parent="root", activate=False)
    cmd("component.move_bodies", bodies=bodies, component=comp)
cmd("occurrence.ground", occurrence="Frame:1", grounded=True)

# ---- joints ----
def joint(type_, name, comp, pt, z, limits=None):
    p = dict(type=type_, name=name, flip=True, quiet=True,
             a={"occurrence": "Frame", "point": pt, "z": z},
             b={"occurrence": comp, "point": pt, "z": z})
    if limits: p["limits"] = limits
    cmd("joint.create", **p)
joint("revolute", "Drum Spin", "Drum", [0, 0, 0], [1, 0, 0])
joint("slider", "Build Head X", "Build Head", [L / 2, 0, R + 70], [1, 0, 0], [[-470, 470]])
joint("slider", "Support Head X", "Support Head", [L / 2, -(R + 70) * S40, (R + 70) * C40], [1, 0, 0], [[-470, 470]])
for g, (x, y) in {"Gear LB": (GX_L, 156), "Gear LF": (GX_L, -156), "Gear RB": (GX_R, 156), "Gear RF": (GX_R, -156)}.items():
    joint("revolute", g, g, [x, y, GZ], [0, 1, 0])
# left and right gears climb opposite walls, so they turn opposite ways
cmd("joint.motion_link", a="Gear LB", b="Gear LF", ratio=1)
cmd("joint.motion_link", a="Gear LB", b="Gear RB", ratio=-1)
cmd("joint.motion_link", a="Gear LB", b="Gear RF", ratio=-1)

json.dump({"commands": c}, open(f"{out}/drone.json", "w"), indent=1)
bbox = {"min": [GX_L - 43, -270, -R], "max": [GX_R + 43, 166, R + 120]}
print("drone steps", len(c), "bbox", json.dumps(bbox))
