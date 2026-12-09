"""Conveyor tower v7, route v2 with the service column at the back, 2026-12-02.

Run: python gen_tower7r.py <out_dir>
  -> tower7r.json, shelfA7.json, shelfB7.json, lift7.json, latch7.json, track7.json, stack7.json, slift7.json

Route v2 (user, 2026-12-02): print track -> lift (up, clockwise) -> over the lift top -> return (up its near end,
along its top run, down its far end) -> queue bump -> Down 1 -> bottom turn -> Up -> top turn -> Down 2 -> print.
Pass #7 (lift back / return near end) and pass #9 (return far end / queue bump) are opposite-motion passes.
The queue is one serpentine chain with one drive. The front service column and both transfer rails are gone.
SERVICE (user, 2026-12-02): the service column sits under the refill station side, at the back over the shelf
stack (Y 1730). The refill loop carries a drone past the station to it; the operator works from the back.
"""
import json, math, sys

out = sys.argv[1].rstrip("/")
L = 1000.0
R = 300.0 / math.pi
MX = 1231.0
TRACK_PINS = (-95.0, 95.0)
CARRY_PINS = (-45.0, 45.0)
PIN_Z = 110.0
PIN_TIP = -80.0
PART_COL = "#c0392b"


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
    def rod(self, name, d, a, b, body=None, op="new", targets=None):
        v = [b[i] - a[i] for i in range(3)]
        n = math.sqrt(sum(x * x for x in v))
        return self.cyl(name, d, n, list(a), [x / n for x in v], body=body, op=op, targets=targets)
    def comp(self, name, bodies):
        self.cmd("component.create", name=name, parent="root", activate=False)
        self.cmd("component.move_bodies", bodies=bodies, component=name)
    def color(self, bodies, col):
        for b in bodies: self.cmd("appearance.assign", bodies=[b], color=col)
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


def shelf_bodies(s):
    """shelf v7 frame (local bed top = Z 130); returns body names"""
    bs = [s.box("Side Rail L", (-30, -10), (-300, 300), (70, 130), body="Shelf Frame (carbon tubes)")]
    s.box("Side Rail R", (MX - 30, MX - 10), (-300, 300), (70, 130), op="join", targets=[bs[0]])
    for tag, ys in (("Front", (-300, -280)), ("Mid", (-10, 10)), ("Back", (280, 300))):
        s.box(f"Cross Beam {tag}", (-10, MX - 30), ys, (70, 100), op="join", targets=[bs[0]])
    s.box("Bed Edge Rail", (L, L + 20), (-280, 280), (70, 100), op="join", targets=[bs[0]])
    bs.append(s.box("Build Bed", (0, L), (-300, 300), (100, 130), body="Build Bed (30 mm carbon honeycomb, 1000 x 600)"))
    for side in "LR":
        for kind, ys in (("Track", TRACK_PINS), ("Carry", CARRY_PINS)):
            for tag, y in zip(("Front", "Back"), ys):
                x0 = PIN_TIP if side == "L" else MX + 30.0
                bs.append(s.cyl(f"{kind} Pin {side} {tag}", 20, 50, [x0, y, PIN_Z], "X"))
    return bs


# ======================= Shelf A: shelf + small finished part (300 tall) =======================
sa = Script()
shelf_bodies(sa)
pa = sa.cyl("Part A Base", 260, 40, [L / 2, 0, 130], "Z", body="Part A (finished, 300 tall)")
sa.cone("Part A Waist", 65, 40, 160, [L / 2, 0, 170], op="join", targets=[pa])
sa.cone("Part A Top", 40, 60, 100, [L / 2, 0, 330], op="join", targets=[pa])
sa.color([pa], PART_COL)
sa.dump("shelfA7.json")
print("shelfA7", len(sa.c))

# ======================= Shelf B: empty shelf + "Part B Layers" disk that rises out of the bed =======================
sb = Script()
fb = shelf_bodies(sb)
disk = sb.cyl("Part B Layers", 300, 30, [L / 2, 0, 100], "Z", body="Part B Layers (first layers; demo only)")
sb.color([disk], PART_COL)
sb.comp("Shelf B Frame", fb)
sb.comp("Part B", [disk])
sb.cmd("occurrence.ground", occurrence="Shelf B Frame:1", grounded=True)
joint(sb, "slider", "Part B Rise", "Shelf B Frame", "Part B", [L / 2, 0, 130], [0, 0, 1], [[0, 30]])
sb.dump("shelfB7.json")
print("shelfB7", len(sb.c))

# ======================= Shelf Lift: origin = bed top of the shelf it carries =======================
# 4 corner carriages (shoe on a guide at Y +-150, arm, fork under the shelf side rail); one rigid part here
# (the 4 belts run off one motor through the top shafts, so the 4 corners move together)
LY = (-150.0, 150.0)
li = Script()
lb = []
for side in "LR":
    for yg in LY:
        ys = (yg + 11, yg + 40) if yg < 0 else (yg - 40, yg - 11)
        tag = "Front" if yg < 0 else "Back"
        lb.append(li.box(f"Lift Shoe {side} {tag}", sr(side, -142, -116), ys, (-150, -20),
                         body=f"Lift Shoe {side} {tag} (rollers on the lift guide, belt clamp)"))
        lb.append(li.box(f"Lift Arm {side} {tag}", sr(side, -116, -30), ys, (-80, -62)))
        lb.append(li.box(f"Lift Fork {side} {tag}", sr(side, -32, -8), ys, (-80, -60),
                         body=f"Lift Fork {side} {tag} (under the shelf side rail)"))
li.color(lb, "#e07a1f")
li.dump("lift7.json")
print("lift7", len(li.c))

# ======================= Park latches (housings fixed to the uprights at Y +-300, tongues slide in X) =======================
LATCH_Z = 1240.0            # tongue top = shelf rail bottom at park (bed top 1300)
LATCH_Y = (-260.0, 260.0)
la = Script()
hb, tb = [], {"L": [], "R": []}
for side in "LR":
    for yt in LATCH_Y:
        tag = "Front" if yt < 0 else "Back"
        yh = (yt - 15, yt + 15)
        hb.append(la.box(f"Latch Housing {side} {tag}", sr(side, -120, -90), (min(yt, yt * 300 / 260) - 20, max(yt, yt * 300 / 260) + 20)
                         if False else yh, (LATCH_Z - 45, LATCH_Z + 15),
                         body=f"Latch Housing {side} {tag} (on upright; solenoid or ratchet comb)"))
        tb[side].append(la.box(f"Latch Tongue {side} {tag}", sr(side, -110, -40), (yt - 10, yt + 10), (LATCH_Z - 25, LATCH_Z),
                               body=f"Latch Tongue {side} {tag}"))
    hb.append(la.box(f"Latch Bracket {side} Front", sr(side, -125, -120), (-300, -245), (LATCH_Z - 45, LATCH_Z + 15)))
    hb.append(la.box(f"Latch Bracket {side} Back", sr(side, -125, -120), (245, 300), (LATCH_Z - 45, LATCH_Z + 15)))
la.color(tb["L"] + tb["R"], "#e07a1f")
la.comp("Latch Housings", hb)
la.comp("Tongues L", tb["L"])
la.comp("Tongues R", tb["R"])
la.cmd("occurrence.ground", occurrence="Latch Housings:1", grounded=True)
joint(la, "slider", "Latch L", "Latch Housings", "Tongues L", [-75, 0, LATCH_Z], [1, 0, 0], [[0, 35]])
joint(la, "slider", "Latch R", "Latch Housings", "Tongues R", [MX + 75, 0, LATCH_Z], [-1, 0, 0], [[0, 35]])
la.dump("latch7.json")
print("latch7", len(la.c))

# ======================= Storage Stack: empty shelves C, D lying flat (origin = C bed top) =======================
st = Script()
cb = shelf_bodies(st)
st.cmd("solid.move", name="Shelf D Copy", bodies=cb, translate=[0, 0, 60], copy=True)
st.cmd("solid.move", name="Stack Down", bodies=cb + [f"{b} (2)" for b in cb], translate=[0, 0, -130], copy=False)
st.dump("stack7.json")
print("stack7", len(st.c))

# ======================= Stack Lift: forks under the track pins of shelf C (origin = C bed top) =======================
sl = Script()
slb = []
for side in "LR":
    for yp in TRACK_PINS:
        tag = "Front" if yp < 0 else "Back"
        ys = (yp - 12, yp + 12)
        slb.append(sl.box(f"Stack Shoe {side} {tag}", sr(side, -142, -116), (yp + 11, yp + 40) if yp < 0 else (yp - 40, yp - 11),
                          (-110, -10), body=f"Stack Shoe {side} {tag} (rollers on the stack guide)"))
        slb.append(sl.box(f"Stack Fork {side} {tag}", sr(side, -116, -40), ys, (-46, -31),
                          body=f"Stack Fork {side} {tag} (under the track pin)"))
sl.color(slb, "#e07a1f")
sl.dump("slift7.json")
print("slift7", len(sl.c))


# ======================= tower geometry shared with the scheduler (route v2) =======================
ZT = 2160.0                        # top level: lift top, return top run, bump top (drone pivot height)
ZB = 1700.0                        # queue top turn (Up -> Down 2); lowered from 1830 so the bump pass fits above it
FT = (2350.0, 2400.0)
Z0 = 100.0 + R
PZ_A = 90.0 + 300.0 + R            # pass height over part A (part top 390)
DIP = 170.0                        # opposite-motion passes: the drone dips this far and comes back up
Z7, Z9 = ZT - DIP, ZT - DIP
Y_FRONT, Y_LB = -440.0, -140.0     # lift front run (up) and back run (down to pass #7, return rises here)
Y_UP, Y_MID, Y_END = 450.0, 750.0, 1050.0
Y_RF = Y_MID                       # return far end falls here; the queue bump rises here (pass #9)
Y_ST = 1400.0                      # refill station (magazine under it)
Y_SV = 1730.0                      # service column: behind the magazine, over the shelf stack, operator at the back
UPR = (-625.0, -300.0, 300.0, 600.0, 900.0, 1225.0, 1525.0, 1850.0)
# name: (Y, guide bottom, guide top, motor?)
LIFTS = {"Lift Front": (Y_FRONT, 100.0, FT[0], "Lift Drive"),
         "Lift Back + Return Near": (Y_LB, Z7 - 120.0, FT[0], "Return Drive"),
         "Down 2": (Y_UP, 200.0, ZB + 170.0, None),
         "Up": (Y_MID, 50.0, ZB + 170.0, None),
         "Return Far + Bump": (Y_RF, Z9 - 120.0, FT[0], None),
         "Down 1": (Y_END, 50.0, FT[0], "Queue Drive"),
         "Service": (Y_SV, 850.0, FT[0], "Service Drive")}
SCREWS = (-570.0, 0.0, 520.0)
TOP_RUN = (Y_FRONT - 150.0, Y_END + 60.0)
SPUR = (Y_END + 60.0, Y_SV + 120.0)
PASS_RAIL = (Y_FRONT - 150.0, Y_UP + 150.0)
Y0, Y1 = UPR[0] - 25, UPR[-1] + 25
TUBE = (-170.0, -120.0)
PUL_D = 330.0
Y_S = 1500.0                       # centre of the flat storage stack
STACK_TOP = 700.0
LIFT_SHAFT_Z = 1750.0
PIN_DZ = 110.0                     # chain runs at the pin height, above the drone pivot


def gaps_split(y0, y1, gaps, w=30):
    segs, cur = [], y0
    for g in sorted(gaps):
        if g - w > cur: segs.append((cur, g - w))
        cur = max(cur, g + w)
    if cur < y1: segs.append((cur, y1))
    return [s for s in segs if s[1] - s[0] > 5]


def arm_ys(yl): return [yl + p for p in TRACK_PINS]


# ======================= Print Track (moves): origin = pass height PZ =======================
tr = Script()
tk = []
for S in "LR":
    pgaps = [y for yl in (Y_FRONT, Y_UP) for y in arm_ys(yl)]
    segs = gaps_split(PASS_RAIL[0], PASS_RAIL[1], pgaps)
    segs2 = []
    for a, b in segs:
        segs2 += [(max(a, p), min(b, q)) for p, q in gaps_split(a, b, [-125.0, 125.0], w=30)]
    for i, (a, b) in enumerate([s for s in segs2 if s[1] - s[0] > 5]):
        tk.append(tr.box(f"Pass Rail {S} seg{i + 1}", sr(S, -105, -85), (a, b), (20, 55),
                         body=f"Pass Rail {S} seg{i + 1} (C-channel; gaps let column arms and lift arms through)"))
    for y in SCREWS:
        tk.append(tr.box(f"Pass Rail Nut {S} y{int(y)}", sr(S, -120, -105), (y - 25, y + 25), (20, 55)))
tr.dump("track7.json")
print("track7", len(tr.c))

# ======================= tower v7, route v2 =======================
t = Script()
for side in "LR":
    S = side
    for i, y in enumerate(UPR):
        t.box(f"Upright {S}{i + 1}", sr(S, *TUBE), (y - 25, y + 25), (0, FT[1]), body=f"Upright {S}{i + 1} (50x50 steel)")
    t.box(f"Top Longitudinal {S}", sr(S, *TUBE), (Y0, Y1), FT)
    t.box(f"Base Longitudinal {S}", sr(S, *TUBE), (Y0, Y1), (0, 50))
    xb = sx(S, -185)
    for tag, (ya, yb) in (("Front", (UPR[0], UPR[1])), ("Back", (UPR[-2], UPR[-1]))):
        t.rod(f"Side Brace {S} {tag} A", 30, (xb, ya, 60), (xb, yb, FT[0] - 20))
        t.rod(f"Side Brace {S} {tag} B", 30, (xb, yb, 60), (xb, ya, FT[0] - 20))
    # ---- shelf lift (unchanged) ----
    for yg in LY:
        tag = "Front" if yg < 0 else "Back"
        t.box(f"Shelf Lift Guide {S} {tag}", sr(S, -135, -122), (yg - 10, yg + 10), (0, LIFT_SHAFT_Z - 20),
              body=f"Shelf Lift Guide {S} {tag}")
        t.box(f"Shelf Lift Belt {S} {tag}", sr(S, -152, -144), (yg - 8, yg + 8), (40, LIFT_SHAFT_Z),
              body=f"Shelf Lift Belt {S} {tag} (to the shoe clamp)")
        t.cyl(f"Shelf Lift Pulley {S} {tag}", 60, 14, [sx(S, -155) if S == "L" else sx(S, -141), yg, LIFT_SHAFT_Z], "X")
        t.cyl(f"Shelf Lift Idler {S} {tag}", 60, 14, [sx(S, -155) if S == "L" else sx(S, -141), yg, 40], "X")
    t.cyl(f"Shelf Lift Side Shaft {S}", 25, 330, [sx(S, -148), -165, LIFT_SHAFT_Z], "Y")
    t.box(f"Shelf Lift Bevel Box {S}", sr(S, -170, -126), (-25, 25), (LIFT_SHAFT_Z - 25, LIFT_SHAFT_Z + 25))
    # ---- chain runs: guides at the pin Y's, one motor per loop ----
    for nm, (yl, z0, zt, motor) in LIFTS.items():
        for tag, ya in zip(("Front", "Back"), arm_ys(yl)):
            t.box(f"{nm} Guide {S} {tag}", sr(S, -135, -122), (ya - 10, ya + 10), (z0, zt))
        t.box(f"{nm} Chain {S}", sr(S, -135, -125), (yl - 8, yl + 8), (z0 + 30, zt - 60))
        if motor:
            t.box(f"{motor} Motor {S}", sr(S, -150, -122), (yl - 30, yl + 30), (FT[0] - 55, FT[0] - 5),
                  body=f"{motor} Motor {S} (NEMA 23 + worm, self-locking)")
    # sprockets in the wall where the chains turn (pin height = drone pivot + 110)
    xs_ = sr(S, -105, -90)[0]
    for nm, yc, zc_, dd in (("Lift Top", (Y_FRONT + Y_LB) / 2, ZT + PIN_DZ, Y_LB - Y_FRONT),
                            ("Queue Bump Top", (Y_RF + Y_END) / 2, ZT + PIN_DZ, Y_END - Y_RF),
                            ("Queue Top Turn", (Y_UP + Y_MID) / 2, ZB + PIN_DZ, Y_MID - Y_UP),
                            ("Queue Bottom Turn", (Y_MID + Y_END) / 2, Z0 + PIN_DZ + (Y_END - Y_MID) / 2, Y_END - Y_MID)):
        t.cyl(f"{nm} Sprocket {S}", dd, 15, [xs_, yc, zc_ - (dd / 2 if "Bottom" not in nm else 0)], "X",
              body=f"{nm} Sprocket {S}")
    # ---- top rail: lift top, return top run, bump top (gaps where the pins drop at the passes and columns) ----
    tgaps = arm_ys(Y_FRONT) + arm_ys(Y_LB) + arm_ys(Y_RF) + arm_ys(Y_END)
    for i, (a, b) in enumerate(gaps_split(TOP_RUN[0], TOP_RUN[1], tgaps)):
        t.box(f"Top Rail {S} seg{i + 1}", sr(S, -80, -60), (a, b), (ZT + 70, ZT + 89),
              body=f"Top Rail {S} seg{i + 1} (track rollers ride on it)")
    # ---- return loop (clockwise): sprockets at the near end (pass #7) and far end (pass #9) ----
    zc = ZT - 17.5
    t.box(f"Return Chain Top {S}", sr(S, -105, -90), (Y_LB, Y_RF), (zc + PUL_D / 2 - 5, zc + PUL_D / 2 + 5),
          body=f"Return Chain Top {S} (clockwise; drones hang from its top run)")
    t.box(f"Return Chain Bottom {S}", sr(S, -105, -90), (Y_LB, Y_RF), (zc - PUL_D / 2 - 5, zc - PUL_D / 2 + 5),
          body=f"Return Chain Bottom {S}")
    for tag, y in (("Near", Y_LB), ("Far", Y_RF)):
        t.cyl(f"Return Sprocket {S} {tag}", PUL_D + 10, 15, [xs_, y, zc], "X", body=f"Return Sprocket {S} {tag}")
    for i, y in enumerate((150.0, 450.0)):
        t.box(f"Top Rail Hanger {S}{i + 1}", sr(S, -120, -100), (y - 12, y + 12), (ZT + 89, FT[0]))
    # ---- refill loop: station at Y_ST, then on to the service column at Y_SV ----
    for i, (a, b) in enumerate(gaps_split(SPUR[0], SPUR[1], arm_ys(Y_END) + arm_ys(Y_SV))):
        t.box(f"Refill Loop Rail {S} seg{i + 1}", sr(S, -80, -60), (a, b), (ZT + 70, ZT + 89),
              body=f"Refill Loop Rail {S} seg{i + 1}")
    t.box(f"Refill Loop Chain {S}", sr(S, -120, -105), (Y_END - 60, Y_SV + 60), (ZT + 150, ZT + 166),
          body=f"Refill Loop Chain {S} (hook runs here; lowers drones to the service carriage too)")
    t.box(f"Refill Loop Hanger {S}", sr(S, -120, -100), (Y_ST - 12, Y_ST + 12), (ZT + 166, FT[0]))
    # ---- print track screws stay in the wall ----
    for y in SCREWS:
        t.cyl(f"Pass Rail Screw {S} y{int(y)}", 15, 1500, [sx(S, -127.5), y, 100], "Z")
        t.box(f"Pass Rail Step Motor {S} y{int(y)}", sr(S, -150, -105), (y - 25, y + 25), (50, 100))
    # ---- floor rail: print floor -> storage ----
    for i, (a, b) in enumerate(gaps_split(-300.0, Y_S + 300.0, list(LY), w=45)):
        t.box(f"Shelf Floor Rail {S} seg{i + 1}", sr(S, -40, 0), (a, b), (0, 20),
              body=f"Shelf Floor Rail {S} seg{i + 1} (shelf rails roll on it)")
    t.box(f"Shelf Roll Belt {S}", sr(S, -48, -42), (-280, Y_S + 280), (4, 14), body=f"Shelf Roll Belt {S} (dog pushes the shelf)")
    # ---- flat storage stack ----
    for tag, yg in zip(("Front", "Back"), arm_ys(Y_S)):
        t.box(f"Stack Lift Guide {S} {tag}", sr(S, -135, -122), (yg - 10, yg + 10), (0, STACK_TOP),
              body=f"Stack Lift Guide {S} {tag}")
        t.box(f"Stack Lift Belt {S} {tag}", sr(S, -152, -144), (yg - 8, yg + 8), (40, STACK_TOP))
    t.cyl(f"Stack Lift Side Shaft {S}", 20, 230, [sx(S, -148), Y_S - 115, STACK_TOP], "Y")
    for tag, yy in zip(("Front", "Back"), arm_ys(Y_ST)):
        t.box(f"Refill Cradle {S} {tag}", sr(S, -70, -40), (yy - 15, yy + 15), (ZT - 120, ZT + 70))

for i, y in enumerate(UPR):
    t.box(f"Top Cross Member {i + 1}", (TUBE[0], MX - TUBE[0]), (y - 25, y + 25), FT)
for y in (UPR[0], UPR[-1]):
    t.box(f"Base Cross Member y{int(y)}", (TUBE[0], MX - TUBE[0]), (y - 25, y + 25), (0, 50))
t.cyl("Shelf Lift Cross Shaft", 25, MX + 2 * 148, [-148, 0, LIFT_SHAFT_Z], "X",
      body="Shelf Lift Cross Shaft (ties both sides to one motor)")
t.box("Shelf Lift Motor", (-230, -170), (-30, 30), (LIFT_SHAFT_Z - 30, LIFT_SHAFT_Z + 30),
      body="Shelf Lift Motor (stepper + 10:1 worm, self-locking)")

P = L - 600.0
xs = (612 + P, 870 + P)
t.box("Refill Magazine", xs, (Y_ST - 190, Y_ST + 190), (1640, 1900),
      body="Refill Magazine (bulk spools; rewinds the drone spools, never swaps them)")
for tag, x in (("Build", 650.0 + P), ("Support", 715.0 + P)):
    t.cyl(f"Refill Pinion {tag}", 24, 20, [x - 10, Y_ST, ZT - 92], "X")
    t.box(f"Refill Pinion Post {tag}", (x - 6, x + 6), (Y_ST - 8, Y_ST + 8), (1900, ZT - 98))
t.box("Refill Cutter + Threader", (760 + P, 840 + P), (Y_ST - 150, Y_ST - 100), (1900, 2010),
      body="Refill Cutter + Threader (open)")

t.cyl("Stack Lift Cross Shaft", 20, MX + 2 * 148, [-148, Y_S, STACK_TOP], "X")
t.box("Stack Lift Motor", (-230, -170), (Y_S - 30, Y_S + 30), (STACK_TOP - 30, STACK_TOP + 30),
      body="Stack Lift Motor (stepper + worm, self-locking)")
t.dump("tower7r.json")
print("tower7r", len(t.c), "PZ_A", round(PZ_A, 2), "Z0", round(Z0, 2), "frame Y", Y0, Y1, "len", Y1 - Y0)
