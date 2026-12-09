"""Conveyor tower v6: the 600 x 600 standard. Garage size (~1.2 x 3.5 x 2.4 m), 1 m walkway open both sides,
bench + magazine at the front, front lift, build bay, UP column (one carriage per drone), DOWN column,
edge rack of empty shelves at the back.

Run: python gen_tower6.py <out_dir>
  -> drone6.json, shelf6.json, tower6.json

Axes: X across (along the drum), Y front -> back (prints travel -Y), Z up.
A drone's origin is its drum axis (drum X 0..600, R = 300/pi). Pins at X -80..-30 and 861..911,
so the machine is mirror-symmetric about X = 415.5 (x' = 831 - x).
No solid side or end plates: slim pin bars carry the pins, narrow hangers carry the drum bearings.
"""
import json, math, sys

out = sys.argv[1].rstrip("/")
L = 600.0
R = 300.0 / math.pi                 # 95.49: 600 mm circumference
MX = 831.0
TRACK_PINS = (-95.0, 95.0)
CARRY_PINS = (-45.0, 45.0)
PIN_Z = 110.0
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
    def rod(self, name, d, a, b, body=None, op="new", targets=None):
        v = [b[i] - a[i] for i in range(3)]
        n = math.sqrt(sum(x * x for x in v))
        return self.cyl(name, d, n, list(a), [x / n for x in v], body=body, op=op, targets=targets)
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


def pins(s, roller=True, zoff=0.0):
    names = []
    for side in "LR":
        for kind, ys in (("Track", TRACK_PINS), ("Carry", CARRY_PINS)):
            for tag, y in zip(("Front", "Back"), ys):
                x0 = PIN_TIP if side == "L" else MX + 30.0
                names.append(s.cyl(f"{kind} Pin {side} {tag}", 20, 50, [x0, y, PIN_Z + zoff], "X"))
                if kind == "Track" and roller:
                    rx = PIN_TIP if side == "L" else MX - (PIN_TIP + 18)
                    names.append(s.cyl(f"Track Roller {side} {tag}", 40, 18, [rx, y, PIN_Z + zoff], "X"))
    return names


# ======================= passive drone v6 (600 drum, 250 deep x 260 tall) =======================
d = Script()
d.cmd("parameters.add", name="DrumL", expression=f"{L} mm", comment="Drum length = print width (600 standard)")
d.cyl("Drum", 2 * R, L, [0, 0, 0], "X")
d.cyl("Drum Bore", 2 * R - 6, L - 10, [5, 0, 0], "X", op="cut", targets=["Drum"])
d.box("Fiducial Stripe", (0, L), (-5, 5), (R - 0.3, R + 1.2), op="join", targets=["Drum"])
d.cmd("solid.pattern.circular", name="Fiducial Stripes", features=["Fiducial Stripe"],
      axis={"origin": [0, 0, 0], "dir": [1, 0, 0]}, count=3)
d.cyl("Angle Mark Ring", 150, 3, [-3, 0, 0], "X", op="join", targets=["Drum"])

fr = []
for side in "LR":
    fr.append(d.box(f"Pin Bar {side}", sr(side, -30, -14), (-125, 125), (70, 150),
                    body=f"Pin Bar {side} (16 x 80 aluminium bar, carries the pins)"))
for tag, ys in (("Front", (-125, -105)), ("Back", (105, 125))):
    fr.append(d.box(f"Top Tube {tag}", (-30, 861), ys, (150, 165)))
    fr.append(d.box(f"Pod Bottom Tube {tag}", (612, 861), ys, (-85, -70)))
    fr.append(d.box(f"Pod Inner Post {tag}", (612, 624), ys, (-70, 150)))
    fr.append(d.box(f"Pod Outer Post {tag}", (845, 861), ys, (-70, 70)))
fr.append(d.box("Bearing Hanger L", (-30, -14), (-20, 20), (-30, 70), body="Bearing Hanger L (drum lift guide)"))
fr.append(d.box("Hanger Bar R", (604, 614), (-105, 105), (150, 165)))
fr.append(d.box("Bearing Hanger R", (604, 614), (-20, 20), (-30, 150), body="Bearing Hanger R (drum lift guide)"))
fr += pins(d)
fr.append(d.box("Drone ID Tag", (-32, -30), (-30, 30), (80, 140), body="Drone ID Tag (ArUco)"))
# side pod beside the drum end (X 612..861): two spools, extruders, battery, controller
fr.append(d.box("Pod Floor", (624, 845), (-105, 105), (-85, -81), body="Pod Floor (thin tray)"))
for tag, (x0, x1) in (("Build", (625, 676)), ("Support", (690, 741))):
    fr.append(d.cyl(f"Spool {tag}", 226, x1 - x0, [x0, 0, 35], "X",
                    body=f"Spool {tag} (230 x 55 on an 80 hub, ~1.6 kg, rewound at the dock)"))
    fr.append(d.cyl(f"Rim Gear {tag}", 230, 4, [x1, 0, 35], "X",
                    body=f"Rim Gear {tag} (dock pinion drives it from below)"))
fr.append(d.cyl("Spool Axle", 20, 143, [612, 0, 35], "X"))
for tag, x in (("Build", 650.0), ("Support", 715.0)):
    fr.append(d.rod(f"Fill Arm {tag}", 6, (x, -115, 158), (x, -30, 154),
                    body=f"Fill Arm {tag} (rests on the filament; pivot angle = spool fill)"))
    fr.append(d.cyl(f"Fill Roller {tag}", 16, 20, [x - 10, -30, 154], "X"))
fr.append(d.box("Extruder Build", (755, 835), (10, 60), (60, 130), body="Extruder Build (feeds the build head)"))
fr.append(d.box("Extruder Support", (755, 835), (-60, -10), (60, 130), body="Extruder Support"))
fr.append(d.box("Battery", (755, 835), (-100, -10), (-60, 40), body="Battery (LFP)"))
fr.append(d.box("Drone Controller", (755, 835), (10, 100), (-60, 40), body="Drone Controller + motor drives"))
fr.append(d.box("Charge Contact", (861, 865), (-30, 30), (75, 95), body="Charge Contact (lift carriages + dock)"))

mod = []
for side, xs in (("L", (-14, -4)), ("R", (600, 604))):
    xc = (xs[0] + xs[1]) / 2
    mod.append(d.box(f"Stage Carriage {side}", xs, (-25, 25), (-25, 25)))
    mod.append(d.rod(f"Heater Arm {side}", 10, (xc, -10, -20), (xc, -95, -72)))
    mod.append(d.rod(f"Wiper Arm {side}", 10, (xc, 10, -20), (xc, 100, -60)))
mod.append(d.cyl("Drum Axle", 25, 618, [-14, 0, 0], "X"))
mod.append(d.cyl("Drum Hub Motor", 80, 100, [450, 0, 0], "X", body="Drum Hub Motor (inside drum)"))
mod.append(d.box("Nip IR Heater", (5, 595), (-110, -80), (-93, -70), body="Nip IR Heater (line emitter + reflector)"))
mod.append(d.box("Drum Wiper Blade", (5, 595), (78, 84), (-75, -52), body="Drum Wiper Blade (after the nip)"))
mod.append(d.box("Waste Bin", (5, 595), (84, 122), (-92, -58), body="Waste Bin (wiper scrapings)"))
mod.append(d.box("X Beam", (-14, 604), (25, 45), (130, 165), body="X Beam (build head gantry)"))
mod.append(d.box("Support X Beam", (-14, 604), (108, 124), (50, 85), body="Support X Beam (support head gantry)"))
d.box("Printhead Carriage", (L / 2 - 15, L / 2 + 15), (-20, 25), (108, 165))
d.box("Heater Block", (L / 2 - 10, L / 2 + 10), (-10, 10), (100, 108))
d.cyl("Nozzle", 6, 4, [L / 2, 0, R + 1], "Z")
head = ["Printhead Carriage", "Heater Block", "Nozzle"]
# support head: a copy of the build head swung 40 deg around the drum toward +Y
d.cmd("solid.move", name="Support Head Copy", bodies=head, axis=[1, 0, 0],
      origin=[0, 0, 0], angle="-40 deg", copy=True)
for b in head:
    d.cmd("body.rename", body=f"{b} (2)", name=f"Support {b}")
for comp, bodies in {"Frame": fr, "Drum Module": mod, "Drum": ["Drum"], "Build Head": head,
                     "Support Head": [f"Support {b}" for b in head]}.items():
    d.comp(comp, bodies)
d.cmd("occurrence.ground", occurrence="Frame:1", grounded=True)
joint(d, "slider", "Drum Lift", "Frame", "Drum Module", [-22, 0, 0], [0, 0, 1], [[-20, 20]])
joint(d, "revolute", "Drum Spin", "Drum Module", "Drum", [0, 0, 0], [1, 0, 0])
joint(d, "slider", "Build Head X", "Drum Module", "Build Head", [L / 2, 0, R + 30], [1, 0, 0], [[-270, 270]])
S40, C40 = math.sin(math.radians(40)), math.cos(math.radians(40))
joint(d, "slider", "Support Head X", "Drum Module", "Support Head",
      [L / 2, (R + 30) * S40, (R + 30) * C40], [1, 0, 0], [[-270, 270]])
d.dump("drone6.json")
print("drone6", len(d.c))

# ======================= shelf v6 (600 x 600 bed, 60 thick, pins at bed level) =======================
# origin = the pin frame (same as a drone's): pins at Z 110, bed top at Z 130.
sh = Script()
frame = sh.box("Side Rail L", (-30, -10), (-300, 300), (70, 130), body="Shelf Frame (carbon tubes)")
sh.box("Side Rail R", (841, 861), (-300, 300), (70, 130), op="join", targets=[frame])
for tag, ys in (("Front", (-300, -280)), ("Mid", (-10, 10)), ("Back", (280, 300))):
    sh.box(f"Cross Beam {tag}", (-10, 841), ys, (70, 100), op="join", targets=[frame])
sh.box("Bed Edge Rail", (600, 620), (-280, 280), (70, 100), op="join", targets=[frame])
sh.box("Build Bed", (0, L), (-300, 300), (100, 130), body="Build Bed (30 mm carbon honeycomb, 600 x 600)")
pins(sh, roller=False)
for side in "LR":
    for tag, y in (("Front", -250.0), ("Back", 250.0)):
        sh.box(f"Caliper {side} {tag}", sr(side, -103, -30), (y - 15, y + 15), (75, 95),
               body=f"Caliper {side} {tag} (spring clamp on the wall blade)")
sh.dump("shelf6.json")
print("shelf6", len(sh.c))

# ======================= tower v6 =======================
ZT = 2160.0                     # drone axis on the top track (drone top 2325, bottom 2064)
FT = (2350.0, 2400.0)           # top frame members
BED_Z = 80.0                    # floor shelf bed top
PART_TOP = 1300.0
PZ = PART_TOP + R               # pass height = part top + R (1395.5)
LV = [100.0 + R + 300.0 * k for k in range(5)]     # column slots, pitch 300; LV[4] = PZ
SHELF0_Z = BED_Z - 130.0        # floor shelf origin (-50)
Y_SERV, Y_FRONT, Y_UP, Y_DOWN = -1800.0, -440.0, 450.0, 750.0
Z_DOCK = 900.0
BENCH = (-2190.0, -1590.0)
WALK = (-1590.0, -590.0)
RACK = (900.0, 1250.0)
UPR = (-2215.0, -1565.0, -615.0, -300.0, 300.0, 600.0, 900.0, 1275.0)
LIFTS = {"Service": (Y_SERV, 760.0), "Front": (Y_FRONT, 50.0), "Up": (Y_UP, 50.0), "Down": (Y_DOWN, 50.0)}
BLADES = (-250.0, 250.0)
SCREWS = (-570.0, 0.0, 520.0)
TRACK = (Y_SERV - 150.0, Y_DOWN + 150.0)
PASS_RAIL = (Y_FRONT - 150.0, Y_UP + 150.0)
XFER = (Y_UP - 150.0, Y_DOWN + 150.0)
Y0, Y1 = UPR[0] - 25, UPR[-1] + 25
TUBE = (-170.0, -120.0)


def gaps_split(y0, y1, gaps, w=30):
    segs, cur = [], y0
    for g in sorted(gaps):
        if g - w > cur: segs.append((cur, g - w))
        cur = max(cur, g + w)
    if cur < y1: segs.append((cur, y1))
    return [s for s in segs if s[1] - s[0] > 5]


def arm_ys(yl): return [yl + p for p in TRACK_PINS]


t = Script()
# ---- printed part on the floor shelf (1.22 m tall, top at 1300) ----
part = t.cyl("Part Base", 380, 60, [300, 0, BED_Z], "Z", body="Printed Part (1.22 m, top layer at Z 1300)")
t.cone("Part Lower", 190, 120, 560, [300, 0, BED_Z + 60], op="join", targets=[part])
t.cone("Part Upper", 120, 175, 600, [300, 0, BED_Z + 620], op="join", targets=[part])

for side in "LR":
    S = side
    for i, y in enumerate(UPR):
        t.box(f"Upright {S}{i + 1}", sr(S, *TUBE), (y - 25, y + 25), (0, FT[1]), body=f"Upright {S}{i + 1} (50x50 steel)")
    t.box(f"Top Longitudinal {S}", sr(S, *TUBE), (Y0, Y1), FT)
    for tag, (a, b) in (("Front", (Y0, WALK[0] + 25)), ("Back", (WALK[1] - 25, Y1))):
        t.box(f"Base Longitudinal {S} {tag}", sr(S, *TUBE), (a, b), (0, 50))
    xb = sx(S, -185)
    for tag, (ya, yb) in (("Bench", (UPR[0], UPR[1])), ("Rack", (UPR[6], UPR[7]))):
        t.rod(f"Side Brace {S} {tag} A", 30, (xb, ya, 60), (xb, yb, FT[0] - 20))
        t.rod(f"Side Brace {S} {tag} B", 30, (xb, yb, 60), (xb, ya, FT[0] - 20))
    for tag, (ya, yb) in (("Front", (WALK[0], WALK[0] + 300)), ("Rear", (WALK[1], WALK[1] - 300))):
        t.rod(f"Walkway Knee Brace {S} {tag}", 30, (xb, ya, 2050), (xb, yb, FT[0] - 5))
    for yb in BLADES:
        t.box(f"Clamp Blade {S} {int(yb)}", sr(S, -120, -105), (yb - 6, yb + 6), (0, 2300),
              body=f"Clamp Blade {S} {int(yb)} (shelf calipers grip it)")
    # ---- lifts: guides + belt + motor in the wall ----
    for nm, (yl, z0) in LIFTS.items():
        for tag, ya in zip(("Front", "Back"), arm_ys(yl)):
            t.box(f"{nm} Lift Guide {S} {tag}", sr(S, -135, -122), (ya - 10, ya + 10), (z0, FT[0]))
        t.box(f"{nm} Lift Belt {S}", sr(S, -135, -125), (yl - 8, yl + 8), (z0 + 30, FT[0] - 60))
        t.box(f"{nm} Lift Motor {S}", sr(S, -150, -122), (yl - 30, yl + 30), (FT[0] - 55, FT[0] - 5))
    # ---- top track (front lift -> DOWN column, and forward over the walkway to the service drop) ----
    tgaps = [y for nm in ("Service", "Front", "Down") for y in arm_ys(LIFTS[nm][0])]
    for i, (a, b) in enumerate(gaps_split(TRACK[0], TRACK[1], tgaps)):
        t.box(f"Top Track {S} seg{i + 1}", sr(S, -80, -60), (a, b), (ZT + 70, ZT + 89))
    for i, y in enumerate(UPR):
        if not TRACK[0] < y < TRACK[1]: continue
        if any(abs(y - g) < 50 for g in tgaps): continue
        t.box(f"Track Hanger {S}{i + 1}", sr(S, -120, -105), (y - 15, y + 15), (ZT + 50, FT[0]))
        t.box(f"Track Hanger Foot {S}{i + 1}", sr(S, -105, -60), (y - 15, y + 15), (ZT + 50, ZT + 70))
    t.box(f"Top Shuttle Belt {S}", sr(S, -105, -90), TRACK, (ZT + 140, ZT + 155),
          body=f"Top Shuttle Belt {S} (dogs push the track rollers)")
    # ---- pass rail (rides up the screws with the part) + bottom transfer rail ----
    pgaps = [y for nm in ("Front", "Up") for y in arm_ys(LIFTS[nm][0])]
    for i, (a, b) in enumerate(gaps_split(PASS_RAIL[0], PASS_RAIL[1], pgaps)):
        t.box(f"Pass Rail {S} seg{i + 1}", sr(S, -105, -85), (a, b), (PZ + 20, PZ + 55),
              body=f"Pass Rail {S} seg{i + 1} (C-channel, gaps let the lift arms through)")
    for y in SCREWS:
        t.cyl(f"Pass Rail Screw {S} y{int(y)}", 15, 2200, [sx(S, -127.5), y, 100], "Z")
        t.box(f"Pass Rail Nut {S} y{int(y)}", sr(S, -120, -105), (y - 25, y + 25), (PZ + 20, PZ + 55))
        t.box(f"Pass Rail Step Motor {S} y{int(y)}", sr(S, -150, -105), (y - 25, y + 25), (50, 100))
    xgaps = [y for nm in ("Up", "Down") for y in arm_ys(LIFTS[nm][0])]
    for i, (a, b) in enumerate(gaps_split(XFER[0], XFER[1], xgaps)):
        t.box(f"Bottom Transfer Rail {S} seg{i + 1}", sr(S, -105, -85), (a, b), (LV[0] + 20, LV[0] + 55))
    # ---- floor pads for the floor shelf ----
    t.box(f"Bay Floor Pad {S}", sr(S, -30, -10), (-280, 280), (0, 20))

for i, y in enumerate(UPR):
    t.box(f"Top Cross Member {i + 1}", (TUBE[0], MX - TUBE[0]), (y - 25, y + 25), FT)
for y in (UPR[0], UPR[-1]):
    t.box(f"Base Cross Member y{int(y)}", (TUBE[0], MX - TUBE[0]), (y - 25, y + 25), (0, 50))
t.box("Walkway Catch Mesh", (-105, MX + 105), (WALK[0] + 25, WALK[1] - 25), (2020, 2030),
      body="Catch Mesh over the walkway (2.02 m clear below)")

# ---- bench (front): 600 deep, 760 high, magazine on top at the back, rewind dock under the service drop ----
t.box("Bench Top", (-100, MX + 100), BENCH, (720, 760), body="Bench (760 mm work height, 600 deep)")
for i, (x, y) in enumerate(((-80, BENCH[0] + 20), (MX + 80, BENCH[0] + 20), (-80, BENCH[1] - 20), (MX + 80, BENCH[1] - 20))):
    t.box(f"Bench Leg {i + 1}", (x - 20, x + 20), (y - 20, y + 20), (0, 720))
t.box("Tool Drawers", (100, 560), (BENCH[0] + 20, BENCH[1] - 20), (60, 690), body="Tool Drawers (under bench)")
t.box("Spool Magazine", (590, 880), (BENCH[0] + 10, BENCH[0] + 230), (760, 1260),
      body="Bulk Spool Magazine (rewind source, on the bench at the back)")
t.box("Rewind Dock", (600, 870), (Y_SERV - 80, Y_SERV + 80), (760, 790), body="Rewind Dock (couples to the pod rim gears)")
for tag, x in (("Build", 650.0), ("Support", 715.0)):
    t.cyl(f"Dock Pinion {tag}", 24, 20, [x - 10, Y_SERV, Z_DOCK - 92], "X")
    t.box(f"Dock Pinion Post {tag}", (x - 6, x + 6), (Y_SERV - 8, Y_SERV + 8), (790, Z_DOCK - 98))
for side in "LR":
    for tag, ya in zip(("Front", "Back"), arm_ys(Y_SERV)):
        t.box(f"Dock Cradle {side} {tag}", sr(side, -70, -40), (ya - 15, ya + 15), (760, Z_DOCK + PIN_Z - 10))
# operator standing in the walkway, facing the bench (-Y)
YC = -1330.0
fig = [t.box("Hips", (380, 620), (YC - 55, YC + 55), (850, 1000), body="Operator (in the walkway, at the bench)")]
t.box("Torso", (360, 640), (YC - 55, YC + 55), (1000, 1450), op="join", targets=fig)
t.cyl("Neck", 110, 60, [500, YC, 1445], "Z", op="join", targets=fig)
t.cyl("Head", 200, 220, [500, YC, 1500], "Z", op="join", targets=fig)
for x in (440, 560):
    t.cyl(f"Leg x{x}", 120, 850, [x, YC, 0], "Z", op="join", targets=fig)
for x in (330, 670):
    t.cyl(f"Upper Arm x{x}", 90, 300, [x, YC - 5, 1130], "Z", op="join", targets=fig)
    t.cyl(f"Forearm x{x}", 80, 300, [x, YC - 5, 1160], [0, -0.9439, 0.3304], op="join", targets=fig)

# ---- edge rack (behind DOWN): empty shelves standing on edge, garage-door tilt carriage ----
for k in range(5):
    y = RACK[0] + 45 + 62 * k
    sb = t.box(f"Rack Shelf {k + 1} Bed", (0, L), (y, y + 30), (80, 680), body=f"Rack Shelf {k + 1} (empty, on edge)")
    for side in "LR":
        t.box(f"Rack Shelf {k + 1} Rail {side}", sr(side, -30, -10), (y - 15, y + 45), (80, 680), op="join", targets=[sb])
for side in "LR":
    t.box(f"Rack Floor Rail {side}", sr(side, -40, 0), RACK, (0, 80), body=f"Rack Floor Rail {side}")
    x = sx(side, -95)
    t.rod(f"Tilt Track {side} Vertical", 16, (x, RACK[1] - 20, 80), (x, RACK[1] - 20, 760))
    t.rod(f"Tilt Track {side} Curve", 16, (x, RACK[1] - 20, 760), (x, RACK[1] - 140, 900))
    t.rod(f"Tilt Track {side} Top", 16, (x, RACK[1] - 140, 900), (x, RACK[0] + 20, 900))
    t.box(f"Tilt Carriage {side}", sr(side, -105, -85), (RACK[1] - 60, RACK[1] - 10), (700, 760),
          body=f"Tilt Carriage {side} (garage-door style, tips a shelf flat)")
t.dump("tower6.json")
print("tower6", len(t.c), "PZ", round(PZ, 2), "LV", [round(v, 1) for v in LV])
