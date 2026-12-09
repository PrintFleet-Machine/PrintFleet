"""Conveyor tower v3: open steel frame, walk-through service bay, lifts + power-and-free top track.

Run: python gen_tower3.py <out_dir>
  -> drone3.json, fixit3.json, tower3.json, tower3_drones.json (paths PASSIVE3 / FIXIT3 / SHELF2 to replace)

Axes as before: X across (drum 0..1000), Y front -> back, Z up. A drone's origin is its drum axis.

What changed from v2 (gen_conveyor.py):
- No walls. A welded 50 mm steel-tube frame: uprights per side, top longitudinals, top cross members
  at every upright, X-braces at the bench end and the back, knee braces at the walkway portal.
- Walk-through bay (Y -1450..-450) between the build bay and the service bench: no floor members,
  2.1 m clear under a catch mesh. The operator sits facing the bench with the print behind them.
- Loop = 3 lifts (exit, entry, service) + an open-top roller track at the top. A power chain with dogs
  pushes drones from the exit lift to the entry lift (power-and-free: drones queue on the track while
  the chain keeps running). A belt shuttle takes a drone over the walkway to the service lift.
- Pass: the drone is set down by the entry lift into a pass carriage (V-blocks under the lift pins,
  hold-down latches over them, so the nip can't lift it). The carriage runs on a captured steel
  C-channel rail on each side. The rail is moved up only every ~80 mm of print (2 lead screws per side)
  and then braked onto the frame blades at Y 200 / 800, so under load it spans <= 650 mm.
- Drone v3: lane pins carry track rollers; a pusher lug for the chain dogs; cross tubes; LFP battery;
  the drum, heads, gantries and nip heater ride on a 100 mm Z stage (two screws, two load cells,
  two laser height sensors). The drum is driven by a hub motor inside it.
- Power: drones run on their battery and top up at charge contacts at the queue stops, in the pass
  carriage and at the service lift. The nip heater gets its 14-16 kW through a docking coupler that only
  mates while the drone is latched in the pass carriage (switched on after mating, never sliding).
"""
import json, math, sys

out = sys.argv[1]
L = 1000.0
R = 500.0 / math.pi
LANE_PINS = (-150.0, 250.0)
LIFT_PINS = (-90.0, 310.0)
PIN_Z = 200.0
PIN_TIP = 130.0


class Script:
    def __init__(self): self.c = []
    def cmd(self, _id, **p): self.c.append({"command": _id, "params": p})
    def box(self, name, x, y, z, body=None, op="new", targets=None):
        p = dict(name=name, length=x[1] - x[0], width=y[1] - y[0], height=z[1] - z[0],
                 center=[(x[0] + x[1]) / 2, (y[0] + y[1]) / 2, (z[0] + z[1]) / 2], operation=op)
        if op == "new": p["body_name"] = body or name
        if targets: p["targets"] = targets
        self.cmd("solid.box", **p)
        return body or name
    def cyl(self, name, d, h, base, axis, body=None, op="new", targets=None):
        p = dict(name=name, diameter=d, height=h, base=base, axis=axis, operation=op)
        if op == "new": p["body_name"] = body or name
        if targets: p["targets"] = targets
        self.cmd("solid.cylinder", **p)
        return body or name
    def rod(self, name, d, a, b, body=None):
        v = [b[i] - a[i] for i in range(3)]
        n = math.sqrt(sum(x * x for x in v))
        return self.cyl(name, d, n, list(a), [x / n for x in v], body=body)
    def dump(self, fn): json.dump({"commands": self.c}, open(f"{out}/{fn}", "w"), indent=1)


def sx(side, x): return x if side == "L" else L - x
def sr(side, x0, x1):
    a, b = sx(side, x0), sx(side, x1)
    return (min(a, b), max(a, b))


BAR_Z = (160.0, 240.0)
ROLLER = (-128.0, -106.0)      # lane roller (track wheel) on each lane pin, d40
LUG = ((-95.0, -63.0), (20.0, 40.0), (240.0, 280.0))
COUPLER = ((-95.0, -63.0), (100.0, 140.0), (172.0, 198.0))


def frame3(s, hangers=()):
    """Shared v3 drone frame: pin bars, pins + rollers, cross tubes, pusher lugs, coupler, battery."""
    names = []
    for side in "LR":
        names.append(s.box(f"Pin Bar {side}", sr(side, -63, -47), (-215, 335), BAR_Z))
        for kind, ys in (("Lane", LANE_PINS), ("Lift", LIFT_PINS)):
            for tag, y in zip(("Front", "Back"), ys):
                nm = f"{kind} Pin {side} {tag}"
                base = [-PIN_TIP, y, PIN_Z] if side == "L" else [L + 63, y, PIN_Z]
                names.append(s.cyl(nm, 20, PIN_TIP - 63, base, "X"))
                if kind == "Lane":
                    x0 = ROLLER[0] if side == "L" else L - ROLLER[1]
                    names.append(s.cyl(f"Track Roller {side} {tag}", 40, ROLLER[1] - ROLLER[0], [x0, y, PIN_Z], "X"))
        for hn, ys, zs in hangers:
            names.append(s.box(f"{hn} {side}", sr(side, -63, -47), ys, zs))
        names.append(s.box(f"Pusher Lug {side}", sr(side, *LUG[0]), LUG[1], LUG[2], body=f"Pusher Lug {side} (chain dog face)"))
        for tag, (y, z) in (("Upper", (40, 222)), ("Lower", (150, 178))):
            base = [-65, y, z] if side == "L" else [L + 63, y, z]
            names.append(s.cyl(f"Fiducial Dot {side} {tag}", 12, 2, base, "X"))
    names.append(s.box("Pass Coupler Drone Half", *COUPLER,
                       body="Power Coupler, drone half (heater power + charging, mates only when latched)"))
    names.append(s.box("Drone ID Tag", (-63, -47), (-217, -215), (165, 235), body="Drone ID Tag (ArUco)"))
    names.append(s.box("Cross Tube Front", (-47, L + 47), (-215, -200), (205, 240)))
    names.append(s.box("Cross Tube Back", (-47, L + 47), (300, 330), (205, 240)))
    names.append(s.box("Battery", (350, 650), (270, 335), (240, 290), body="Battery (LFP, ~0.3 kWh)"))
    names.append(s.box("Drone Controller", (680, 900), (270, 335), (240, 280), body="Drone Controller + motor drives"))
    return names


def joint(s, type_, name, a, b, pt, z, limits=None):
    p = dict(type=type_, name=name, flip=True, quiet=True,
             a={"occurrence": a, "point": pt, "z": z}, b={"occurrence": b, "point": pt, "z": z})
    if limits: p["limits"] = limits
    s.cmd("joint.create", **p)


# ======================= passive print drone v3 =======================
d = Script()
d.cmd("parameters.add", name="DrumL", expression=f"{L} mm", comment="Drum length = print width (1 m)")
d.cmd("parameters.add", name="StageTravel", expression="100 mm", comment="Drum Z stage travel (+/- 50 mm)")
d.cyl("Drum", 2 * R, L, [0, 0, 0], "X")
d.cyl("Drum Bore", 2 * R - 6, L - 10, [5, 0, 0], "X", op="cut", targets=["Drum"])
d.box("Fiducial Stripe", (0, L), (-6, 6), (R - 0.3, R + 1.2), op="join", targets=["Drum"])
d.cmd("solid.pattern.circular", name="Fiducial Stripes", features=["Fiducial Stripe"],
      axis={"origin": [0, 0, 0], "dir": [1, 0, 0]}, count=3)
d.cyl("Angle Mark Ring", 250, 8, [-8, 0, 0], "X", op="join", targets=["Drum"])

fr = frame3(d, hangers=[("Z Stage Rail", (-20, 20), (-90, 160)), ("Spool Hanger", (250, 270), (50, 160))])
# Z stage: screws + motors fixed to the frame, carriages + load cells move with the drum module
for side in "LR":
    fr.append(d.cyl(f"Drum Lift Screw {side}", 12, 230, [sx(side, -34), 50, -70], "Z"))
    fr.append(d.box(f"Drum Lift Motor {side}", sr(side, -47, -17), (35, 65), (160, 200)))
mod = []
for side in "LR":
    mod.append(d.box(f"Stage Carriage {side}", sr(side, -45, -10), (-35, 35), (-35, 35)))
    mod.append(d.box(f"Nip Load Cell {side}", sr(side, -45, -23), (35, 62), (-10, 10),
                     body=f"Nip Load Cell {side} (screw nut)"))
    mod.append(d.box(f"Heater Arm {side}", sr(side, -45, -30), (-140, -35), (-150, -35)))
    mod.append(d.box(f"Part Height Sensor {side}", sr(side, -45, -25), (-140, -106), (-152, -125),
                     body=f"Part Height Sensor {side} (laser)"))
mod.append(d.cyl("Drum Axle", 25, L + 90, [-45, 0, 0], "X"))
mod.append(d.cyl("Drum Hub Motor", 120, 140, [820, 0, 0], "X", body="Drum Hub Motor (inside drum)"))
mod.append(d.box("Nip IR Heater", (-45, L + 45), (-105, -75), (-154, -144), body="Nip IR Heater (line emitter + reflector)"))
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
mod += gantry + [f"Support {b}" for b in gantry]
fr.append(d.cyl("Spool Axle", 10, L + 94, [-47, 260, 60], "X"))
for tag, x0 in (("Build", 180), ("Support", 760)):
    fr.append(d.cyl(f"{tag} Spool Flange A", 170, 4, [x0, 260, 60], "X"))
    fr.append(d.cyl(f"{tag} Filament", 150, 50, [x0 + 4, 260, 60], "X", body=f"{tag} Filament (mini spool)"))
    fr.append(d.cyl(f"{tag} Spool Flange B", 170, 4, [x0 + 54, 260, 60], "X"))

for comp, bodies in {"Frame": fr, "Drum Module": mod, "Drum": ["Drum"], "Build Head": head,
                     "Support Head": [f"Support {b}" for b in head]}.items():
    d.cmd("component.create", name=comp, parent="root", activate=False)
    d.cmd("component.move_bodies", bodies=bodies, component=comp)
d.cmd("occurrence.ground", occurrence="Frame:1", grounded=True)
joint(d, "slider", "Drum Lift", "Frame", "Drum Module", [-30, 0, 0], [0, 0, 1], [[-50, 50]])
joint(d, "revolute", "Drum Spin", "Drum Module", "Drum", [0, 0, 0], [1, 0, 0])
joint(d, "slider", "Build Head X", "Drum Module", "Build Head", [L / 2, 0, R + 70], [1, 0, 0], [[-470, 470]])
S40, C40 = math.sin(math.radians(40)), math.cos(math.radians(40))
joint(d, "slider", "Support Head X", "Drum Module", "Support Head",
      [L / 2, -(R + 70) * S40, (R + 70) * C40], [1, 0, 0], [[-470, 470]])
d.dump("drone3.json")
print("drone3", len(d.c))

# ======================= fix-it drone v3 =======================
f = Script()
fr = frame3(f, hangers=[("Rail Hanger", (-72, 72), (-30, 160)), ("Spool Hanger", (140, 160), (130, 160))])
for tag, y in (("Front", -60), ("Back", 60)):
    fr.append(f.box(f"X Rail {tag}", (-47, L + 47), (y - 12, y + 12), (-30, -6)))
hot = [f.box("Fixit Carriage", (430, 570), (-80, 80), (-80, -30))]
for i, y in enumerate((-54, -18, 18, 54)):
    hot.append(f.cyl(f"Hotend {i + 1}", 22, 50, [500, y, -130], "Z"))
    hot.append(f.cyl(f"Fixit Nozzle {i + 1}", 6, 27, [500, y, -157], "Z"))
hot.append(f.box("Fixit Part Fan", (575, 595), (-50, 50), (-120, -70)))
hot.append(f.box("Nozzle Camera", (405, 425), (60, 80), (-110, -80)))
fr.append(f.cyl("Spool Rack Axle", 10, L + 94, [-47, 150, 140], "X"))
for i, x0 in enumerate((60, 225, 390, 560, 725, 890)):
    fr.append(f.cyl(f"Fixit Spool {i + 1}", 150, 50, [x0, 150, 140], "X", body=f"Fixit Spool {i + 1} (material {i + 1})"))
fr.append(f.box("Fixit Extruders", (300, 700), (200, 265), (100, 170), body="Fixit 4 extruders"))
f.cmd("component.create", name="Frame", parent="root", activate=False)
f.cmd("component.move_bodies", component="Frame", bodies=fr)
f.cmd("component.create", name="Fixit Head", parent="root", activate=False)
f.cmd("component.move_bodies", bodies=hot, component="Fixit Head")
f.cmd("occurrence.ground", occurrence="Frame:1", grounded=True)
joint(f, "slider", "Fixit Head X", "Frame", "Fixit Head", [500, 0, -55], [1, 0, 0], [[-430, 430]])
f.dump("fixit3.json")
print("fixit3", len(f.c))

# ======================= tower v3 =======================
TOP = 2350.0                     # drum axis on the top track (drone bottom ~2190, catch mesh 2110-2120)
PASS = (500.0, 659.0)
LIFTS = {"Exit": -150.0, "Entry": 1100.0, "Service": -1725.0}
UPR = (-2000.0, -1450.0, -450.0, 200.0, 800.0, 1500.0)
WALK = (-1450.0, -450.0)
FT = (2720.0, 2770.0)            # top members
TUBE = (-265.0, -215.0)          # upright tubes, outboard of everything the drone carries (pins end at -130)
BLADES = (200.0, 800.0)
SCREWS = (-470.0, 1460.0)
Y0, Y1 = UPR[0] - 25, UPR[-1] + 25

drones = [("P", PASS), ("P", (LIFTS["Exit"], 1500.0)), ("P", (300.0, TOP)), ("P", (900.0, TOP)),
          ("P", (LIFTS["Entry"], 1400.0)), ("P", (LIFTS["Service"], 1050.0)), ("F", (-1000.0, TOP))]
lift_z = {"Exit": 1500.0, "Entry": 1400.0, "Service": 1050.0}

t = Script()
# printed part in its support block (the shelf v2 is inserted with the drones)
t.box("Support Material Block", (150, 850), (150, 850), (100, 500), body="Support Material (printed around part)")
t.cyl("Part Pocket", 500, 402, [500, 500, 99], "Z", op="cut", targets=["Support Material (printed around part)"])
t.cyl("Printed Part", 500, 400, [500, 500, 100], "Z")

def gaps_split(y0, y1, gaps, w=45):
    segs, cur = [], y0
    for g in sorted(gaps):
        if g - w > cur: segs.append((cur, g - w))
        cur = max(cur, g + w)
    if cur < y1: segs.append((cur, y1))
    return segs

roller_ys = [yl + p for yl in LIFTS.values() for p in LANE_PINS]
for side in "LR":
    S = side
    # ---- welded frame ----
    for i, y in enumerate(UPR):
        t.box(f"Upright {S}{i + 1}", sr(S, *TUBE), (y - 25, y + 25), (0, FT[1]), body=f"Upright {S}{i + 1} (50x50 steel)")
    for yl_name, yl in LIFTS.items():
        t.box(f"Lift Post {S} {yl_name}", sr(S, *TUBE), (yl + 25, yl + 75), (0, FT[1]))
    t.box(f"Top Longitudinal {S}", sr(S, *TUBE), (Y0, Y1), FT)
    for tag, (a, b) in (("Bench", (Y0, WALK[0] + 25)), ("Build", (WALK[1] - 25, Y1))):
        t.box(f"Base Longitudinal {S} {tag}", sr(S, *TUBE), (a, b), (0, 50))
    xm = sx(S, -240)
    for tag, (ya, yb) in (("Bench", (UPR[0], UPR[1])), ("Back", (UPR[4], UPR[5]))):
        t.rod(f"Side Brace {S} {tag} A", 30, (xm, ya, 60), (xm, yb, FT[0]))
        t.rod(f"Side Brace {S} {tag} B", 30, (xm, yb, 60), (xm, ya, FT[0]))
    for tag, (ya, yb) in (("Front", (WALK[0], WALK[0] + 350)), ("Rear", (WALK[1], WALK[1] - 350))):
        t.rod(f"Walkway Knee Brace {S} {tag}", 40, (xm, ya, 2300), (xm, yb, FT[0]))
    for yb in BLADES:
        t.box(f"Clamp Blade {S} {int(yb)}", sr(S, -215, -195), (yb - 6, yb + 6), (0, 2460),
              body=f"Clamp Blade {S} {int(yb)} (ground steel, shelf + pass rail brakes)")

    # ---- lifts: guide rail, belt, fall-arrest ratchet, carriage with track stubs + safety pawl ----
    for nm, yl in LIFTS.items():
        z = lift_z[nm]
        t.box(f"{nm} Lift Guide {S}", sr(S, -215, -205), (yl + 40, yl + 60), (50, FT[0]))
        t.box(f"{nm} Lift Ratchet {S}", sr(S, -215, -209), (yl + 62, yl + 75), (50, FT[0]),
              body=f"{nm} Lift Ratchet Strip {S} (fall arrest)")
        t.box(f"{nm} Lift Belt {S}", sr(S, -205, -200), (yl + 10, yl + 30), (100, FT[0] - 40))
        car = t.box(f"{nm} Lift Carriage {S}", sr(S, -205, -130), (yl - 200, yl + 300), (z + 140, z + 160))
        for tag, p in zip(("Front", "Back"), LANE_PINS):
            t.box(f"{nm} Lift Stub {S} {tag}", sr(S, -130, -106), (yl + p - 40, yl + p + 40), (z + 160, z + 180),
                  op="join", targets=[car])
        t.box(f"{nm} Safety Pawl {S}", sr(S, -209, -200), (yl + 62, yl + 78), (z + 140, z + 175))
        t.box(f"{nm} Lift Motor {S}", sr(S, -240, -200), (yl, yl + 40), (FT[0] - 60, FT[0]))

    # ---- top track: open-top roller rail + anti-lift guard, gaps where the lift stubs pass ----
    for i, (a, b) in enumerate(gaps_split(-1900, 1300, roller_ys)):
        t.box(f"Top Track {S} seg{i + 1}", sr(S, -130, -106), (a, b), (TOP + 160, TOP + 180))
        t.box(f"Anti-Lift Guard {S} seg{i + 1}", sr(S, -130, -106), (a, b), (TOP + 222, TOP + 230))
    for i, y in enumerate(UPR):          # hanger drops outboard of the rollers, foot under the track
        if any(abs(y - g) < 70 for g in roller_ys): continue   # lift stubs pass here
        t.box(f"Track Hanger {S}{i + 1}", sr(S, -215, -185), (y - 15, y + 15), (TOP + 140, FT[0]))
        t.box(f"Track Hanger Foot {S}{i + 1}", sr(S, -185, -106), (y - 15, y + 15), (TOP + 140, TOP + 160))
        t.box(f"Guard Hanger {S}{i + 1}", sr(S, -185, -130), (y - 15, y + 15), (TOP + 222, TOP + 230))
    # power chain (push run + return run) with dogs, exit lift -> entry lift
    t.box(f"Power Chain {S} Push Run", sr(S, -100, -70), (-250, 1200), (TOP + 300, TOP + 315))
    t.box(f"Power Chain {S} Return Run", sr(S, -100, -70), (-250, 1200), (TOP + 335, TOP + 350))
    for y in (-250, 1200):
        t.cyl(f"Chain Sprocket {S} y{int(y)}", 65, 30, [sx(S, -100) if S == "L" else sx(S, -70), y, TOP + 325], "X")
    for k, y in enumerate((-300, 300, 900)):   # dog sits just behind each drone's pusher lug
        t.box(f"Chain Dog {S} {k + 1}", sr(S, -95, -65), (y - 10, y + 10), (TOP + 250, TOP + 300))
    # service shuttle over the walkway (belt + pusher)
    t.box(f"Service Shuttle Belt {S}", sr(S, -100, -70), (-1900, -250), (TOP + 300, TOP + 312))
    t.box(f"Service Shuttle Pusher {S}", sr(S, -95, -65), (-950, -930), (TOP + 250, TOP + 300))   # pushes the drone -Y toward the service lift

    # ---- pass: captured C-channel rail, stepped by 2 lead screws, braked to the blades ----
    pz = PASS[1]
    t.box(f"Pass Rail {S}", sr(S, -105, -65), (-490, 1480), (pz + 55, pz + 135), body=f"Pass Rail {S} (captured steel C-channel)")
    for y in SCREWS:
        t.cyl(f"Pass Rail Screw {S} y{int(y)}", 20, 1900, [sx(S, -85), y, 50], "Z")
        t.box(f"Pass Rail Nut {S} y{int(y)}", sr(S, -110, -60), (y - 25, y + 25), (pz + 55, pz + 135))
    for yb in BLADES:
        t.box(f"Pass Rail Brake {S} {int(yb)}", sr(S, -195, -105), (yb - 30, yb + 30), (pz + 70, pz + 120),
              body=f"Pass Rail Brake {S} {int(yb)} (spring caliper on blade)")
    for y in SCREWS:    # one stepper per screw, kept in step electronically (no shaft under the shelf)
        t.box(f"Pass Rail Step Motor {S} y{int(y)}", sr(S, -110, -60), (y - 25, y + 25), (0, 50))
    t.box(f"Energy Chain Tray {S}", sr(S, -105, -65), (-490, 1480), (pz + 5, pz + 50))
    # pass carriage at the drone: V-blocks under the lift pins, hold-down latches over them
    py = PASS[0]
    car = t.box(f"Pass Carriage {S}", sr(S, -100, -70), (py - 110, py + 330), (pz + 140, pz + 165))
    for tag, p in zip(("Front", "Back"), LIFT_PINS):
        t.box(f"Pass V-Block {S} {tag}", sr(S, -100, -70), (py + p - 15, py + p + 15), (pz + 165, pz + 190),
              op="join", targets=[car])
        t.box(f"Hold-Down Latch {S} {tag}", sr(S, -100, -70), (py + p - 15, py + p + 15), (pz + 212, pz + 225))
        t.box(f"Hold-Down Latch Arm {S} {tag}", sr(S, -104, -100), (py + p + 15, py + p + 20), (pz + 165, pz + 225))
    t.box(f"Pass Carriage Motor {S}", sr(S, -125, -100), (py + 150, py + 190), (pz + 120, pz + 160))

# carriage-side coupler half, cameras that ride on the pass carriage
py, pz = PASS
t.box("Pass Coupler Carriage Half", (-100, -70), (py + 100, py + 140), (pz + 165, pz + 172),
      body="Power Coupler, carriage half (fed by the energy chain)")
t.box("Pass Front Camera Bar", (-155, 1155), (py - 300, py - 280), (pz + 150, pz + 170))
t.box("Pass Rear Camera Bar", (-155, 1155), (py + 380, py + 400), (pz + 150, pz + 170))
t.box("Layer Scan Camera", (420, 580), (py - 275, py - 235), (pz - 20, pz + 20),
      body="Layer Scan Camera (line-scan, reads drum before contact)")
t.box("Layer Scan Bracket", (490, 510), (py - 300, py - 280), (pz + 20, pz + 150))
t.box("Part Scan Camera", (420, 580), (py + 350, py + 390), (pz - 140, pz - 100),
      body="Part Scan Camera (line-scan, reads part after contact)")
t.box("Part Scan Bracket", (490, 510), (py + 380, py + 400), (pz - 100, pz + 150))
# queue charge contacts on the top track
for y in (300.0, 900.0):
    t.box(f"Queue Charge Contact y{int(y)}", (-100, -70), (y + 100, y + 140), (TOP + 165, TOP + 172))
    t.box(f"Charge Contact Arm y{int(y)}", (-104, -100), (y + 100, y + 140), (TOP + 165, TOP + 222))

# cross members and drives tying the two sides
for i, y in enumerate(UPR):
    t.box(f"Top Cross Member {i + 1}", (TUBE[0], L - TUBE[0]), (y - 25, y + 25), FT)
for y in (UPR[0], UPR[-1]):
    t.box(f"Base Cross Member y{int(y)}", (TUBE[0], L - TUBE[0]), (y - 25, y + 25), (0, 50))
    t.rod(f"End Brace y{int(y)} A", 30, (-240, y, 60), (L + 240, y, FT[0]))
    t.rod(f"End Brace y{int(y)} B", 30, (L + 240, y, 60), (-240, y, FT[0]))
for nm, yl in LIFTS.items():
    t.cyl(f"{nm} Lift Sync Shaft", 20, L + 480, [-240, yl + 20, FT[0] - 30], "X")
t.cyl("Chain Drive Shaft", 20, L + 200, [-100, 1200, TOP + 325], "X")
t.box("Chain Drive Motor", (L + 70, L + 130), (1170, 1230), (TOP + 295, TOP + 355))
t.box("Walkway Catch Mesh", (-215, L + 215), (WALK[0] + 25, WALK[1] - 25), (2110, 2120),
      body="Catch Mesh over the walkway (2.1 m clear below)")

# service bench under the service lift
sy, sz = LIFTS["Service"], lift_z["Service"]
t.box("Service Bench Top", (-150, L + 150), (-1960, -1400), (720, 760), body="Service Bench (760 mm work height)")
for i, (x, y) in enumerate(((-130, -1940), (L + 130, -1940), (-130, -1420), (L + 130, -1420))):
    t.box(f"Bench Leg {i + 1}", (x - 20, x + 20), (y - 20, y + 20), (0, 720))
t.box("Scrap Catch Bin", (100, 900), (sy - 150, sy + 150), (760, 860))
t.box("Scraper Holder", (0, 1000), (sy + 10, sy + 50), (860, sz - R - 8))
t.box("Drum Scraper Blade", (0, 1000), (sy - 10, sy + 50), (sz - R - 8, sz - R - 2))
t.box("Refill Coupling", (L + 63, L + 110), (sy + 235, sy + 285), (sz + 40, sz + 80))
for tag, x in (("Build", 150), ("Support", 650)):
    t.cyl(f"Bulk Spool {tag}", 300, 90, [x, -1680, 200], "X", body=f"Bulk Spool {tag} (refill, under bench)")
# operator chair + seated figure (facing the bench, print behind)
t.cyl("Chair Base", 600, 30, [500, -1050, 0], "Z")
t.cyl("Chair Column", 50, 400, [500, -1050, 30], "Z")
t.box("Chair Seat", (300, 700), (-1250, -850), (430, 460))
t.box("Chair Back", (310, 690), (-870, -840), (480, 900))
fig = [t.box("Hips", (350, 650), (-1100, -870), (460, 600), body="Operator (seated)")]
for nm, args in (("Torso", ((345, 655), (-1020, -880), (600, 1040))),):
    t.box(nm, *args, op="join", targets=fig)
t.cyl("Neck", 110, 60, [500, -960, 1030], "Z", op="join", targets=fig)
t.cyl("Head", 200, 210, [500, -970, 1085], "Z", op="join", targets=fig)
for x in (425, 575):
    t.cyl(f"Thigh x{x}", 150, 500, [x, -900, 525], [0, -1, 0], op="join", targets=fig)
    t.cyl(f"Shin x{x}", 110, 480, [x, -1380, 60], "Z", op="join", targets=fig)
    t.box(f"Foot x{x}", (x - 50, x + 50), (-1500, -1330), (0, 60), op="join", targets=fig)
for x in (310, 690):
    t.cyl(f"Upper Arm x{x}", 90, 260, [x, -950, 780], "Z", op="join", targets=fig)
    t.cyl(f"Forearm x{x}", 80, 560, [x, -950, 805], [0, -1, 0], op="join", targets=fig)
t.dump("tower3.json")

ins = []
for i, (kind, (y, z)) in enumerate(drones):
    p = {"path": "PASSIVE3" if kind == "P" else "FIXIT3", "translate": [0, y, z], "structure": True}
    if kind == "P" and i: p["reuse"] = True
    ins.append({"command": "component.insert_design", "params": p})
ins.append({"command": "component.insert_design", "params": {"path": "SHELF2", "translate": [0, 500, -40], "structure": True}})
json.dump({"commands": ins}, open(f"{out}/tower3_drones.json", "w"), indent=1)
print("tower3", len(t.c), "inserts", len(ins))
