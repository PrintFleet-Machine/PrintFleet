"""Conveyor tower v4: v3 open frame + utility drone, shelf storage lift, pit stop.

Run: python gen_tower4.py <out_dir> <sc_dir>
  -> drone4.json, utility4.json, tower4.json, tower4_all.json (inserts drones from <sc_dir>)

Axes as before: X across (drum 0..1000), Y front -> back, Z up. A drone's origin is its drum axis.

What changed from v3 (gen_tower3.py):
- Front = people and shelves, back = machines and consumables. The frame is 6 m long now:
  storage bay (Y -3250..-2000) | service bench | walkway | build bay | pit bay (Y 1500..2700).
- Utility drone = the v3 fix-it drone + shelf hooks. Long hooks hang the shelf 257 mm under the drone,
  below its fix-it nozzles; release solenoids hold the shelf's caliper buttons down while it carries.
  The fix-it spools and extruders moved up above the pin bars so a shelf fits under the frame.
- Storage lift over a flat stack of shelves behind the bench (opposite the operator). The utility
  drone lives on the storage lift. The stack sits on a 60 mm Y shift table so the hooks can slide
  under the top shelf's beams. Locating cones on each shelf's beam ends.
- Pit stop at the back: pit shuttle from the entry lift to a pit lift that lowers the drone to a
  person-height station. One drone at a time: cassette swap (changer + human-filled magazine) and
  deep clean (brush roller + suction under the drum, waste bin dump chute) at the same time.
- Print drone v4: 4 filament cassettes (build A/B, support A/B, auto switch-over) instead of mini
  spools, loaded from +Y; an onboard drum wiper blade + waste bin behind the nip (laser-printer style).
- Service bench is manual work only (no scraper, scrap bin, refill coupling, bulk spools).
- Catch mesh over the walkway at 2.08 m so a carried shelf clears it.
"""
import json, math, sys

out, SC = sys.argv[1], sys.argv[2].rstrip("/")
L = 1000.0
R = 500.0 / math.pi
LANE_PINS = (-150.0, 250.0)
LIFT_PINS = (-90.0, 310.0)
PIN_Z = 200.0
PIN_TIP = 130.0
SHELF_DROP = 257.0          # shelf origin sits this far under the utility drone's origin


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
ROLLER = (-128.0, -106.0)
LUG = ((-95.0, -63.0), (20.0, 40.0), (240.0, 280.0))
COUPLER = ((-95.0, -63.0), (100.0, 140.0), (172.0, 198.0))


def frame3(s, hangers=(), bar_y=(-215, 335)):
    names = []
    for side in "LR":
        names.append(s.box(f"Pin Bar {side}", sr(side, -63, -47), bar_y, BAR_Z))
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
    names.append(s.box("Drone ID Tag", (-63, -47), (bar_y[0] - 2, bar_y[0]), (165, 235), body="Drone ID Tag (ArUco)"))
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


# ======================= print drone v4 (cassettes + onboard cleaning) =======================
d = Script()
d.cmd("parameters.add", name="DrumL", expression=f"{L} mm", comment="Drum length = print width (1 m)")
d.cmd("parameters.add", name="StageTravel", expression="100 mm", comment="Drum Z stage travel (+/- 50 mm)")
d.cyl("Drum", 2 * R, L, [0, 0, 0], "X")
d.cyl("Drum Bore", 2 * R - 6, L - 10, [5, 0, 0], "X", op="cut", targets=["Drum"])
d.box("Fiducial Stripe", (0, L), (-6, 6), (R - 0.3, R + 1.2), op="join", targets=["Drum"])
d.cmd("solid.pattern.circular", name="Fiducial Stripes", features=["Fiducial Stripe"],
      axis={"origin": [0, 0, 0], "dir": [1, 0, 0]}, count=3)
d.cyl("Angle Mark Ring", 250, 8, [-8, 0, 0], "X", op="join", targets=["Drum"])

fr = frame3(d, hangers=[("Z Stage Rail", (-20, 20), (-90, 160)), ("Cassette Hanger", (170, 335), (140, 160))])
for side in "LR":
    fr.append(d.cyl(f"Drum Lift Screw {side}", 12, 230, [sx(side, -34), 50, -70], "Z"))
    fr.append(d.box(f"Drum Lift Motor {side}", sr(side, -47, -17), (35, 65), (160, 200)))
# cassette deck behind the drum: 4 sealed cassettes slide in from +Y (pit stop changer)
fr.append(d.box("Cassette Deck", (-47, L + 47), (170, 350), (140, 150), body="Cassette Deck (4 bays, latches + feed motors)"))
for tag, x0 in (("Build A", 140), ("Build B", 225), ("Support A", 700), ("Support B", 785)):
    fr.append(d.box(f"Cassette {tag}", (x0, x0 + 75), (180, 345), (-20, 140),
                    body=f"Cassette {tag} (sealed, desiccant, ~1 kg)"))
    fr.append(d.box(f"Cassette Handle {tag}", (x0 + 20, x0 + 55), (345, 355), (90, 120)))
mod = []
for side in "LR":
    mod.append(d.box(f"Stage Carriage {side}", sr(side, -45, -10), (-35, 35), (-35, 35)))
    mod.append(d.box(f"Nip Load Cell {side}", sr(side, -45, -23), (35, 62), (-10, 10),
                     body=f"Nip Load Cell {side} (screw nut)"))
    mod.append(d.box(f"Heater Arm {side}", sr(side, -45, -30), (-140, -35), (-150, -35)))
    mod.append(d.box(f"Part Height Sensor {side}", sr(side, -45, -25), (-140, -106), (-152, -125),
                     body=f"Part Height Sensor {side} (laser)"))
    mod.append(d.box(f"Wiper Arm {side}", sr(side, -45, -5), (100, 180), (-140, -100)))
mod.append(d.cyl("Drum Axle", 25, L + 90, [-45, 0, 0], "X"))
mod.append(d.cyl("Drum Hub Motor", 120, 140, [820, 0, 0], "X", body="Drum Hub Motor (inside drum)"))
mod.append(d.box("Nip IR Heater", (-45, L + 45), (-105, -75), (-154, -144), body="Nip IR Heater (line emitter + reflector)"))
# drum surface runs -Y -> +Y through the nip, so the wiper sits on the +Y side, after the nip, before the heads
mod.append(d.box("Drum Wiper Blade", (5, L - 5), (145, 153), (-100, -72), body="Drum Wiper Blade (urethane, after the nip)"))
mod.append(d.box("Waste Bin", (5, L - 5), (140, 178), (-135, -100), body="Waste Bin (wiper scrapings, emptied at the pit)"))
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
d.dump("drone4.json")
print("drone4", len(d.c))

# ======================= utility drone v4 (fix-it + shelf mover) =======================
BEAMS = (-300.0, 300.0)
HOOK_Z = -SHELF_DROP + 37.0          # finger bottom (shelf v2 finger sat at local Z 37)
f = Script()
fr = frame3(f, hangers=[("Rail Hanger", (-72, 72), (20, 160)), ("Spool Rack Post", (90, 110), (240, 300))],
            bar_y=(-335, 335))
for tag, y in (("Front", -60), ("Back", 60)):
    fr.append(f.box(f"X Rail {tag}", (-47, L + 47), (y - 12, y + 12), (20, 44)))
hot = [f.box("Fixit Carriage", (430, 570), (-80, 80), (-30, 20))]
for i, y in enumerate((-54, -18, 18, 54)):
    hot.append(f.cyl(f"Hotend {i + 1}", 22, 50, [500, y, -80], "Z"))
    hot.append(f.cyl(f"Fixit Nozzle {i + 1}", 6, 27, [500, y, -107], "Z"))
hot.append(f.box("Fixit Part Fan", (575, 595), (-50, 50), (-70, -20)))
hot.append(f.box("Nozzle Camera", (405, 425), (60, 80), (-60, -30)))
# fix-it spools + extruders up above the pin bars (the shelf rides under the frame now)
fr.append(f.cyl("Spool Rack Axle", 10, L + 94, [-47, 100, 290], "X"))
for i, x0 in enumerate((60, 225, 390, 560, 725, 890)):
    fr.append(f.cyl(f"Fixit Spool {i + 1}", 140, 50, [x0, 100, 290], "X", body=f"Fixit Spool {i + 1} (material {i + 1})"))
fr.append(f.box("Fixit Extruders", (300, 700), (-190, -110), (245, 315), body="Fixit 4 extruders"))
# shelf hooks + caliper release (from shelf drone v2), lengthened so the shelf hangs under the nozzles
pl = []
for side in "LR":
    for tag, (vy, fy) in (("Front", ((-335, -320), (-335, -285))), ("Back", ((265, 280), (265, 315)))):
        fr.append(f.box(f"Shelf Hook {side} {tag}", sr(side, -63, -47), vy, (HOOK_Z, 160)))
        fr.append(f.box(f"Hook Finger {side} {tag}", sr(side, -63, -47), fy, (HOOK_Z, HOOK_Z + 13)))   # top touches the shelf lift land
    for tag, y in zip(("Front", "Back"), BEAMS):
        fr.append(f.box(f"Solenoid Arm {side} {tag}", sr(side, -61, -49), (y - 6, y + 6), (-60, 160)))
        fr.append(f.box(f"Release Solenoid {side} {tag}", sr(side, -63, -47), (y - 12, y + 12), (-95, -60),
                        body=f"Release Solenoid {side} {tag} (holds shelf calipers open)"))
        pl.append(f.cyl(f"Release Plunger {side} {tag}", 10, 15, [sx(side, -55), y, -SHELF_DROP + 147], "Z"))
    fr.append(f.box(f"Hook Camera {side}", sr(side, -75, -63), (-20, 20), (-140, -100)))
f.cmd("component.create", name="Frame", parent="root", activate=False)
f.cmd("component.move_bodies", component="Frame", bodies=fr)
f.cmd("component.create", name="Fixit Head", parent="root", activate=False)
f.cmd("component.move_bodies", bodies=hot, component="Fixit Head")
f.cmd("component.create", name="Release Plungers", parent="root", activate=False)
f.cmd("component.move_bodies", bodies=pl, component="Release Plungers")
f.cmd("occurrence.ground", occurrence="Frame:1", grounded=True)
joint(f, "slider", "Fixit Head X", "Frame", "Fixit Head", [500, 0, -5], [1, 0, 0], [[-430, 430]])
joint(f, "slider", "Release Plungers", "Frame", "Release Plungers", [-55, -300, -100], [0, 0, 1], [[-10, 20]])
f.dump("utility4.json")
print("utility4", len(f.c))

# ======================= tower v4 =======================
TOP = 2350.0
PASS = (500.0, 659.0)
LIFTS = {"Exit": -150.0, "Entry": 1100.0, "Service": -1725.0, "Storage": -2650.0, "Pit": 2100.0}
lift_z = {"Exit": 1500.0, "Entry": 1400.0, "Service": 1050.0, "Storage": 1300.0, "Pit": 1100.0}
UPR = (-3250.0, -2000.0, -1450.0, -450.0, 200.0, 800.0, 1500.0, 2700.0)
WALK = (-1450.0, -450.0)
FT = (2720.0, 2770.0)
BRACE_TOP = 2560.0   # side braces stop under the lift motors (Z 2660-2720)
TUBE = (-265.0, -215.0)
BLADES = (200.0, 800.0)
SCREWS = (-470.0, 1460.0)
TRACK = (-3100.0, 2500.0)
Y0, Y1 = UPR[0] - 25, UPR[-1] + 25
MESH_Z = (2080.0, 2090.0)
STACK_N, STACK_PITCH, STACK_Z0 = 4, 120.0, 40.0     # shelves left in the stack (origin Z of the bottom one)

t = Script()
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
post_c = {nm: yl + 50 for nm, yl in LIFTS.items()}       # lift post centres
for side in "LR":
    S = side
    for i, y in enumerate(UPR):
        t.box(f"Upright {S}{i + 1}", sr(S, *TUBE), (y - 25, y + 25), (0, FT[1]), body=f"Upright {S}{i + 1} (50x50 steel)")
    for yl_name, yl in LIFTS.items():
        t.box(f"Lift Post {S} {yl_name}", sr(S, *TUBE), (yl + 25, yl + 75), (0, FT[1]))
    t.box(f"Top Longitudinal {S}", sr(S, *TUBE), (Y0, Y1), FT)
    for tag, (a, b) in (("Front", (Y0, WALK[0] + 25)), ("Back", (WALK[1] - 25, Y1))):
        t.box(f"Base Longitudinal {S} {tag}", sr(S, *TUBE), (a, b), (0, 50))
    xm = sx(S, -240)
    # side X-braces run between an upright and a lift post (never through a post)
    for tag, (ya, yb) in (("Storage", (UPR[0], post_c["Storage"])), ("Bench", (UPR[1], post_c["Service"])),
                          ("Back", (UPR[5], post_c["Entry"])), ("Pit", (post_c["Pit"], UPR[7]))):
        t.rod(f"Side Brace {S} {tag} A", 30, (xm, ya, 60), (xm, yb, BRACE_TOP))
        t.rod(f"Side Brace {S} {tag} B", 30, (xm, yb, 60), (xm, ya, BRACE_TOP))
    for tag, (ya, yb) in (("Front", (WALK[0], WALK[0] + 350)), ("Rear", (WALK[1], WALK[1] - 350))):
        t.rod(f"Walkway Knee Brace {S} {tag}", 40, (xm, ya, 2300), (xm, yb, FT[0]))
    for yb in BLADES:
        t.box(f"Clamp Blade {S} {int(yb)}", sr(S, -215, -195), (yb - 6, yb + 6), (0, 2460),
              body=f"Clamp Blade {S} {int(yb)} (ground steel, shelf + pass rail brakes)")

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

    for i, (a, b) in enumerate(gaps_split(TRACK[0], TRACK[1], roller_ys)):
        t.box(f"Top Track {S} seg{i + 1}", sr(S, -130, -106), (a, b), (TOP + 160, TOP + 180))
        t.box(f"Anti-Lift Guard {S} seg{i + 1}", sr(S, -130, -106), (a, b), (TOP + 222, TOP + 230))
    for i, y in enumerate(UPR):
        if not TRACK[0] < y < TRACK[1]: continue
        if any(abs(y - g) < 70 for g in roller_ys): continue
        t.box(f"Track Hanger {S}{i + 1}", sr(S, -215, -185), (y - 15, y + 15), (TOP + 140, FT[0]))
        t.box(f"Track Hanger Foot {S}{i + 1}", sr(S, -185, -106), (y - 15, y + 15), (TOP + 140, TOP + 160))
        t.box(f"Guard Hanger {S}{i + 1}", sr(S, -185, -130), (y - 15, y + 15), (TOP + 222, TOP + 230))
    t.box(f"Power Chain {S} Push Run", sr(S, -100, -70), (-250, 1200), (TOP + 300, TOP + 315))
    t.box(f"Power Chain {S} Return Run", sr(S, -100, -70), (-250, 1200), (TOP + 335, TOP + 350))
    for y in (-250, 1200):
        t.cyl(f"Chain Sprocket {S} y{int(y)}", 65, 30, [sx(S, -100) if S == "L" else sx(S, -70), y, TOP + 325], "X")
    for k, y in enumerate((-300, 300, 900)):
        t.box(f"Chain Dog {S} {k + 1}", sr(S, -95, -65), (y - 10, y + 10), (TOP + 250, TOP + 300))
    # front shuttle: walkway, service lift and storage lift; back shuttle: entry lift -> pit lift
    t.box(f"Front Shuttle Belt {S}", sr(S, -100, -70), (-2950, -290), (TOP + 300, TOP + 312))
    t.box(f"Front Shuttle Pusher {S}", sr(S, -95, -65), (-950, -930), (TOP + 250, TOP + 300))
    t.box(f"Pit Shuttle Belt {S}", sr(S, -100, -70), (1260, 2450), (TOP + 300, TOP + 312))
    t.box(f"Pit Shuttle Pusher {S}", sr(S, -95, -65), (1700, 1720), (TOP + 250, TOP + 300))

    pz = PASS[1]
    t.box(f"Pass Rail {S}", sr(S, -105, -65), (-490, 1480), (pz + 55, pz + 135), body=f"Pass Rail {S} (captured steel C-channel)")
    for y in SCREWS:
        t.cyl(f"Pass Rail Screw {S} y{int(y)}", 20, 1900, [sx(S, -85), y, 50], "Z")
        t.box(f"Pass Rail Nut {S} y{int(y)}", sr(S, -110, -60), (y - 25, y + 25), (pz + 55, pz + 135))
    for yb in BLADES:
        t.box(f"Pass Rail Brake {S} {int(yb)}", sr(S, -195, -105), (yb - 30, yb + 30), (pz + 70, pz + 120),
              body=f"Pass Rail Brake {S} {int(yb)} (spring caliper on blade)")
    for y in SCREWS:
        t.box(f"Pass Rail Step Motor {S} y{int(y)}", sr(S, -110, -60), (y - 25, y + 25), (0, 50))
    t.box(f"Energy Chain Tray {S}", sr(S, -105, -65), (-490, 1480), (pz + 5, pz + 50))
    py = PASS[0]
    car = t.box(f"Pass Carriage {S}", sr(S, -100, -70), (py - 110, py + 330), (pz + 140, pz + 165))
    for tag, p in zip(("Front", "Back"), LIFT_PINS):
        t.box(f"Pass V-Block {S} {tag}", sr(S, -100, -70), (py + p - 15, py + p + 15), (pz + 165, pz + 190),
              op="join", targets=[car])
        t.box(f"Hold-Down Latch {S} {tag}", sr(S, -100, -70), (py + p - 15, py + p + 15), (pz + 212, pz + 225))
        t.box(f"Hold-Down Latch Arm {S} {tag}", sr(S, -104, -100), (py + p + 15, py + p + 20), (pz + 165, pz + 225))
    t.box(f"Pass Carriage Motor {S}", sr(S, -125, -100), (py + 150, py + 190), (pz + 120, pz + 160))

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
for y in (300.0, 900.0):
    t.box(f"Queue Charge Contact y{int(y)}", (-100, -70), (y + 100, y + 140), (TOP + 165, TOP + 172))
    t.box(f"Charge Contact Arm y{int(y)}", (-104, -100), (y + 100, y + 140), (TOP + 165, TOP + 222))

for i, y in enumerate(UPR):
    t.box(f"Top Cross Member {i + 1}", (TUBE[0], L - TUBE[0]), (y - 25, y + 25), FT)
for y in (UPR[0], UPR[-1]):
    t.box(f"Base Cross Member y{int(y)}", (TUBE[0], L - TUBE[0]), (y - 25, y + 25), (0, 50))
y = UPR[0]          # end X-brace at the front only; the back end stays open for the pit magazine
t.rod("End Brace Front A", 30, (-240, y, 60), (L + 240, y, FT[0]))
t.rod("End Brace Front B", 30, (L + 240, y, 60), (-240, y, FT[0]))
for nm, yl in LIFTS.items():
    t.cyl(f"{nm} Lift Sync Shaft", 20, L + 480, [-240, yl + 20, FT[0] - 30], "X")
t.cyl("Chain Drive Shaft", 20, L + 200, [-100, 1200, TOP + 325], "X")
t.box("Chain Drive Motor", (L + 70, L + 130), (1170, 1230), (TOP + 295, TOP + 355))
t.box("Walkway Catch Mesh", (-215, L + 215), (WALK[0] + 25, WALK[1] - 25), MESH_Z,
      body="Catch Mesh over the walkway (2.08 m clear below)")

# ---- service bench: manual work only ----
t.box("Service Bench Top", (-150, L + 150), (-1960, -1400), (720, 760), body="Service Bench (760 mm work height)")
for i, (x, y) in enumerate(((-130, -1940), (L + 130, -1940), (-130, -1420), (L + 130, -1420))):
    t.box(f"Bench Leg {i + 1}", (x - 20, x + 20), (y - 20, y + 20), (0, 720))
t.box("Tool Drawers", (650, 1050), (-1930, -1560), (60, 690), body="Tool Drawers (under bench)")
t.box("Bench Parts Tray", (760, 1060), (-1900, -1700), (760, 800))   # back right, clear of the operator's arms

# ---- storage bay: flat shelf stack under the storage lift ----
sy = LIFTS["Storage"]
t.box("Stack Shift Rails", (100, 900), (sy - 420, sy + 420), (0, 50), body="Stack Shift Rails (60 mm Y stroke)")
t.box("Shelf Stack Table", (-40, L + 40), (sy - 530, sy + 530), (50, 90), body="Shelf Stack Table")
for k in range(STACK_N):
    oz = STACK_Z0 + STACK_PITCH * k
    for side in "LR":
        for tag, by in zip(("Front", "Back"), BEAMS):
            t.cyl(f"Stack Cone {side} {tag} {k + 1}", 20, 40, [sx(side, -88), sy + by, oz + 132], "Z",
                  body=f"Stack Cone {side} {tag} {k + 1} (locates the shelf above)")

# ---- pit stop: cassette swap + deep clean, one drone at a time ----
qy, qz = LIFTS["Pit"], lift_z["Pit"]
for side in "LR":
    t.box(f"Changer Column {side}", sr(side, 30, 60), (2460, 2490), (900, 1850))
t.box("Changer Y Rail", (30, L - 30), (2460, 2690), (1040, 1060), body="Cassette Changer Y Rail")
t.box("Changer Gripper", (140, 215), (2458, 2498), (1080, 1240), body="Cassette Changer Gripper (X-Y-Z, swaps one cassette at a time)")
for lv, z0 in enumerate((1300.0, 1480.0, 1660.0)):
    t.box(f"Magazine Shelf {lv + 1}", (80, 920), (2500, 2690), (z0, z0 + 10))
    for i in range(8):
        x0 = 95 + 100 * i
        t.box(f"Magazine Cassette {lv + 1}-{i + 1}", (x0, x0 + 75), (2510, 2675), (z0 + 10, z0 + 170),
              body=f"Magazine Cassette {lv + 1}-{i + 1}")
for side in "LR":
    t.box(f"Magazine Post {side}", sr(side, 70, 80), (2500, 2690), (1060, 1850))
t.box("Clean Station Stand", (300, 700), (qy - 20, qy + 20), (0, 800))
t.box("Suction Hood", (0, L), (qy - 60, qy + 100), (800, 845), body="Suction Hood (vacuum, drum deep clean)")
t.cyl("Brush Roller", 80, L, [0, qy, qz - R - 50], "X", body="Brush Roller (deep clean, drum turns over it)")
for side in "LR":
    t.box(f"Brush Bearing {side}", sr(side, -40, 0), (qy - 20, qy + 20), (qz - R - 80, qz - R - 20))
t.box("Waste Dump Chute", (100, 900), (qy + 110, qy + 210), (520, 940), body="Waste Dump Chute (drone bin tips here)")
t.box("Waste Collection Bin", (200, 800), (qy + 50, qy + 350), (0, 500))
# cassette refill bench outside the back end (a person fills cassettes from bulk spools)
t.box("Cassette Fill Bench", (150, 850), (3000, 3400), (860, 900))
for i, (x, y) in enumerate(((170, 3020), (830, 3020), (170, 3380), (830, 3380))):
    t.box(f"Fill Bench Leg {i + 1}", (x - 20, x + 20), (y - 20, y + 20), (0, 860))
for tag, x in (("Build", 220), ("Support", 560)):
    t.cyl(f"Bulk Spool {tag}", 300, 90, [x, 3200, 1050], "X", body=f"Bulk Spool {tag} (10 kg)")
# part cart at floor level beside the pass
t.box("Part Cart Deck", (L + 350, L + 950), (200, 800), (620, 660), body="Part Cart (finished prints out at floor level)")
for i, (x, y) in enumerate(((L + 380, 230), (L + 920, 230), (L + 380, 770), (L + 920, 770))):
    t.cyl(f"Cart Wheel {i + 1}", 100, 30, [x - 15, y, 50], "X")
    t.box(f"Cart Leg {i + 1}", (x - 15, x + 15), (y - 15, y + 15), (100, 620))

# operator chair + seated figure (facing the bench, print behind)
t.cyl("Chair Base", 600, 30, [500, -1050, 0], "Z")
t.cyl("Chair Column", 50, 400, [500, -1050, 30], "Z")
t.box("Chair Seat", (300, 700), (-1250, -850), (430, 460))
t.box("Chair Back", (310, 690), (-870, -840), (480, 900))
fig = [t.box("Hips", (350, 650), (-1100, -870), (460, 600), body="Operator (seated)")]
t.box("Torso", (345, 655), (-1020, -880), (600, 1040), op="join", targets=fig)
t.cyl("Neck", 110, 60, [500, -960, 1030], "Z", op="join", targets=fig)
t.cyl("Head", 200, 210, [500, -970, 1085], "Z", op="join", targets=fig)
for x in (425, 575):
    t.cyl(f"Thigh x{x}", 150, 500, [x, -900, 525], [0, -1, 0], op="join", targets=fig)
    t.cyl(f"Shin x{x}", 110, 480, [x, -1380, 60], "Z", op="join", targets=fig)
    t.box(f"Foot x{x}", (x - 50, x + 50), (-1500, -1330), (0, 60), op="join", targets=fig)
for x in (310, 690):
    t.cyl(f"Upper Arm x{x}", 90, 260, [x, -950, 780], "Z", op="join", targets=fig)
    t.cyl(f"Forearm x{x}", 80, 560, [x, -950, 805], [0, -1, 0], op="join", targets=fig)
# standing figure at the pit magazine (back end)
fig2 = [t.box("Pit Hips", (380, 620), (2780, 2900), (850, 1000), body="Operator (standing, pit)")]
t.box("Pit Torso", (360, 640), (2790, 2900), (1000, 1450), op="join", targets=fig2)
t.cyl("Pit Head", 200, 220, [500, 2845, 1500], "Z", op="join", targets=fig2)
t.cyl("Pit Neck", 110, 60, [500, 2845, 1445], "Z", op="join", targets=fig2)
for x in (440, 560):
    t.cyl(f"Pit Leg x{x}", 120, 850, [x, 2840, 0], "Z", op="join", targets=fig2)
for x in (330, 670):
    t.cyl(f"Pit Upper Arm x{x}", 90, 300, [x, 2830, 1130], "Z", op="join", targets=fig2)
    t.cyl(f"Pit Forearm x{x}", 80, 300, [x, 2830, 1160], [0, -0.9439, 0.3304], op="join", targets=fig2)
t.dump("tower4.json")

PASSIVE, UTIL, SHELF = f"{SC}/Passive Drone v4.sc", f"{SC}/Utility Drone v4.sc", f"{SC}/Shelf v2.sc"
drones = [(PASSIVE, PASS), (PASSIVE, (LIFTS["Exit"], 1500.0)), (PASSIVE, (300.0, TOP)), (PASSIVE, (900.0, TOP)),
          (PASSIVE, (LIFTS["Entry"], 1400.0)), (PASSIVE, (LIFTS["Service"], 1050.0)), (PASSIVE, (qy, qz)),
          (UTIL, (sy, lift_z["Storage"])),
          (SHELF, (500.0, -40.0)), (SHELF, (sy, lift_z["Storage"] - SHELF_DROP))]
drones += [(SHELF, (sy, STACK_Z0 + STACK_PITCH * k)) for k in range(STACK_N)]
seen = set()
ins = []
for path, (y, z) in drones:
    p = {"path": path, "translate": [0, y, z], "structure": True}
    if path in seen: p["reuse"] = True
    seen.add(path)
    ins.append({"command": "component.insert_design", "params": p})
json.dump({"commands": t.c + ins}, open(f"{out}/tower4_all.json", "w"), indent=1)
print("tower4", len(t.c), "inserts", len(ins))
