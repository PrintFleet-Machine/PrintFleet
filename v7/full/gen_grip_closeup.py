"""Close-up of one drone end on its EMT tube through a 3" bend pair, using the grip exactly as modeled
in EMT Drone v7 C50.sc (drone-local mm). Writes grip_build.json, grip_study.json, grip_meta.json."""
import json, math, os
OUT = os.path.dirname(os.path.abspath(__file__))
R, TD, OFF, SH = 76.2, 23.4, 41.7, 125.0
TXC = -50.0
Z0 = SH - OFF                       # tube centre under the wheel at home (83.3)
DV = 6.0                            # mm per frame
# path pieces (y, z) of the tube centreline, travel +Y first
A0 = (0.0, Z0); OA = (0.0, Z0 - R); A1 = (R, Z0 - R)
B0 = (R, Z0 - R - 200); OB = (2 * R, Z0 - R - 200); B1 = (2 * R, Z0 - 2 * R - 200)
P = [("L", (-310.0, Z0), A0), ("A", OA, math.pi / 2, 0.0), ("L", A1, B0), ("A", OB, math.pi, 1.5 * math.pi),
     ("L", B1, (B1[0] + 310, B1[1]))]

def plen(p):
    return math.dist(p[1], p[2]) if p[0] == "L" else R * abs(p[3] - p[2])

def at(s):
    """centre point and tangent angle at arc length s"""
    for p in P:
        L = plen(p)
        if s <= L or p is P[-1]:
            if p[0] == "L":
                u = ((p[2][0] - p[1][0]) / L, (p[2][1] - p[1][1]) / L)
                return (p[1][0] + u[0] * s, p[1][1] + u[1] * s), math.atan2(u[1], u[0])
            a = p[2] + (p[3] - p[2]) * s / L
            c = (p[1][0] + R * math.cos(a), p[1][1] + R * math.sin(a))
            d = 1 if p[3] > p[2] else -1
            return c, math.atan2(d * math.cos(a), -d * math.sin(a))
        s -= L

TOT = sum(plen(p) for p in P)
# dense centreline for distances
DENSE = [at(TOT * k / 4000)[0] for k in range(4001)]
def dist_line(q):
    return min(math.dist(q, d) for d in DENSE)

def rot(v, t):
    return (v[0] * math.cos(t) - v[1] * math.sin(t), v[0] * math.sin(t) + v[1] * math.cos(t))

# --------------------------------------------------------------- bodies
C = []
def box(name, x0, x1, y0, y1, z0, z1):
    C.append({"command": "solid.box", "params": {"name": name, "length": x1 - x0, "width": y1 - y0, "height": z1 - z0,
              "center": [(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2], "operation": "new", "body_name": name}})
def cyl(name, base, axis, dia, h):
    C.append({"command": "solid.cylinder", "params": {"name": name, "diameter": dia, "height": round(h, 3),
              "base": [round(v, 4) for v in base], "axis": [round(v, 6) for v in axis], "operation": "new",
              "body_name": name}})

tube, corner = [], []
def seg(nm, a, b, lst, ext=0.8):
    L = math.dist(a, b); u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
    cyl(nm, [TXC, a[0] - ext * u[0], a[1] - ext * u[1]], [0, u[0], u[1]], TD, L + 2 * ext); lst.append(nm)
seg("EMT In", P[0][1], P[0][2], tube); seg("EMT Drop", P[2][1], P[2][2], tube); seg("EMT Out", P[4][1], P[4][2], tube)
for lab, p in (("A", P[1]), ("B", P[3])):
    n = 18
    pts = [(p[1][0] + R * math.cos(p[2] + (p[3] - p[2]) * k / n), p[1][1] + R * math.sin(p[2] + (p[3] - p[2]) * k / n))
           for k in range(n + 1)]
    for k in range(n):
        seg(f"3in Corner {lab} {k}", pts[k], pts[k + 1], corner, ext=0.6)

frame = ["End Bar L", "Top Tube Front", "Top Tube Back", "Drive Shaft", "Shaft Hanger L", "Follower Roller L"]
box("End Bar L", -30, -14, -125, 125, 70, 150)
box("Top Tube Front", -30, 60, -125, -95, 107.5, 122.5)
box("Top Tube Back", -30, 60, 95, 125, 107.5, 122.5)
cyl("Drive Shaft", [-103, 0, 125], [1, 0, 0], 22, 163)
box("Shaft Hanger L", -103, -93, -10, 10, -97, 125)
cyl("Follower Roller L", [-103, 0, -97], [1, 0, 0], 16, 10)
grip = ["Grip Plate L"]
box("Grip Plate L", -66, -60, -60, 60, 46, 135)
cyl("Drive Wheel L", [-58, 0, 125], [1, 0, 0], 60, 16); box("Drive Wheel Mark", -59.5, -57.9, -2.5, 2.5, 127, 153)
WHEEL = ["Drive Wheel L", "Drive Wheel Mark"]
IDL = {}
for nm, y in (("Front", -45.0), ("Back", 45.0)):
    cyl(f"Idler {nm}", [-58, y, 56.6], [1, 0, 0], 30, 16)
    box(f"Idler {nm} Mark", -59.5, -57.9, y - 2, y + 2, 58, 70)
    IDL[nm] = [f"Idler {nm}", f"Idler {nm} Mark"]

def comp(name, bodies):
    C.append({"command": "component.create", "params": {"name": name, "parent": "root", "activate": False}})
    C.append({"command": "component.move_bodies", "params": {"bodies": bodies, "component": name}})
comp("Drone End", frame); comp("Grip", grip); comp("Drive Wheel", WHEEL)
comp("Idler Front", IDL["Front"]); comp("Idler Back", IDL["Back"])

def look(bodies, color, opacity=1.0):
    C.append({"command": "appearance.assign", "params": {"bodies": bodies, "color": color, "opacity": opacity}})
look(tube, "#c9ced3"); look(corner, "#8a6fc0")
look(["End Bar L", "Top Tube Front", "Top Tube Back"], "#2f6fd6")
look(["Drive Shaft", "Shaft Hanger L", "Follower Roller L"], "#7d858c")
look(["Grip Plate L"], "#3aa86b", 0.3)
look(["Drive Wheel L"], "#e8892b"); look(["Idler Front", "Idler Back"], "#f2c230")
look(["Drive Wheel Mark", "Idler Front Mark", "Idler Back Mark"], "#222222")

J = []
for nm in ("Drone End", "Grip", "Drive Wheel", "Idler Front", "Idler Back"):
    J.append({"command": "occurrence.ground", "params": {"occurrence": nm, "grounded": False}})
fr = {"origin": [-60, 0, 125], "z": [1, 0, 0], "x": [0, 1, 0]}
J.append({"command": "joint.create", "params": {"type": "planar", "name": "Travel", "flip": True,
          "limits": [[-3000, 3000], [-3000, 3000], [0, 0]], "quiet": True,
          "a": {"occurrence": 0, "frame": fr}, "b": {"occurrence": "Drone End", "frame": fr}}})
J.append({"command": "joint.create", "params": {"type": "revolute", "name": "Grip Turn", "flip": True, "quiet": True,
          "a": {"occurrence": "Drone End", "point": [-60, 0, 125], "z": [1, 0, 0]},
          "b": {"occurrence": "Grip", "point": [-60, 0, 125], "z": [1, 0, 0]}}})
for nm, p in (("Drive Wheel", [-50, 0, 125]), ("Idler Front", [-50, -45, 56.6]), ("Idler Back", [-50, 45, 56.6])):
    J.append({"command": "joint.create", "params": {"type": "revolute", "name": f"Spin {nm}", "flip": True,
              "quiet": True, "a": {"occurrence": "Grip", "point": p, "z": [1, 0, 0]},
              "b": {"occurrence": nm, "point": p, "z": [1, 0, 0]}}})
json.dump({"commands": C}, open(f"{OUT}/grip_build.json", "w"), indent=0)
json.dump({"commands": J}, open(f"{OUT}/grip_joints.json", "w"), indent=0)

# --------------------------------------------------------------- motion
N = int((TOT - 120) / DV) + 1
ty, tz, gt, sw, sf, sb, meta = [], [], [], [], [], [], []
W0 = (0.0, SH)
prev_c, prev_t = None, None
spin_w = spin_i = 0.0
for f in range(N):
    s = min(TOT - 60, 60 + f * DV)
    c, t = at(s)
    n = rot((0, 1), t)                         # wheel side (left of travel)
    W = (c[0] + OFF * n[0], c[1] + OFF * n[1])
    if prev_c is not None:                     # roll on the surface: contact path length / radius
        dt = (t - prev_t + math.pi) % (2 * math.pi) - math.pi
        ds = math.dist(c, prev_c)
        dsw = ds - (TD / 2) * dt               # wheel-side surface (left)
        dsi = ds + (TD / 2) * dt               # idler-side surface (right)
        spin_w += -math.degrees(dsw / 30.0)
        spin_i += math.degrees(dsi / 15.0)
    prev_c, prev_t = c, t
    ty.append([f, round(W[0] - W0[0], 3)]); tz.append([f, round(W[1] - W0[1], 3)])
    gt.append([f, round(math.degrees(t), 3)])
    sw.append([f, round(spin_w, 2)]); sf.append([f, round(spin_i, 2)]); sb.append([f, round(spin_i, 2)])
    rec = {}
    for nm, y in (("front", -45.0), ("back", 45.0)):
        q = rot((y, 56.6 - SH), t); q = (W[0] + q[0], W[1] + q[1])
        rec[nm] = round(dist_line(q) - (15 + TD / 2), 1)   # >0 gap, <0 into the tube
    meta.append(rec)
keys = [{"joint": "Travel", "index": 0, "points": ty}, {"joint": "Travel", "index": 1, "points": tz},
        {"joint": "Grip Turn", "points": gt}, {"joint": "Spin Drive Wheel", "points": sw},
        {"joint": "Spin Idler Front", "points": sf}, {"joint": "Spin Idler Back", "points": sb}]
json.dump({"commands": [{"command": "motion.study", "params": {"name": "Grip Close-up", "steps": N - 1, "keys": keys}}]},
          open(f"{OUT}/grip_study.json", "w"))
json.dump({"N": N, "gaps": meta}, open(f"{OUT}/grip_meta.json", "w"))
print("frames", N, "length", round(TOT, 1))
print("worst into tube", min(min(m.values()) for m in meta), "worst gap", max(max(m.values()) for m in meta))
for f in range(0, N, 8):
    print(f, meta[f])
