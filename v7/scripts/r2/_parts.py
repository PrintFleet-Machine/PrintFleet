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

