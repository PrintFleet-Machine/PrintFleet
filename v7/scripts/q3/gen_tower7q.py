"""Conveyor tower v7, three queue columns (down, up, down), 2026-12-02.

Run: python gen_tower7q.py <out_dir>
  -> tower7q.json (the queue changes; the shelf, lift, latch, track, stack parts are as gen_tower7s.py), shelfA7.json, shelfB7.json, lift7.json, latch7.json, track7.json, stack7.json, slift7.json

Changes against gen_tower7s.py (user, 2026-12-02): the queue goes DOWN at Y 1050 (ZT to the floor), UP at Y 750
(floor to ZB), DOWN at Y 450 (ZB to the print height) and enters the print track from above. The overhead feeder,
the return belt and the refill dock all hand drones to the back down column. The empty-shelf stack, the refill
station and the back frame move about 270 mm back to clear the back down column.

Earlier changes against gen_tower7.py:
  - the big printed part is gone; Shelf A carries a small finished part (300 tall)
  - clamp blades are replaced by the SHELF LIFT: 4 guides at Y +-150 (one per corner), shoes + arms + forks under
    the shelf side rails, one motor on a top cross shaft driving 4 belts (the lift is also the print Z stage)
  - PARK LATCHES on the uprights at Y +-300: tongues slide 35 mm in X under the shelf rails at Z 1240 and hold the
    finished shelf up top (real version: ratchet comb so any park height works)
  - the PRINT TRACK (pass rail + screw nuts) is its own component and moves; the screws stay in the wall
  - a FLOOR RAIL runs from the print floor back to the storage (Y -300..1500), with gaps for the lift forks
  - SHELF STORAGE (user, 2026-12-02): a flat stack of empty shelves under the refill station (Y 1230). The bottom
    shelf slides straight out along the floor rail to the print floor. Put back: the stack lift raises the stack by its
    track pins, the shelf slides back under, the stack sets down on it.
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

# ======================= tower geometry shared with the scheduler =======================
ZT, ZB = 2160.0, 1830.0
FT = (2350.0, 2400.0)
Z0 = 100.0 + R
PZ_A = 90.0 + 300.0 + R            # pass height over part A (part top 390)
Y_SERV, Y_FRONT, Y_UP, Y_MID = -800.0, -440.0, 450.0, 750.0
Y_END, Y_ST = 1050.0, 1400.0
UPR = (-950.0, -625.0, -300.0, 300.0, 600.0, 900.0, 1225.0, 1525.0, 1850.0)
LIFTS = {"Service": (Y_SERV, 850.0), "Front": (Y_FRONT, 100.0), "Down 2": (Y_UP, 200.0), "Up": (Y_MID, 50.0),
         "Down 1": (Y_END, 50.0)}
LIFT_TOP = {"Service": FT[0], "Front": FT[0], "Down 2": ZB + 170, "Up": ZB + 170, "Down 1": FT[0]}
SCREWS = (-570.0, 0.0, 520.0)
TOP_RUN = (Y_SERV - 150.0, Y_END + 60.0)
SPUR = (Y_END + 60.0, Y_ST + 150.0)
TOP_XFER = (Y_UP - 150.0, Y_MID + 150.0)          # top crossing, Up -> Down 2, at ZB
PASS_RAIL = (Y_FRONT - 150.0, Y_UP + 150.0)
XFER = (Y_MID - 150.0, Y_END + 150.0)              # bottom crossing, Down 1 -> Up, at Z0
Y0, Y1 = UPR[0] - 25, UPR[-1] + 25
TUBE = (-170.0, -120.0)
PUL_D = ZT - ZB
Y_S = 1500.0                       # centre of the flat storage stack (behind the back down column)
STACK_TOP = 700.0
LIFT_SHAFT_Z = 1750.0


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
    pgaps = [y for nm in ("Front", "Down 2") for y in arm_ys(LIFTS[nm][0])]
    segs = gaps_split(PASS_RAIL[0], PASS_RAIL[1], pgaps)
    # extra gaps where the shelf-lift shoes and arms pass (Y +-110..139)
    segs2 = []
    for a, b in segs:
        segs2 += [(max(a, p), min(b, q)) for p, q in gaps_split(a, b, [-125.0, 125.0], w=30) if True]
    for i, (a, b) in enumerate([s for s in segs2 if s[1] - s[0] > 5]):
        tk.append(tr.box(f"Pass Rail {S} seg{i + 1}", sr(S, -105, -85), (a, b), (20, 55),
                         body=f"Pass Rail {S} seg{i + 1} (C-channel; gaps let column arms and lift arms through)"))
    for y in SCREWS:
        tk.append(tr.box(f"Pass Rail Nut {S} y{int(y)}", sr(S, -120, -105), (y - 25, y + 25), (20, 55)))
tr.dump("track7.json")
print("track7", len(tr.c))

# ======================= tower v7 shelves =======================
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
    # ---- shelf lift: 2 guides + 2 belts per side, a Y shaft over them, bevel box to the cross shaft ----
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
    # ---- columns: guides + belt + motor in the wall ----
    for nm, (yl, z0) in LIFTS.items():
        zt = LIFT_TOP[nm]
        for tag, ya in zip(("Front", "Back"), arm_ys(yl)):
            t.box(f"{nm} Column Guide {S} {tag}", sr(S, -135, -122), (ya - 10, ya + 10), (z0, zt))
        t.box(f"{nm} Column Belt {S}", sr(S, -135, -125), (yl - 8, yl + 8), (z0 + 30, zt - 60))
        t.box(f"{nm} Column Motor {S}", sr(S, -150, -122), (yl - 30, yl + 30), (zt - 55, zt - 5) if zt < FT[0] else (FT[0] - 55, FT[0] - 5))
    # ---- overhead return loop ----
    tgaps = arm_ys(Y_FRONT) + arm_ys(Y_SERV) + arm_ys(Y_END)
    for i, (a, b) in enumerate(gaps_split(TOP_RUN[0], TOP_RUN[1], tgaps)):
        t.box(f"Return Top Rail {S} seg{i + 1}", sr(S, -80, -60), (a, b), (ZT + 70, ZT + 89),
              body=f"Return Top Rail {S} seg{i + 1} (track rollers ride on it)")
    for i, (a, b) in enumerate(gaps_split(TOP_XFER[0], TOP_XFER[1], arm_ys(Y_UP) + arm_ys(Y_MID))):
        t.box(f"Top Transfer Rail {S} seg{i + 1}", sr(S, -80, -60), (a, b), (ZB + 70, ZB + 89),
              body=f"Top Transfer Rail {S} seg{i + 1} (Up column -> Down 2 column; drones hang from it)")
    ya, yb = Y_FRONT + 60.0, Y_END
    zc = (ZT + ZB) / 2 + 147.5
    t.box(f"Return Belt Top {S}", sr(S, -105, -90), (ya, yb), (zc + PUL_D / 2 - 5, zc + PUL_D / 2 + 5),
          body=f"Return Belt Top {S} (clockwise; dogs push the track rollers)")
    t.box(f"Return Belt Bottom {S}", sr(S, -105, -90), (ya, yb), (zc - PUL_D / 2 - 5, zc - PUL_D / 2 + 5),
          body=f"Return Belt Bottom {S}")
    t.box(f"Service Spur Belt {S}", sr(S, -105, -90), (Y_SERV - 30, Y_FRONT - 40),
          (zc + PUL_D / 2 - 5, zc + PUL_D / 2 + 5), body=f"Service Spur Belt {S} (reversible)")
    for tag, y in (("Front", Y_SERV - 30), ("Back", Y_FRONT - 40)):
        t.cyl(f"Service Spur Pulley {S} {tag}", 50, 15, [sr(S, -105, -90)[0], y, zc + PUL_D / 2 - 25], "X")
    t.box(f"Service Spur Motor {S}", sr(S, -160, -105), (Y_SERV - 70, Y_SERV + 10), (zc + PUL_D / 2 - 60, zc + PUL_D / 2))
    for tag, y in (("Front", ya), ("Back", yb)):
        t.cyl(f"Return Sprocket {S} {tag}", PUL_D + 10, 15, [sr(S, -105, -90)[0], y, zc], "X",
              body=f"Return Sprocket {S} {tag}")
    t.box(f"Return Drive Motor {S}", sr(S, -160, -105), (ya - 40, ya + 40), (zc - 40, zc + 40))   # front: the back sprocket shares Y with the Down 1 column
    for i, y in enumerate((-150.0, 150.0, 450.0, 750.0)):  # 450 / 750 also carry the top transfer rail
        t.box(f"Return Hanger {S}{i + 1}", sr(S, -120, -100), (y - 12, y + 12), (ZB + 89, FT[0]))
        t.box(f"Return Hanger Foot {S}{i + 1}", sr(S, -100, -60), (y - 12, y + 12), (ZB + 60, ZB + 70))
    # ---- refill spur ----
    for i, (a, b) in enumerate(gaps_split(SPUR[0], SPUR[1], arm_ys(Y_END))):
        t.box(f"Spur Rail {S} seg{i + 1}", sr(S, -80, -60), (a, b), (ZT + 70, ZT + 89), body=f"Refill Spur Rail {S} seg{i + 1}")
    t.box(f"Puller Rail {S}", sr(S, -120, -105), (Y_END - 60, Y_ST + 120), (ZT + 150, ZT + 166),
          body=f"Puller Rail {S} (hook carriage runs here)")
    t.box(f"Spur Hanger {S}", sr(S, -120, -100), (Y_ST + 138, Y_ST + 162), (ZT + 89, FT[0]))
    # ---- print track screws stay in the wall (the rail + nuts are the Print Track part) ----
    for y in SCREWS:
        t.cyl(f"Pass Rail Screw {S} y{int(y)}", 15, 1500, [sx(S, -127.5), y, 100], "Z")
        t.box(f"Pass Rail Step Motor {S} y{int(y)}", sr(S, -150, -105), (y - 25, y + 25), (50, 100))
    xgaps = [y for nm in ("Up", "Down 1") for y in arm_ys(LIFTS[nm][0])]
    for i, (a, b) in enumerate(gaps_split(XFER[0], XFER[1], xgaps)):
        t.box(f"Bottom Transfer Rail {S} seg{i + 1}", sr(S, -105, -85), (a, b), (Z0 + 20, Z0 + 55))
    # ---- floor rail: print floor -> storage, gaps for the lift forks ----
    for i, (a, b) in enumerate(gaps_split(-300.0, Y_S + 300.0, list(LY), w=45)):
        t.box(f"Shelf Floor Rail {S} seg{i + 1}", sr(S, -40, 0), (a, b), (0, 20),
              body=f"Shelf Floor Rail {S} seg{i + 1} (shelf rails roll on it)")
    t.box(f"Shelf Roll Belt {S}", sr(S, -48, -42), (-280, Y_S + 280), (4, 14), body=f"Shelf Roll Belt {S} (dog pushes the shelf)")
    # ---- flat storage stack: 2 guides per side, forks under the track pins of the lowest held shelf ----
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
t.dump("tower7q.json")
print("tower7q", len(t.c), "PZ_A", round(PZ_A, 2), "Z0", round(Z0, 2))
