"""Conveyor tower v5: fits an 8 ft (2438 mm) room, prints up to ~1.9 m, side-pod drones, 1x1 m shelves
carried on the same lifts as the drones, shelf stack behind the down column.

Run: python gen_tower5.py <out_dir> <sc_dir>
  -> drone5.json, shelf3.json, layer5.json, tower5.json, tower5_all.json (inserts drones/shelves from <sc_dir>)

Axes as before: X across, Y front -> back, Z up. A drone's origin is its drum axis (drum X 0..1000).
The machine is mirror-symmetric about X = 670 (drone frame X -30..1370, pins out to -80 / 1420).

Wall layers, left wall (right wall mirrored), outside -> in:
  X -170..-120  uprights + top/base longitudinals
  X -135..-120  lift guides, lift belts, pass rail lift screws
  X -120..-105  clamp blades (shelves), track hangers, lift carriage ties
  X -105..-85   pass rail, bottom transfer rail, top shuttle belt (all with gaps where lift arms pass)
  X  -80..-60   top track rail (under the drones' track rollers)
  X  -80..-30   drone / shelf pins (track pins Y +/-130 ride lifts + track, carry pins Y +/-60 ride the pass)

Y layout (front -> back):
  bench dock -2950..-2050 | walkway -2050..-500 (1.55 m) | front lift -300 | build bay 0..1000 |
  up column 1250 | down column 1700 | shelf stack 2000..3000
Path, low mode: lead drone crosses from the bottom of the down column to the up column, rises to pass
height, prints moving -Y, rides the front lift to the top track, runs +Y and drops down the down column.
Tall mode (part above ~1.5 m): print -Y, the pass carriage returns +Y at pass height through the empty
up column into the down column, down to the queue.
"""
import json, math, sys

out, SC = sys.argv[1], sys.argv[2].rstrip("/")
L = 1000.0
R = 500.0 / math.pi
MX = 1340.0                         # mirror: x' = MX - x  (symmetry plane X = 670)
TRACK_PINS = (-130.0, 130.0)
CARRY_PINS = (-60.0, 60.0)
PIN_Z = 120.0
PIN_TIP = -80.0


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
    def cone(self, name, r0, r1, h, base, body=None, op="new", targets=None):
        p = dict(name=name, radius=r0, top_radius=r1, height=h, base=base, axis="Z", operation=op)
        if op == "new": p["body_name"] = body or name
        if targets: p["targets"] = targets
        self.cmd("solid.cone", **p)
        return body or name
    def sphere(self, name, r, c, body=None, op="new", targets=None):
        p = dict(name=name, radius=r, center=c, operation=op)
        if op == "new": p["body_name"] = body or name
        if targets: p["targets"] = targets
        self.cmd("solid.sphere", **p)
        return body or name
    def rod(self, name, d, a, b, body=None):
        v = [b[i] - a[i] for i in range(3)]
        n = math.sqrt(sum(x * x for x in v))
        return self.cyl(name, d, n, list(a), [x / n for x in v], body=body)
    def comp(self, name, bodies):
        self.cmd("component.create", name=name, parent="root", activate=False)
        self.cmd("component.move_bodies", bodies=bodies, component=name)
    def dump(self, fn): json.dump({"commands": self.c}, open(f"{out}/{fn}", "w"), indent=1)


def sx(side, x): return x if side == "L" else MX - x
def sr(side, a, b):
    p, q = sx(side, a), sx(side, b)
    return (min(p, q), max(p, q))


def joint(s, type_, name, a, b, pt, z, limits=None):
    p = dict(type=type_, name=name, flip=True, quiet=True,
             a={"occurrence": a, "point": pt, "z": z}, b={"occurrence": b, "point": pt, "z": z})
    if limits: p["limits"] = limits
    s.cmd("joint.create", **p)


def pins(s, roller=True):
    names = []
    for side in "LR":
        for kind, ys in (("Track", TRACK_PINS), ("Carry", CARRY_PINS)):
            for tag, y in zip(("Front", "Back"), ys):
                x0 = PIN_TIP if side == "L" else MX - (-30.0)
                x_len = -30.0 - PIN_TIP if s is not None else 0
                names.append(s.cyl(f"{kind} Pin {side} {tag}", 20, x_len, [x0, y, PIN_Z], "X"))
                if kind == "Track" and roller:
                    rx = PIN_TIP if side == "L" else MX - (PIN_TIP + 18)
                    names.append(s.cyl(f"Track Roller {side} {tag}", 40, 18, [rx, y, PIN_Z], "X"))
    return names


# ======================= passive drone v5 (side pod, 400 x 400 section) =======================
d = Script()
d.cmd("parameters.add", name="DrumL", expression=f"{L} mm", comment="Drum length = print width (1 m)")
d.cyl("Drum", 2 * R, L, [0, 0, 0], "X")
d.cyl("Drum Bore", 2 * R - 6, L - 10, [5, 0, 0], "X", op="cut", targets=["Drum"])
d.box("Fiducial Stripe", (0, L), (-6, 6), (R - 0.3, R + 1.2), op="join", targets=["Drum"])
d.cmd("solid.pattern.circular", name="Fiducial Stripes", features=["Fiducial Stripe"],
      axis={"origin": [0, 0, 0], "dir": [1, 0, 0]}, count=3)
d.cyl("Angle Mark Ring", 200, 3, [-3, 0, 0], "X", op="join", targets=["Drum"])

fr = []
# open frame, no plates: a pin bar at each end carries the pins, a narrow hanger carries the drum bearing
for side in "LR":
    fr.append(d.box(f"Pin Bar {side}", sr(side, -30, -15), (-170, 170), (95, 145),
                    body=f"Pin Bar {side} (15 x 50 aluminium bar, carries the pins)"))
    for tag, ys in (("Front", (-190, -170)), ("Back", (170, 190))):
        z0 = 95 if side == "L" else -150           # right side posts also form the pod's outer corners
        fr.append(d.box(f"Corner Post {side} {tag}", sr(side, -30, -15), ys, (z0, 165)))
fr.append(d.box("Bearing Hanger L", (-30, -15), (-25, 25), (-55, 95), body="Bearing Hanger L (drum lift guide)"))
fr.append(d.box("Pod Top Bar", (1015, 1030), (-170, 170), (165, 195)))
fr.append(d.box("Bearing Hanger R", (1015, 1030), (-25, 25), (-55, 165), body="Bearing Hanger R (drum lift guide)"))
for tag, ys in (("Front", (-190, -170)), ("Back", (170, 190))):
    fr.append(d.box(f"Top Tube {tag}", (-30, 1370), ys, (165, 195)))
    fr.append(d.box(f"Bottom Tube {tag}", (1030, 1355), ys, (-150, -120)))
    fr.append(d.box(f"Pod Inner Post {tag}", (1015, 1030), ys, (-150, 165)))
fr += pins(d)
fr.append(d.box("Drone ID Tag", (-32, -30), (-40, 40), (97, 143), body="Drone ID Tag (ArUco)"))
for tag, y in (("Upper", 100), ("Lower", -100)):
    fr.append(d.cyl(f"Fiducial Dot {tag}", 12, 2, [-32, y, 120], "X"))
# side pod (X 1030..1355): spools, extruders, battery, controller
fr.append(d.box("Pod Floor", (1030, 1355), (-170, 170), (-150, -140), body="Pod Floor (thin tray on the bottom tubes)"))
fr.append(d.box("Extruder Rail", (1210, 1260), (-170, 170), (150, 170)))
fr.append(d.cyl("Spool Build", 280, 70, [1045, 0, 0], "X", body="Spool Build (1 kg, swapped from below at the dock)"))
fr.append(d.cyl("Spool Support", 280, 70, [1125, 0, 0], "X", body="Spool Support (1 kg)"))
fr.append(d.cyl("Spool Axle", 20, 165, [1030, 0, 0], "X"))
fr.append(d.box("Extruder Build", (1210, 1260), (20, 80), (100, 150), body="Extruder Build (feeds the build head)"))
fr.append(d.box("Extruder Support", (1210, 1260), (-80, -20), (100, 150), body="Extruder Support"))
fr.append(d.box("Battery", (1210, 1350), (-165, -20), (-140, 60), body="Battery (LFP, ~0.3 kWh)"))
fr.append(d.box("Drone Controller", (1270, 1350), (20, 165), (-140, 60), body="Drone Controller + motor drives"))
fr.append(d.box("Pod Charge Contact", (1350, 1355), (-40, 40), (100, 130), body="Charge Contact (lift carriages + dock)"))

mod = []
for side in "LR":
    xs = sr(side, -14, -4) if side == "L" else (1004, 1014)
    mod.append(d.box(f"Stage Carriage {side}", xs, (-30, 30), (-30, 30)))
    mod.append(d.box(f"Heater Arm {side}", xs, (-140, -35), (-150, -35)))
    mod.append(d.box(f"Wiper Arm {side}", xs, (100, 180), (-140, -100)))
    mod.append(d.box(f"Part Height Sensor {side}", (xs[0], xs[1]), (-150, -140), (-150, -125),
                     body=f"Part Height Sensor {side} (laser)"))
mod.append(d.cyl("Drum Axle", 25, 1028, [-14, 0, 0], "X"))
mod.append(d.cyl("Drum Hub Motor", 120, 140, [820, 0, 0], "X", body="Drum Hub Motor (inside drum)"))
mod.append(d.box("Nip IR Heater", (5, 995), (-105, -75), (-154, -144), body="Nip IR Heater (line emitter + reflector)"))
mod.append(d.box("Drum Wiper Blade", (5, 995), (145, 153), (-100, -72), body="Drum Wiper Blade (after the nip)"))
mod.append(d.box("Waste Bin", (5, 995), (140, 178), (-135, -100), body="Waste Bin (wiper scrapings)"))
# head gantry: beam behind the head so everything stays under +200
d.box("X Beam", (-14, 1014), (40, 70), (160, 190))
d.box("Printhead Carriage", (L / 2 - 25, L / 2 + 25), (-25, 38), (180, 199))
d.cyl("Part Fan", 30, 8, [L / 2, -25, 175], [0, -1, 0])
d.box("Heater Block", (L / 2 - 12, L / 2 + 12), (-12, 12), (168, 180))
d.cyl("Nozzle", 6, 8, [L / 2, 0, R + 1.5], "Z")
head = ["Printhead Carriage", "Part Fan", "Heater Block", "Nozzle"]
gantry = ["X Beam"]
d.cmd("solid.move", name="Support Head Gantry", bodies=gantry + head, axis=[1, 0, 0],
      origin=[0, 0, 0], angle="40 deg", copy=True)
for b in gantry + head:
    d.cmd("body.rename", body=f"{b} (2)", name=f"Support {b}")
mod += gantry + [f"Support {b}" for b in gantry]
for comp, bodies in {"Frame": fr, "Drum Module": mod, "Drum": ["Drum"], "Build Head": head,
                     "Support Head": [f"Support {b}" for b in head]}.items():
    d.comp(comp, bodies)
d.cmd("occurrence.ground", occurrence="Frame:1", grounded=True)
joint(d, "slider", "Drum Lift", "Frame", "Drum Module", [-20, 0, 0], [0, 0, 1], [[-20, 20]])
joint(d, "revolute", "Drum Spin", "Drum Module", "Drum", [0, 0, 0], [1, 0, 0])
joint(d, "slider", "Build Head X", "Drum Module", "Build Head", [L / 2, 0, R + 30], [1, 0, 0], [[-470, 470]])
S40, C40 = math.sin(math.radians(40)), math.cos(math.radians(40))
joint(d, "slider", "Support Head X", "Drum Module", "Support Head",
      [L / 2, -(R + 30) * S40, (R + 30) * C40], [1, 0, 0], [[-470, 470]])
d.dump("drone5.json")
print("drone5", len(d.c))

# ======================= shelf v3 (1 x 1 m bed, drone-style pins) =======================
# origin = the pin frame (same as a drone's): pins at Z 120. Bed top at -80 -> bottom shelf origin Z 160.
BED_TOP = -80.0
sh = Script()
# light frame, no side panels: a 25 x 40 side rail at bed level, two posts up to a short pin bar
frame = sh.box("Side Rail L", (-60, -35), (-500, 500), (-150, -110), body="Shelf Frame (carbon tubes)")
sh.box("Side Rail R", (MX + 35, MX + 60), (-500, 500), (-150, -110), op="join", targets=[frame])
for tag, ys in (("Front", (-470, -430)), ("Back", (430, 470))):
    sh.box(f"Cross Beam {tag}", (-35, MX + 35), ys, (-150, -110), op="join", targets=[frame])
for side in "LR":
    sh.box(f"Pin Bar {side}", sr(side, -60, -30), (-160, 160), (95, 130), op="join", targets=[frame])
    for tag, ys in (("Front", (-160, -140)), ("Back", (140, 160))):
        sh.box(f"Pin Post {side} {tag}", sr(side, -60, -35), ys, (-110, 95), op="join", targets=[frame])
    for tag, y in (("Front", -300.0), ("Back", 300.0)):
        sh.box(f"Caliper Post {side} {tag}", sr(side, -60, -35), (y - 20, y + 20), (-110, -40), op="join", targets=[frame])
sh.box("Build Bed", (0, L), (-500, 500), (-110, BED_TOP), body="Build Bed (30 mm carbon honeycomb, 1 x 1 m)")
pn = pins(sh, roller=False)
for side in "LR":
    for tag, y in (("Front", -300.0), ("Back", 300.0)):
        sh.box(f"Caliper {side} {tag}", sr(side, -103, -60), (y - 25, y + 25), (-40, -10),
               body=f"Caliper {side} {tag} (spring clamp on the wall blade)")
        sh.box(f"Release Button {side} {tag}", sr(side, -55, -40), (y - 10, y + 10), (-40, -30),
               body=f"Release Button {side} {tag} (press to unclamp by hand)")
sh.dump("shelf3.json")
print("shelf3", len(sh.c))

# ======================= one printed layer on the new shelf (thigh sections) =======================
LY = Script()
LY.cyl("Thigh Layer L", 170, 12, [390, 470, 0], "Z", body="Thigh Section L (one 12 mm layer, exaggerated)")
LY.cyl("Thigh Layer R", 170, 12, [610, 470, 0], "Z", body="Thigh Section R")
LY.dump("layer5.json")

# ======================= tower v5 =======================
ZT = 2140.0                     # drone axis on the top track (drone top 2340)
FT = (2350.0, 2390.0)           # top frame members (ceiling 2438)
ZQ = 260.0                      # lowest queue position (drone bottom 60)
BED_Z = 80.0
LEG_TOP = 600.0                 # legs printed to the knee
PZ = LEG_TOP + R                # pass height for the next leg layer
SHELF0_Z = BED_Z - BED_TOP      # 160
SHELF2_Z = 725.0                # second shelf, above the knees (bed top 645)
STACK_Y, STACK_N, STACK_PITCH = 2500.0, 3, 310.0
STACK_Z = [SHELF0_Z + STACK_PITCH * k for k in range(STACK_N)]      # 160, 470, 780
LIFTS = {"Service": (-2500.0, [980.0]), "Front": (-300.0, [ZT]), "Up": (1250.0, [PZ]),
         "Down": (1700.0, [ZQ, ZQ + 430.0]), "Shelf": (STACK_Y, [STACK_Z[-1]])}
UPR = (-3000.0, -2050.0, -500.0, 500.0, 1475.0, 2050.0, 3050.0)
WALK = (-2050.0, -500.0)
BLADES = (200.0, 800.0)
SCREWS = (-100.0, 1000.0, 1950.0, 2720.0)
TRACK = (-2720.0, 1920.0)
PASS_RAIL = (-480.0, 2720.0)
XFER = (1040.0, 1910.0)
Y0, Y1 = UPR[0] - 25, UPR[-1] + 25
TUBE = (-170.0, -120.0)


def gaps_split(y0, y1, gaps, w=45):
    segs, cur = [], y0
    for g in sorted(gaps):
        if g - w > cur: segs.append((cur, g - w))
        cur = max(cur, g + w)
    if cur < y1: segs.append((cur, y1))
    return [s for s in segs if s[1] - s[0] > 5]


def arm_ys(yl): return [yl + p for p in TRACK_PINS]


t = Script()
# ---- printed part: two legs to the knee on the bottom shelf ----
for x, tag in ((390.0, "L"), (610.0, "R")):
    leg = t.box(f"Foot {tag}", (x - 46, x + 46), (400, 590), (BED_Z, BED_Z + 45), body=f"Printed Leg {tag}")
    t.cyl(f"Toes {tag}", 70, 92, [x - 46, 400, BED_Z + 35], "X", op="join", targets=[leg])
    t.cyl(f"Heel {tag}", 92, 70, [x, 560, BED_Z], "Z", op="join", targets=[leg])
    t.sphere(f"Ankle {tag}", 46, [x, 545, BED_Z + 100], op="join", targets=[leg])
    t.cone(f"Lower Shin {tag}", 40, 58, 190, [x, 535, BED_Z + 95], op="join", targets=[leg])
    t.cone(f"Calf {tag}", 58, 52, 170, [x, 530, BED_Z + 285], op="join", targets=[leg])
    t.sphere(f"Knee {tag}", 56, [x, 528, BED_Z + 470], op="join", targets=[leg])
    t.box(f"Knee Cut {tag}", (x - 80, x + 80), (440, 620), (LEG_TOP, LEG_TOP + 100), op="cut", targets=[leg])

for side in "LR":
    S = side
    for i, y in enumerate(UPR):
        t.box(f"Upright {S}{i + 1}", sr(S, *TUBE), (y - 25, y + 25), (0, FT[1]), body=f"Upright {S}{i + 1} (50x50 steel)")
    t.box(f"Top Longitudinal {S}", sr(S, *TUBE), (Y0, Y1), FT)
    for tag, (a, b) in (("Front", (Y0, WALK[0] + 25)), ("Back", (WALK[1] - 25, Y1))):
        t.box(f"Base Longitudinal {S} {tag}", sr(S, *TUBE), (a, b), (0, 50))
    xb = sx(S, -185)
    for tag, (ya, yb) in (("Dock", (UPR[0], UPR[1])), ("Stack", (UPR[5], UPR[6]))):
        t.rod(f"Side Brace {S} {tag} A", 30, (xb, ya, 60), (xb, yb, FT[0] - 20))
        t.rod(f"Side Brace {S} {tag} B", 30, (xb, yb, 60), (xb, ya, FT[0] - 20))
    for tag, (ya, yb) in (("Front", (WALK[0], WALK[0] + 300)), ("Rear", (WALK[1], WALK[1] - 300))):
        t.rod(f"Walkway Knee Brace {S} {tag}", 30, (xb, ya, 2050), (xb, yb, FT[0] - 5))
    for yb in BLADES:
        t.box(f"Clamp Blade {S} {int(yb)}", sr(S, -120, -105), (yb - 6, yb + 6), (0, 2300),
              body=f"Clamp Blade {S} {int(yb)} (ground steel, shelf calipers grip it)")

    # ---- lifts: guides + belt in the wall, carriage arms reach in under the track pins ----
    for nm, (yl, zs) in LIFTS.items():
        for tag, ya in zip(("Front", "Back"), arm_ys(yl)):
            t.box(f"{nm} Lift Guide {S} {tag}", sr(S, -135, -122), (ya - 10, ya + 10), (50, FT[0]))
        t.box(f"{nm} Lift Belt {S}", sr(S, -135, -125), (yl + 165, yl + 180), (80, FT[0] - 60))
        t.box(f"{nm} Lift Motor {S}", sr(S, -150, -122), (yl - 115, yl - 75), (FT[0] - 55, FT[0] - 5))
        for k, z in enumerate(zs):
            car = t.box(f"{nm} Lift Carriage {S} {k + 1}", sr(S, -122, -105), (yl - 150, yl + 150), (z + 70, z + 95))
            for tag, ya in zip(("Front", "Back"), arm_ys(yl)):
                t.box(f"{nm} Lift Arm {S} {k + 1} {tag}", sr(S, -105, -35), (ya - 20, ya + 20), (z + 70, z + 95),
                      op="join", targets=[car])
                t.box(f"{nm} Lift V-Block {S} {k + 1} {tag}", sr(S, -58, -36), (ya - 15, ya + 15), (z + 95, z + 109),
                      op="join", targets=[car])

    # ---- top track (front lift -> down column, plus forward over the walkway to the service drop) ----
    tgaps = [y for nm in ("Service", "Front", "Down") for y in arm_ys(LIFTS[nm][0])]
    for i, (a, b) in enumerate(gaps_split(TRACK[0], TRACK[1], tgaps)):
        t.box(f"Top Track {S} seg{i + 1}", sr(S, -80, -60), (a, b), (ZT + 80, ZT + 99))
    for i, y in enumerate(UPR):
        if not TRACK[0] < y < TRACK[1]: continue
        if any(abs(y - g) < 70 for g in tgaps): continue
        t.box(f"Track Hanger {S}{i + 1}", sr(S, -120, -105), (y - 15, y + 15), (ZT + 60, FT[0]))
        t.box(f"Track Hanger Foot {S}{i + 1}", sr(S, -105, -60), (y - 15, y + 15), (ZT + 60, ZT + 80))
    t.box(f"Top Shuttle Belt {S}", sr(S, -105, -90), TRACK, (ZT + 150, ZT + 165),
          body=f"Top Shuttle Belt {S} (dogs push the track rollers)")

    # ---- pass rail (rides up the screws with the part) + bottom transfer ----
    pgaps = [y for nm in ("Front", "Up", "Down", "Shelf") for y in arm_ys(LIFTS[nm][0])]
    for i, (a, b) in enumerate(gaps_split(PASS_RAIL[0], PASS_RAIL[1], pgaps)):
        t.box(f"Pass Rail {S} seg{i + 1}", sr(S, -105, -85), (a, b), (PZ + 30, PZ + 65),
              body=f"Pass Rail {S} seg{i + 1} (C-channel, gaps let the lift arms through)")
    for y in SCREWS:
        t.cyl(f"Pass Rail Screw {S} y{int(y)}", 15, 2200, [sx(S, -127.5), y, 100], "Z")
        t.box(f"Pass Rail Nut {S} y{int(y)}", sr(S, -120, -105), (y - 25, y + 25), (PZ + 30, PZ + 65))
        t.box(f"Pass Rail Step Motor {S} y{int(y)}", sr(S, -150, -105), (y - 25, y + 25), (50, 100))
    xgaps = [y for nm in ("Up", "Down") for y in arm_ys(LIFTS[nm][0])]
    for i, (a, b) in enumerate(gaps_split(XFER[0], XFER[1], xgaps)):
        t.box(f"Bottom Transfer Rail {S} seg{i + 1}", sr(S, -105, -85), (a, b), (ZQ + 30, ZQ + 65))
    for nm, (py, pz) in (("Pass", (500.0, PZ)), ("Transfer", (LIFTS["Down"][0], ZQ))):
        car = t.box(f"{nm} Carriage {S}", sr(S, -105, -36), (py - 90, py + 90), (pz + 66, pz + 90))
        for tag, p in zip(("Front", "Back"), CARRY_PINS):
            t.box(f"{nm} V-Block {S} {tag}", sr(S, -58, -36), (py + p - 15, py + p + 15), (pz + 90, pz + 109),
                  op="join", targets=[car])
        t.box(f"{nm} Carriage Motor {S}", sr(S, -100, -70), (py - 20, py + 20), (pz + 90, pz + 120))

for i, y in enumerate(UPR):
    t.box(f"Top Cross Member {i + 1}", (TUBE[0], MX - TUBE[0]), (y - 25, y + 25), FT)
for y in (UPR[0], UPR[-1]):
    t.box(f"Base Cross Member y{int(y)}", (TUBE[0], MX - TUBE[0]), (y - 25, y + 25), (0, 50))
# lift sides are synced electronically (no cross shaft: it would sit in the drones' path)
t.box("Walkway Catch Mesh", (-105, MX + 105), (WALK[0] + 25, WALK[1] - 25), (1900, 1910),
      body="Catch Mesh over the walkway (1.90 m clear below, drones pass at 1.94 m)")
py = 500.0
t.box("Layer Scan Camera", (420, 580), (py - 300, py - 260), (PZ + 210, PZ + 240),
      body="Layer Scan Camera (on the pass carriage cross bar)")
t.box("Pass Camera Bar", (-36, MX + 36), (py - 300, py - 280), (PZ + 240, PZ + 260))

# ---- bench dock (front): the service lift lowers a drone onto it ----
dy = LIFTS["Service"][0]
t.box("Bench Dock Top", (-100, MX + 100), (-2950, -2060), (720, 760), body="Bench Dock (760 mm work height)")
for i, (x, y) in enumerate(((-80, -2930), (MX + 80, -2930), (-80, -2080), (MX + 80, -2080))):
    t.box(f"Dock Leg {i + 1}", (x - 20, x + 20), (y - 20, y + 20), (0, 720))
for tag, (x0, x1) in (("Build", (1050, 1110)), ("Support", (1130, 1190))):
    t.box(f"Refill Feeder {tag}", (x0, x1), (dy - 60, dy + 60), (760, 800),
          body=f"Refill Feeder {tag} (pushes a full spool up into the pod)")
t.box("Spool Magazine", (980, 1300), (dy - 200, dy + 200), (100, 700), body="Spool Magazine (under the dock)")
t.box("Tool Drawers", (100, 700), (-2930, -2600), (60, 690), body="Tool Drawers (under bench)")
# operator standing at the dock front
fig = [t.box("Hips", (380, 620), (-3220, -3100), (850, 1000), body="Operator (standing at the dock)")]
t.box("Torso", (360, 640), (-3220, -3110), (1000, 1450), op="join", targets=fig)
t.cyl("Neck", 110, 60, [500, -3165, 1445], "Z", op="join", targets=fig)
t.cyl("Head", 200, 220, [500, -3165, 1500], "Z", op="join", targets=fig)
for x in (440, 560):
    t.cyl(f"Leg x{x}", 120, 850, [x, -3160, 0], "Z", op="join", targets=fig)
for x in (330, 670):
    t.cyl(f"Upper Arm x{x}", 90, 300, [x, -3170, 1130], "Z", op="join", targets=fig)
    t.cyl(f"Forearm x{x}", 80, 300, [x, -3170, 1160], [0, 0.9439, 0.3304], op="join", targets=fig)

# ---- shelf stack behind the down column ----
for side in "LR":
    t.box(f"Stack Floor Pad {side}", sr(side, -60, -35), (STACK_Y - 420, STACK_Y + 420), (0, 10))
    t.box(f"Bay Floor Pad {side}", sr(side, -60, -35), (100, 900), (0, 10))
    for k in range(STACK_N - 1):
        oz = STACK_Z[k]
        for tag, dy_ in (("Front", -400.0), ("Back", 400.0)):
            t.box(f"Stack Spacer {side} {tag} {k + 1}", sr(side, -60, -35), (STACK_Y + dy_ - 20, STACK_Y + dy_ + 20),
                  (oz + 65, oz + STACK_PITCH - 150))
t.dump("tower5.json")

PASSIVE, SHELF = f"{SC}/Passive Drone v5.sc", f"{SC}/Shelf v3.sc"
drones = [(PASSIVE, (500.0, PZ)),                      # A printing the legs
          (PASSIVE, (LIFTS["Up"][0], PZ)),             # B up the up column, waiting for the pass
          (PASSIVE, (LIFTS["Down"][0], ZQ)),           # C lead of the queue
          (PASSIVE, (LIFTS["Down"][0], ZQ + 430.0)),   # D in the queue
          (PASSIVE, (-1100.0, ZT)),                    # E on the top track over the walkway
          (PASSIVE, (dy, 980.0)),                      # F on the bench dock
          (SHELF, (500.0, SHELF0_Z))]
drones += [(SHELF, (STACK_Y, z)) for z in STACK_Z]
seen, ins = set(), []
for path, (y, z) in drones:
    p = {"path": path, "translate": [0, y, round(z, 3)], "structure": True}
    if path in seen: p["reuse"] = True
    seen.add(path)
    ins.append({"command": "component.insert_design", "params": p})
json.dump({"commands": t.c + ins}, open(f"{out}/tower5_all.json", "w"), indent=1)
print("tower5", len(t.c), "inserts", len(ins), "PZ", round(PZ, 1))
