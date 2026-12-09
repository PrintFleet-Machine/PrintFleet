"""Shelf v2: light shelf that hangs right under the shelf drone and clamps itself to wall blades.

Run: python gen_shelf2.py <out_dir> <tower.json> <shelf.sc> <shelf_drone.sc>
  -> shelf2.json, shelf_drone2.json, shelf_scene2.json, shelf_parts2.json, shelf_study2.json

Axes as in the tower: X across between the walls, Y front -> back, Z up. Shelf and drone share the
drone's origin; placed at world (Y 500, Z 659).

Shelf (~4 kg): 8 mm carbon-skin honeycomb bed on two 80 x 30 carbon box beams. At each beam end a
spring-applied caliper: springs push it 40 mm out over a vertical steel blade on the wall and squeeze
it (brake pads, toggle at the end of stroke). A push button on the beam top, just inside the drone's
pin bar, pulls it back through a rod inside the beam. No key, no turning: the drone holds the
buttons down while it carries the shelf, lets go at the height it wants, and the shelf grips the blades.
Wall blades: one 40 x 40 upright + 20 x 12 steel blade per beam per wall (world Y 200 / 800). They
also give the pass carriage a vertical guide.
"""
import json, sys

out, tower_json, SHELF_SC, DRONE_SC = sys.argv[1:5]
L = 1000.0
LANE_PINS = (-150.0, 250.0)
LIFT_PINS = (-90.0, 310.0)
PIN_Z, PIN_TIP = 200.0, 130.0

DRONE_Y, PLACE_Z = 500.0, 659.0
START_Z = PLACE_Z + 400.0
BEAMS = (-300.0, 300.0)               # beam centres (local Y) -> world 200 / 800
BEAM_Z = (52.0, 132.0)                # 80 tall
BED_Z = (132.0, 140.0)                # bed top 60 mm under the pin axis
CAL_Z = (64.0, 120.0)
STROKE = 40.0                         # caliper throw
BTN_X, BTN_DOWN = -55.0, 10.0         # release buttons, under the drone's pin bar
PL_UP = 20.0                          # plunger lift clear of the buttons
DROP, SLIDE, RISE = 15.0, 60.0, 100.0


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

def X(side, a, b):
    return (a, b) if side == "L" else (L - b, L - a)


# ============================== shelf ==============================
s = Script()
body = []
def sb(fn, name, *a, **k):
    fn(name, *a, **k)
    if k.get("op", "new") == "new": body.append(k.get("body") or name)
sb(s.box, "Bed Panel", (-40, L + 40), (-500, 500), BED_Z, body="Bed Panel (8 mm carbon-skin honeycomb)")
cal = {"L": [], "R": []}; btn = []
for tag, y in zip(("Front", "Back"), BEAMS):
    sb(s.box, f"Beam {tag}", (-121, L + 121), (y - 15, y + 15), BEAM_Z, body=f"Beam {tag} (carbon box 80x30x2)")
    for side in "LR":
        sb(s.box, f"Caliper Guide {side} {tag}", X(side, -125, -105), (y - 20, y + 20), (CAL_Z[0] - 4, CAL_Z[1] + 4))
        # caliper in the engaged position: jaws straddle the blade (blade at x -215..-195, y +-6)
        nm = f"Caliper {side} {tag}"
        s.box(f"{nm} Bridge", X(side, -185, -167), (y - 20, y + 20), CAL_Z); cal[side].append(f"{nm} Bridge")
        s.box(f"{nm} Jaw Front", X(side, -213, -185), (y - 20, y - 8), CAL_Z, op="join", targets=[f"{nm} Bridge"])
        s.box(f"{nm} Jaw Back", X(side, -213, -185), (y + 8, y + 20), CAL_Z, op="join", targets=[f"{nm} Bridge"])
        s.cyl(f"{nm} Rod", 16, 80, [-171 if side == "L" else L + 171, y, sum(CAL_Z) / 2],
              "X" if side == "L" else [-1, 0, 0], op="join", targets=[f"{nm} Bridge"])
        for jt, (y0, y1) in (("Front", (y - 8, y - 6)), ("Back", (y + 6, y + 8))):
            s.box(f"{nm} Pad {jt}", X(side, -211, -197), (y0, y1), (CAL_Z[0] + 4, CAL_Z[1] - 4),
                  body=f"{nm} Pad {jt} (brake lining)"); cal[side].append(f"{nm} Pad {jt} (brake lining)")
        bx = BTN_X if side == "L" else L - BTN_X
        s.cyl(f"Release Button {side} {tag}", 12, 15, [bx, y, BEAM_Z[1]], "Z"); btn.append(f"Release Button {side} {tag}")
# lift lands under each beam where the drone's fingers sit (wear strips)
for side in "LR":
    for tag, y in zip(("Front", "Back"), BEAMS):
        sb(s.box, f"Lift Land {side} {tag}", X(side, -66, -44), (y - 15, y + 15), (BEAM_Z[0] - 2, BEAM_Z[0]))
s.comp("Shelf Body", body)
s.comp("Calipers L", cal["L"])
s.comp("Calipers R", cal["R"])
s.comp("Release Buttons", btn)
s.cmd("occurrence.ground", occurrence="Shelf Body:1", grounded=True)
s.joint("slider", "Calipers L", "Shelf Body", "Calipers L", [-150, BEAMS[0], 100], [1, 0, 0], [[0, STROKE]])
s.joint("slider", "Calipers R", "Shelf Body", "Calipers R", [L + 150, BEAMS[0], 100], [-1, 0, 0], [[0, STROKE]])
s.joint("slider", "Release Buttons", "Shelf Body", "Release Buttons", [BTN_X, BEAMS[0], 140], [0, 0, -1], [[0, BTN_DOWN]])
s.dump("shelf2.json")

# ============================== shelf drone ==============================
d = Script()
fr = []
def fb(fn, name, *a, **k):
    fn(name, *a, **k)
    if k.get("op", "new") == "new": fr.append(k.get("body") or name)
pl = []
for side in "LR":
    fb(d.box, f"Pin Bar {side}", X(side, -63, -47), (-335, 335), (160, 240))
    for kind, ys in (("Lane", LANE_PINS), ("Lift", LIFT_PINS)):
        for tag, y in zip(("Front", "Back"), ys):
            nm = f"{kind} Pin {side} {tag}"
            base = [-PIN_TIP, y, PIN_Z] if side == "L" else [L + 63, y, PIN_Z]
            fb(d.cyl, nm, 20, PIN_TIP - 63, base, "X", body=f"{nm} (seat + power contact)")
    # lift hooks: vertical drop in front of each beam, finger under it
    for tag, (vy, fy) in (("Front", ((-335, -320), (-335, -285))), ("Back", ((265, 280), (265, 315)))):
        fb(d.box, f"Hook {side} {tag}", X(side, -63, -47), vy, (37, 160))
        fb(d.box, f"Hook Finger {side} {tag}", X(side, -63, -47), fy, (37, 52))
    for tag, y in zip(("Front", "Back"), BEAMS):
        fb(d.box, f"Release Solenoid {side} {tag}", X(side, -47, -35), (y - 15, y + 15), (170, 230))
        px = BTN_X if side == "L" else L - BTN_X
        d.cyl(f"Release Plunger {side} {tag}", 10, 40, [px, y, 147], "Z"); pl.append(f"Release Plunger {side} {tag}")
    fb(d.box, f"Blade Camera {side}", X(side, -75, -63), (-20, 20), (175, 225))
    fb(d.cyl, f"Fiducial Dot {side}", 12, 2, [-65 if side == "L" else L + 63, 60, 220], "X")
for tag, (y0, y1) in (("Front", (-240, -210)), ("Back", (210, 240))):
    fb(d.box, f"Cross Tube {tag}", (-47, L + 47), (y0, y1), (170, 230))
fb(d.box, "Drone Controller", (400, 600), (-25, 80), (175, 225), body="Controller + battery")
fb(d.box, "Drone ID Tag", (-63, -47), (-337, -335), (170, 230), body="Drone ID Tag (ArUco)")
d.comp("Drone Frame", fr)
d.comp("Release Plungers", pl)
d.cmd("occurrence.ground", occurrence="Drone Frame:1", grounded=True)
d.joint("slider", "Release Plungers", "Drone Frame", "Release Plungers", [BTN_X, BEAMS[0], 160], [0, 0, 1], [[-BTN_DOWN, PL_UP]])
d.dump("shelf_drone2.json")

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
for side in "LR":
    for tag, y in zip(("Front", "Back"), BEAMS):
        yw = DRONE_Y + y
        nm = f"Shelf Upright {side} {tag}"
        sc.box(nm, X(side, -255, -215), (yw - 20, yw + 20), (40, 2460))
        sc.box(f"Shelf Blade {side} {tag}", X(side, -215, -195), (yw - 6, yw + 6), (40, 2460),
               body=f"Shelf Blade {side} {tag} (ground steel)")
sc.comp("Pass Carriage", carriage)
sc.comp("Pass Shuttle", shuttle)
sc.dump("shelf_scene2.json")

parts = [{"command": "component.insert_design", "params": {"path": p, "translate": [0, DRONE_Y, START_Z],
          "structure": True, "flexible": True}} for p in (SHELF_SC, DRONE_SC)]
json.dump({"commands": parts}, open(f"{out}/shelf_parts2.json", "w"), indent=1)

# ============================== study ==============================
SHELF, DRONE = "Shelf v2:1", "Shelf Drone v2:1"
st = Script()
for o in (SHELF, DRONE, "Pass Carriage:1"):
    st.cmd("occurrence.ground", occurrence=o, grounded=False)
for nm, occ, z in (("Shelf Travel", SHELF, START_Z), ("Drone Travel", DRONE, START_Z),
                   ("Pass Travel", "Pass Carriage:1", PLACE_Z), ("Shuttle Travel", "Pass Shuttle:1", PLACE_Z)):
    f_ = {"origin": [500, DRONE_Y, z], "z": [1, 0, 0], "x": [0, 1, 0]}
    st.cmd("joint.create", type="planar", name=nm, flip=True, quiet=True,
           limits=[[-5000, 5000], [-3000, 3000], [0, 0]],
           a={"occurrence": 0, "frame": f_}, b={"occurrence": occ, "frame": f_})

FR = 116
def ease(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
def seg(f, a, b, v0, v1): return v0 + (v1 - v0) * ease((f - a) / (b - a))
# frames: descend 0-30 | let go 32-40, calipers out 34-46 | drop 50-56 | slide out 58-66 | rise 68-76
#         | ride to the up column 78-96 | up the column 98-115
def drone_z(f):
    if f <= 30: return seg(f, 0, 30, 0, -400)
    if f <= 56: return seg(f, 50, 56, -400, -400 - DROP)
    if f <= 76: return seg(f, 68, 76, -400 - DROP, -400 - DROP + RISE)
    return seg(f, 98, 115, -400 - DROP + RISE, -400 - DROP + RISE + 300)
def drone_y(f):
    if f <= 66: return seg(f, 58, 66, 0, -SLIDE)
    return seg(f, 78, 96, -SLIDE, -500)
def pass_z(f):          # the pass carries the drone until it reaches the up column, then stays
    return (drone_z(min(f, 97))) + 400
def shelf_z(f): return seg(f, 0, 30, 0, -400)
def plunger(f): return seg(f, 32, 40, -BTN_DOWN, PL_UP)
def buttons(f): return seg(f, 32, 38, BTN_DOWN, 0)
def calipers(f): return seg(f, 34, 46, STROKE, 0)

def track(fn): return [[f, round(fn(f), 3)] for f in range(FR)]
keys = [
    {"joint": "Shelf Travel", "index": 1, "points": track(shelf_z)},
    {"joint": "Drone Travel", "index": 0, "points": track(drone_y)},
    {"joint": "Drone Travel", "index": 1, "points": track(drone_z)},
    {"joint": "Pass Travel", "index": 1, "points": track(pass_z)},
    {"joint": "Shuttle Travel", "index": 0, "points": track(lambda f: drone_y(min(f, 97)))},
    {"joint": "Shuttle Travel", "index": 1, "points": track(pass_z)},
    {"joint": "Release Plungers", "points": track(plunger)},
    {"joint": "Release Buttons", "points": track(buttons)},
    {"joint": "Calipers L", "points": track(calipers)},
    {"joint": "Calipers R", "points": track(calipers)},
]
st.cmd("motion.study", name="Shelf Placement", steps=FR - 1, keys=keys)
st.dump("shelf_study2.json")

# rough mass (kg): composite bed 1.6 kg/m2, carbon beam 0.53 kg/m, aluminium caliper ~0.12 each
mass = dict(bed=1.08 * 1.0 * 1.6, beams=2 * (L + 242) / 1000 * 0.68, calipers=4 * 0.12, guides_buttons=0.25)
print("shelf", len(s.c), "drone", len(d.c), "scene", len(sc.c), "carriage", len(carriage), "shuttle", len(shuttle),
      "mass", {k: round(v, 2) for k, v in mass.items()}, "total", round(sum(mass.values()), 2))
