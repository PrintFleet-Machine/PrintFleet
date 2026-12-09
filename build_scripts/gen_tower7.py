"""Conveyor tower v7 (loop layout of 2026-12-02): drum 600 circumference (dia 191) x 1000 long.

Run: python gen_tower7.py <out_dir>
  -> drone7.json, shelf7.json, puller7.json, tower7.json

Loops (side view, -Y = front = left):
  lift loop     Y -440, from the print pass up to the top (ZT)
  overhead return loop  clockwise belt loop: top run ZT carries drones +Y from the lift to the refill
                station end (Y 1050); drones wrap round the right end and hang under the bottom run (ZB),
                which carries them back -Y to the queue loop
  queue loop    DOWN side Y 750 (from ZB, under the overhead) -> bottom transfer -> UP side Y 450 -> print hold
  refill spur   straight on past the right end of the top run (Y 1050 -> 1350), above the shelf storage;
                a puller hooks a drone off the loop, rewinds its spools, and pushes it back
  service column  front (Y -800): a short reversible spur at the top run level takes a drone left from the
                lift loop top; the service carriage lowers it to the operator (drone axis Z 967) and back up
Axes: X across (along the drum), Y front -> back, Z up. Mirror-symmetric about X = MX/2.
No solid side or end plates: slim pin bars, narrow hangers.
"""
import json, math, sys

out = sys.argv[1].rstrip("/")
L = 1000.0
R = 300.0 / math.pi                 # 95.49: 600 mm circumference
DL = L - 600.0                      # pod shift versus v6
MX = 831.0 + DL                     # 1231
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
    def sphere(self, name, d, center, body=None):
        self.cmd("solid.sphere", name=name, diameter=d, center=list(center), operation="new", body_name=body or name)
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


# ======================= passive drone v7 (drum 191 x 1000) =======================
P = DL                                   # add to every v6 pod X
d = Script()
d.cmd("parameters.add", name="DrumL", expression=f"{L} mm", comment="Drum length = print width (1000 for this study)")
d.cyl("Drum", 2 * R, L, [0, 0, 0], "X", body="Drum (rolled sheet, riveted over internal rings)")
D = "Drum (rolled sheet, riveted over internal rings)"
d.cyl("Drum Bore", 2 * R - 6, L - 10, [5, 0, 0], "X", op="cut", targets=[D])
d.box("Fiducial Stripe", (0, L), (-5, 5), (R - 0.3, R + 1.2), op="join", targets=[D])
d.cmd("solid.pattern.circular", name="Fiducial Stripes", features=["Fiducial Stripe"],
      axis={"origin": [0, 0, 0], "dir": [1, 0, 0]}, count=3)
d.cyl("Angle Mark Ring", 150, 3, [-3, 0, 0], "X", op="join", targets=[D])
for k in range(1, 4):
    d.cyl(f"Inner Ring {k}", 2 * R - 6, 4, [k * L / 4, 0, 0], "X", op="join", targets=[D])

fr = []
for side in "LR":
    fr.append(d.box(f"Pin Bar {side}", sr(side, -30, -14), (-125, 125), (70, 150),
                    body=f"Pin Bar {side} (16 x 80 aluminium bar, carries the pins)"))
for tag, ys in (("Front", (-125, -105)), ("Back", (105, 125))):
    fr.append(d.box(f"Top Tube {tag}", (-30, 861 + P), ys, (150, 165)))
    fr.append(d.box(f"Pod Bottom Tube {tag}", (612 + P, 861 + P), ys, (-85, -70)))
    fr.append(d.box(f"Pod Inner Post {tag}", (612 + P, 624 + P), ys, (-70, 150)))
    fr.append(d.box(f"Pod Outer Post {tag}", (845 + P, 861 + P), ys, (-70, 70)))
fr.append(d.box("Bearing Hanger L", (-30, -14), (-20, 20), (-30, 70), body="Bearing Hanger L (drum lift guide)"))
fr.append(d.box("Hanger Bar R", (604 + P, 614 + P), (-105, 105), (150, 165)))
fr.append(d.box("Bearing Hanger R", (604 + P, 614 + P), (-20, 20), (-30, 150), body="Bearing Hanger R (drum lift guide)"))
fr += pins(d)
fr.append(d.box("Drone ID Tag", (-32, -30), (-30, 30), (80, 140), body="Drone ID Tag (ArUco)"))
fr.append(d.box("Pod Floor", (624 + P, 845 + P), (-105, 105), (-85, -81), body="Pod Floor (thin tray)"))
for tag, (x0, x1) in (("Build", (625, 676)), ("Support", (690, 741))):
    fr.append(d.cyl(f"Spool {tag}", 226, x1 - x0, [x0 + P, 0, 35], "X",
                    body=f"Spool {tag} (230 x 55 on an 80 hub, rewound at the refill station)"))
    fr.append(d.cyl(f"Rim Gear {tag}", 230, 4, [x1 + P, 0, 35], "X",
                    body=f"Rim Gear {tag} (refill pinion drives it from below)"))
fr.append(d.cyl("Spool Axle", 20, 143, [612 + P, 0, 35], "X"))
for tag, x in (("Build", 650.0 + P), ("Support", 715.0 + P)):
    fr.append(d.rod(f"Fill Arm {tag}", 6, (x, -115, 158), (x, -30, 154),
                    body=f"Fill Arm {tag} (rests on the filament; pivot angle = spool fill)"))
    fr.append(d.cyl(f"Fill Roller {tag}", 16, 20, [x - 10, -30, 154], "X"))
fr.append(d.box("Extruder Build", (755 + P, 835 + P), (10, 60), (60, 130), body="Extruder Build (feeds the build head)"))
fr.append(d.box("Extruder Support", (755 + P, 835 + P), (-60, -10), (60, 130), body="Extruder Support"))
fr.append(d.box("Battery", (755 + P, 835 + P), (-100, -10), (-60, 40), body="Battery (LFP)"))
fr.append(d.box("Drone Controller", (755 + P, 835 + P), (10, 100), (-60, 40), body="Drone Controller + motor drives"))
fr.append(d.box("Charge Contact", (861 + P, 865 + P), (-30, 30), (75, 95), body="Charge Contact (lift carriages + dock)"))

mod = []
for side, xs in (("L", (-14, -4)), ("R", (L, L + 4))):
    xc = (xs[0] + xs[1]) / 2
    mod.append(d.box(f"Stage Carriage {side}", xs, (-25, 25), (-25, 25)))
    mod.append(d.rod(f"Heater Arm {side}", 10, (xc, -10, -20), (xc, -95, -72)))
    mod.append(d.rod(f"Wiper Arm {side}", 10, (xc, 10, -20), (xc, 100, -60)))
mod.append(d.cyl("Drum Axle", 25, L + 18, [-14, 0, 0], "X"))
mod.append(d.cyl("Drum Hub Motor", 80, 100, [L - 150, 0, 0], "X", body="Drum Hub Motor (inside drum)"))
mod.append(d.box("Nip IR Heater", (5, L - 5), (-110, -80), (-93, -70), body="Nip IR Heater (line emitter + reflector)"))
mod.append(d.box("Drum Wiper Blade", (5, L - 5), (78, 84), (-75, -52), body="Drum Wiper Blade (after the nip)"))
mod.append(d.box("Waste Bin", (5, L - 5), (84, 122), (-92, -58), body="Waste Bin (wiper scrapings)"))
mod.append(d.box("X Beam", (-14, L + 4), (25, 45), (130, 165), body="X Beam (build head gantry)"))
mod.append(d.box("Support X Beam", (-14, L + 4), (108, 124), (50, 85), body="Support X Beam (support head gantry)"))
d.box("Printhead Carriage", (L / 2 - 15, L / 2 + 15), (-20, 25), (108, 165))
d.box("Heater Block", (L / 2 - 10, L / 2 + 10), (-10, 10), (100, 108))
d.cyl("Nozzle", 6, 4, [L / 2, 0, R + 1], "Z")
head = ["Printhead Carriage", "Heater Block", "Nozzle"]
d.cmd("solid.move", name="Support Head Copy", bodies=head, axis=[1, 0, 0],
      origin=[0, 0, 0], angle="-40 deg", copy=True)
for b in head:
    d.cmd("body.rename", body=f"{b} (2)", name=f"Support {b}")
for comp, bodies in {"Frame": fr, "Drum Module": mod, "Drum": [D], "Build Head": head,
                     "Support Head": [f"Support {b}" for b in head]}.items():
    d.comp(comp, bodies)
d.cmd("occurrence.ground", occurrence="Frame:1", grounded=True)
joint(d, "slider", "Drum Lift", "Frame", "Drum Module", [-22, 0, 0], [0, 0, 1], [[-20, 20]])
joint(d, "revolute", "Drum Spin", "Drum Module", "Drum", [0, 0, 0], [1, 0, 0])
HX = L / 2 - 40
joint(d, "slider", "Build Head X", "Drum Module", "Build Head", [L / 2, 0, R + 30], [1, 0, 0], [[-HX, HX]])
S40, C40 = math.sin(math.radians(40)), math.cos(math.radians(40))
joint(d, "slider", "Support Head X", "Drum Module", "Support Head",
      [L / 2, (R + 30) * S40, (R + 30) * C40], [1, 0, 0], [[-HX, HX]])
d.dump("drone7.json")
print("drone7", len(d.c))

# ======================= shelf v7 (1000 x 600 bed) =======================
sh = Script()
frame = sh.box("Side Rail L", (-30, -10), (-300, 300), (70, 130), body="Shelf Frame (carbon tubes)")
sh.box("Side Rail R", (MX - 30, MX - 10), (-300, 300), (70, 130), op="join", targets=[frame])
for tag, ys in (("Front", (-300, -280)), ("Mid", (-10, 10)), ("Back", (280, 300))):
    sh.box(f"Cross Beam {tag}", (-10, MX - 30), ys, (70, 100), op="join", targets=[frame])
sh.box("Bed Edge Rail", (L, L + 20), (-280, 280), (70, 100), op="join", targets=[frame])
sh.box("Build Bed", (0, L), (-300, 300), (100, 130), body="Build Bed (30 mm carbon honeycomb, 1000 x 600)")
pins(sh, roller=False)
sh.dump("shelf7.json")
print("shelf7", len(sh.c))

# ======================= refill puller (hooks a drone off the loop and back) =======================
# origin = drum axis of the drone it pulls; moves in Y only.
pu = Script()
pb = []
for side in "LR":
    pb.append(pu.box(f"Puller Carriage {side}", sr(side, -120, -95), (-60, 60), (168, 200),
                     body=f"Puller Carriage {side} (runs on the puller rail)"))
    pb.append(pu.box(f"Hook Arm {side}", sr(side, -112, -100), (-110, -98), (95, 168)))
    pb.append(pu.box(f"Hook {side}", sr(side, -112, -78), (-110, -98), (95, 105),
                     body=f"Hook {side} (drops behind the front track pin)"))
pu.box("Puller Cross Tube", (-120, MX + 120), (-15, 15), (170, 186), body="Puller Cross Tube")
pu.dump("puller7.json")
print("puller7", len(pu.c))

# ======================= service carriage (rides the service column, drone sits on it) =======================
# origin = drum axis of the drone it carries. Arms sit beside the column guides (inside the rail gaps) and a
# short fork reaches under each track pin, inboard of the track rail.
sc = Script()
scb = []
for side in "LR":
    for tag, yp in zip(("Front", "Back"), TRACK_PINS):
        scb.append(sc.box(f"Carriage Shoe {side} {tag}", sr(side, -142, -116), (yp + 11, yp + 32), (40, 150),
                          body=f"Carriage Shoe {side} {tag} (runs on the service column guide)"))
        scb.append(sc.box(f"Carriage Arm {side} {tag}", sr(side, -116, -58), (yp + 12, yp + 28), (80, 100)))
        scb.append(sc.box(f"Carriage Fork {side} {tag}", sr(side, -58, -34), (yp - 12, yp + 28), (80, 100),
                          body=f"Carriage Fork {side} {tag} (under the track pin)"))
for b in scb:
    sc.cmd("appearance.assign", bodies=[b], color="#e07a1f")
sc.dump("service7.json")
print("service7", len(sc.c))

# ======================= operator (stick-simple person, faces +Y, shoulders at Z 1450) =======================
SHOULDER_Z, ARM_L = 1450.0, 650.0
op = Script()
c = MX / 2
body, arms = [], []
for sgn in (-1, 1):
    body.append(op.box(f"Shoe {'L' if sgn < 0 else 'R'}", (c + sgn * 110 - 60, c + sgn * 110 + 60), (-50, 170), (0, 50)))
    body.append(op.cyl(f"Leg {'L' if sgn < 0 else 'R'}", 130, 820, [c + sgn * 110, 0, 50], "Z"))
body.append(op.box("Pelvis", (c - 200, c + 200), (-95, 95), (850, 990)))
body.append(op.box("Torso", (c - 210, c + 210), (-110, 110), (980, 1480)))
body.append(op.cyl("Neck", 90, 90, [c, 0, 1470], "Z"))
body.append(op.sphere("Head", 230, [c, 0, 1670]))
for sgn, nm in ((-1, "L"), (1, "R")):
    x = c + sgn * 255
    arms.append(op.sphere(f"Shoulder {nm}", 115, [x, 0, SHOULDER_Z]))
    arms.append(op.cyl(f"Arm {nm}", 90, ARM_L, [x, 0, SHOULDER_Z - ARM_L], "Z"))
    arms.append(op.sphere(f"Hand {nm}", 105, [x, 0, SHOULDER_Z - ARM_L]))
for b, col in [(b, "#2c3e57") for b in body if b.startswith(("Shoe", "Leg", "Pelvis"))] + \
              [(b, "#3d7fc4") for b in body + arms if b.startswith(("Torso", "Shoulder", "Arm"))] + \
              [(b, "#e5b48f") for b in body + arms if b.startswith(("Head", "Neck", "Hand"))]:
    op.cmd("appearance.assign", bodies=[b], color=col)
op.comp("Body", body)
op.comp("Arms", arms)
op.cmd("occurrence.ground", occurrence="Body:1", grounded=True)
joint(op, "revolute", "Shoulder", "Body", "Arms", [c, 0, SHOULDER_Z], [1, 0, 0])
op.dump("operator7.json")
print("operator7", len(op.c))

# ======================= tower v7 =======================
ZT = 2160.0                     # top run of the overhead return (drone axis)
ZB = 1830.0                     # bottom run of the overhead return (drone axis, hanging)
FT = (2350.0, 2400.0)
BED_Z = 80.0
PART_TOP = 1300.0
PZ = PART_TOP + R               # pass height 1395.5
Z0 = 100.0 + R                  # queue bottom (drone axis)
SHELF0_Z = BED_Z - 130.0
Y_SERV, Y_FRONT, Y_UP, Y_DOWN = -800.0, -440.0, 450.0, 750.0
Y_END, Y_ST = 1050.0, 1350.0    # right end of the overhead loop, refill station
UPR = (-950.0, -625.0, -300.0, 300.0, 600.0, 900.0, 1175.0, 1550.0)
LIFTS = {"Service": (Y_SERV, 850.0), "Front": (Y_FRONT, PZ - 150), "Up": (Y_UP, 50.0), "Down": (Y_DOWN, 50.0)}
LIFT_TOP = {"Service": FT[0], "Front": FT[0], "Up": PZ + 200, "Down": ZB + 170}
BLADES = (-250.0, 250.0)
SCREWS = (-570.0, 0.0, 520.0)
TOP_RUN = (Y_SERV - 150.0, Y_END + 60.0)   # front part (Y < -590) = service spur
SPUR = (Y_END + 60.0, Y_ST + 150.0)
BOT_RUN = (Y_DOWN - 150.0, Y_END + 60.0)
PASS_RAIL = (Y_FRONT - 150.0, Y_UP + 150.0)
XFER = (Y_UP - 150.0, Y_DOWN + 150.0)
Y0, Y1 = UPR[0] - 25, UPR[-1] + 25
TUBE = (-170.0, -120.0)
PUL_D = ZT - ZB                 # overhead end sprocket diameter (centre between the runs)


def gaps_split(y0, y1, gaps, w=30):
    segs, cur = [], y0
    for g in sorted(gaps):
        if g - w > cur: segs.append((cur, g - w))
        cur = max(cur, g + w)
    if cur < y1: segs.append((cur, y1))
    return [s for s in segs if s[1] - s[0] > 5]


def arm_ys(yl): return [yl + p for p in TRACK_PINS]


t = Script()
part = t.cyl("Part Base", 380, 60, [L / 2, 0, BED_Z], "Z", body="Printed Part (1.22 m, top layer at Z 1300)")
t.cone("Part Lower", 190, 120, 560, [L / 2, 0, BED_Z + 60], op="join", targets=[part])
t.cone("Part Upper", 120, 175, 600, [L / 2, 0, BED_Z + 620], op="join", targets=[part])

for side in "LR":
    S = side
    for i, y in enumerate(UPR):
        t.box(f"Upright {S}{i + 1}", sr(S, *TUBE), (y - 25, y + 25), (0, FT[1]), body=f"Upright {S}{i + 1} (50x50 steel)")
    t.box(f"Top Longitudinal {S}", sr(S, *TUBE), (Y0, Y1), FT)
    t.box(f"Base Longitudinal {S}", sr(S, *TUBE), (Y0, Y1), (0, 50))
    xb = sx(S, -185)
    for tag, (ya, yb) in (("Front", (UPR[0], UPR[1])), ("Back", (UPR[6], UPR[7]))):
        t.rod(f"Side Brace {S} {tag} A", 30, (xb, ya, 60), (xb, yb, FT[0] - 20))
        t.rod(f"Side Brace {S} {tag} B", 30, (xb, yb, 60), (xb, ya, FT[0] - 20))
    for yb in BLADES:
        t.box(f"Clamp Blade {S} {int(yb)}", sr(S, -120, -105), (yb - 6, yb + 6), (0, 1250),
              body=f"Clamp Blade {S} {int(yb)} (shelf calipers grip it)")
    # ---- columns: guides + belt + motor in the wall ----
    for nm, (yl, z0) in LIFTS.items():
        zt = LIFT_TOP[nm]
        for tag, ya in zip(("Front", "Back"), arm_ys(yl)):
            t.box(f"{nm} Column Guide {S} {tag}", sr(S, -135, -122), (ya - 10, ya + 10), (z0, zt))
        t.box(f"{nm} Column Belt {S}", sr(S, -135, -125), (yl - 8, yl + 8), (z0 + 30, zt - 60))
        t.box(f"{nm} Column Motor {S}", sr(S, -150, -122), (yl - 30, yl + 30), (zt - 55, zt - 5) if zt < FT[0] else (FT[0] - 55, FT[0] - 5))
    # ---- overhead return loop: top run + bottom run rails, belt loop round two end sprockets ----
    tgaps = arm_ys(Y_FRONT) + arm_ys(Y_SERV)
    for i, (a, b) in enumerate(gaps_split(TOP_RUN[0], TOP_RUN[1], tgaps)):
        t.box(f"Return Top Rail {S} seg{i + 1}", sr(S, -80, -60), (a, b), (ZT + 70, ZT + 89),
              body=f"Return Top Rail {S} seg{i + 1} (track rollers ride on it)")
    bgaps = [y for y in arm_ys(Y_DOWN)]
    for i, (a, b) in enumerate(gaps_split(BOT_RUN[0], BOT_RUN[1], bgaps)):
        t.box(f"Return Bottom Rail {S} seg{i + 1}", sr(S, -80, -60), (a, b), (ZB + 70, ZB + 89),
              body=f"Return Bottom Rail {S} seg{i + 1} (drones hang from it)")
    ya, yb = Y_FRONT + 60.0, Y_END
    zc = (ZT + ZB) / 2 + 147.5
    t.box(f"Return Belt Top {S}", sr(S, -105, -90), (ya, yb), (zc + PUL_D / 2 - 5, zc + PUL_D / 2 + 5),
          body=f"Return Belt Top {S} (clockwise; dogs push the track rollers)")
    t.box(f"Return Belt Bottom {S}", sr(S, -105, -90), (ya, yb), (zc - PUL_D / 2 - 5, zc - PUL_D / 2 + 5),
          body=f"Return Belt Bottom {S}")
    # service spur: short reversible belt from the lift loop top to the service column
    t.box(f"Service Spur Belt {S}", sr(S, -105, -90), (Y_SERV - 30, Y_FRONT - 40),
          (zc + PUL_D / 2 - 5, zc + PUL_D / 2 + 5), body=f"Service Spur Belt {S} (reversible)")
    for tag, y in (("Front", Y_SERV - 30), ("Back", Y_FRONT - 40)):
        t.cyl(f"Service Spur Pulley {S} {tag}", 50, 15, [sr(S, -105, -90)[0], y, zc + PUL_D / 2 - 25], "X")
    t.box(f"Service Spur Motor {S}", sr(S, -160, -105), (Y_SERV - 70, Y_SERV + 10), (zc + PUL_D / 2 - 60, zc + PUL_D / 2))
    for tag, y in (("Front", ya), ("Back", yb)):
        t.cyl(f"Return Sprocket {S} {tag}", PUL_D + 10, 15, [sr(S, -105, -90)[0], y, zc], "X",
              body=f"Return Sprocket {S} {tag}")
    t.box(f"Return Drive Motor {S}", sr(S, -160, -105), (yb - 40, yb + 40), (zc - 40, zc + 40))
    for i, y in enumerate((-150.0, 150.0, 450.0, 750.0)):
        t.box(f"Return Hanger {S}{i + 1}", sr(S, -120, -100), (y - 12, y + 12), (ZB + 89, FT[0]))
        t.box(f"Return Hanger Foot {S}{i + 1}", sr(S, -100, -60), (y - 12, y + 12), (ZB + 60, ZB + 70))
    # ---- refill spur: straight on past the right end, on the same level as the top run ----
    t.box(f"Spur Rail {S}", sr(S, -80, -60), SPUR, (ZT + 70, ZT + 89), body=f"Refill Spur Rail {S}")
    t.box(f"Puller Rail {S}", sr(S, -120, -105), (Y_END - 60, Y_ST + 120), (ZT + 150, ZT + 166),
          body=f"Puller Rail {S} (hook carriage runs here)")
    t.box(f"Spur Hanger {S}", sr(S, -120, -100), (Y_ST + 138, Y_ST + 162), (ZT + 89, FT[0]))
    # ---- pass rail (rides up the screws with the part) + bottom transfer rail ----
    pgaps = [y for nm in ("Front", "Up") for y in arm_ys(LIFTS[nm][0])]
    for i, (a, b) in enumerate(gaps_split(PASS_RAIL[0], PASS_RAIL[1], pgaps)):
        t.box(f"Pass Rail {S} seg{i + 1}", sr(S, -105, -85), (a, b), (PZ + 20, PZ + 55),
              body=f"Pass Rail {S} seg{i + 1} (C-channel, gaps let the column arms through)")
    for y in SCREWS:
        t.cyl(f"Pass Rail Screw {S} y{int(y)}", 15, 1500, [sx(S, -127.5), y, 100], "Z")
        t.box(f"Pass Rail Nut {S} y{int(y)}", sr(S, -120, -105), (y - 25, y + 25), (PZ + 20, PZ + 55))
        t.box(f"Pass Rail Step Motor {S} y{int(y)}", sr(S, -150, -105), (y - 25, y + 25), (50, 100))
    xgaps = [y for nm in ("Up", "Down") for y in arm_ys(LIFTS[nm][0])]
    for i, (a, b) in enumerate(gaps_split(XFER[0], XFER[1], xgaps)):
        t.box(f"Bottom Transfer Rail {S} seg{i + 1}", sr(S, -105, -85), (a, b), (Z0 + 20, Z0 + 55))
    t.box(f"Bay Floor Pad {S}", sr(S, -30, -10), (-280, 280), (0, 20))
    # refill dock cradles under the station
    for tag, yy in zip(("Front", "Back"), arm_ys(Y_ST)):
        t.box(f"Refill Cradle {S} {tag}", sr(S, -70, -40), (yy - 15, yy + 15), (ZT - 120, ZT + 70))

for i, y in enumerate(UPR):
    t.box(f"Top Cross Member {i + 1}", (TUBE[0], MX - TUBE[0]), (y - 25, y + 25), FT)
for y in (UPR[0], UPR[-1]):
    t.box(f"Base Cross Member y{int(y)}", (TUBE[0], MX - TUBE[0]), (y - 25, y + 25), (0, 50))

# ---- refill station (above the shelf storage): bulk spools, rewind pinions under the drone pod ----
xs = (612 + P, 870 + P)
t.box("Refill Magazine", xs, (Y_ST - 190, Y_ST + 190), (1640, 1900),
      body="Refill Magazine (bulk spools; rewinds the drone spools, never swaps them)")
for tag, x in (("Build", 650.0 + P), ("Support", 715.0 + P)):
    t.cyl(f"Refill Pinion {tag}", 24, 20, [x - 10, Y_ST, ZT - 92], "X")
    t.box(f"Refill Pinion Post {tag}", (x - 6, x + 6), (Y_ST - 8, Y_ST + 8), (1900, ZT - 98))
t.box("Refill Cutter + Threader", (760 + P, 840 + P), (Y_ST - 150, Y_ST - 100), (1900, 2010),
      body="Refill Cutter + Threader (open)")

# ---- shelf storage under the refill station: 2 shelves standing on edge ----
for k in range(2):
    y = 1240 + 110 * k
    sb = t.box(f"Stored Shelf {k + 1} Bed", (0, L), (y, y + 30), (80, 680), body=f"Stored Shelf {k + 1} (on edge)")
    for side in "LR":
        t.box(f"Stored Shelf {k + 1} Rail {side}", sr(side, -30, -10), (y - 15, y + 45), (80, 680), op="join", targets=[sb])
for side in "LR":
    t.box(f"Storage Floor Rail {side}", sr(side, -40, 0), (1200, 1500), (0, 80), body=f"Storage Floor Rail {side}")
t.dump("tower7.json")
print("tower7", len(t.c), "PZ", round(PZ, 2), "Z0", round(Z0, 2))
