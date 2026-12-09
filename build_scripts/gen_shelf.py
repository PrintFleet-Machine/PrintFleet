"""Build shelf with a keyed dowel lock, the shelf drone that places it, and a placement scene.

Run: python gen_shelf.py <out_dir> <tower.json> <shelf.sc> <shelf_drone.sc>
  -> shelf.json, shelf_drone.json, shelf_scene.json, shelf_parts.json, shelf_study.json

Axes as in the tower: X across between the walls, Y front -> back, Z up.
Shelf and shelf drone share the drone's origin (where a drum axis would be). Placing a shelf
whose bed sits under the first-layer pass height, the drone is at world (Y 500, Z 659), so the
bed top (local Z -160) lands at world Z 499 = drum bottom.

Shelf: honeycomb bed panel on two steel box ribs. Each rib hides two dowels: the left one slides
out -X, the right one +X through a yoke on a drive rod (espagnolette). One key socket on the
left margin, outside the 0..1000 print area, turns a worm gearbox -> drive shaft -> lock shaft
-> a pinion in each rib between the left dowel and the drive rod, so both ends throw together.
The worm makes the lock self-holding: load on the dowels cannot back-drive the key.
Wall racks: one 40x40 post per rib per wall, holes every 25 mm.
"""
import json, math, sys

out, tower_json, SHELF_SC, DRONE_SC = sys.argv[1:5]
L = 1000.0
LANE_PINS = (-150.0, 250.0)
LIFT_PINS = (-90.0, 310.0)
PIN_Z, PIN_TIP = 200.0, 130.0

DRONE_Y, PLACE_Z = 500.0, 659.0       # drone origin when the shelf is locked
START_Z = PLACE_Z + 400.0             # where the animation starts (carrying the shelf down)
RIBS = (-100.0, 300.0)                # rib centres (local Y) -> world 400 / 800
RIB_Z = (-240.0, -180.0)              # 60 x 60 x 4 steel box
DOW_Z = -210.0                        # dowel axis (local) -> world 449 when placed
STROKE = 210.0
KEY = (-20.0, 100.0)                  # key socket (local X, Y) -> world Y 600
PIN_X = 215.0                         # lock shaft / pinions
PITCH = 25.0
HOLE_Z0 = (PLACE_Z + DOW_Z) % PITCH + 2 * PITCH   # first rack hole, aligned with the dowels (49)
KEY_TURNS = 2                         # 2 turns of the key throw 210 mm


class Script:
    def __init__(self): self.c = []
    def cmd(self, _id, **p): self.c.append({"command": _id, "params": p})
    def box(self, name, x, y, z, body=None, op="new", targets=None):
        p = dict(name=name, length=x[1] - x[0], width=y[1] - y[0], height=z[1] - z[0],
                 center=[(x[0] + x[1]) / 2, (y[0] + y[1]) / 2, (z[0] + z[1]) / 2], operation=op)
        if op == "new": p["body_name"] = body or name
        if targets: p["targets"] = targets
        self.cmd("solid.box", **p)
    def cyl(self, name, d, h, base, axis, body=None, op="new", targets=None):
        p = dict(name=name, diameter=d, height=h, base=base, axis=axis, operation=op)
        if op == "new": p["body_name"] = body or name
        if targets: p["targets"] = targets
        self.cmd("solid.cylinder", **p)
    def comp(self, name, bodies):
        self.cmd("component.create", name=name, parent="root", activate=False)
        self.cmd("component.move_bodies", bodies=bodies, component=name)
    def joint(self, type_, name, a, b, pt, z, limits=None):
        p = dict(type=type_, name=name, flip=True, quiet=True,
                 a={"occurrence": a, "point": pt, "z": z}, b={"occurrence": b, "point": pt, "z": z})
        if limits: p["limits"] = limits
        self.cmd("joint.create", **p)
    def dump(self, fn): json.dump({"commands": self.c}, open(f"{out}/{fn}", "w"), indent=1)


# ============================== shelf ==============================
s = Script()
body = []
def sb(fn, name, *a, **k):
    fn(name, *a, **k)
    if k.get("op", "new") == "new": body.append(k.get("body") or name)
sb(s.box, "Bed Panel", (-40, L + 40), (-500, 500), (-180, -160), body="Bed Panel (aluminium honeycomb, 20 mm)")
for tag, y in zip(("Front", "Back"), RIBS):
    sb(s.box, f"Rib {tag}", (-40, L + 40), (y - 30, y + 30), RIB_Z, body=f"Rib {tag} (steel box 60x60x4)")
    s.box(f"Rib {tag} Bore", (-41, L + 41), (y - 26, y + 26), (RIB_Z[0] + 4, RIB_Z[1] - 4), op="cut",
          targets=[f"Rib {tag} (steel box 60x60x4)"])
    sb(s.cyl, f"Pinion {tag}", 33, 10, [PIN_X, y + 1, DOW_Z], "Y")
# lift lugs + pins the drone's fingers hook under
for side, (x0, x1), (p0, p1) in (("L", (-30, -10), (-44, -30)), ("R", (L + 10, L + 30), (L + 30, L + 44))):
    for tag, y in (("Front", -200.0), ("Back", 250.0)):
        sb(s.box, f"Lift Lug {side} {tag}", (x0, x1), (y - 15, y + 15), (-160, -115))
        sb(s.cyl, f"Lift Pin {side} {tag}", 16, p1 - p0, [p0, y, -125], "X")
# drive train: key -> worm box -> drive shaft (X) -> corner box -> lock shaft (Y) -> pinions
kx, ky = KEY
sb(s.box, "Key Worm Gearbox", (-40, 0), (ky - 25, ky + 25), (-235, -180), body="Key Worm Gearbox (self-locking)")
sb(s.cyl, "Drive Shaft", 12, PIN_X - 20, [0, ky, DOW_Z], "X")
sb(s.box, "Corner Gearbox", (PIN_X - 20, PIN_X + 20), (ky - 20, ky + 20), (DOW_Z - 20, DOW_Z + 20))
sb(s.cyl, "Lock Shaft", 16, RIBS[1] - RIBS[0] + 60, [PIN_X, RIBS[0] - 30, DOW_Z], "Y")
sb(s.cyl, "Key Bezel", 34, 2, [kx, ky, -160], "Z")
s.comp("Shelf Body", body)

s.cyl("Key Hub", 24, 20, [kx, ky, -160], "Z")
s.box("Key Pointer", (kx - 2, kx + 2), (ky, ky + 14), (-143, -140), op="join", targets=["Key Hub"])
s.cyl("Key Hex Socket", 8.2, 16, [kx, ky, -156], "Z", op="cut", targets=["Key Hub"])
s.comp("Key", ["Key Hub"])

dl, dr = [], []
for tag, y in zip(("Front", "Back"), RIBS):
    s.cyl(f"Dowel L {tag}", 20, 490, [-35, y - 10, DOW_Z], "X"); dl.append(f"Dowel L {tag}")
    s.cyl(f"Dowel R {tag}", 20, 290, [745, y - 10, DOW_Z], "X"); dr.append(f"Dowel R {tag}")
    s.cyl(f"Drive Rod {tag}", 12, 755, [-10, y + 12, DOW_Z], "X"); dr.append(f"Drive Rod {tag}")
    s.box(f"Yoke {tag}", (740, 750), (y - 12, y + 18), (DOW_Z - 6, DOW_Z + 6)); dr.append(f"Yoke {tag}")
s.comp("Dowels L", dl)
s.comp("Dowels R", dr)
s.cmd("occurrence.ground", occurrence="Shelf Body:1", grounded=True)
s.joint("revolute", "Key Turn", "Shelf Body", "Key", [kx, ky, -150], [0, 0, 1])
s.joint("slider", "Dowels L", "Shelf Body", "Dowels L", [0, RIBS[0] - 10, DOW_Z], [-1, 0, 0], [[0, STROKE]])
s.joint("slider", "Dowels R", "Shelf Body", "Dowels R", [L, RIBS[0] - 10, DOW_Z], [1, 0, 0], [[0, STROKE]])
s.dump("shelf.json")

# ============================== shelf drone ==============================
d = Script()
fr = []
def fb(fn, name, *a, **k):
    fn(name, *a, **k)
    if k.get("op", "new") == "new": fr.append(k.get("body") or name)
for side in "LR":
    X = (lambda a, b: (a, b)) if side == "L" else (lambda a, b: (L - b, L - a))
    fb(d.box, f"Pin Bar {side}", X(-63, -47), (-215, 335), (160, 240))
    for kind, ys in (("Lane", LANE_PINS), ("Lift", LIFT_PINS)):
        for tag, y in zip(("Front", "Back"), ys):
            nm = f"{kind} Pin {side} {tag}"
            base = [-PIN_TIP, y, PIN_Z] if side == "L" else [L + 63, y, PIN_Z]
            fb(d.cyl, nm, 20, PIN_TIP - 63, base, "X", body=f"{nm} (seat + power contact)")
    for tag, (y0, y1) in (("Front", (-215, -185)), ("Back", (235, 265))):
        fb(d.box, f"Drop Arm {side} {tag}", X(-63, -47), (y0, y1), (-143, 160))
        fb(d.box, f"Finger {side} {tag}", X(-63, -34), (y0, y1), (-143, -133))
    fb(d.box, f"Post Locator Camera {side}", X(-75, -63), (-20, 20), (175, 225))
    fb(d.cyl, f"Fiducial Dot {side}", 12, 2, [-65 if side == "L" else L + 63, 60, 220], "X")
for tag, (y0, y1) in (("Front", (-60, -30)), ("Back", (ky - 15, ky + 15))):
    fb(d.box, f"Cross Tube {tag}", (-47, L + 47), (y0, y1), (170, 230))
fb(d.box, "Drone Controller", (400, 600), (-25, 80), (175, 225), body="Controller + battery")
fb(d.box, "Driver Guide Rail", (-50, -42), (ky - 8, ky + 8), (-40, 170))
fb(d.box, "Drone ID Tag", (-63, -47), (-217, -215), (170, 230), body="Drone ID Tag (ArUco)")
d.comp("Drone Frame", fr)
d.box("Driver Motor", (kx - 20, kx + 20), (ky - 20, ky + 20), (90, 170))
d.box("Driver Carriage", (-42, kx - 20), (ky - 10, ky + 10), (120, 160))
d.comp("Bit Driver", ["Driver Motor", "Driver Carriage"])
d.cyl("Hex Bit", 8, 120, [kx, ky, -30], "Z", body="Hex Bit (8 mm)")
d.box("Bit Flag", (kx, kx + 14), (ky - 1.5, ky + 1.5), (60, 80), op="join", targets=["Hex Bit (8 mm)"])
d.comp("Bit", ["Hex Bit (8 mm)"])
d.cmd("occurrence.ground", occurrence="Drone Frame:1", grounded=True)
d.joint("slider", "Bit Plunge", "Drone Frame", "Bit Driver", [kx, ky, 90], [0, 0, -1], [[0, 120]])
d.joint("revolute", "Bit Turn", "Bit Driver", "Bit", [kx, ky, 0], [0, 0, 1])
d.dump("shelf_drone.json")

# ============================== scene ==============================
drop = ("Hook", "Camera", "Scan", "Build Shelf", "Shelf Leg", "Support Material", "Part Pocket",
        "Printed Part", "Scrap", "Scraper")
cmds = json.load(open(tower_json))["commands"]
keep = [c for c in cmds if not any(k in c["params"].get("name", "") for k in drop)]
def bodies_of(prefixes):
    return [c["params"]["body_name"] for c in keep if c["params"].get("operation") == "new"
            and c["params"].get("name", "").startswith(prefixes)]
carriage = bodies_of(("Pass Rail", "Pass Nut Block"))
shuttle = bodies_of(("Pass Shuttle",))
sc = Script(); sc.c = keep
# shelf racks: a post under each rib's dowels on both walls, holes every 25 mm
n_holes = int((2440 - HOLE_Z0) // PITCH) + 1
for side, (x0, x1), hx in (("L", (-255, -215), -260), ("R", (L + 215, L + 255), L + 210)):
    for tag, y in zip(("Front", "Back"), RIBS):
        yw = DRONE_Y + y - 10
        nm = f"Shelf Rack Post {side} {tag}"
        sc.box(nm, (x0, x1), (yw - 20, yw + 20), (40, 2460))
        sc.cyl(f"{nm} Hole", 21, 50, [hx, yw, HOLE_Z0], "X", op="cut", targets=[nm])
        sc.cmd("solid.pattern.rectangular", name=f"{nm} Holes", features=[f"{nm} Hole"],
               dir1=[0, 0, 1], count1=n_holes, spacing1=PITCH)
sc.comp("Pass Carriage", carriage)
sc.comp("Pass Shuttle", shuttle)
sc.dump("shelf_scene.json")

parts = [{"command": "component.insert_design", "params": {"path": p, "translate": [0, DRONE_Y, START_Z],
          "structure": True, "flexible": True}} for p in (SHELF_SC, DRONE_SC)]
json.dump({"commands": parts}, open(f"{out}/shelf_parts.json", "w"), indent=1)

# ============================== study ==============================
SHELF, DRONE = "Shelf v1:1", "Shelf Drone v1:1"
st = Script()
for o in (SHELF, DRONE, "Pass Carriage:1"):
    st.cmd("occurrence.ground", occurrence=o, grounded=False)
for nm, occ, y, z in (("Shelf Travel", SHELF, DRONE_Y, START_Z), ("Drone Travel", DRONE, DRONE_Y, START_Z),
                      ("Pass Travel", "Pass Carriage:1", DRONE_Y, PLACE_Z),
                      ("Shuttle Travel", "Pass Shuttle:1", DRONE_Y, PLACE_Z)):
    f_ = {"origin": [500, y, z], "z": [1, 0, 0], "x": [0, 1, 0]}
    st.cmd("joint.create", type="planar", name=nm, flip=True, quiet=True,
           limits=[[-5000, 5000], [-3000, 3000], [0, 0]],
           a={"occurrence": 0, "frame": f_}, b={"occurrence": occ, "frame": f_})

FR = 120
def ease(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
def seg(f, a, b, v0, v1):
    return v0 + (v1 - v0) * ease((f - a) / (b - a))
# phases (frames): descend 0-30, plunge 30-40, turn 42-72, lift bit 74-82, drop 84-90, back off 92-108, rise 108-119
def drone_z(f):
    if f <= 30: return seg(f, 0, 30, 0, -400)
    if f <= 90: return seg(f, 84, 90, -400, -410)
    return seg(f, 108, 119, -410, -110)
def drone_y(f): return seg(f, 92, 108, 0, -500)
def pass_z(f):           # the pass carriage starts 400 up and lowers the drone onto the racks
    return (drone_z(f) if f <= 90 else -410) + 400
def shelf_z(f): return seg(f, 0, 30, 0, -400)
def plunge(f): return seg(f, 30, 40, 0, 120) if f <= 60 else seg(f, 74, 82, 120, 0)
def turn(f): return seg(f, 42, 72, 0, 360 * KEY_TURNS)
def throw(f): return seg(f, 42, 72, 0, STROKE)

def track(fn): return [[f, round(fn(f), 3)] for f in range(FR)]
keys = [
    {"joint": "Shelf Travel", "index": 1, "points": track(shelf_z)},
    {"joint": "Drone Travel", "index": 0, "points": track(drone_y)},
    {"joint": "Drone Travel", "index": 1, "points": track(drone_z)},
    {"joint": "Pass Travel", "index": 1, "points": track(pass_z)},
    {"joint": "Shuttle Travel", "index": 0, "points": track(drone_y)},
    {"joint": "Shuttle Travel", "index": 1, "points": track(pass_z)},
    {"joint": "Bit Plunge", "points": track(plunge)},
    {"joint": "Bit Turn", "points": track(turn)},
    {"joint": "Key Turn", "points": track(turn)},
    {"joint": "Dowels L", "points": track(throw)},
    {"joint": "Dowels R", "points": track(throw)},
]
st.cmd("motion.study", name="Shelf Placement", steps=FR - 1, keys=keys)
st.dump("shelf_study.json")
print("shelf", len(s.c), "drone", len(d.c), "scene", len(sc.c), "holes/post", n_holes, "first hole", HOLE_Z0,
      "carriage", len(carriage), "shuttle", len(shuttle))
